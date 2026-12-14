#!/usr/bin/env python3
"""W3C SPARQL 1.1 + SKOS-driven ontology migration utility.

FEATURE SET:
============
1. migrate_graph - Migrate an RDF graph to a target OWL ontology using the
   target ontology's W3C SKOS mapping annotations (skos:exactMatch by default,
   with opt-in for skos:closeMatch / skos:broadMatch / skos:narrowMatch).
2. diagnose_migration - Inspect how every class/predicate IRI in a data graph
   maps onto a target ontology (exact, close, broad, narrow, unmapped).
3. MigrationResult - Structured result with migrated graph + full mapping audit.

SPECIFICATION REFERENCES:
=========================
- W3C SPARQL 1.1 Query Language: https://www.w3.org/TR/sparql11-query/
- W3C SKOS Reference (Section 10): https://www.w3.org/TR/skos-reference/
- Declarative query artifacts:
  - mappings/sparql/skos-migrate.rq
  - mappings/sparql/skos-diagnose.rq

USAGE:
======
    from pathlib import Path
    from omb.utils.skos_migrator import migrate_graph

    result = migrate_graph(
        data_graph,
        target_owl=Path("artifacts/openlabel/openlabel.owl.ttl"),
    )
    print(len(result.exact_mapped), result.unmapped)

STANDALONE TESTING:
===================
    python3 -m omb.utils.skos_migrator --test
"""

from __future__ import annotations

import argparse
import logging
import sys
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Set, Tuple

from rdflib import BNode, Dataset, Graph, Literal, URIRef
from rdflib.collection import Collection
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

from omb.core.constants import FAST_STORE
from omb.core.logging import configure_cli_logging, get_logger
from omb.core.paths import builtin_data_root

logger = get_logger(__name__)

_DATA_GRAPH_IRI = URIRef("urn:omb:data")
_MAPPINGS_GRAPH_IRI = URIRef("urn:omb:mappings")
_TARGET_OWL_GRAPH_IRI = URIRef("urn:omb:target_owl")
_MAP_TO_PRED = URIRef("urn:omb:mapTo")

_RELATION_NAMES = {
    SKOS.exactMatch: "exact",
    SKOS.closeMatch: "close",
    SKOS.broadMatch: "broad",
    SKOS.narrowMatch: "narrow",
}
_APPROX_PRECEDENCE = {"close": 0, "broad": 1, "narrow": 2}

# ASAM OpenLABEL V1.0.0 verbatim TTL declares properties as rdfs:Property (non-standard)
_RDFS_PROPERTY = URIRef(f"{RDFS}Property")

_OWL_DECLARED_TYPES = (
    OWL.Class,
    RDFS.Class,
    OWL.ObjectProperty,
    OWL.DatatypeProperty,
    RDF.Property,
    _RDFS_PROPERTY,
    OWL.AnnotationProperty,
    OWL.NamedIndividual,
)

# Normative W3C XSD 1.1 Part 2 §3.2 integer-to-supertype widening edges
# (strictly lossless: every lexical form of the subtype is valid in the supertype).
_XSD_INTEGER_SUBTYPES: Set[URIRef] = {
    XSD.integer,
    XSD.nonPositiveInteger,
    XSD.negativeInteger,
    XSD.nonNegativeInteger,
    XSD.positiveInteger,
    XSD.long,
    XSD.int,
    XSD.short,
    XSD.byte,
    XSD.unsignedLong,
    XSD.unsignedInt,
    XSD.unsignedShort,
    XSD.unsignedByte,
}
_XSD_NONNEG_SUBTYPES: Set[URIRef] = {
    XSD.positiveInteger,
    XSD.unsignedLong,
    XSD.unsignedInt,
    XSD.unsignedShort,
    XSD.unsignedByte,
}

__all__ = [
    "MigrationResult",
    "diagnose_migration",
    "migrate_graph",
    "resolve_owl_range_datatype",
]


def resolve_owl_range_datatype(owl_graph: Graph, prop: URIRef) -> Optional[URIRef]:
    """Resolve the base XSD/RDFS datatype IRI from a property's ``rdfs:range``.

    Handles both direct datatype IRIs (e.g. ``xsd:decimal``, ``rdfs:Literal``)
    and OWL 2 blank-node datatype definitions using ``owl:onDatatype``,
    ``owl:intersectionOf``, or ``owl:unionOf`` via ``rdflib.collection.Collection``.
    """

    def _unwrap(node: object, seen: Set[object]) -> Optional[URIRef]:
        if node is None or node in seen:
            return None
        seen.add(node)
        if isinstance(node, URIRef):
            if str(node).startswith(str(XSD)) or node == RDFS.Literal:
                return node
            return None
        if isinstance(node, BNode):
            on_dt = owl_graph.value(node, OWL.onDatatype)
            if on_dt is not None:
                found = _unwrap(on_dt, seen)
                if found is not None:
                    return found
            for list_pred in (OWL.intersectionOf, OWL.unionOf):
                head = owl_graph.value(node, list_pred)
                if head is not None:
                    for member in Collection(owl_graph, head):
                        found = _unwrap(member, seen)
                        if found is not None:
                            return found
        return None

    for rng in owl_graph.objects(prop, RDFS.range):
        dt = _unwrap(rng, set())
        if dt is not None:
            return dt
    return None


def _can_align_xsd_numeric_datatype(
    source_dt: Optional[URIRef], target_dt: URIRef, lexical: str
) -> bool:
    """Return True iff a literal in the W3C XSD numeric family safely conforms to ``target_dt``.

    Handles both lossless widening (e.g. ``xsd:nonNegativeInteger`` -> ``xsd:decimal``
    when migrating v1.1 -> v2) and value-checked integer refinement (e.g. ASAM V1.0.0
    ``xsd:integer`` -> ``xsd:positiveInteger`` / ``xsd:nonNegativeInteger`` when the
    actual integer value satisfies the target's facet bounds; invalid values like ``0``
    or ``-1`` stay untouched so downstream SHACL rejects them).
    """
    if (
        source_dt is None
        or source_dt == target_dt
        or source_dt not in _XSD_INTEGER_SUBTYPES
    ):
        return False
    if target_dt == XSD.decimal:
        try:
            Decimal(lexical)
            return True
        except InvalidOperation:
            return False
    if target_dt not in _XSD_INTEGER_SUBTYPES:
        return False
    try:
        int_val = int(lexical)
    except ValueError:
        return False
    if target_dt == XSD.positiveInteger:
        return int_val >= 1
    if target_dt in (
        XSD.nonNegativeInteger,
        XSD.unsignedLong,
        XSD.unsignedInt,
        XSD.unsignedShort,
        XSD.unsignedByte,
    ):
        return int_val >= 0
    if target_dt == XSD.negativeInteger:
        return int_val <= -1
    if target_dt == XSD.nonPositiveInteger:
        return int_val <= 0
    return target_dt == XSD.integer


def _active_and_deprecated_terms(owl_graph: Graph) -> Tuple[Set[str], Set[str]]:
    """Partition subjects in ``owl_graph`` into active target terms vs deprecated terms."""
    deprecated: Set[str] = set()
    for dep_cls in (OWL.DeprecatedClass, OWL.DeprecatedProperty):
        for s in owl_graph.subjects(RDF.type, dep_cls):
            if isinstance(s, URIRef):
                deprecated.add(str(s))
    for s, o in owl_graph.subject_objects(OWL.deprecated):
        if (
            isinstance(s, URIRef)
            and isinstance(o, Literal)
            and str(o).lower() == "true"
        ):
            deprecated.add(str(s))

    active: Set[str] = set()
    for cls in _OWL_DECLARED_TYPES:
        for s in owl_graph.subjects(RDF.type, cls):
            if isinstance(s, URIRef) and str(s) not in deprecated:
                active.add(str(s))
    return active, deprecated


@dataclass
class MigrationResult:
    """Outcome of a W3C SPARQL 1.1 + SKOS ontology migration."""

    graph: Graph
    exact_mapped: Dict[str, str] = field(default_factory=dict)
    approximate_mapped: Dict[str, Tuple[str, str]] = field(default_factory=dict)
    skipped_approximate: Dict[str, List[Tuple[str, str]]] = field(default_factory=dict)
    unmapped: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def _sparql_dir(root_dir: Optional[Path] = None) -> Path:
    base = root_dir if root_dir is not None else builtin_data_root()
    return base / "mappings" / "sparql"


def _load_owl(target_owl: Path | Graph) -> Graph:
    if isinstance(target_owl, Graph):
        return target_owl
    return Graph(store=FAST_STORE).parse(str(target_owl), format="turtle")


def _build_diagnostic_dataset(data_graph: Graph, owl_graph: Graph) -> Dataset:
    ds = Dataset(store=FAST_STORE)
    dg = ds.graph(_DATA_GRAPH_IRI)
    for triple in data_graph:
        dg.add(triple)
    og = ds.graph(_TARGET_OWL_GRAPH_IRI)
    for triple in owl_graph:
        og.add(triple)
    return ds


def _diagnose_detailed(
    data_graph: Graph,
    owl_graph: Graph,
    *,
    source_namespaces: Optional[Sequence[str]] = None,
    root_dir: Optional[Path] = None,
) -> Tuple[
    Dict[str, List[Tuple[Optional[str], Optional[str], Optional[str]]]],
    Dict[str, Set[str]],
]:
    query_text = (_sparql_dir(root_dir) / "skos-diagnose.rq").read_text(
        encoding="utf-8"
    )
    ds = _build_diagnostic_dataset(data_graph, owl_graph)

    findings: Dict[str, List[Tuple[Optional[str], Optional[str], Optional[str]]]] = {}
    roles: Dict[str, Set[str]] = {}
    for row in ds.query(query_text):
        src = str(row.source_term)
        if source_namespaces and not any(
            src.startswith(ns) for ns in source_namespaces
        ):
            continue
        roles.setdefault(src, set()).add(str(row.role))
        rel = _RELATION_NAMES.get(row.relation) if row.relation is not None else None
        tgt = str(row.target_term) if row.target_term is not None else None
        direction = str(row.direction) if row.direction is not None else None
        findings.setdefault(src, []).append((rel, tgt, direction))
    return findings, roles


def diagnose_migration(
    data_graph: Graph,
    target_owl: Path | Graph,
    *,
    source_namespaces: Optional[Sequence[str]] = None,
    root_dir: Optional[Path] = None,
) -> Dict[str, List[Tuple[Optional[str], Optional[str]]]]:
    """Classify every IRI in ``data_graph`` against ``target_owl``.

    Executes ``mappings/sparql/skos-diagnose.rq`` (W3C SPARQL 1.1 SELECT)
    on OMB's Oxigraph-backed dataset store.

    Returns:
        Dict mapping ``source_term_iri`` to a list of ``(relation_name, target_iri)``
        pairs; unmapped terms have ``[(None, None)]``.
    """
    owl_graph = _load_owl(target_owl)
    detailed, _roles = _diagnose_detailed(
        data_graph,
        owl_graph,
        source_namespaces=source_namespaces,
        root_dir=root_dir,
    )
    return {
        src: list(dict.fromkeys((rel, tgt) for rel, tgt, _ in rows))
        for src, rows in detailed.items()
    }


def migrate_graph(
    data_graph: Graph,
    target_owl: Path | Graph,
    *,
    source_namespaces: Optional[Sequence[str]] = None,
    include_close: bool = False,
    include_approximate: bool = False,
    root_dir: Optional[Path] = None,
) -> MigrationResult:
    """Migrate ``data_graph`` to ``target_owl`` via W3C SPARQL 1.1 CONSTRUCT + SKOS.

    By default only unambiguous ``skos:exactMatch`` links are rewritten so migration
    is strictly lossless. Pass ``include_close=True`` to also apply unique
    ``skos:closeMatch`` links, or ``include_approximate=True`` to also apply unique
    ``skos:broadMatch`` / ``skos:narrowMatch`` links. Ambiguous (1-to-many)
    mappings are never guessed; they are reported in ``warnings`` and ``unmapped``
    for explicit user resolution.

    Literal datatypes that are strict W3C XSD 1.1 derived subtypes of the target
    property's ``rdfs:range`` (e.g. ``xsd:nonNegativeInteger`` -> ``xsd:decimal``)
    are widened losslessly so migrated graphs conform to target SHACL datatype
    constraints.

    Args:
        data_graph: Source RDF graph.
        target_owl: Path to the target OWL ontology (``.owl.ttl``) or parsed Graph.
        source_namespaces: Optional namespace prefixes limiting which IRIs are
            rewritten and diagnosed (defaults to all vocabulary IRIs present in
            ``data_graph`` that do not already belong to ``target_owl``).
        include_close: Also rewrite unambiguous ``skos:closeMatch`` terms.
        include_approximate: Also rewrite unambiguous ``skos:closeMatch``,
            ``skos:broadMatch``, and ``skos:narrowMatch`` terms.
        root_dir: Optional OMB data root override.

    Returns:
        :class:`MigrationResult` containing the rewritten graph and mapping audit.
    """
    owl_graph = _load_owl(target_owl)
    active_terms, deprecated_terms = _active_and_deprecated_terms(owl_graph)

    detailed, roles = _diagnose_detailed(
        data_graph,
        owl_graph,
        source_namespaces=source_namespaces,
        root_dir=root_dir,
    )

    allowed_approx = set()
    if include_close or include_approximate:
        allowed_approx.add("close")
    if include_approximate:
        allowed_approx.update(("broad", "narrow"))

    result = MigrationResult(graph=Graph())
    mapping_pairs: Dict[URIRef, URIRef] = {}

    for src, candidates in sorted(detailed.items()):
        if src in active_terms:
            continue

        valid_pairs_set: Set[Tuple[str, str]] = set()
        for rel, tgt, direction in candidates:
            if rel is None or tgt is None or tgt == src or tgt in deprecated_terms:
                continue
            if direction == "reverse":
                # Accept symmetric exactMatch/closeMatch only when pointing into the target
                tgt_is_source = bool(source_namespaces) and any(
                    tgt.startswith(ns) for ns in source_namespaces
                )
                if tgt_is_source or (
                    not source_namespaces and active_terms and tgt not in active_terms
                ):
                    continue
            valid_pairs_set.add((rel, tgt))
        valid_pairs = sorted(valid_pairs_set)

        if not valid_pairs:
            # Only vocabulary positions (rdf:type classes and predicates) are unmapped
            # vocabulary terms; unmapped subject/object entity IRIs are instance data.
            if "vocab" not in roles.get(src, set()):
                continue
            if source_namespaces or not src.startswith(
                (
                    "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
                    "http://www.w3.org/2000/01/rdf-schema#",
                    "http://www.w3.org/2002/07/owl#",
                    "http://www.w3.org/2001/XMLSchema#",
                )
            ):
                result.unmapped.append(src)
                result.warnings.append(
                    f"Unmapped term {src} has no SKOS mapping in target ontology; left unchanged"
                )
            continue

        exact_targets = sorted({t for r, t in valid_pairs if r == "exact"})
        if len(exact_targets) == 1:
            tgt = exact_targets[0]
            mapping_pairs[URIRef(src)] = URIRef(tgt)
            result.exact_mapped[src] = tgt
            continue
        if len(exact_targets) > 1:
            result.warnings.append(
                f"Ambiguous skos:exactMatch for {src}: {exact_targets}; left unmapped"
            )
            result.unmapped.append(src)
            continue

        approx_pairs = [(r, t) for r, t in valid_pairs if r in allowed_approx]
        approx_targets = sorted({t for _r, t in approx_pairs})
        if len(approx_targets) == 1:
            tgt = approx_targets[0]
            best_rel = min(
                (r for r, t in approx_pairs if t == tgt),
                key=lambda r: _APPROX_PRECEDENCE.get(r, 99),
            )
            mapping_pairs[URIRef(src)] = URIRef(tgt)
            result.approximate_mapped[src] = (best_rel, tgt)
            result.warnings.append(
                f"Applied non-exact skos:{best_rel}Match: {src} -> {tgt}"
            )
        elif len(approx_targets) > 1:
            result.skipped_approximate[src] = valid_pairs
            result.unmapped.append(src)
            result.warnings.append(
                f"Ambiguous approximate mapping for {src}: {approx_pairs}; left unmapped"
            )
        else:
            result.skipped_approximate[src] = valid_pairs
            result.warnings.append(
                f"Skipped non-exact mapping for {src} ({valid_pairs}); pass include_close/include_approximate to apply"
            )

    # Execute declarative W3C SPARQL 1.1 CONSTRUCT over named graphs on Oxigraph
    ds = Dataset(store=FAST_STORE)
    dg = ds.graph(_DATA_GRAPH_IRI)
    for triple in data_graph:
        dg.add(triple)
    mg = ds.graph(_MAPPINGS_GRAPH_IRI)
    for src_uri, tgt_uri in mapping_pairs.items():
        mg.add((src_uri, _MAP_TO_PRED, tgt_uri))

    migrate_query = (_sparql_dir(root_dir) / "skos-migrate.rq").read_text(
        encoding="utf-8"
    )
    constructed = ds.query(migrate_query).graph

    # Cache target OWL datatype ranges for lossless XSD subtype widening
    target_dt_cache: Dict[URIRef, Optional[URIRef]] = {}
    migrated = Graph()
    for prefix, ns in owl_graph.namespaces():
        migrated.bind(prefix, ns)
    for s, p, o in constructed:
        if isinstance(p, URIRef) and isinstance(o, Literal) and o.datatype is not None:
            if p not in target_dt_cache:
                target_dt_cache[p] = resolve_owl_range_datatype(owl_graph, p)
            target_dt = target_dt_cache[p]
            if target_dt is not None and _can_align_xsd_numeric_datatype(
                o.datatype, target_dt, str(o)
            ):
                o = Literal(str(o), datatype=target_dt)
        migrated.add((s, p, o))
    result.graph = migrated
    return result


def _run_tests() -> int:
    src_ns = "https://example.org/v1/"
    tgt_ns = "https://example.org/v2/"
    data = Graph()
    s = URIRef("urn:test:scenario1")
    data.add((s, RDF.type, URIRef(src_ns + "Scenario")))
    data.add((s, URIRef(src_ns + "oldProp"), URIRef(src_ns + "RenamedClass")))

    owl = Graph()
    owl.add((URIRef(tgt_ns + "Scenario"), SKOS.exactMatch, URIRef(src_ns + "Scenario")))
    owl.add((URIRef(tgt_ns + "newProp"), SKOS.exactMatch, URIRef(src_ns + "oldProp")))
    owl.add(
        (URIRef(tgt_ns + "NewClass"), SKOS.closeMatch, URIRef(src_ns + "RenamedClass"))
    )

    res_exact = migrate_graph(data, owl, source_namespaces=[src_ns])
    assert (s, RDF.type, URIRef(tgt_ns + "Scenario")) in res_exact.graph
    assert (
        s,
        URIRef(tgt_ns + "newProp"),
        URIRef(src_ns + "RenamedClass"),
    ) in res_exact.graph
    assert src_ns + "RenamedClass" in res_exact.skipped_approximate

    res_close = migrate_graph(data, owl, source_namespaces=[src_ns], include_close=True)
    assert (
        s,
        URIRef(tgt_ns + "newProp"),
        URIRef(tgt_ns + "NewClass"),
    ) in res_close.graph
    assert res_close.approximate_mapped[src_ns + "RenamedClass"] == (
        "close",
        tgt_ns + "NewClass",
    )
    print("[OK] skos_migrator self-tests passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Migrate an RDF graph across ontology versions via W3C SPARQL 1.1 + SKOS"
    )
    parser.add_argument("--test", action="store_true", help="Run built-in self-tests")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    args = parser.parse_args()
    configure_cli_logging(level=logging.DEBUG if args.verbose else logging.INFO)
    if args.test:
        return _run_tests()
    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
