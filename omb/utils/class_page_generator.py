#!/usr/bin/env python3
"""
Class Page Generator - Generate per-class documentation pages with visualizations.

Creates individual documentation pages for each OWL class, featuring:
    - Interactive WebVOWL visualization
- Inheritance tree (parents and children)
- Slots table with cardinality, range, and inheritance provenance
- Usages table (where this class is referenced)
- Cross-domain navigation links

FEATURE SET:
============
1. generate_class_pages - Create docs/ontologies/classes/{domain}/{class}.md
2. build_class_index - Build cross-domain class lookup for usages
3. generate_gx_redirect - Create redirect page for gx domain

USAGE:
======
    from omb.utils.class_page_generator import generate_all_class_pages

    generate_all_class_pages()

STANDALONE TESTING:
==================
    python3 -m omb.utils.class_page_generator [--verbose] [--domain DOMAIN]

DEPENDENCIES:
=============
- rdflib: RDF graph handling

NOTES:
======
- gx domain redirects to official Gaia-X docs
- Cross-domain references link to appropriate pages
"""

from __future__ import annotations

import argparse
import os
import re
import shutil
from typing import Dict, List, Optional, Set
from urllib.parse import quote

from omb.core.iri_utils import get_local_name
from omb.core.logging import configure_cli_logging, get_logger
from omb.core.paths import builtin_data_root
from omb.utils.class_model import (
    EXTERNAL_DOMAINS,
    ClassIndex,
    ClassInfo,
    PropertyInfo,
    UsageInfo,
    apply_inherited_properties,
    build_usages_index,
    collect_property_paths,
    extract_classes,
    extract_domain_from_iri,
    extract_properties,
    parse_turtle_file,
)
from omb.utils.doc_helpers import (
    anchor_id as _anchor_id,
    extract_version_info as _extract_version_info,
)
from omb.utils.registry_resolver import RegistryResolver

__all__ = [
    "EXTERNAL_DOMAINS",
    "ClassIndex",
    "ClassInfo",
    "PropertyInfo",
    "UsageInfo",
    "apply_inherited_properties",
    "build_usages_index",
    "collect_property_paths",
    "extract_classes",
    "extract_domain_from_iri",
    "extract_properties",
    "generate_all_class_pages",
    "generate_domain_index",
    "render_class_page",
]

logger = get_logger(__name__)


def local_name(iri: str) -> str:
    return get_local_name(iri.rstrip("/"))


ROOT_DIR = builtin_data_root()
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
DOCS_DIR = ROOT_DIR / "docs"
CLASSES_DIR = DOCS_DIR / "ontologies" / "classes"
MKDOCS_YML = ROOT_DIR / "mkdocs.yml"

WEBVOWL_BASE_URL = "https://service.tib.eu/webvowl/#iri="


def _load_site_url() -> Optional[str]:
    if not MKDOCS_YML.exists():
        return None
    for line in MKDOCS_YML.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if stripped.startswith("site_url:"):
            return stripped.split("site_url:", 1)[1].strip()
    return None


SITE_URL = os.environ.get("DOCS_SITE_URL") or _load_site_url()
ARTIFACTS_SITE_BASE_URL = f"{SITE_URL.rstrip('/')}/artifacts" if SITE_URL else None


def _is_local_site() -> bool:
    if not SITE_URL:
        return False
    lowered = SITE_URL.lower()
    return "127.0.0.1" in lowered or "localhost" in lowered


def build_raw_owl_url(
    domain: str, version_info: str, filename: Optional[str] = None
) -> str:
    """Build an absolute URL for an OWL file (used by WebVOWL)."""
    owl_name = filename or f"{domain}.owl.ttl"
    if ARTIFACTS_SITE_BASE_URL:
        return f"{ARTIFACTS_SITE_BASE_URL}/{domain}/{version_info}/{owl_name}"
    return (
        "https://raw.githubusercontent.com/ASCS-eV/"
        f"ontology-management-base/main/artifacts/{domain}/{owl_name}"
    )


def build_webvowl_url(owl_url: str) -> str:
    """Build a WebVOWL viewer URL for an OWL file."""
    return f"{WEBVOWL_BASE_URL}{quote(owl_url, safe='')}"


def safe_filename(name: str) -> str:
    """Convert name to safe filename."""
    return re.sub(r"[^a-zA-Z0-9_-]", "_", name)


def _build_class_url(domain: str, class_name: str) -> Optional[str]:
    if not SITE_URL:
        return None
    base = SITE_URL.rstrip("/")
    filename = safe_filename(class_name)
    return f"{base}/ontologies/classes/{domain}/{filename}/"


parse_owl_file = parse_turtle_file
parse_shacl_file = parse_turtle_file


def _format_class_link(
    class_iri: str,
    current_domain: str,
    index: ClassIndex,
) -> str:
    class_name = local_name(class_iri)
    domain = index.class_domain(class_iri)

    if domain in EXTERNAL_DOMAINS:
        ext = EXTERNAL_DOMAINS[domain]
        url = ext["class_url"].format(**{"class": class_name})
        return f"[{class_name}]({url}){{ target=_blank }}"

    if domain and class_iri in index.by_domain.get(domain, {}):
        if domain == current_domain:
            return f"[{class_name}]({safe_filename(class_name)}.md)"
        return f"[{class_name}](../{domain}/{safe_filename(class_name)}.md)"

    return class_name


def _build_ancestry_paths(class_iri: str, index: ClassIndex) -> List[List[str]]:
    info = index.class_info(class_iri)
    if not info or not info.parents:
        return [[class_iri]]

    paths: List[List[str]] = []
    for parent in info.parents:
        if index.class_info(parent) is None:
            paths.append([parent, class_iri])
            continue
        for path in _build_ancestry_paths(parent, index):
            paths.append(path + [class_iri])

    return paths


def _render_descendants(
    class_iri: str,
    depth: int,
    current_domain: str,
    index: ClassIndex,
) -> List[str]:
    indent = "  " * depth
    lines = [f"{indent}- {_format_class_link(class_iri, current_domain, index)}"]
    info = index.class_info(class_iri)
    if info:
        for child in info.children:
            lines.extend(_render_descendants(child, depth + 1, current_domain, index))
    return lines


def _render_inheritance_tree(class_info: ClassInfo, index: ClassIndex) -> List[str]:
    paths = _build_ancestry_paths(class_info.iri, index)
    if not paths:
        return ["_No inheritance available._"]

    lines: List[str] = []
    for path in paths:
        for depth, iri in enumerate(path):
            indent = "  " * depth
            lines.append(
                f"{indent}- {_format_class_link(iri, class_info.domain, index)}"
            )
            if iri == class_info.iri:
                for child in class_info.children:
                    lines.extend(
                        _render_descendants(child, depth + 1, class_info.domain, index)
                    )
    return lines


def _render_inheritance_mermaid(class_info: ClassInfo, index: ClassIndex) -> List[str]:
    paths = _build_ancestry_paths(class_info.iri, index)
    if not paths:
        return ["_No inheritance diagram available._"]

    edges = set()
    nodes = set()

    for path in paths:
        nodes.update(path)
        for idx in range(len(path) - 1):
            edges.add((path[idx], path[idx + 1]))

    nodes.add(class_info.iri)
    for child in class_info.children:
        edges.add((class_info.iri, child))
        nodes.add(child)

    id_map: Dict[str, str] = {}
    seen: Dict[str, int] = {}
    for iri in sorted(nodes):
        label = local_name(iri)
        base = re.sub(r"[^a-zA-Z0-9_]", "_", label) or "Class"
        count = seen.get(base, 0)
        seen[base] = count + 1
        id_map[iri] = f"{base}_{count}" if count else base

    lines = ["```mermaid", "graph TD"]
    for iri in sorted(nodes):
        lines.append(f'{id_map[iri]}["{local_name(iri)}"]')

    for parent, child in sorted(edges):
        lines.append(f"{id_map[parent]} --> {id_map[child]}")

    for iri in sorted(nodes):
        domain = index.class_domain(iri)
        class_name = local_name(iri)
        url = None
        if domain in EXTERNAL_DOMAINS:
            url = EXTERNAL_DOMAINS[domain]["class_url"].format(**{"class": class_name})
        elif domain and iri in index.by_domain.get(domain, {}):
            url = _build_class_url(domain, class_name)
        if url:
            lines.append(f'click {id_map[iri]} "{url}"')

    lines.append("```")
    return lines


def render_class_page(
    class_info: ClassInfo,
    all_classes: Dict[str, Dict[str, ClassInfo]],
    usages_index: Dict[str, List[UsageInfo]],
    version_info: str,
    property_paths_by_domain: Dict[str, Set[str]],
    index: Optional[ClassIndex] = None,
) -> str:
    idx = index or ClassIndex.build(
        all_classes,
        property_paths_by_domain=property_paths_by_domain,
        usages=usages_index,
    )
    domain = class_info.domain
    lines = [
        f"# {class_info.label}",
        "",
        f"**IRI:** `{class_info.iri}`",
        "",
    ]

    if class_info.comment:
        lines.extend([class_info.comment, ""])

    lines.append("## Class Diagram")
    lines.append("")
    if _is_local_site():
        lines.extend(_render_inheritance_mermaid(class_info, idx))
        lines.append("")
    else:
        owl_url = build_raw_owl_url(domain, version_info)
        webvowl_url = build_webvowl_url(owl_url)
        lines.extend(
            [
                '<div class="ontology-webvowl">',
                f'  <iframe src="{webvowl_url}" title="WebVOWL: {domain}" loading="lazy"></iframe>',
                "</div>",
                "",
                f"[Open in WebVOWL]({webvowl_url}){{ target=_blank }}",
                "",
            ]
        )

    lines.extend(["## Inheritance", "", *_render_inheritance_tree(class_info, idx), ""])

    if class_info.properties:
        lines.extend(
            [
                "## Slots",
                "",
                "| Name | Cardinality and Range | Description | Inheritance |",
                "|------|-----------------------|-------------|-------------|",
            ]
        )

        for prop in sorted(class_info.properties, key=lambda p: p.name.lower()):
            cardinality = _format_cardinality(prop.min_count, prop.max_count)
            prop_type = _format_property_type(prop, domain, idx)
            desc = (prop.description or "").replace("\n", " ").replace("|", "\\|")
            has_type = prop_type and prop_type != "-"
            card_range = f"{cardinality}<br>{prop_type}" if has_type else cardinality

            provenance = (
                "direct"
                if prop.provenance == "direct"
                else _format_class_link(prop.provenance, domain, idx)
            )

            prop_label = prop.name
            if prop.path.startswith("http"):
                prop_domain = idx.property_domain(prop.path, current_domain=domain)
                if prop_domain and prop.path in idx.property_paths_by_domain.get(
                    prop_domain, ()
                ):
                    anchor = f"prop-{_anchor_id(prop.path)}"
                    prop_label = (
                        f"[{prop.name}](../../properties/{prop_domain}.md#{anchor})"
                    )
                else:
                    prop_label = f"[{prop.name}]({prop.path}){{ target=_blank }}"

            lines.append(f"| {prop_label} | {card_range} | {desc} | {provenance} |")

        lines.append("")

    usages = idx.usages.get(class_info.iri, [])
    if usages:
        lines.extend(
            [
                "## Usages",
                "",
                "This class is referenced by:",
                "",
                "| Class | Property | Domain |",
                "|-------|----------|--------|",
            ]
        )

        for usage in sorted(
            usages, key=lambda u: (u.source_domain, local_name(u.source_class))
        ):
            source_name = local_name(usage.source_class)
            if usage.source_domain == domain:
                source_link = f"[{source_name}]({safe_filename(source_name)}.md)"
            elif usage.source_domain in EXTERNAL_DOMAINS:
                ext = EXTERNAL_DOMAINS[usage.source_domain]
                url = ext["class_url"].format(**{"class": source_name})
                source_link = f"[{source_name}]({url}){{ target=_blank }}"
            else:
                source_link = f"[{source_name}](../{usage.source_domain}/{safe_filename(source_name)}.md)"

            lines.append(
                f"| {source_link} | {usage.property_name} | {usage.source_domain} |"
            )

        lines.append("")

    link_prefix = f"../../../artifacts/{domain}/{version_info}"
    source_lines = _build_source_lines(domain, link_prefix)
    lines.extend(["## Source", ""])
    if source_lines:
        lines.extend(source_lines)
    else:
        lines.append("- (No source artifacts found)")
    lines.append("")

    return "\n".join(lines)


def _format_cardinality(min_count: Optional[str], max_count: Optional[str]) -> str:
    """Format cardinality string."""
    min_val = min_count or "0"
    max_val = max_count or "*"
    if min_val == max_val:
        return min_val
    return f"{min_val}..{max_val}"


def _format_property_type(
    prop: PropertyInfo, current_domain: str, index: ClassIndex
) -> str:
    """Format property type with links."""
    if prop.datatype:
        return f"`{local_name(prop.datatype)}`"

    if prop.class_ref:
        return _format_class_link(prop.class_ref, current_domain, index)

    if prop.node_ref:
        return _format_class_link(prop.node_ref, current_domain, index)

    return "-"


def generate_domain_index(
    domain: str, classes: Dict[str, ClassInfo], version_info: str
) -> str:
    """Generate index page for a domain's classes."""
    lines = [
        f"# {domain} Classes",
        "",
        f"This domain defines {len(classes)} classes.",
        "",
        "## Class List",
        "",
        "| Class | Description |",
        "|-------|-------------|",
    ]

    for class_info in sorted(classes.values(), key=lambda c: c.label.lower()):
        class_name = local_name(class_info.iri)
        desc = (class_info.comment or "").replace("\n", " ").replace("|", "\\|")
        if len(desc) > 80:
            desc = desc[:77] + "..."
        lines.append(
            f"| [{class_info.label}]({safe_filename(class_name)}.md) | {desc} |"
        )

    artifacts_prefix = f"../../../artifacts/{domain}/{version_info}"
    source_lines = _build_source_lines(domain, artifacts_prefix, code_label=False)
    lines.extend(["", "## Artifacts", ""])
    lines.extend(source_lines or ["- (No artifacts found)"])
    lines.append("")

    return "\n".join(lines)


def generate_gx_redirect_page() -> str:
    """Generate redirect page for gx domain."""
    ext = EXTERNAL_DOMAINS["gx"]
    return f"""# Gaia-X Ontology

The Gaia-X ontology is maintained by the Gaia-X community. This project extends
and references the official Gaia-X types.

## Official Documentation

For complete class definitions, interactive visualizations, and the latest
specifications, please visit the official documentation:

**[{ext["url"]}]({ext["url"]}){{ .md-button .md-button--primary target=_blank }}**

## Common Classes Referenced

The following Gaia-X classes are commonly referenced by ENVITED-X ontologies:

- [LegalPerson]({ext["class_url"].format(**{"class": "LegalPerson"})}){{ target=_blank }}
- [ServiceOffering]({ext["class_url"].format(**{"class": "ServiceOffering"})}){{ target=_blank }}
- [DataResource]({ext["class_url"].format(**{"class": "DataResource"})}){{ target=_blank }}
- [Participant]({ext["class_url"].format(**{"class": "Participant"})}){{ target=_blank }}
"""


def _build_source_lines(
    domain: str, link_prefix: str, *, code_label: bool = True
) -> List[str]:
    domain_dir = ARTIFACTS_DIR / domain
    if not domain_dir.exists():
        return []

    standard_owl = domain_dir / f"{domain}.owl.ttl"
    owl_files = (
        [standard_owl]
        if standard_owl.exists()
        else sorted(domain_dir.glob("*.owl.ttl"))
    )
    groups = [
        ("OWL", owl_files),
        ("SHACL", sorted(domain_dir.glob("*.shacl.ttl"))),
        ("Context", sorted(domain_dir.glob("*.context.jsonld"))),
    ]
    lines: List[str] = []
    for kind, paths in groups:
        for path in paths:
            label = f"`{path.name}`" if code_label else path.name
            lines.append(f"- {kind}: [{label}]({link_prefix}/{path.name})")
    return lines


def generate_classes_index(all_domains: List[str]) -> str:
    """Generate main classes index page."""
    lines = [
        "# Ontology Classes",
        "",
        "Browse classes by domain:",
        "",
    ]

    for domain in sorted(all_domains):
        if domain in EXTERNAL_DOMAINS:
            ext = EXTERNAL_DOMAINS[domain]
            lines.append(
                f"- **[{domain}]({domain}/index.md)** - {ext['name']} (external)"
            )
        else:
            lines.append(f"- **[{domain}]({domain}/index.md)**")

    lines.extend(
        [
            "",
            "## Interactive Visualization",
            "",
            "Each class page includes an interactive diagram showing:",
            "",
            "- Class inheritance relationships",
            "- Object property connections",
            "- Cross-domain references",
            "",
            "Click on any node to see details, or double-click to navigate to that class page.",
            "",
        ]
    )

    return "\n".join(lines)


def generate_all_class_pages(domains: Optional[List[str]] = None) -> None:
    if not ARTIFACTS_DIR.exists():
        logger.error("Artifacts directory not found: %s", ARTIFACTS_DIR)
        return

    resolver = RegistryResolver(ROOT_DIR)
    catalog_domains = sorted(resolver.get_artifact_domains())
    available_domains = [
        d for d in catalog_domains if (ARTIFACTS_DIR / d / f"{d}.owl.ttl").exists()
    ]
    if domains:
        available_domains = [d for d in available_domains if d in domains]

    logger.info("Processing %d domains: %s", len(available_domains), available_domains)

    all_classes: Dict[str, Dict[str, ClassInfo]] = {}
    domain_versions: Dict[str, str] = {}

    for domain in available_domains:
        if domain in EXTERNAL_DOMAINS:
            continue

        owl_rel = resolver.get_ontology_path(domain)
        owl_file = (
            resolver.to_absolute(owl_rel)
            if owl_rel
            else ARTIFACTS_DIR / domain / f"{domain}.owl.ttl"
        )
        if not owl_file.exists():
            logger.warning("OWL file not found: %s", owl_file)
            continue

        owl_graph = parse_owl_file(owl_file)
        domain_versions[domain] = _extract_version_info(owl_graph)
        classes = extract_classes(owl_graph, domain)

        shacl_paths = [
            resolver.to_absolute(p) for p in resolver.get_shacl_paths(domain)
        ]
        if not shacl_paths:
            default_shacl = ARTIFACTS_DIR / domain / f"{domain}.shacl.ttl"
            if default_shacl.exists():
                shacl_paths = [default_shacl]
        for shacl_file in shacl_paths:
            if shacl_file.exists():
                extract_properties(parse_shacl_file(shacl_file), classes)

        all_classes[domain] = classes

    index = ClassIndex.build(all_classes, resolver=resolver)

    for classes in all_classes.values():
        apply_inherited_properties(classes)

    if CLASSES_DIR.exists():
        shutil.rmtree(CLASSES_DIR)
    CLASSES_DIR.mkdir(parents=True, exist_ok=True)

    all_domain_names = list(all_classes.keys()) + list(EXTERNAL_DOMAINS.keys())

    for domain, classes in all_classes.items():
        domain_dir = CLASSES_DIR / domain
        domain_dir.mkdir(exist_ok=True)

        index_content = generate_domain_index(
            domain, classes, domain_versions.get(domain, "unknown")
        )
        (domain_dir / "index.md").write_text(
            index_content, encoding="utf-8", newline="\n"
        )

        for class_iri, class_info in classes.items():
            class_name = local_name(class_iri)
            filename = f"{safe_filename(class_name)}.md"
            content = render_class_page(
                class_info,
                all_classes,
                index.usages,
                domain_versions.get(domain, "unknown"),
                index.property_paths_by_domain,
                index=index,
            )
            (domain_dir / filename).write_text(content, encoding="utf-8", newline="\n")

        logger.info("Generated %d class pages for %s", len(classes), domain)

    gx_dir = CLASSES_DIR / "gx"
    gx_dir.mkdir(exist_ok=True)
    (gx_dir / "index.md").write_text(
        generate_gx_redirect_page(), encoding="utf-8", newline="\n"
    )
    logger.info("Generated gx redirect page")

    (CLASSES_DIR / "index.md").write_text(
        generate_classes_index(all_domain_names), encoding="utf-8", newline="\n"
    )
    logger.info("Generated classes index")


def main():
    """CLI entry point."""
    configure_cli_logging()
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--verbose", "-v", action="store_true", help="Verbose output")
    parser.add_argument(
        "--domain",
        "-d",
        nargs="+",
        help="Specific domains to process (default: all)",
    )

    args = parser.parse_args()

    if args.verbose:
        import logging

        logging.getLogger().setLevel(logging.DEBUG)

    generate_all_class_pages(args.domain)
    print("Class page generation complete!")


if __name__ == "__main__":
    raise SystemExit(main())
