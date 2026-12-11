#!/usr/bin/env python3

from __future__ import annotations

import argparse
import re
import shutil
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import NamedTuple
from urllib.parse import urlparse

import rdflib
from rdflib.namespace import OWL, RDF

PAV_VERSION = rdflib.URIRef("http://purl.org/pav/version")
W3ID_PREFIXES = ("gaia-x4plcaad/ontologies/", "ascs-ev/envited-x/")
VERSIONED_DOMAIN_RE = re.compile(r"-v\d+(?:\.\d+)*(?:-[0-9A-Za-z.-]+)?$")
IRI_VERSION_RE = re.compile(r"/v(\d+(?:\.\d+)*)(?:-([^/]+))?(?:/|$)")
NUMERIC_VERSION_RE = re.compile(
    r"^(?:Version\s+)?v?(\d+(?:\.\d+)*)(?:-(.+))?$", re.IGNORECASE
)


@dataclass(frozen=True)
class PublishedVersion:
    domain_dir: str
    version_iri: str
    version_info: str | None
    version_dir: Path


class VersionRank(NamedTuple):
    is_stable: bool
    is_canonical_prerelease: bool
    version: tuple[int, ...]
    version_iri: str


def w3id_path(version_iri: str) -> str | None:
    parsed = urlparse(version_iri)
    if parsed.netloc != "w3id.org":
        return None
    path = parsed.path.lstrip("/").rstrip("/")
    if any(path.startswith(prefix) for prefix in W3ID_PREFIXES):
        return path
    return None


def parse_ontology_metadata(owl_path: Path) -> tuple[str | None, str | None]:
    g = rdflib.Graph()
    g.parse(owl_path)
    ontology = next(g.subjects(RDF.type, OWL.Ontology), None)
    if ontology is None:
        return None, None
    version_iri = g.value(ontology, OWL.versionIRI) or ontology
    version_info = g.value(ontology, OWL.versionInfo) or g.value(ontology, PAV_VERSION)
    return str(version_iri), (
        str(version_info).strip() if version_info is not None else None
    )


def parse_version_tuple(
    version_info: str | None, version_iri: str
) -> tuple[tuple[int, ...], bool]:
    is_prerelease = False
    if version_info:
        match = NUMERIC_VERSION_RE.match(version_info.strip())
        if match:
            parts = tuple(int(part) for part in match.group(1).split("."))
            is_prerelease = match.group(2) is not None
            return parts, is_prerelease
        is_prerelease = "-" in version_info

    iri_match = IRI_VERSION_RE.search(version_iri)
    if iri_match:
        parts = tuple(int(part) for part in iri_match.group(1).split("."))
        is_prerelease = is_prerelease or (iri_match.group(2) is not None)
        return parts, is_prerelease

    return (0,), is_prerelease


def rank_version(candidate: PublishedVersion) -> VersionRank:
    version_parts, is_prerelease = parse_version_tuple(
        candidate.version_info, candidate.version_iri
    )
    padded_version = version_parts + (0,) * max(0, 3 - len(version_parts))
    is_stable = not is_prerelease
    is_canonical_domain = VERSIONED_DOMAIN_RE.search(candidate.domain_dir) is None
    return VersionRank(
        is_stable=is_stable,
        is_canonical_prerelease=(not is_stable and is_canonical_domain),
        version=padded_version,
        version_iri=candidate.version_iri,
    )


def select_latest_version(candidates: list[PublishedVersion]) -> PublishedVersion:
    if not candidates:
        raise ValueError("candidates must be non-empty")
    return max(candidates, key=rank_version)


def merge_shacl(shacl_files: list[Path], output_path: Path) -> None:
    g = rdflib.Graph()
    for file_path in shacl_files:
        g.parse(file_path)
    g.serialize(destination=output_path, format="turtle")


def build_w3id_site(
    artifacts_dir: Path, w3id_dir: Path
) -> dict[Path, PublishedVersion]:
    w3id_dir.mkdir(parents=True, exist_ok=True)
    by_parent: dict[Path, list[PublishedVersion]] = defaultdict(list)

    for owl_path in sorted(artifacts_dir.glob("*/*.owl.ttl")):
        version_iri, version_info = parse_ontology_metadata(owl_path)
        if not version_iri:
            continue

        path = w3id_path(version_iri)
        if not path:
            continue

        version_dir = w3id_dir / path
        version_dir.mkdir(parents=True, exist_ok=True)

        shutil.copy2(owl_path, version_dir / "ontology.ttl")

        shacl_files = sorted(owl_path.parent.glob("*.shacl.ttl"))
        if shacl_files:
            merge_shacl(shacl_files, version_dir / "shapes.ttl")

        context_files = sorted(owl_path.parent.glob("*.context.jsonld"))
        if context_files:
            shutil.copy2(context_files[0], version_dir / "context.jsonld")

        schema_files = sorted(owl_path.parent.glob("*.schema.json"))
        if schema_files:
            shutil.copy2(schema_files[0], version_dir / "schema.json")

        by_parent[version_dir.parent].append(
            PublishedVersion(
                domain_dir=owl_path.parent.name,
                version_iri=version_iri,
                version_info=version_info,
                version_dir=version_dir,
            )
        )

    latest_winners: dict[Path, PublishedVersion] = {}
    for parent_dir, candidates in sorted(by_parent.items()):
        winner = select_latest_version(candidates)
        latest_winners[parent_dir] = winner
        latest_dir = parent_dir / "latest"
        latest_dir.mkdir(parents=True, exist_ok=True)
        shutil.copy2(winner.version_dir / "ontology.ttl", latest_dir / "ontology.ttl")
        if (winner.version_dir / "shapes.ttl").exists():
            shutil.copy2(winner.version_dir / "shapes.ttl", latest_dir / "shapes.ttl")
        if (winner.version_dir / "context.jsonld").exists():
            shutil.copy2(
                winner.version_dir / "context.jsonld", latest_dir / "context.jsonld"
            )
        if (winner.version_dir / "schema.json").exists():
            shutil.copy2(winner.version_dir / "schema.json", latest_dir / "schema.json")

    return latest_winners


def main() -> int:
    parser = argparse.ArgumentParser(description="Build W3ID redirect artifacts.")
    parser.add_argument(
        "--artifacts-dir",
        type=Path,
        default=Path("artifacts"),
        help="Path to the repository artifacts directory.",
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path("site") / "w3id",
        help="Destination directory for W3ID redirect artifacts.",
    )
    args = parser.parse_args()
    build_w3id_site(args.artifacts_dir.resolve(), args.output_dir.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
