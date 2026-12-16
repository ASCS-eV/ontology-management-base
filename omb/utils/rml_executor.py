#!/usr/bin/env python3
"""W3C RML-Core mapping executor over tabular logical sources.

FEATURE SET:
============
1. execute_rml - Execute a W3C RML-Core mapping graph against in-memory record
   tables and return an rdflib.Graph.
2. Built-in zero-dependency W3C RML-Core evaluator (uses OMB's rdflib only).
3. Optional Morph-KGC backend adapter (engine="morph-kgc") when morph_kgc is
   installed and compatible with the active rdflib/pyoxigraph environment.

SPECIFICATION REFERENCES:
=========================
- W3C Knowledge Graph Construction CG, RML-Core: https://w3id.org/rml/core/spec
- W3C Recommendation, R2RML (Section 7.3 IRI-safe percent encoding):
  https://www.w3.org/TR/r2rml/
- Software Description Ontology (sd:DatasetSpecification, sd:name):
  https://w3id.org/okn/o/sd#

USAGE:
======
    from pathlib import Path
    from omb.utils.rml_executor import execute_rml

    graph = execute_rml(
        Path("mappings/openlabel/openlabel-v1-lifting.rml.ttl"),
        {"scenarios": [{"scenario_iri": "urn:ex:s1", "scenario_class_iri": "..."}]},
    )

STANDALONE TESTING:
===================
    python3 -m omb.utils.rml_executor --test

DEPENDENCIES:
=============
- rdflib: RDF parsing and graph construction (core OMB dependency)
- morph_kgc (optional): External W3C RML engine when engine="morph-kgc"
"""

from __future__ import annotations

import argparse
import logging
import re
import sys
from pathlib import Path
from typing import Any, Mapping, Optional, Sequence
from urllib.parse import quote

from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, XSD
from rdflib.term import Identifier, Node

from omb.core.logging import configure_cli_logging, get_logger

logger = get_logger(__name__)

RML = Namespace("http://w3id.org/rml/")
SD = Namespace("https://w3id.org/okn/o/sd#")

_TEMPLATE_TOKEN_RE = re.compile(r"\\\{|\\\}|\{([^{}]+)\}")
_BNODE_SAFE_RE = re.compile(r"[^A-Za-z0-9-]")

__all__ = ["RML", "SD", "execute_rml"]


def _is_missing(value: Any) -> bool:
    return value is None


def _iri_safe(text: str) -> str:
    """W3C R2RML / RML-Core §7.3 IRI-safe percent encoding (RFC 3986 unreserved)."""
    return quote(text, safe="-._~")


def _bnode_label(raw: str) -> str:
    """Bijectively encode any raw string into a valid RDF blank-node identifier."""
    return _BNODE_SAFE_RE.sub(lambda m: f"_{ord(m.group(0)):02x}_", raw)


def _eval_template(
    template: str, record: Mapping[str, Any], iri_safe: bool
) -> Optional[str]:
    missing = False

    def repl(match: re.Match[str]) -> str:
        nonlocal missing
        token = match.group(0)
        if token == r"\{":
            return "{"
        if token == r"\}":
            return "}"
        key = match.group(1)
        val = record.get(key)
        if _is_missing(val):
            missing = True
            return ""
        text = str(val)
        return _iri_safe(text) if iri_safe else text

    rendered = _TEMPLATE_TOKEN_RE.sub(repl, template)
    return None if missing else rendered


def _eval_expression_map(
    mapping: Graph,
    expr_map: Node,
    record: Mapping[str, Any],
    *,
    default_term_type: URIRef,
) -> Optional[Node]:
    """Evaluate one RML-Core TermMap / ExpressionMap against a single record."""
    term_type = mapping.value(expr_map, RML.termType) or default_term_type

    const = mapping.value(expr_map, RML.constant)
    if const is not None:
        return const

    ref_node = mapping.value(expr_map, RML.reference)
    tpl_node = mapping.value(expr_map, RML.template)

    if ref_node is not None:
        raw = record.get(str(ref_node))
        if _is_missing(raw):
            return None
        value_str = str(raw)
    elif tpl_node is not None:
        iri_safe = term_type in (RML.IRI, RML.URI)
        rendered = _eval_template(str(tpl_node), record, iri_safe=iri_safe)
        if rendered is None:
            return None
        value_str = rendered
    else:
        return None

    if term_type in (RML.IRI, RML.UnsafeIRI, RML.URI, RML.UnsafeURI):
        return URIRef(value_str) if value_str else None
    if term_type == RML.BlankNode:
        return BNode(_bnode_label(value_str)) if value_str else None

    # Literal term map: resolve optional datatype/datatypeMap or language/languageMap
    lang: Optional[str] = None
    datatype: Optional[URIRef] = None

    lang_const = mapping.value(expr_map, RML.language)
    lang_map = mapping.value(expr_map, RML.languageMap)
    dt_const = mapping.value(expr_map, RML.datatype)
    dt_map = mapping.value(expr_map, RML.datatypeMap)

    if lang_const is not None:
        lang = str(lang_const)
    elif lang_map is not None:
        lang_node = _eval_expression_map(
            mapping, lang_map, record, default_term_type=RML.Literal
        )
        if lang_node is None or not str(lang_node):
            return None
        lang = str(lang_node)
    elif dt_const is not None:
        datatype = URIRef(str(dt_const))
    elif dt_map is not None:
        dt_node = _eval_expression_map(
            mapping, dt_map, record, default_term_type=RML.IRI
        )
        if dt_node is None or not str(dt_node):
            return None
        datatype = URIRef(str(dt_node))

    if lang:
        return Literal(value_str, lang=lang)
    return Literal(value_str, datatype=datatype or XSD.string)


def _default_object_term_type(mapping: Graph, omap: Node) -> URIRef:
    """W3C R2RML §7.4 / RML-Core default termType for an ObjectMap."""
    if any(
        mapping.value(omap, pred) is not None
        for pred in (
            RML.reference,
            RML.language,
            RML.languageMap,
            RML.datatype,
            RML.datatypeMap,
        )
    ):
        return RML.Literal
    return RML.IRI


def _eval_join_side(
    mapping: Graph,
    jc: Node,
    literal_pred: URIRef,
    map_pred: URIRef,
    record: Mapping[str, Any],
) -> Optional[str]:
    """Evaluate one side of an rml:joinCondition (shorthand or childMap/parentMap)."""
    expr_map = mapping.value(jc, map_pred)
    if expr_map is not None:
        node = _eval_expression_map(
            mapping, expr_map, record, default_term_type=RML.Literal
        )
        return None if node is None else str(node)
    col = mapping.value(jc, literal_pred)
    if col is None:
        return None
    raw = record.get(str(col))
    return None if _is_missing(raw) else str(raw)


def _same_logical_source(mapping: Graph, tm_a: Node, tm_b: Node) -> bool:
    ls_a = mapping.value(tm_a, RML.logicalSource)
    ls_b = mapping.value(tm_b, RML.logicalSource)
    if ls_a is not None and ls_a == ls_b:
        return True
    name_a = _logical_source_name(mapping, tm_a)
    name_b = _logical_source_name(mapping, tm_b)
    return name_a is not None and name_a == name_b


def _discover_triples_maps(mapping: Graph) -> list[Node]:
    """Discover explicit and implicit (rml:logicalSource-bearing) TriplesMaps."""
    seen: dict[Node, None] = {}
    for tm in mapping.subjects(RDF.type, RML.TriplesMap):
        seen.setdefault(tm, None)
    for tm in mapping.subjects(RML.logicalSource, None):
        if (tm, RDF.type, RML.NonAssertedTriplesMap) not in mapping:
            seen.setdefault(tm, None)
    return list(seen)


def _logical_source_name(mapping: Graph, triples_map: Node) -> Optional[str]:
    ls = mapping.value(triples_map, RML.logicalSource)
    if ls is None:
        return None
    src = mapping.value(ls, RML.source)
    if src is None:
        return None
    sd_name = mapping.value(src, SD.name)
    if sd_name is not None:
        return str(sd_name)
    return str(src)


def _execute_builtin(
    mapping: Graph,
    sources: Mapping[str, Sequence[Mapping[str, Any]]],
) -> Graph:
    """Execute W3C RML-Core TriplesMaps over in-memory tabular sources."""
    out = Graph()
    for prefix, ns in mapping.namespaces():
        if str(ns) not in (str(RML), str(SD)):
            out.bind(prefix, ns)

    triples_maps = _discover_triples_maps(mapping)
    if not triples_maps:
        raise ValueError("RML mapping contains no rml:TriplesMap declarations")

    # Pre-index subjects per TriplesMap for ReferencingObjectMap joins if used
    tm_rows: dict[Node, Sequence[Mapping[str, Any]]] = {}
    for tm in triples_maps:
        src_name = _logical_source_name(mapping, tm)
        if src_name is None:
            tm_rows[tm] = [{}]
        else:
            tm_rows[tm] = sources.get(src_name, ())

    for tm in triples_maps:
        rows = tm_rows[tm]
        if not rows:
            continue

        subj_const = mapping.value(tm, RML.subject)
        subj_map = mapping.value(tm, RML.subjectMap)
        if subj_const is None and subj_map is None:
            raise ValueError(f"TriplesMap {tm} missing rml:subject or rml:subjectMap")

        subj_classes = (
            list(mapping.objects(subj_map, RML["class"]))
            if subj_map is not None
            else []
        )
        poms = list(mapping.objects(tm, RML.predicateObjectMap))

        for record in rows:
            subject: Optional[Node] = (
                subj_const
                if subj_const is not None
                else _eval_expression_map(
                    mapping, subj_map, record, default_term_type=RML.IRI
                )
            )
            if subject is None or not isinstance(subject, (URIRef, BNode)):
                continue

            for cls in subj_classes:
                out.add((subject, RDF.type, cls))

            for pom in poms:
                predicates: list[URIRef] = [
                    p
                    for p in mapping.objects(pom, RML.predicate)
                    if isinstance(p, URIRef)
                ]
                for pmap in mapping.objects(pom, RML.predicateMap):
                    pnode = _eval_expression_map(
                        mapping, pmap, record, default_term_type=RML.IRI
                    )
                    if isinstance(pnode, URIRef):
                        predicates.append(pnode)
                if not predicates:
                    continue

                objects: list[Identifier] = list(mapping.objects(pom, RML.object))
                for omap in mapping.objects(pom, RML.objectMap):
                    parent_tm = mapping.value(omap, RML.parentTriplesMap)
                    if parent_tm is not None:
                        jcs = list(mapping.objects(omap, RML.joinCondition))
                        parent_sconst = mapping.value(parent_tm, RML.subject)
                        parent_smap = mapping.value(parent_tm, RML.subjectMap)
                        if not jcs and _same_logical_source(mapping, tm, parent_tm):
                            candidate_rows: Sequence[Mapping[str, Any]] = [record]
                        else:
                            candidate_rows = tm_rows.get(parent_tm, ())
                        for prow in candidate_rows:
                            matched = True
                            for jc in jcs:
                                cval = _eval_join_side(
                                    mapping, jc, RML.child, RML.childMap, record
                                )
                                pval = _eval_join_side(
                                    mapping, jc, RML.parent, RML.parentMap, prow
                                )
                                if cval is None or pval is None or cval != pval:
                                    matched = False
                                    break
                            if matched:
                                psubj = (
                                    parent_sconst
                                    if parent_sconst is not None
                                    else _eval_expression_map(
                                        mapping,
                                        parent_smap,
                                        prow,
                                        default_term_type=RML.IRI,
                                    )
                                )
                                if isinstance(psubj, (URIRef, BNode)):
                                    objects.append(psubj)
                    else:
                        default_tt = _default_object_term_type(mapping, omap)
                        onode = _eval_expression_map(
                            mapping, omap, record, default_term_type=default_tt
                        )
                        if onode is not None:
                            objects.append(onode)

                for pred in predicates:
                    for obj in objects:
                        out.add((subject, pred, obj))

    return out


def _execute_morph_kgc(
    mapping_path: Path,
    sources: Mapping[str, Sequence[Mapping[str, Any]]],
) -> Graph:
    """Delegate execution to Morph-KGC when installed."""
    try:
        import morph_kgc  # type: ignore[import-not-found]
    except ImportError as exc:
        raise ImportError(
            "morph-kgc is not installed; use engine='builtin' (default) or install "
            "a compatible morph-kgc release (rdflib>=7.6 / pyoxigraph>=0.5)."
        ) from exc

    config = {
        "CONFIGURATION": {"logging_level": "ERROR"},
        "DataSource": {"mappings": str(mapping_path.resolve())},
    }
    return morph_kgc.materialize(config, dict(sources))


def execute_rml(
    mapping: Path | Graph,
    sources: Mapping[str, Sequence[Mapping[str, Any]]],
    *,
    engine: str = "builtin",
) -> Graph:
    """Execute a W3C RML-Core mapping against in-memory tabular logical sources.

    Args:
        mapping: Path to an ``.rml.ttl`` file or a pre-parsed ``rdflib.Graph``.
        sources: Mapping of ``sd:name`` logical source identifiers to sequences of
            record dicts.
        engine: ``"builtin"`` (default, zero extra dependencies) or ``"morph-kgc"``.

    Returns:
        Materialized ``rdflib.Graph``.
    """
    if engine == "morph-kgc":
        if not isinstance(mapping, Path):
            raise TypeError(
                "engine='morph-kgc' requires a filesystem Path to the mapping"
            )
        return _execute_morph_kgc(mapping, sources)
    if engine != "builtin":
        raise ValueError(
            f"Unsupported RML engine: {engine!r} (expected 'builtin' or 'morph-kgc')"
        )

    mapping_graph = (
        mapping
        if isinstance(mapping, Graph)
        else Graph().parse(str(mapping), format="turtle")
    )
    return _execute_builtin(mapping_graph, sources)


def _run_tests() -> int:
    sample = """
    @prefix rml: <http://w3id.org/rml/> .
    @prefix sd: <https://w3id.org/okn/o/sd#> .
    @prefix ex: <https://example.org/> .
    @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

    <#M> a rml:TriplesMap ;
        rml:logicalSource [
            rml:source [ a sd:DatasetSpecification ; sd:name "rows" ] ;
            rml:referenceFormulation rml:DataFrame
        ] ;
        rml:subjectMap [ rml:template "https://example.org/item/{id}" ; rml:class ex:Item ] ;
        rml:predicateObjectMap [
            rml:predicate ex:score ;
            rml:objectMap [ rml:reference "score" ; rml:datatype xsd:decimal ]
        ] .
    """
    g = Graph().parse(data=sample, format="turtle")
    out = execute_rml(
        g, {"rows": [{"id": "a 1", "score": "3.5"}, {"id": "b", "score": None}]}
    )
    assert (
        URIRef("https://example.org/item/a%201"),
        RDF.type,
        URIRef("https://example.org/Item"),
    ) in out
    assert (
        URIRef("https://example.org/item/a%201"),
        URIRef("https://example.org/score"),
        Literal("3.5", datatype=XSD.decimal),
    ) in out
    assert (
        URIRef("https://example.org/item/b"),
        RDF.type,
        URIRef("https://example.org/Item"),
    ) in out
    assert len(out) == 3
    print("[OK] rml_executor self-tests passed")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Execute a W3C RML-Core mapping")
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
