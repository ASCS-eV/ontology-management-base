#!/usr/bin/env python3

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
SCRIPT_PATH = ROOT_DIR / "scripts" / "build_w3id_site.py"

_SPEC = importlib.util.spec_from_file_location("build_w3id_site", SCRIPT_PATH)
assert _SPEC and _SPEC.loader
build_w3id = importlib.util.module_from_spec(_SPEC)
sys.modules["build_w3id_site"] = build_w3id
_SPEC.loader.exec_module(build_w3id)


def _write_ontology(
    artifacts_dir: Path,
    domain: str,
    version_iri: str,
    version_info: str,
    *,
    with_schema: bool = False,
) -> None:
    domain_dir = artifacts_dir / domain
    domain_dir.mkdir(parents=True, exist_ok=True)
    (domain_dir / f"{domain}.owl.ttl").write_text(
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        "@prefix pav: <http://purl.org/pav/> .\n"
        f"<{version_iri}> a owl:Ontology ;\n"
        f'    pav:version "{version_info}"@en .\n',
        encoding="utf-8",
    )
    (domain_dir / f"{domain}.shacl.ttl").write_text(
        "@prefix sh: <http://www.w3.org/ns/shacl#> .\n"
        f"<{version_iri}/Shape> a sh:NodeShape .\n",
        encoding="utf-8",
    )
    (domain_dir / f"{domain}.context.jsonld").write_text(
        f'{{"@context": {{"@vocab": "{version_iri}/"}}}}\n',
        encoding="utf-8",
    )
    if with_schema:
        (domain_dir / f"{domain}.schema.json").write_text(
            f'{{"$id": "{version_iri}/schema", "type": "object"}}\n',
            encoding="utf-8",
        )


def test_build_w3id_site_keeps_canonical_v1_as_latest_when_v2_is_alpha(tmp_path: Path):
    artifacts = tmp_path / "artifacts"
    out = tmp_path / "w3id"
    _write_ontology(
        artifacts,
        "openlabel",
        "https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha",
        "1.1.0-alpha",
    )
    _write_ontology(
        artifacts,
        "openlabel-v2",
        "https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha",
        "2.0.0-alpha",
    )

    winners = build_w3id.build_w3id_site(artifacts, out)

    parent = out / "ascs-ev" / "envited-x" / "openlabel"
    assert winners[parent].domain_dir == "openlabel"
    assert (parent / "v1.1.0-alpha" / "ontology.ttl").exists()
    assert (parent / "v2.0.0-alpha" / "ontology.ttl").exists()
    assert (parent / "latest" / "ontology.ttl").read_bytes() == (
        parent / "v1.1.0-alpha" / "ontology.ttl"
    ).read_bytes()
    assert (parent / "latest" / "context.jsonld").read_bytes() == (
        parent / "v1.1.0-alpha" / "context.jsonld"
    ).read_bytes()


def test_build_w3id_site_copies_schema_json_to_version_and_latest(tmp_path: Path):
    artifacts = tmp_path / "artifacts"
    out = tmp_path / "w3id"
    _write_ontology(
        artifacts,
        "openlabel",
        "https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha",
        "1.1.0-alpha",
        with_schema=True,
    )

    winners = build_w3id.build_w3id_site(artifacts, out)

    parent = out / "ascs-ev" / "envited-x" / "openlabel"
    version_schema = parent / "v1.1.0-alpha" / "schema.json"
    latest_schema = parent / "latest" / "schema.json"
    assert winners[parent].domain_dir == "openlabel"
    assert version_schema.exists()
    assert latest_schema.exists()
    assert latest_schema.read_bytes() == version_schema.read_bytes()
    assert (
        version_schema.read_bytes()
        == (artifacts / "openlabel" / "openlabel.schema.json").read_bytes()
    )


def test_select_latest_version_prefers_stable_over_higher_prerelease(tmp_path: Path):
    v1 = build_w3id.PublishedVersion(
        domain_dir="openlabel",
        version_iri="https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0",
        version_info="1.1.0",
        version_dir=tmp_path / "v1.1.0",
    )
    v2_alpha = build_w3id.PublishedVersion(
        domain_dir="openlabel-v2",
        version_iri="https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha",
        version_info="2.0.0-alpha",
        version_dir=tmp_path / "v2.0.0-alpha",
    )

    assert build_w3id.select_latest_version([v1, v2_alpha]) == v1


def test_select_latest_version_promotes_higher_stable_release(tmp_path: Path):
    v1 = build_w3id.PublishedVersion(
        domain_dir="openlabel",
        version_iri="https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0",
        version_info="1.1.0",
        version_dir=tmp_path / "v1.1.0",
    )
    v2_stable = build_w3id.PublishedVersion(
        domain_dir="openlabel-v2",
        version_iri="https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0",
        version_info="2.0.0",
        version_dir=tmp_path / "v2.0.0",
    )

    assert build_w3id.select_latest_version([v1, v2_stable]) == v2_stable


def test_build_w3id_site_preserves_single_version_domain_behavior(tmp_path: Path):
    artifacts = tmp_path / "artifacts"
    out = tmp_path / "w3id"
    _write_ontology(
        artifacts,
        "hdmap",
        "https://w3id.org/ascs-ev/envited-x/hdmap/v6",
        "v6",
    )

    winners = build_w3id.build_w3id_site(artifacts, out)

    parent = out / "ascs-ev" / "envited-x" / "hdmap"
    assert winners[parent].domain_dir == "hdmap"
    assert (parent / "latest" / "ontology.ttl").read_bytes() == (
        parent / "v6" / "ontology.ttl"
    ).read_bytes()
    assert not (parent / "v6" / "schema.json").exists()
    assert not (parent / "latest" / "schema.json").exists()
