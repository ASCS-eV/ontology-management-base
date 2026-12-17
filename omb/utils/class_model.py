#!/usr/bin/env python3

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Dict, List, Optional, Set

import rdflib
from rdflib import RDFS, URIRef

from omb.core.iri_utils import VERSION_SEGMENT, get_local_name, get_namespace
from omb.core.logging import get_logger
from omb.utils.doc_helpers import (
    best_literal,
    extract_description,
    markdown_code_cell,
    shacl_path_text,
)
from omb.utils.properties_updater import described_classes
from omb.utils.registry_resolver import RegistryResolver

logger = get_logger(__name__)

EXTERNAL_DOMAINS = {
    "gx": {
        "name": "Gaia-X",
        "url": "https://docs.gaia-x.eu/ontology/development/",
        "class_url": "https://docs.gaia-x.eu/ontology/development/classes/{class}/",
    }
}


@dataclass
class ClassInfo:
    iri: str
    label: str
    comment: Optional[str]
    domain: str
    parents: List[str] = field(default_factory=list)
    children: List[str] = field(default_factory=list)
    properties: List["PropertyInfo"] = field(default_factory=list)
    usages: List["UsageInfo"] = field(default_factory=list)


@dataclass
class PropertyInfo:
    path: str
    name: str
    min_count: Optional[str]
    max_count: Optional[str]
    description: Optional[str]
    datatype: Optional[str]
    class_ref: Optional[str]
    node_ref: Optional[str]
    provenance: str


@dataclass
class UsageInfo:
    source_class: str
    source_domain: str
    property_path: str
    property_name: str


def extract_domain_from_iri(iri: str) -> Optional[str]:
    match = re.search(rf"/([a-z0-9-]+)/{VERSION_SEGMENT}(?=/|#|$)", iri, re.IGNORECASE)
    if match:
        return match.group(1)

    if "gaia-x" in iri.lower() or "/gx/" in iri or "/gx#" in iri:
        return "gx"

    return None


@dataclass(frozen=True)
class ClassIndex:
    by_domain: Dict[str, Dict[str, ClassInfo]]
    class_to_domain: Dict[str, str]
    property_paths_by_domain: Dict[str, Set[str]]
    usages: Dict[str, List[UsageInfo]]
    resolve_iri_domain: Callable[[str], Optional[str]]

    @classmethod
    def build(
        cls,
        all_classes: Dict[str, Dict[str, ClassInfo]],
        property_paths_by_domain: Optional[Dict[str, Set[str]]] = None,
        usages: Optional[Dict[str, List[UsageInfo]]] = None,
        resolver: Optional[RegistryResolver] = None,
    ) -> "ClassIndex":
        class_to_domain = {
            iri: domain for domain, classes in all_classes.items() for iri in classes
        }
        prop_paths = (
            property_paths_by_domain
            if property_paths_by_domain is not None
            else {d: collect_property_paths(c) for d, c in all_classes.items()}
        )
        resolve = (
            resolver.resolve_type_to_domain
            if resolver is not None
            else (lambda _: None)
        )
        return cls(
            by_domain=all_classes,
            class_to_domain=class_to_domain,
            property_paths_by_domain=prop_paths,
            usages=usages if usages is not None else build_usages_index(all_classes),
            resolve_iri_domain=resolve,
        )

    def class_domain(self, class_iri: str) -> Optional[str]:
        owner = self.resolve_iri_domain(class_iri)
        if owner and (
            owner in EXTERNAL_DOMAINS or class_iri in self.by_domain.get(owner, {})
        ):
            return owner
        if class_iri in self.class_to_domain:
            return self.class_to_domain[class_iri]
        return owner or extract_domain_from_iri(class_iri)

    def class_info(self, class_iri: str) -> Optional[ClassInfo]:
        domain = self.class_domain(class_iri)
        if domain and domain in self.by_domain:
            return self.by_domain[domain].get(class_iri)
        return None

    def property_domain(
        self, prop_path: str, current_domain: Optional[str] = None
    ) -> Optional[str]:
        owner = self.resolve_iri_domain(prop_path)
        if owner in EXTERNAL_DOMAINS:
            return None
        if owner:
            return (
                owner
                if prop_path in self.property_paths_by_domain.get(owner, ())
                else None
            )

        iri_domain = extract_domain_from_iri(prop_path)
        if iri_domain in EXTERNAL_DOMAINS:
            return None
        if iri_domain and prop_path in self.property_paths_by_domain.get(
            iri_domain, ()
        ):
            return iri_domain

        if current_domain and prop_path in self.property_paths_by_domain.get(
            current_domain, ()
        ):
            if any(
                prop_path.startswith(get_namespace(class_iri))
                for class_iri in self.by_domain.get(current_domain, ())
            ):
                return current_domain

        return None


def parse_turtle_file(turtle_file: Path) -> rdflib.Graph:
    graph = rdflib.Graph()
    graph.parse(str(turtle_file), format="turtle")
    return graph


def extract_classes(owl_graph: rdflib.Graph, domain: str) -> Dict[str, ClassInfo]:
    classes: Dict[str, ClassInfo] = {}

    # A class the ontology only declares belongs to the ontology that defines it.
    for class_iri in described_classes(owl_graph):
        iri_str = str(class_iri)
        label = best_literal(
            owl_graph.objects(class_iri, RDFS.label)
        ) or get_local_name(iri_str)
        comment = extract_description(owl_graph, class_iri)
        parents = sorted(
            {
                str(parent)
                for parent in owl_graph.objects(class_iri, RDFS.subClassOf)
                if isinstance(parent, URIRef)
            }
        )
        classes[iri_str] = ClassInfo(
            iri=iri_str,
            label=label,
            comment=comment,
            domain=domain,
            parents=parents,
        )

    for class_iri, info in classes.items():
        for parent_iri in info.parents:
            if parent_iri in classes:
                classes[parent_iri].children.append(class_iri)

    for info in classes.values():
        info.children.sort(key=lambda iri: get_local_name(iri).lower())

    logger.info("Extracted %d classes from %s domain", len(classes), domain)
    return classes


def extract_properties(
    shacl_graph: rdflib.Graph, classes: Dict[str, ClassInfo]
) -> None:
    """Extract SHACL properties and attach them to matching classes in place."""
    query = """
    PREFIX sh: <http://www.w3.org/ns/shacl#>

    SELECT ?shape ?targetClass ?path ?name ?minCount ?maxCount ?description
           ?datatype ?nodeKind ?classRef ?nodeRef
    WHERE {
      ?shape a sh:NodeShape .
      ?shape sh:property ?property .
      ?property sh:path ?path .
      OPTIONAL { ?shape sh:targetClass ?targetClass }
      OPTIONAL { ?property sh:name ?name }
      OPTIONAL { ?property sh:minCount ?minCount }
      OPTIONAL { ?property sh:maxCount ?maxCount }
      OPTIONAL { ?property sh:description ?description }
      OPTIONAL { ?property sh:datatype ?datatype }
      OPTIONAL { ?property sh:nodeKind ?nodeKind }
      OPTIONAL { ?property sh:class ?classRef }
      OPTIONAL { ?property sh:node ?nodeRef }
    }
    """
    rows = list(shacl_graph.query(query))
    shape_to_class = {
        str(row.shape): str(row.targetClass) for row in rows if row.targetClass
    }

    for row in rows:
        target_class = (
            str(row.targetClass)
            if row.targetClass
            else shape_to_class.get(str(row.shape))
        )
        if not target_class or target_class not in classes:
            continue
        path = shacl_path_text(shacl_graph, row.path)
        if row.name:
            name = str(row.name)
        elif isinstance(row.path, URIRef):
            name = get_local_name(path)
        else:
            name = markdown_code_cell(path)
        classes[target_class].properties.append(
            PropertyInfo(
                path=path,
                name=name,
                min_count=str(row.minCount) if row.minCount else None,
                max_count=str(row.maxCount) if row.maxCount else None,
                description=str(row.description) if row.description else None,
                datatype=str(row.datatype) if row.datatype else None,
                class_ref=str(row.classRef) if row.classRef else None,
                node_ref=str(row.nodeRef) if row.nodeRef else None,
                provenance="direct",
            )
        )

    logger.debug("Extracted properties for %d classes", len(classes))


def build_usages_index(
    all_classes: Dict[str, Dict[str, ClassInfo]],
) -> Dict[str, List[UsageInfo]]:
    usages: Dict[str, List[UsageInfo]] = {}
    for domain, classes in all_classes.items():
        for class_iri, class_info in classes.items():
            for prop in class_info.properties:
                target = prop.class_ref or prop.node_ref
                if target:
                    usages.setdefault(target, []).append(
                        UsageInfo(
                            source_class=class_iri,
                            source_domain=domain,
                            property_path=prop.path,
                            property_name=prop.name,
                        )
                    )
    return usages


def apply_inherited_properties(classes: Dict[str, ClassInfo]) -> None:
    direct_props = {iri: list(info.properties) for iri, info in classes.items()}

    def walk_ancestors(
        class_iri: str,
        seen_paths: Set[str],
        target: List[PropertyInfo],
        visited: Set[str],
    ) -> None:
        for parent in classes[class_iri].parents:
            if parent not in classes or parent in visited:
                continue
            visited.add(parent)
            for prop in direct_props.get(parent, []):
                if prop.path in seen_paths:
                    continue
                seen_paths.add(prop.path)
                target.append(
                    PropertyInfo(
                        path=prop.path,
                        name=prop.name,
                        min_count=prop.min_count,
                        max_count=prop.max_count,
                        description=prop.description,
                        datatype=prop.datatype,
                        class_ref=prop.class_ref,
                        node_ref=prop.node_ref,
                        provenance=parent,
                    )
                )
            walk_ancestors(parent, seen_paths, target, visited)

    for class_iri, class_info in classes.items():
        inherited: List[PropertyInfo] = []
        seen_paths = {prop.path for prop in direct_props.get(class_iri, [])}
        walk_ancestors(class_iri, seen_paths, inherited, set())
        class_info.properties = direct_props.get(class_iri, []) + inherited


def collect_property_paths(classes: Dict[str, ClassInfo]) -> Set[str]:
    return {
        prop.path for class_info in classes.values() for prop in class_info.properties
    }
