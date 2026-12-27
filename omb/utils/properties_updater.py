#!/usr/bin/env python3
"""
Properties Updater - Generate ontology property docs and catalog links.

This module extracts SHACL properties and OWL class metadata to build
PROPERTIES.md files in artifacts/{domain}/ and updates documentation
pages that reference these artifacts.

FEATURE SET:
============
1. generate_properties_docs - Create/refresh artifacts/{domain}/PROPERTIES.md
2. update_catalog_table - Refresh docs/ontologies/catalog.md with local artifact links
3. update_properties_pages - Build docs/ontologies/properties/{domain}.md via snippets
4. update_properties_overview - Build docs/ontologies/properties.md overview

USAGE:
======
    from omb.utils.properties_updater import generate_all

    generate_all()

STANDALONE TESTING:
==================
    python3 -m omb.utils.properties_updater [--verbose]

    Options:
      --artifacts PATH   Read caller-owned ontology domain directories
      --output PATH      Write artifacts/ and docs/ beneath this directory
      --verbose          Verbose output

DEPENDENCIES:
=============
- rdflib: RDF graph handling

NOTES:
======
- PROPERTIES.md files live with artifacts for each ontology domain.
- Docs consume artifacts PROPERTIES via pymdownx.snippets.
- Artifact links resolve to docs/artifacts/<domain>/<versionInfo>.
- Installed output defaults to ./generated-docs; package data remains read-only.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional, Tuple

import rdflib
from rdflib import OWL, RDF, RDFS, URIRef
from rdflib.exceptions import ParserError

from omb.core.logging import configure_cli_logging, get_logger
from omb.core.paths import builtin_data_root
from omb.core.result import ReturnCodes
from omb.utils.doc_helpers import (
    anchor_id as _anchor_id,
    best_literal as _best_literal,
    extract_description,
    extract_ontology_description,
    extract_version_info,
    markdown_code_cell as _markdown_code_cell,
    normalize_version_info as _normalize_version_info,
    shacl_path_text as _shacl_path_text,
)
from omb.utils.print_formatter import ensure_utf8_output

logger = get_logger(__name__)

ROOT_DIR = builtin_data_root()
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
DOCS_DIR = ROOT_DIR / "docs"
CATALOG_PATH = DOCS_DIR / "ontologies" / "catalog.md"
PROPERTIES_DIR = DOCS_DIR / "ontologies" / "properties"
PROPERTIES_OVERVIEW = DOCS_DIR / "ontologies" / "properties.md"
REGISTRY_PATH = DOCS_DIR / "registry.json"

CATALOG_ARTIFACTS_PREFIX = "../artifacts"
PROPERTIES_DOMAIN_ARTIFACTS_PREFIX = "../../artifacts"
PROPERTIES_OVERVIEW_ARTIFACTS_PREFIX = "../artifacts"

START_MARKER = "<!-- START_REGISTRY_TABLE -->"
END_MARKER = "<!-- END_REGISTRY_TABLE -->"

MAX_MERMAID_CLASSES = 200
MAX_MERMAID_EDGES = 400


@dataclass
class ClassInfo:
    """Container for class metadata extracted from OWL."""

    iri: str
    label: str
    comment: Optional[str]
    parents: List[str]


@dataclass
class ShaclProperty:
    """Container for SHACL property metadata."""

    shape: str
    path: str
    min_count: Optional[str]
    max_count: Optional[str]
    description: Optional[str]
    datatype: Optional[str]
    node_kind: Optional[str]
    filename: str
    is_predicate: bool = True
    """False when ``path`` is a SPARQL property path, not the IRI of one property."""


def parse_graph(file_path: Path, fmt: str) -> rdflib.Graph:
    """
    Parse RDF data into a graph.

    Args:
        file_path: RDF file path
        fmt: RDFLib format string

    Returns:
        Parsed graph
    """
    # Preserve prefixes authored in the source graph instead of inheriting
    # RDFLib's pre-bound namespace aliases (e.g. schema -> https://schema.org/).
    graph = rdflib.Graph(bind_namespaces="none")
    graph.parse(str(file_path), format=fmt)
    return graph


def _display_name(iri: str, label: Optional[str]) -> str:
    if label:
        return label
    if "#" in iri:
        return iri.rsplit("#", 1)[-1]
    if "/" in iri:
        return iri.rstrip("/").rsplit("/", 1)[-1]
    return iri


def _resolve_version_dir(version_entry: dict, fallback: Optional[str]) -> str:
    version_info = version_entry.get("versionInfo") if version_entry else None
    return _normalize_version_info(version_info or fallback or "unknown")


def described_classes(graph: rdflib.Graph) -> List[URIRef]:
    """
    Return the named classes that an ontology describes, sorted by IRI.

    A class in another namespace that the graph only declares (``a owl:Class``
    and nothing else) is one it uses and another ontology defines, such as the
    class of a class assertion, which OWL 2 DL wants declared (Structural
    Specification 5.8.1); it is left out. A class in the namespace of the
    graph's own ontology is always kept.

    Args:
        graph: Parsed OWL graph

    Returns:
        IRIs of the classes of the ontology's own namespace and of the classes
        with at least one statement beyond their declaration
    """
    class_types = (OWL.Class, RDFS.Class)
    own_namespaces = tuple(
        namespace
        for ontology in graph.subjects(RDF.type, OWL.Ontology)
        if isinstance(ontology, URIRef)
        for namespace in (
            (str(ontology),)
            if str(ontology).endswith(("/", "#"))
            else (f"{ontology}/", f"{ontology}#")
        )
    )
    declared = {
        subject
        for class_type in class_types
        for subject in graph.subjects(RDF.type, class_type)
        if isinstance(subject, URIRef)
    }
    return sorted(
        (
            class_iri
            for class_iri in declared
            if str(class_iri).startswith(own_namespaces)
            or any(
                predicate != RDF.type or value not in class_types
                for predicate, value in graph.predicate_objects(class_iri)
            )
        ),
        key=str,
    )


def extract_class_definitions(owl_file: Path) -> Dict[str, ClassInfo]:
    """
    Extract class definitions from an OWL Turtle file.

    Classes the file only declares are left out, see :func:`described_classes`.

    Args:
        owl_file: Path to OWL TTL file

    Returns:
        Mapping of class IRI to ClassInfo
    """
    graph = parse_graph(owl_file, "turtle")

    classes: Dict[str, ClassInfo] = {}
    for class_iri in described_classes(graph):
        iri_str = str(class_iri)
        label = _best_literal(graph.objects(class_iri, RDFS.label))
        comment = extract_description(graph, class_iri)

        parent_iris = []
        for parent in graph.objects(class_iri, RDFS.subClassOf):
            if isinstance(parent, URIRef):
                parent_iris.append(str(parent))

        classes[iri_str] = ClassInfo(
            iri=iri_str,
            label=_display_name(iri_str, label),
            comment=comment,
            parents=sorted(set(parent_iris)),
        )

    logger.info("Extracted %d classes from %s", len(classes), owl_file.name)
    return classes


def build_class_hierarchy(
    classes: Dict[str, ClassInfo],
) -> Tuple[List[str], Dict[str, List[str]]]:
    """
    Build a parent->children map and determine root classes.

    Args:
        classes: Map of class IRI to ClassInfo

    Returns:
        Tuple of (roots, children_by_parent)
    """
    children_by_parent: Dict[str, List[str]] = {}
    for class_iri, class_info in classes.items():
        for parent in class_info.parents:
            if parent in classes:
                children_by_parent.setdefault(parent, []).append(class_iri)

    for parent, children in children_by_parent.items():
        children_by_parent[parent] = sorted(
            children, key=lambda iri: classes[iri].label.lower()
        )

    roots = [
        iri
        for iri, class_info in classes.items()
        if not any(parent in classes for parent in class_info.parents)
    ]
    roots.sort(key=lambda iri: classes[iri].label.lower())

    return roots, children_by_parent


def _render_class_tree(
    class_iri: str,
    classes: Dict[str, ClassInfo],
    children_by_parent: Dict[str, List[str]],
    depth: int = 0,
) -> List[str]:
    indent = "  " * depth
    label = classes[class_iri].label
    lines = [f"{indent}- {label} ({classes[class_iri].iri})"]
    for child_iri in children_by_parent.get(class_iri, []):
        lines.extend(
            _render_class_tree(child_iri, classes, children_by_parent, depth + 1)
        )
    return lines


def render_class_hierarchy(
    roots: List[str],
    classes: Dict[str, ClassInfo],
    children_by_parent: Dict[str, List[str]],
) -> str:
    """
    Render class hierarchy as a Markdown bullet list.

    Args:
        roots: Root class IRIs
        classes: Map of class IRI to ClassInfo
        children_by_parent: Parent -> children mapping

    Returns:
        Markdown string
    """
    if not roots:
        return "_No class hierarchy available._"

    lines: List[str] = []
    for root in roots:
        lines.extend(_render_class_tree(root, classes, children_by_parent))
    return "\n".join(lines)


def _mermaid_id(value: str, seen: Dict[str, int]) -> str:
    cleaned = "".join(ch if ch.isalnum() else "_" for ch in value.strip())
    cleaned = cleaned.strip("_") or "Class"
    count = seen.get(cleaned, 0)
    seen[cleaned] = count + 1
    return f"{cleaned}_{count}" if count else cleaned


def render_mermaid_class_diagram(classes: Dict[str, ClassInfo]) -> str:
    """
    Render a Mermaid classDiagram for a subset of classes.

    Args:
        classes: Map of class IRI to ClassInfo

    Returns:
        Mermaid diagram markdown or an explanatory note
    """
    if not classes:
        return "_No class diagram available._"

    total_classes = len(classes)
    if total_classes > MAX_MERMAID_CLASSES:
        return (
            f"_Class diagram omitted for size ({total_classes} classes). "
            "See class hierarchy and definitions below._"
        )

    label_to_id: Dict[str, str] = {}
    seen: Dict[str, int] = {}
    for class_info in sorted(classes.values(), key=lambda c: c.label.lower()):
        label_to_id[class_info.iri] = _mermaid_id(class_info.label, seen)

    lines = ["```mermaid", "classDiagram"]

    for class_info in sorted(classes.values(), key=lambda c: c.label.lower()):
        class_id = label_to_id[class_info.iri]
        lines.append(f"class {class_id}")

    edge_count = 0
    for class_info in classes.values():
        child_id = label_to_id[class_info.iri]
        for parent in class_info.parents:
            if parent not in classes:
                continue
            parent_id = label_to_id[parent]
            lines.append(f"{parent_id} <|-- {child_id}")
            edge_count += 1
            if edge_count >= MAX_MERMAID_EDGES:
                lines.append("%% Truncated edges for brevity")
                lines.append("```")
                return "\n".join(lines)

    lines.append("```")
    return "\n".join(lines)


def _escape_pipes(value: str) -> str:
    return " ".join(value.split()).replace("|", "\\|")


def render_class_table(classes: Dict[str, ClassInfo]) -> str:
    if not classes:
        return "_No classes found._"

    header = "|Class|IRI|Description|Parents|\n|---|---|---|---|"
    rows = []

    for class_info in sorted(classes.values(), key=lambda c: c.label.lower()):
        parents = ", ".join(
            _display_name(parent, None) for parent in class_info.parents
        )
        row = (
            f"|{_escape_pipes(class_info.label)}|"
            f"{_escape_pipes(class_info.iri)}|"
            f"{_escape_pipes(class_info.comment or '')}|"
            f"{_escape_pipes(parents)}|"
        )
        rows.append(row)

    return "\n".join([header, *rows])


def extract_shacl_properties(graph: rdflib.Graph, filename: str) -> List[ShaclProperty]:
    """
    Extract SHACL properties from a graph.

    Args:
        graph: SHACL graph
        filename: Source filename

    Returns:
        List of ShaclProperty
    """
    query = """
    PREFIX sh: <http://www.w3.org/ns/shacl#>

    SELECT ?shape ?path ?minCount ?maxCount ?description ?datatype ?nodeKind
    WHERE {
      ?shape a sh:NodeShape .
      ?shape sh:property ?property .
      ?property sh:path ?path .
      OPTIONAL { ?property sh:minCount ?minCount }
      OPTIONAL { ?property sh:maxCount ?maxCount }
      OPTIONAL { ?property sh:description ?description }
      OPTIONAL { ?property sh:datatype ?datatype }
      OPTIONAL { ?property sh:nodeKind ?nodeKind }
    }
    """

    results = graph.query(query)
    properties: List[ShaclProperty] = []
    for row in results:
        properties.append(
            ShaclProperty(
                shape=str(row.shape),
                path=_shacl_path_text(graph, row.path),
                min_count=str(row.minCount) if row.minCount is not None else None,
                max_count=str(row.maxCount) if row.maxCount is not None else None,
                description=(
                    str(row.description) if row.description is not None else None
                ),
                datatype=str(row.datatype) if row.datatype is not None else None,
                node_kind=str(row.nodeKind) if row.nodeKind is not None else None,
                filename=filename,
                is_predicate=isinstance(row.path, URIRef),
            )
        )
    return properties


def extract_prefixes(graph: rdflib.Graph) -> Dict[str, str]:
    prefixes = {}
    for prefix, namespace in graph.namespaces():
        prefixes[str(namespace)] = prefix
    return prefixes


def _replace_with_prefix(uri: str, prefixes: Dict[str, str]) -> Tuple[str, str]:
    for namespace, prefix in prefixes.items():
        if uri.startswith(namespace):
            return prefix, uri.replace(namespace, "")
    return "", uri


def _property_prefix_and_name(
    prop: ShaclProperty, prefixes: Dict[str, str]
) -> Tuple[str, str]:
    """Prefix and name of a property; a property path has no prefix of its own."""
    if not prop.is_predicate:
        return "", _markdown_code_cell(prop.path)
    return _replace_with_prefix(prop.path, prefixes)


def _property_anchor(prop: ShaclProperty) -> str:
    """Anchor of a property; a property path adds a digest of itself.

    Paths that differ only in their operators (``a/b``, ``a|b``) share every letter
    and digit, which is all an anchor keeps. An underscore is not kept either:
    Markdown reads ``__init__`` in a heading's attribute list as emphasis.
    """
    anchor = _anchor_id(prop.path)
    if prop.is_predicate:
        return anchor
    digest = hashlib.sha256(prop.path.encode("utf-8")).hexdigest()[:8]
    return f"{anchor.replace('_', '-')}-{digest}"


def render_properties_table(
    properties: List[ShaclProperty], prefixes: Dict[str, str]
) -> str:
    if not properties:
        return "_No SHACL properties found._"

    header = (
        "|Shape|Property prefix|Property|MinCount|MaxCount|Description|Datatype/NodeKind|Filename|\n"
        "|---|---|---|---|---|---|---|---|"
    )
    rows: List[str] = []

    seen_props = set()
    for prop in properties:
        shape_prefix, shape_name = _replace_with_prefix(prop.shape, prefixes)
        prop_prefix, prop_name = _property_prefix_and_name(prop, prefixes)
        datatype_or_nodekind = ""
        if prop.datatype:
            datatype_or_nodekind = f"<{prop.datatype}>"
        elif prop.node_kind:
            datatype_or_nodekind = f"<{prop.node_kind}>"

        prop_cell = prop_name
        if prop.path not in seen_props:
            seen_props.add(prop.path)
            prop_cell = f'<a id="prop-{_property_anchor(prop)}"></a>{prop_name}'

        rows.append(
            "|"
            + "|".join(
                [
                    f"{shape_name}",
                    f"{prop_prefix}",
                    f"{prop_cell}",
                    prop.min_count or "",
                    prop.max_count or "",
                    _escape_pipes(prop.description or ""),
                    datatype_or_nodekind,
                    prop.filename,
                ]
            )
            + "|"
        )

    return "\n".join([header, *rows])


def render_property_anchor_headings(
    properties: List[ShaclProperty], prefixes: Dict[str, str]
) -> List[str]:
    """Render hidden headings to provide stable anchors for property links."""
    if not properties:
        return []

    unique: Dict[str, Tuple[str, str]] = {}
    for prop in properties:
        if prop.path in unique:
            continue
        prop_prefix, prop_name = _property_prefix_and_name(prop, prefixes)
        if prop_prefix:
            display = f"{prop_prefix}:{prop_name}"
        elif prop.is_predicate:
            display = _display_name(prop.path, None)
        else:
            display = prop_name
        unique[prop.path] = (display, _property_anchor(prop))

    lines: List[str] = []
    for display, anchor in sorted(unique.values(), key=lambda item: item[0].lower()):
        lines.append(f"#### {display} {{: #prop-{anchor} .property-anchor }}")

    return lines


def render_properties_markdown(
    domain: str,
    classes: Dict[str, ClassInfo],
    shacl_properties: List[ShaclProperty],
    prefixes: Dict[str, str],
    ontology_description: Optional[str] = None,
) -> str:
    """
    Render the full PROPERTIES.md content for a domain.

    Args:
        domain: Domain name
        classes: Class definitions
        shacl_properties: SHACL properties list
        prefixes: Prefix mapping

    Returns:
        Markdown string
    """
    roots, children_by_parent = build_class_hierarchy(classes)
    class_hierarchy = render_class_hierarchy(roots, classes, children_by_parent)
    class_table = render_class_table(classes)
    class_diagram = render_mermaid_class_diagram(classes)
    properties_table = render_properties_table(shacl_properties, prefixes)
    property_anchors = render_property_anchor_headings(shacl_properties, prefixes)

    prefix_lines = []
    if prefixes:
        prefix_lines = ["## Prefixes", ""] + [
            f"- {prefix}: <{namespace}>"
            for namespace, prefix in sorted(prefixes.items(), key=lambda x: x[1])
        ]

    header_lines = [f"## {domain} Properties", ""]
    if ontology_description:
        header_lines.extend([ontology_description, ""])

    content_lines = [
        *header_lines,
        "### Class Diagram",
        "",
        class_diagram,
        "",
        "### Class Hierarchy",
        "",
        class_hierarchy,
        "",
        "### Class Definitions",
        "",
        class_table,
        "",
        *prefix_lines,
        "",
        "### SHACL Properties",
        "",
        *property_anchors,
        "",
        properties_table,
        "",
    ]

    return "\n".join(content_lines)


def _find_first_file(domain_dir: Path, suffix: str) -> Optional[Path]:
    matches = sorted(domain_dir.glob(f"*{suffix}"))
    return matches[0] if matches else None


def generate_properties_docs(
    artifacts_dir: Optional[Path] = None, output_dir: Optional[Path] = None
) -> List[str]:
    """Generate domain PROPERTIES.md files and return the generated domain names.

    ``artifacts_dir`` contains the input domain folders; ``output_dir`` contains
    the output domain folders. Source defaults update artifacts in place.
    Installed defaults write to ./generated-docs/artifacts.
    """
    artifact_root = Path(artifacts_dir) if artifacts_dir is not None else ARTIFACTS_DIR
    output_root = (
        Path(output_dir)
        if output_dir is not None
        else _documentation_output_dir(artifacts_dir, None) / "artifacts"
    )
    if not artifact_root.is_dir():
        raise ValueError(f"Artifacts directory not found: {artifact_root}")

    generated = []
    for domain_dir in sorted(d for d in artifact_root.iterdir() if d.is_dir()):
        domain = domain_dir.name
        shacl_files = sorted(domain_dir.glob("*.shacl.ttl"))
        if not shacl_files:
            continue

        owl_file = _find_first_file(domain_dir, ".owl.ttl")
        ontology_description = None
        if not owl_file:
            logger.warning("No OWL file found for %s", domain)
            classes: Dict[str, ClassInfo] = {}
        else:
            owl_graph = parse_graph(owl_file, "turtle")
            ontology_description = extract_ontology_description(owl_graph)
            classes = extract_class_definitions(owl_file)

        all_properties: List[ShaclProperty] = []
        all_prefixes: Dict[str, str] = {}

        for shacl_file in shacl_files:
            graph = parse_graph(shacl_file, "turtle")
            all_properties.extend(extract_shacl_properties(graph, shacl_file.name))
            all_prefixes.update(extract_prefixes(graph))

        properties_content = render_properties_markdown(
            domain,
            classes,
            all_properties,
            all_prefixes,
            ontology_description=ontology_description,
        )

        properties_file = output_root / domain / "PROPERTIES.md"
        properties_file.parent.mkdir(parents=True, exist_ok=True)
        properties_file.write_text(properties_content, encoding="utf-8", newline="\n")
        generated.append(domain)
        logger.info("Updated PROPERTIES.md for %s", domain)

    if not generated:
        raise ValueError(f"No SHACL domain artifacts found in: {artifact_root}")
    return generated


def generate_registry_table(registry: dict) -> str:
    """Generate catalog table with links to raw files and properties pages."""
    header = (
        "|Domain|Latest|IRI|Ontology|SHACL|Context|Properties|Example Instance|\n"
        "|---|---|---|---|---|---|---|---|"
    )
    rows = []

    for domain, entry in sorted(registry.get("ontologies", {}).items()):
        latest = entry.get("latest")
        latest_entry = entry.get("versions", {}).get(latest, {})
        files = latest_entry.get("files", {})
        version_dir = _resolve_version_dir(latest_entry, latest)
        artifacts_base = f"{CATALOG_ARTIFACTS_PREFIX}/{domain}/{version_dir}"

        iri_link = f"[IRI]({entry.get('iri', '')})" if entry.get("iri") else ""

        def link_or_empty(path_str: Optional[str]) -> str:
            if not path_str:
                return ""
            name = Path(path_str).name
            return f"[{name}]({artifacts_base}/{name})"

        def list_links(paths: List[str]) -> str:
            if not paths:
                return ""
            links = [
                f"[{Path(path_str).name}]({artifacts_base}/{Path(path_str).name})"
                for path_str in paths
            ]
            return "<br>".join(links)

        properties_link = (
            f"[{domain} Properties](properties/{domain}.md)"
            if files.get("properties")
            else ""
        )

        rows.append(
            "|"
            + "|".join(
                [
                    domain,
                    latest or "",
                    iri_link,
                    link_or_empty(files.get("ontology")),
                    list_links(files.get("shacl", [])),
                    link_or_empty(files.get("jsonld")),
                    properties_link,
                    link_or_empty(files.get("instance")),
                ]
            )
            + "|"
        )

    return "\n".join([header, *rows])


def update_catalog_table(
    catalog_path: Path, table_markdown: str, *, create: bool = False
) -> None:
    """Replace the marked table, preserving surrounding prose and comments.

    With ``create=True``, supply the template for a new consumer output tree.
    Existing pages always require markers, so authored content is not replaced.
    """
    if create and not catalog_path.exists():
        content = f"# Ontology Catalog\n\n{START_MARKER}\n{END_MARKER}\n"
    else:
        content = catalog_path.read_text(encoding="utf-8")
    if START_MARKER not in content or END_MARKER not in content:
        raise ValueError("Catalog markers not found in catalog.md")

    before, rest = content.split(START_MARKER, 1)
    _, after = rest.split(END_MARKER, 1)
    updated = f"{before}{START_MARKER}\n{table_markdown}\n{END_MARKER}{after}"

    catalog_path.parent.mkdir(parents=True, exist_ok=True)
    catalog_path.write_text(updated, encoding="utf-8", newline="\n")
    logger.info("Updated catalog table in %s", catalog_path)


def _read_version_file(domain_dir: Path) -> Optional[str]:
    """Read version from a VERSION file if present."""
    version_file = domain_dir / "VERSION"
    if not version_file.exists():
        return None
    return _normalize_version_info(version_file.read_text(encoding="utf-8").strip())


def _discover_artifact_files(domain_dir: Path, domain: str) -> dict:
    """Discover artifact files from a domain directory."""
    files: dict = {}
    artifact_parent = domain_dir.parent.parent
    owl = domain_dir / f"{domain}.owl.ttl"
    if owl.exists():
        files["ontology"] = owl.relative_to(artifact_parent).as_posix()
    shacl_paths = sorted(domain_dir.glob("*.shacl.ttl"))
    if shacl_paths:
        files["shacl"] = [
            p.relative_to(artifact_parent).as_posix() for p in shacl_paths
        ]
    jsonld = domain_dir / f"{domain}.context.jsonld"
    if jsonld.exists():
        files["jsonld"] = jsonld.relative_to(artifact_parent).as_posix()
    props = domain_dir / "PROPERTIES.md"
    if props.exists():
        files["properties"] = props.relative_to(artifact_parent).as_posix()
    return files


def _generate_properties_page(
    domain: str, version_dir: str, files: dict, page_path: Path
) -> None:
    """Write a single properties page."""
    artifacts_base = f"{PROPERTIES_DOMAIN_ARTIFACTS_PREFIX}/{domain}/{version_dir}"

    source_lines = ["## Sources", ""]

    def add_source(label: str, path_str: Optional[str]) -> None:
        if not path_str:
            return
        name = Path(path_str).name
        source_lines.append(f"- {label}: [{name}]({artifacts_base}/{name})")

    add_source("OWL", files.get("ontology"))
    for shacl_path in files.get("shacl", []) or []:
        add_source("SHACL", shacl_path)
    add_source("Context", files.get("jsonld"))
    add_source("PROPERTIES.md", files.get("properties"))
    add_source("Example Instance", files.get("instance"))

    snippet_path = f"artifacts/{domain}/{version_dir}/PROPERTIES.md"

    page_content = [
        "---",
        "hide:",
        "  - toc",
        "---",
        "",
        f"# {domain} Properties",
        "",
        f"Version: `{version_dir}`",
        "",
        *source_lines,
        "",
        "## Properties",
        "",
        f'--8<-- "{snippet_path}"',
        "",
    ]
    page_path.write_text("\n".join(page_content), encoding="utf-8", newline="\n")


def update_properties_pages(
    registry: dict,
    *,
    artifacts_dir: Optional[Path] = None,
    properties_dir: Optional[Path] = None,
) -> None:
    """Generate domain pages using the selected artifacts and output directory."""
    artifact_root = artifacts_dir if artifacts_dir is not None else ARTIFACTS_DIR
    properties_root = properties_dir if properties_dir is not None else PROPERTIES_DIR
    properties_root.mkdir(parents=True, exist_ok=True)

    registry_domains = set(registry.get("ontologies", {}).keys())

    # Process registry-tracked domains
    for domain in sorted(registry_domains):
        domain_entry = registry["ontologies"][domain]
        latest = domain_entry.get("latest")
        latest_entry = domain_entry.get("versions", {}).get(latest, {})
        version_dir = _resolve_version_dir(latest_entry, latest)

        properties_path = artifact_root / domain / "PROPERTIES.md"
        if not properties_path.exists():
            continue

        files = latest_entry.get("files", {})
        _generate_properties_page(
            domain, version_dir, files, properties_root / f"{domain}.md"
        )

    # Process domains with PROPERTIES.md but not in registry (e.g. gx).
    # Skip if a hand-maintained page already exists (committed to git).
    for domain_dir in sorted(artifact_root.iterdir()):
        if not domain_dir.is_dir():
            continue
        domain = domain_dir.name
        if domain in registry_domains:
            continue
        properties_path = domain_dir / "PROPERTIES.md"
        if not properties_path.exists():
            continue

        page_path = properties_root / f"{domain}.md"
        if page_path.exists():
            logger.info("Keeping existing properties page for %s", domain)
            continue

        version_dir = _read_version_file(domain_dir) or "unknown"
        files = _discover_artifact_files(domain_dir, domain)
        _generate_properties_page(domain, version_dir, files, page_path)
        logger.info("Generated properties page for unregistered domain: %s", domain)

    logger.info("Updated properties pages in %s", properties_root)


def _build_overview_row(
    domain: str,
    version_dir: str,
    files: dict,
    artifacts_prefix: str,
    artifacts_dir: Optional[Path] = None,
) -> str:
    """Build a single overview table row."""
    artifacts_base = f"{artifacts_prefix}/{domain}/{version_dir}"

    artifact_root = artifacts_dir if artifacts_dir is not None else ARTIFACTS_DIR
    properties_path = artifact_root / domain / "PROPERTIES.md"
    has_properties = properties_path.exists()
    properties_link = (
        f"[{domain} Properties](properties/{domain}.md)" if has_properties else ""
    )

    def link_or_empty(path_str: Optional[str]) -> str:
        if not path_str:
            return ""
        name = Path(path_str).name
        return f"[{name}]({artifacts_base}/{name})"

    def list_links(paths: List[str]) -> str:
        if not paths:
            return ""
        links = [
            f"[{Path(path_str).name}]({artifacts_base}/{Path(path_str).name})"
            for path_str in paths
        ]
        return "<br>".join(links)

    artifact_parts = [
        link_or_empty(files.get("ontology")),
        list_links(files.get("shacl", [])),
        link_or_empty(files.get("jsonld")),
        link_or_empty(files.get("instance")),
    ]
    artifact_links = "<br>".join([part for part in artifact_parts if part])

    return "|" + "|".join([domain, version_dir, properties_link, artifact_links]) + "|"


def update_properties_overview(
    registry: dict,
    *,
    artifacts_dir: Optional[Path] = None,
    overview_path: Optional[Path] = None,
) -> None:
    """Generate the domain overview using the selected artifact and output paths."""
    artifact_root = artifacts_dir if artifacts_dir is not None else ARTIFACTS_DIR
    output_path = overview_path if overview_path is not None else PROPERTIES_OVERVIEW
    ontologies = registry.get("ontologies", {})

    overview_lines = [
        "---",
        "hide:",
        "  - toc",
        "---",
        "",
        "# Domains",
        "",
        "Browse ontology domains and open their generated property pages.",
        "",
        "## Domains",
        "",
        "|Domain|Version|Properties|Artifacts|",
        "|---|---|---|---|",
    ]

    # Collect all domains: registry + unregistered with PROPERTIES.md
    all_domains: Dict[str, Tuple[str, dict]] = {}

    for domain, domain_entry in ontologies.items():
        latest = domain_entry.get("latest")
        latest_entry = domain_entry.get("versions", {}).get(latest, {})
        version_dir = _resolve_version_dir(latest_entry, latest)
        files = latest_entry.get("files", {})
        all_domains[domain] = (version_dir, files)

    for domain_dir in sorted(artifact_root.iterdir()):
        if not domain_dir.is_dir():
            continue
        domain = domain_dir.name
        if domain in all_domains:
            continue
        if not (domain_dir / "PROPERTIES.md").exists():
            continue
        version_dir = _read_version_file(domain_dir) or "unknown"
        files = _discover_artifact_files(domain_dir, domain)
        all_domains[domain] = (version_dir, files)

    for domain in sorted(all_domains.keys()):
        version_dir, files = all_domains[domain]
        overview_lines.append(
            _build_overview_row(
                domain,
                version_dir,
                files,
                PROPERTIES_OVERVIEW_ARTIFACTS_PREFIX,
                artifact_root,
            )
        )

    content = "\n".join(overview_lines + [""])
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8", newline="\n")
    logger.info("Updated domains overview: %s", output_path)


def load_registry() -> dict:
    """Load docs/registry.json."""
    return json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))


def _is_source_checkout() -> bool:
    return (ROOT_DIR / "pyproject.toml").is_file() and (ROOT_DIR / "omb").is_dir()


def _documentation_output_dir(
    artifacts_dir: Optional[Path], output_dir: Optional[Path]
) -> Path:
    if output_dir is not None:
        output = Path(output_dir)
    elif artifacts_dir is None and _is_source_checkout():
        output = ROOT_DIR
    else:
        output = Path.cwd() / "generated-docs"
    if not _is_source_checkout() and output.resolve().is_relative_to(
        ROOT_DIR.parent.resolve()
    ):
        raise ValueError("Documentation output must be outside the installed package")
    return output


def _consumer_registry(artifacts_dir: Path, domains: List[str]) -> dict:
    """Describe the current caller artifacts without requiring a release registry."""
    ontologies = {}
    for domain in domains:
        domain_dir = artifacts_dir / domain
        owl_file = _find_first_file(domain_dir, ".owl.ttl")
        iri = ""
        version = _read_version_file(domain_dir)
        if owl_file is not None:
            graph = parse_graph(owl_file, "turtle")
            ontology = next(graph.subjects(RDF.type, OWL.Ontology), None)
            if ontology is not None:
                iri = str(ontology)
            if version is None:
                version = extract_version_info(graph)
        version = _normalize_version_info(version or "unknown")
        if "/" in version or "\\" in version:
            raise ValueError(
                f"Version must be a directory name for {domain}: {version!r}"
            )
        files = _discover_artifact_files(domain_dir, domain)
        if owl_file is not None:
            files["ontology"] = owl_file.relative_to(artifacts_dir.parent).as_posix()
        files["properties"] = f"artifacts/{domain}/PROPERTIES.md"
        ontologies[domain] = {
            "iri": iri,
            "latest": version,
            "versions": {version: {"versionInfo": version, "files": files}},
        }
    return {"ontologies": ontologies}


def _copy_consumer_sources(
    registry: dict, artifacts_dir: Path, output_root: Path
) -> None:
    """Populate the versioned files referenced by the generated Markdown pages."""
    for domain, entry in registry["ontologies"].items():
        version = entry["latest"]
        target_dir = output_root / "docs" / "artifacts" / domain / version
        target_dir.mkdir(parents=True, exist_ok=True)
        files = entry["versions"][version]["files"]
        for kind, paths in files.items():
            for path in paths if isinstance(paths, list) else [paths]:
                source = (
                    output_root / "artifacts" / domain / "PROPERTIES.md"
                    if kind == "properties"
                    else artifacts_dir.parent / path
                )
                target = target_dir / source.name
                if source.resolve() != target.resolve():
                    shutil.copyfile(source, target)


def generate_all(
    artifacts_dir: Optional[Path] = None, output_dir: Optional[Path] = None
) -> None:
    """Generate property documentation from built-in or caller-owned artifacts.

    With no arguments in a source checkout, preserve the contributor workflow
    and its release registry. Otherwise write artifacts/PROPERTIES.md and docs/
    beneath ``output_dir`` (default ./generated-docs), deriving a current-version
    registry and catalog template from the selected artifact inputs.
    """
    artifact_root = Path(artifacts_dir) if artifacts_dir is not None else ARTIFACTS_DIR
    output_root = _documentation_output_dir(artifacts_dir, output_dir)
    contributor = artifacts_dir is None and output_dir is None and _is_source_checkout()
    output_artifacts = output_root / "artifacts"
    output_docs = output_root / "docs"
    domains = generate_properties_docs(artifact_root, output_artifacts)
    registry = (
        load_registry() if contributor else _consumer_registry(artifact_root, domains)
    )
    update_properties_pages(
        registry,
        artifacts_dir=output_artifacts,
        properties_dir=output_docs / "ontologies" / "properties",
    )
    update_properties_overview(
        registry,
        artifacts_dir=output_artifacts,
        overview_path=output_docs / "ontologies" / "properties.md",
    )
    if not contributor:
        _copy_consumer_sources(registry, artifact_root, output_root)
        (output_docs / "registry.json").write_text(
            json.dumps(registry, indent=2) + "\n", encoding="utf-8", newline="\n"
        )
    update_catalog_table(
        output_docs / "ontologies" / "catalog.md",
        generate_registry_table(registry),
        create=not contributor,
    )


def _parse_args(argv: Optional[List[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--verbose", action="store_true", help="Verbose output")
    parser.add_argument(
        "--artifacts",
        type=Path,
        help="Input root containing ontology domain directories",
    )
    parser.add_argument(
        "--output",
        type=Path,
        help="Output root for artifacts/ and docs/ (installed default: ./generated-docs)",
    )
    return parser.parse_args(argv)


def _run_tests() -> bool:
    """Run minimal self-tests."""
    print("Running module self-tests...")
    all_passed = True

    try:
        assert ARTIFACTS_DIR.exists()
        print("PASS: artifacts dir exists")
    except AssertionError:
        print("FAIL: artifacts dir missing")
        all_passed = False

    return all_passed


def main(argv: Optional[List[str]] = None) -> int:
    """CLI entry point. Returns a process exit code."""
    ensure_utf8_output()
    configure_cli_logging()
    args = _parse_args(argv)
    if args.verbose:
        logger.setLevel("DEBUG")

    try:
        generate_all(artifacts_dir=args.artifacts, output_dir=args.output)
    except (OSError, ValueError, RuntimeError, SyntaxError, ParserError) as exc:
        logger.error("Documentation generation failed: %s", exc)
        return ReturnCodes.GENERAL_ERROR
    return ReturnCodes.SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
