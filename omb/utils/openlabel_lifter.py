#!/usr/bin/env python3
"""Standards-conformant ASAM OpenLABEL V1.0.0 JSON-to-RDF lifter.

Lifts raw ASAM OpenLABEL V1.0.0 scenario tagging JSON files (Sections 8.2,
8.2.4, 8.2.5, 8.8.4) into RDF using the declarative W3C RML-Core mapping at
``mappings/openlabel/openlabel-v1-lifting.rml.ttl``, optionally migrates the
resulting RDF graph to a target ontology domain via W3C SPARQL 1.1 + SKOS,
and exports either RDF (Turtle) or compact OMB JSON-LD (no redundant nested
``@type`` on monomorphic range objects).

FEATURE SET:
============
1. is_asam_openlabel_json - Detect raw ASAM OpenLABEL V1.0.0 JSON documents.
2. project_openlabel_to_tables - Project keyed ASAM OpenLABEL JSON structures
   into tabular logical sources consumed by ``openlabel-v1-lifting.rml.ttl``.
3. lift_openlabel - Lift a raw ASAM OpenLABEL JSON file (or dict) to RDF via
   W3C RML-Core, with optional SKOS migration and compact JSON-LD export.
4. graph_to_compact_jsonld - Serialize a lifted OpenLABEL RDF graph into
   compact prefix-free JSON-LD.
5. main - CLI entry point (``onto-lift``).

SPECIFICATION REFERENCES:
=========================
- ASAM OpenLABEL V1.0.0 Sections 8.2.1, 8.2.2, 8.2.4, 8.2.5, 8.8.4:
  https://www.asam.net/fileadmin/Standards/OpenLABEL/ASAM_OpenLABEL_BS_V1-0-0.html
- W3C RML-Core: https://w3id.org/rml/core/spec
- W3C JSON-LD 1.1 Section 8.2.2 (decimal string serialization):
  https://www.w3.org/TR/json-ld11/

USAGE:
======
    from pathlib import Path
    from omb.utils.openlabel_lifter import lift_openlabel

    lifted = lift_openlabel(Path("scenario.openlabel.json"))
    # lifted.graph is an rdflib.Graph ready for validate_graph()
    # lifted.to_compact_jsonld() produces compact JSON-LD

STANDALONE TESTING:
===================
    python3 -m omb.utils.openlabel_lifter --test
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Set, Tuple
from urllib.parse import quote

import pyoxigraph
from rdflib import Graph, Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, XSD

from omb.core.constants import FAST_STORE
from omb.core.iri_utils import get_local_name, get_namespace
from omb.core.logging import configure_cli_logging, get_logger
from omb.core.paths import builtin_data_root
from omb.utils.print_formatter import ensure_utf8_output
from omb.utils.registry_resolver import RegistryResolver
from omb.utils.rml_executor import execute_rml
from omb.utils.skos_migrator import (
    MigrationResult,
    migrate_graph,
    resolve_owl_range_datatype,
)

logger = get_logger(__name__)

ASAM_OPENLABEL_V1_NS = "https://openlabel.asam.net/V1-0-0/ontologies/"
OMB_OPENLABEL_V1_1_NS = "https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/"
SCHEMA_NS = "https://schema.org/"

# ASAM OpenLABEL V1.0.0 verbatim TTL uses the non-standard rdfs:Property type
_RDFS_PROPERTY = URIRef(f"{RDFS}Property")
_FILE_SUFFIX_RE = re.compile(r"/[^/]+\.(?:ttl|owl|rdf|xml|jsonld)$", re.IGNORECASE)
_INTEGER_DATATYPES = {
    str(XSD.integer),
    str(XSD.positiveInteger),
    str(XSD.nonNegativeInteger),
    str(XSD.int),
    str(XSD.long),
}
# ASAM OpenLABEL V1.0.0 §8.5 Table 26 (tag) and Tables 27-30 (tag_data)
_STANDARD_TAG_KEYS = frozenset({"type", "ontology_uid", "tag_data", "resource_uid"})
_STANDARD_TAG_DATA_KEYS = frozenset({"num", "text", "vec", "boolean"})
# Chapter 7 multi-sensor labeling sections (outside Chapter 8 scenario tagging)
_CHAPTER_7_LABELING_KEYS = frozenset(
    {
        "objects",
        "frames",
        "streams",
        "coordinate_systems",
        "frame_intervals",
        "contexts",
        "actions",
        "events",
        "relations",
    }
)

__all__ = [
    "ASAM_OPENLABEL_V1_NS",
    "OMB_OPENLABEL_V1_1_NS",
    "LiftingResult",
    "is_asam_openlabel_json",
    "normalize_ontology_namespace",
    "project_openlabel_to_tables",
    "graph_to_compact_jsonld",
    "lift_openlabel",
]


@dataclass
class _VocabularyMetadata:
    """Property and class metadata read from catalog OWL ontologies."""

    classes: Set[str] = field(default_factory=set)
    declared_props: Set[str] = field(default_factory=set)
    scenario_props: Dict[str, str] = field(default_factory=dict)
    datatype_props: Dict[str, str] = field(default_factory=dict)
    object_props: Set[str] = field(default_factory=set)
    # Class local name -> ordered ancestor local names (from rdflib transitive_objects)
    class_ancestors: Dict[str, List[str]] = field(default_factory=dict)
    # Domain class local name -> {prop_local_name} declared with rdfs:domain == class
    domain_props: Dict[str, Set[str]] = field(default_factory=dict)


@dataclass
class LiftingResult:
    """Result of lifting an ASAM OpenLABEL V1.0.0 JSON document to RDF via W3C RML."""

    graph: Graph
    scenario_iri: str
    target_namespace: str
    context_iri: Optional[str] = None
    context_path: Optional[Path] = None
    boundaries: List[Dict[str, Any]] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    migration: Optional[MigrationResult] = None

    def to_compact_jsonld(self) -> Dict[str, Any]:
        """Serialize the lifted graph into compact OMB JSON-LD."""
        return graph_to_compact_jsonld(
            self.graph,
            scenario_iri=self.scenario_iri,
            primary_namespace=self.target_namespace,
            context_iri=self.context_iri,
            context_path=self.context_path,
        )


def is_asam_openlabel_json(payload: Any) -> bool:
    """Return True when ``payload`` is a raw ASAM OpenLABEL V1.0.0 JSON document."""
    return (
        isinstance(payload, dict)
        and "@context" not in payload
        and isinstance(payload.get("openlabel"), dict)
    )


def normalize_ontology_namespace(raw_uri: str) -> str:
    """Normalize an ASAM OpenLABEL ontology URI to a namespace ending in ``/`` or ``#``.

    Per ASAM OpenLABEL V1.0.0 section 8.8.4, JSON ontology references like
    ``https://openlabel.asam.net/V1-0-0/ontologies/openlabel_ontology_scenario_tags.ttl``
    resolve to the vocabulary namespace ``https://openlabel.asam.net/V1-0-0/ontologies/``.
    """
    uri = raw_uri.strip()
    if uri.startswith("https://openlabel.asam.net/"):
        return ASAM_OPENLABEL_V1_NS
    uri = _FILE_SUFFIX_RE.sub("/", uri)
    if not uri.endswith(("/", "#")):
        uri += "/"
    return uri


def _safe_term_iri(
    namespace: str, local_name: str, warnings: List[str], ctx: str
) -> str:
    """Build a valid RFC 3987 IRI, percent-encoding invalid characters with a warning."""
    candidate = f"{namespace}{local_name}"
    try:
        pyoxigraph.NamedNode(candidate)
        return candidate
    except ValueError:
        encoded = quote(local_name, safe="-._~")
        warnings.append(
            f"{ctx}: term {local_name!r} contains characters invalid in an IRI; "
            f"percent-encoded as {encoded!r}"
        )
        return f"{namespace}{encoded}"


def _inspect_owl_vocabulary(owl_paths: Sequence[Path]) -> _VocabularyMetadata:
    """Read classes, property datatypes/ranges, and rdfs:subClassOf hierarchies from OWL."""
    meta = _VocabularyMetadata()
    for path in owl_paths:
        if not path.is_file():
            continue
        g = Graph(store=FAST_STORE).parse(str(path), format="turtle")
        cls_nodes: Set[URIRef] = {
            cls
            for cls_type in (OWL.Class, RDFS.Class)
            for cls in g.subjects(RDF.type, cls_type)
            if isinstance(cls, URIRef)
        }
        for cls in cls_nodes:
            cls_name = get_local_name(str(cls))
            meta.classes.add(cls_name)
            ancestors = [
                get_local_name(str(sup))
                for sup in g.transitive_objects(cls, RDFS.subClassOf)
                if isinstance(sup, URIRef) and sup != cls
            ]
            if ancestors:
                existing = meta.class_ancestors.setdefault(cls_name, [])
                for anc in ancestors:
                    if anc not in existing:
                        existing.append(anc)

        props: Set[URIRef] = {
            p
            for ptype in (
                OWL.DatatypeProperty,
                OWL.ObjectProperty,
                RDF.Property,
                _RDFS_PROPERTY,
            )
            for p in g.subjects(RDF.type, ptype)
            if isinstance(p, URIRef)
        }
        for prop in props:
            lname = get_local_name(str(prop))
            meta.declared_props.add(lname)
            is_obj = (prop, RDF.type, OWL.ObjectProperty) in g
            resolved_dt = resolve_owl_range_datatype(g, prop)
            raw_rng = g.value(prop, RDFS.range)
            has_non_datatype_range = resolved_dt is None and isinstance(raw_rng, URIRef)
            if resolved_dt is not None and not is_obj:
                dt_str = (
                    str(XSD.string) if resolved_dt == RDFS.Literal else str(resolved_dt)
                )
                meta.datatype_props.setdefault(lname, dt_str)
            elif is_obj or has_non_datatype_range:
                meta.object_props.add(lname)
            else:
                meta.datatype_props.setdefault(lname, str(XSD.string))

            for dom in g.objects(prop, RDFS.domain):
                if isinstance(dom, URIRef):
                    dom_name = get_local_name(str(dom))
                    meta.domain_props.setdefault(dom_name, set()).add(lname)
                    if dom_name == "Scenario" and lname != "hasTag":
                        meta.scenario_props.setdefault(
                            lname, meta.datatype_props.get(lname, str(XSD.string))
                        )
    return meta


def _resolve_tag_property(
    tag_type: str, suffix: str, vocab: _VocabularyMetadata
) -> str:
    """Resolve the ``*Value`` or ``*Range`` property name for ``tag_type`` (including superclasses)."""
    direct = f"{tag_type[0].lower()}{tag_type[1:]}{suffix}"
    if direct in vocab.declared_props:
        return direct
    for cls_name in (tag_type, *vocab.class_ancestors.get(tag_type, ())):
        for prop in sorted(vocab.domain_props.get(cls_name, ())):
            if prop.endswith(suffix):
                return prop
        candidate = f"{cls_name[0].lower()}{cls_name[1:]}{suffix}"
        if candidate in vocab.declared_props:
            return candidate
    return direct


def _format_decimal_lexical(raw_val: Any) -> str:
    """Format a numeric value in valid XSD 1.1 ``xsd:decimal`` non-exponential lexical form."""
    if isinstance(raw_val, bool):
        return "true" if raw_val else "false"
    if isinstance(raw_val, str):
        text = raw_val.strip()
        if "e" not in text.lower():
            return raw_val
        try:
            d = Decimal(text)
        except InvalidOperation:
            return raw_val
    elif isinstance(raw_val, (int, float, Decimal)):
        try:
            d = Decimal(str(raw_val))
        except InvalidOperation:
            return str(raw_val)
    else:
        return str(raw_val)
    if not d.is_finite():
        return str(raw_val)
    fixed = format(d, "f")
    if "." in fixed:
        fixed = fixed.rstrip("0").rstrip(".") or "0"
    return fixed


def _format_scalar_literal(raw_val: Any, datatype_iri: str) -> str:
    """Format a JSON value cleanly for its target XSD lexical space."""
    if isinstance(raw_val, bool):
        return "true" if raw_val else "false"
    if datatype_iri == str(XSD.decimal):
        return _format_decimal_lexical(raw_val)
    if (
        datatype_iri in _INTEGER_DATATYPES
        and isinstance(raw_val, float)
        and raw_val.is_integer()
    ):
        return str(int(raw_val))
    return str(raw_val)


def _derive_scenario_iri(
    payload: Mapping[str, Any], source_path: Optional[Path]
) -> str:
    meta = payload.get("openlabel", {}).get("metadata") or {}
    tagged = meta.get("tagged_file") or meta.get("name")
    if isinstance(tagged, str) and tagged.strip():
        stem = (
            Path(tagged).stem
            if "/" in tagged or "\\" in tagged or "." in tagged
            else tagged
        )
    elif source_path is not None:
        stem = source_path.stem
    else:
        stem = "scenario"
    safe_stem = quote(re.sub(r"\s+", "_", stem.strip()), safe="-._~")
    return f"urn:openlabel:scenario:{safe_stem}"


def _extract_ontologies(
    openlabel: Mapping[str, Any],
    *,
    primary_ns: str,
    asam_alias_ns: Optional[str],
    warnings: List[str],
    boundaries: List[Dict[str, Any]],
) -> Dict[str, str]:
    raw_ontologies = openlabel.get("ontologies")
    uid_to_ns: Dict[str, str] = {}
    if not isinstance(raw_ontologies, dict):
        return uid_to_ns

    for uid, entry in raw_ontologies.items():
        if isinstance(entry, str):
            raw_uri = entry
        elif isinstance(entry, dict) and isinstance(entry.get("uri"), str):
            raw_uri = entry["uri"]
            if "boundary_list" in entry or "boundary_mode" in entry:
                boundaries.append(
                    {
                        "ontology_uid": str(uid),
                        "uri": raw_uri,
                        "boundary_mode": entry.get("boundary_mode"),
                        "boundary_list": list(entry.get("boundary_list") or []),
                    }
                )
                warnings.append(
                    f"Ontology uid '{uid}' declares closed-world boundary_list "
                    f"(boundary_mode={entry.get('boundary_mode')!r}); open-world RDF "
                    f"records present tags only and preserves boundary metadata in LiftingResult.boundaries."
                )
        else:
            warnings.append(f"Skipping malformed ontology entry for uid '{uid}'")
            continue

        norm = normalize_ontology_namespace(raw_uri)
        if asam_alias_ns and norm == ASAM_OPENLABEL_V1_NS:
            norm = asam_alias_ns
        uid_to_ns[str(uid)] = norm
    return uid_to_ns


def project_openlabel_to_tables(
    payload: Mapping[str, Any],
    *,
    scenario_iri: Optional[str] = None,
    source_path: Optional[Path] = None,
    target_namespace: Optional[str] = None,
    owl_paths: Sequence[Path] = (),
) -> Tuple[Dict[str, List[Dict[str, Any]]], str, str, List[Dict[str, Any]], List[str]]:
    """Project an ASAM OpenLABEL V1.0.0 JSON document into tabular RML logical sources.

    Returns:
        ``(tables, scenario_iri, primary_namespace, boundaries, warnings)``
    """
    if not is_asam_openlabel_json(payload):
        raise ValueError(
            "Input JSON is not a raw ASAM OpenLABEL V1.0.0 document (expected top-level 'openlabel' object without '@context')"
        )

    openlabel = payload["openlabel"]
    warnings: List[str] = []
    boundaries: List[Dict[str, Any]] = []

    primary_ns = (
        normalize_ontology_namespace(target_namespace)
        if target_namespace
        else ASAM_OPENLABEL_V1_NS
    )
    asam_alias = primary_ns if target_namespace else None

    uid_to_ns = _extract_ontologies(
        openlabel,
        primary_ns=primary_ns,
        asam_alias_ns=asam_alias,
        warnings=warnings,
        boundaries=boundaries,
    )

    vocab = _inspect_owl_vocabulary(owl_paths)
    scen_iri = scenario_iri or _derive_scenario_iri(payload, source_path)

    # Interval predicates use target namespace only when declared by the target OWL;
    # otherwise fall back to schema.org (e.g. unitText in openlabel v1.1 or asam-v1).
    min_pred = (
        f"{primary_ns}minValue"
        if target_namespace is not None and "minValue" in vocab.declared_props
        else f"{SCHEMA_NS}minValue"
    )
    max_pred = (
        f"{primary_ns}maxValue"
        if target_namespace is not None and "maxValue" in vocab.declared_props
        else f"{SCHEMA_NS}maxValue"
    )
    unit_pred = (
        f"{primary_ns}unitText"
        if target_namespace is not None and "unitText" in vocab.declared_props
        else f"{SCHEMA_NS}unitText"
    )

    tables: Dict[str, List[Dict[str, Any]]] = {
        "scenarios": [
            {"scenario_iri": scen_iri, "scenario_class_iri": f"{primary_ns}Scenario"}
        ],
        "admin_tags": [],
        "tags": [],
        "tag_literal_values": [],
        "tag_object_values": [],
        "tag_ranges": [],
    }

    raw_tags = openlabel.get("tags") or {}
    if not isinstance(raw_tags, dict):
        warnings.append("openlabel.tags is not a JSON object; skipping tags")
        return tables, scen_iri, primary_ns, boundaries, warnings

    if not raw_tags:
        ch7_keys = sorted(set(openlabel.keys()) & _CHAPTER_7_LABELING_KEYS)
        if ch7_keys:
            warnings.append(
                f"OpenLABEL document contains Chapter 7 multi-sensor labeling section(s) "
                f"{ch7_keys} with no Chapter 8 'tags'; only the Scenario root node was lifted."
            )
        return tables, scen_iri, primary_ns, boundaries, warnings

    for tag_uid, tag in raw_tags.items():
        if not isinstance(tag, dict) or not isinstance(tag.get("type"), str):
            warnings.append(f"Skipping malformed tag entry '{tag_uid}'")
            continue

        tag_type = tag["type"].strip()
        if not tag_type:
            warnings.append(f"Skipping tag entry '{tag_uid}' with empty type")
            continue

        extra_tag_keys = sorted(set(tag.keys()) - _STANDARD_TAG_KEYS)
        if extra_tag_keys:
            warnings.append(
                f"Tag '{tag_uid}' ({tag_type}) has non-standard top-level key(s) "
                f"{extra_tag_keys} outside 'tag_data' (ASAM OpenLABEL V1.0.0 §8.5 Table 26); "
                f"ignored during lifting."
            )

        ont_uid = str(tag.get("ontology_uid", ""))
        if ont_uid in uid_to_ns:
            tag_ns = uid_to_ns[ont_uid]
        else:
            tag_ns = primary_ns
            warnings.append(
                f"Tag '{tag_uid}' ({tag_type}) references undeclared ontology_uid "
                f"'{ont_uid}'; defaulting to {primary_ns}"
            )

        raw_tag_data = tag.get("tag_data")
        tag_data_str = raw_tag_data if isinstance(raw_tag_data, str) else None
        tag_data = raw_tag_data if isinstance(raw_tag_data, dict) else {}
        if tag_data:
            extra_td_keys = sorted(set(tag_data.keys()) - _STANDARD_TAG_DATA_KEYS)
            if extra_td_keys:
                warnings.append(
                    f"Tag '{tag_uid}' ({tag_type}) has non-standard tag_data key(s) "
                    f"{extra_td_keys}; ignored during lifting."
                )

        # Administration tag: known Scenario property OR lowercase non-class property
        is_admin = tag_type in vocab.scenario_props or (
            tag_type[0].islower() and tag_type not in vocab.classes
        )
        if is_admin:
            dt = vocab.scenario_props.get(tag_type, str(XSD.string))
            pred_iri = _safe_term_iri(
                tag_ns, tag_type, warnings, f"Admin tag '{tag_uid}'"
            )
            if tag_data_str is not None:
                warnings.append(
                    f"Admin tag '{tag_uid}' ({tag_type}) uses string-form tag_data "
                    f"(ASAM §8.5 Table 26); lifting string directly"
                )
                extracted = [(_format_scalar_literal(tag_data_str, dt), dt)]
            else:
                extracted = _extract_admin_values(
                    tag_data, default_dt=dt, warnings=warnings, tag_uid=tag_uid
                )
            for val_str, val_dt in extracted:
                tables["admin_tags"].append(
                    {
                        "scenario_iri": scen_iri,
                        "predicate_iri": pred_iri,
                        "value": val_str,
                        "datatype_iri": val_dt,
                    }
                )
            continue

        # Semantic tag class attached to Scenario via hasTag
        tag_bnode = f"tag_{tag_uid}"
        tag_class_iri = _safe_term_iri(tag_ns, tag_type, warnings, f"Tag '{tag_uid}'")
        tables["tags"].append(
            {
                "scenario_iri": scen_iri,
                "has_tag_predicate_iri": f"{primary_ns}hasTag",
                "tag_bnode": tag_bnode,
                "tag_class_iri": tag_class_iri,
            }
        )

        if tag_data_str is not None:
            warnings.append(
                f"Tag '{tag_uid}' ({tag_type}) uses string-form tag_data "
                f"(ASAM §8.5 Table 26); preserving value as rdfs:comment"
            )
            tables["tag_literal_values"].append(
                {
                    "tag_bnode": tag_bnode,
                    "predicate_iri": str(RDFS.comment),
                    "value": tag_data_str,
                    "datatype_iri": str(XSD.string),
                }
            )
            continue

        if not tag_data:
            continue

        val_prop_name = _resolve_tag_property(tag_type, "Value", vocab)
        range_prop_name = _resolve_tag_property(tag_type, "Range", vocab)
        val_prop_iri = _safe_term_iri(
            tag_ns, val_prop_name, warnings, f"Tag '{tag_uid}'"
        )
        range_prop_iri = _safe_term_iri(
            tag_ns, range_prop_name, warnings, f"Tag '{tag_uid}'"
        )
        val_dt = vocab.datatype_props.get(val_prop_name, str(XSD.decimal))
        _project_tag_data(
            tag_data=tag_data,
            tag_uid=str(tag_uid),
            tag_type=tag_type,
            tag_ns=tag_ns,
            tag_bnode=tag_bnode,
            val_prop_name=val_prop_name,
            val_prop_iri=val_prop_iri,
            range_prop_name=range_prop_name,
            range_prop_iri=range_prop_iri,
            val_dt=val_dt,
            min_pred=min_pred,
            max_pred=max_pred,
            unit_pred=unit_pred,
            target_namespace=target_namespace,
            vocab=vocab,
            tables=tables,
            warnings=warnings,
        )

    return tables, scen_iri, primary_ns, boundaries, warnings


def _project_tag_data(
    *,
    tag_data: Mapping[str, Any],
    tag_uid: str,
    tag_type: str,
    tag_ns: str,
    tag_bnode: str,
    val_prop_name: str,
    val_prop_iri: str,
    range_prop_name: str,
    range_prop_iri: str,
    val_dt: str,
    min_pred: str,
    max_pred: str,
    unit_pred: str,
    target_namespace: Optional[str],
    vocab: _VocabularyMetadata,
    tables: Dict[str, List[Dict[str, Any]]],
    warnings: List[str],
) -> None:
    """Project one tag's ``tag_data`` (num, vec, text, boolean) into RML record tables."""
    pending_mins: List[Tuple[str, Optional[str]]] = []
    pending_maxs: List[Tuple[str, Optional[str]]] = []
    range_idx = 0
    obj_idx = 0
    emitted_range = False

    def add_lit(raw_v: Any, dt: str) -> None:
        tables["tag_literal_values"].append(
            {
                "tag_bnode": tag_bnode,
                "predicate_iri": val_prop_iri,
                "value": _format_scalar_literal(raw_v, dt),
                "datatype_iri": dt,
            }
        )

    def add_obj(class_name: str) -> None:
        nonlocal obj_idx
        tables["tag_object_values"].append(
            {
                "tag_bnode": tag_bnode,
                "predicate_iri": val_prop_iri,
                "value_bnode": f"val_{tag_uid}_{obj_idx}",
                "value_class_iri": _safe_term_iri(
                    tag_ns, class_name.strip(), warnings, f"Tag '{tag_uid}'"
                ),
            }
        )
        obj_idx += 1

    def add_range(
        lo_val: Optional[str], hi_val: Optional[str], unit_val: Optional[str]
    ) -> None:
        nonlocal range_idx, emitted_range
        tables["tag_ranges"].append(
            {
                "tag_bnode": tag_bnode,
                "range_predicate_iri": range_prop_iri,
                "range_bnode": f"range_{tag_uid}_{range_idx}",
                "min_predicate_iri": min_pred,
                "max_predicate_iri": max_pred,
                "min_value": lo_val,
                "max_value": hi_val,
                "value_datatype_iri": str(XSD.decimal),
                "unit_predicate_iri": unit_pred,
                "unit_text": unit_val,
            }
        )
        range_idx += 1
        emitted_range = True

    # 1. tag_data.num (scalar values + one-sided min/max bounds)
    num_entries = tag_data.get("num")
    if isinstance(num_entries, list):
        for entry in num_entries:
            if not isinstance(entry, dict) or "val" not in entry:
                continue
            etype = (entry.get("type") or "value").strip().lower()
            unit = entry.get("unit") if isinstance(entry.get("unit"), str) else None
            raw_v = entry["val"]
            if raw_v is None and etype in ("value", "min", "max"):
                warnings.append(
                    f"Tag '{tag_uid}' ({tag_type}) has null num {etype}; skipping"
                )
                continue
            if etype == "value":
                add_lit(raw_v, val_dt)
            elif etype == "min":
                pending_mins.append((_format_decimal_lexical(raw_v), unit))
            elif etype == "max":
                pending_maxs.append((_format_decimal_lexical(raw_v), unit))
            else:
                warnings.append(
                    f"Tag '{tag_uid}' ({tag_type}) has unsupported num.type '{etype}'"
                )

    if len(pending_mins) == 1 and len(pending_maxs) == 1:
        add_range(
            pending_mins[0][0],
            pending_maxs[0][0],
            pending_mins[0][1] or pending_maxs[0][1],
        )
    else:
        for lo_val, lo_unit in pending_mins:
            add_range(lo_val, None, lo_unit)
        for hi_val, hi_unit in pending_maxs:
            add_range(None, hi_val, hi_unit)

    # 2. tag_data.vec (ranges [lo, hi] and sets of discrete values)
    vec_entries = tag_data.get("vec")
    if vec_entries is not None and not isinstance(vec_entries, list):
        warnings.append(
            f"Tag '{tag_uid}' ({tag_type}) has non-list tag_data.vec (non-normative ASAM JSON)"
        )
        vec_entries = [vec_entries] if isinstance(vec_entries, dict) else []
    if isinstance(vec_entries, list):
        for entry in vec_entries:
            if not isinstance(entry, dict) or not isinstance(entry.get("val"), list):
                continue
            etype = (entry.get("type") or "values").strip().lower()
            unit = entry.get("unit") if isinstance(entry.get("unit"), str) else None
            vals = entry["val"]
            if etype == "range" and len(vals) == 2:
                lo_v = None if vals[0] is None else _format_decimal_lexical(vals[0])
                hi_v = None if vals[1] is None else _format_decimal_lexical(vals[1])
                if lo_v is None and hi_v is None:
                    warnings.append(
                        f"Tag '{tag_uid}' ({tag_type}) has range with both bounds null; skipping"
                    )
                    continue
                add_range(lo_v, hi_v, unit)
            elif etype == "values":
                for item in vals:
                    if item is None:
                        continue
                    if val_prop_name in vocab.object_props and isinstance(item, str):
                        add_obj(item)
                    else:
                        item_dt = (
                            vocab.datatype_props[val_prop_name]
                            if val_prop_name in vocab.datatype_props
                            else (
                                str(XSD.boolean)
                                if isinstance(item, bool)
                                else str(XSD.decimal)
                                if isinstance(item, (int, float))
                                else str(XSD.string)
                            )
                        )
                        add_lit(item, item_dt)
            else:
                warnings.append(
                    f"Tag '{tag_uid}' ({tag_type}) has unsupported vec entry type='{etype}' len={len(vals)}"
                )

    # 3. tag_data.text (string values or object-class references)
    text_entries = tag_data.get("text")
    if isinstance(text_entries, list):
        text_dt = vocab.datatype_props.get(val_prop_name, str(XSD.string))
        for entry in text_entries:
            if (
                not isinstance(entry, dict)
                or "val" not in entry
                or entry["val"] is None
            ):
                continue
            raw_v = entry["val"]
            if val_prop_name in vocab.object_props and isinstance(raw_v, str):
                add_obj(raw_v)
            else:
                add_lit(raw_v, text_dt)

    # 4. tag_data.boolean
    bool_entries = tag_data.get("boolean")
    if isinstance(bool_entries, list):
        for entry in bool_entries:
            if (
                not isinstance(entry, dict)
                or "val" not in entry
                or entry["val"] is None
            ):
                continue
            add_lit(entry["val"], str(XSD.boolean))

    if (
        emitted_range
        and target_namespace is None
        and range_prop_name not in vocab.declared_props
    ):
        warnings.append(
            f"Tag '{tag_uid}' ({tag_type}) emitted '{range_prop_iri}', which is not "
            f"declared in ASAM OpenLABEL V1.0.0 OWL; use target_domain='openlabel' for "
            f"OMB v1.1.0-alpha range properties."
        )


def _extract_admin_values(
    tag_data: Mapping[str, Any],
    *,
    default_dt: str,
    warnings: List[str],
    tag_uid: str,
) -> List[Tuple[str, str]]:
    values: List[Tuple[str, str]] = []
    for bucket, fallback_dt in (
        ("text", default_dt),
        ("num", default_dt if default_dt != str(XSD.string) else str(XSD.decimal)),
        ("boolean", str(XSD.boolean)),
    ):
        entries = tag_data.get(bucket)
        if isinstance(entries, list):
            for entry in entries:
                if isinstance(entry, dict) and "val" in entry:
                    values.append(
                        (_format_scalar_literal(entry["val"], fallback_dt), fallback_dt)
                    )
    vec_entries = tag_data.get("vec")
    if isinstance(vec_entries, list):
        for entry in vec_entries:
            if isinstance(entry, dict) and isinstance(entry.get("val"), list):
                for item in entry["val"]:
                    values.append(
                        (_format_scalar_literal(item, default_dt), default_dt)
                    )
    if not values and tag_data:
        warnings.append(
            f"Admin tag '{tag_uid}' had tag_data with no extractable values"
        )
    return values


def _build_resolver(
    root_dir: Path,
    artifacts: Optional[Sequence[str | Path]] = None,
    resolver: Optional[RegistryResolver] = None,
) -> RegistryResolver:
    if resolver is not None:
        return resolver
    res = RegistryResolver(root_dir)
    if artifacts:
        for art_dir in artifacts:
            res.register_artifact_directory(Path(art_dir))
    return res


def _context_iri_for_ontology_iri(owl_iri: str) -> Optional[str]:
    if "w3id.org/ascs-ev/envited-x/" in owl_iri:
        return f"{owl_iri.rstrip('/')}/context"
    return None


def _resolve_domain_artifacts(
    domain: str,
    root_dir: Path,
    artifacts: Optional[Sequence[str | Path]] = None,
    resolver: Optional[RegistryResolver] = None,
) -> Tuple[Path, str, Optional[str], Optional[Path]]:
    """Resolve ``(owl_path, namespace, context_iri, context_path)`` for a catalog domain."""
    res = _build_resolver(root_dir, artifacts=artifacts, resolver=resolver)
    owl_str = res.get_ontology_path(domain)
    if not owl_str:
        raise ValueError(f"Domain '{domain}' not found in ontology catalog")
    owl_path = res.to_absolute(owl_str)
    owl_iri = res.get_iri(domain)
    if not owl_iri:
        raise ValueError(f"Domain '{domain}' has no registered ontology IRI")
    ns = owl_iri if owl_iri.endswith(("/", "#")) else f"{owl_iri}/"
    ctx_iri = _context_iri_for_ontology_iri(owl_iri)
    ctx_str = res.get_context_path(domain)
    ctx_path = res.to_absolute(ctx_str) if ctx_str else None
    if ctx_path is not None and not ctx_path.is_file():
        ctx_path = None
    return owl_path, ns, ctx_iri, ctx_path


def _resolve_namespace_artifacts(
    namespace: str,
    resolver: RegistryResolver,
) -> Tuple[Optional[Path], Optional[str], Optional[Path]]:
    """Find catalog ``(owl_path, context_iri, context_path)`` matching an ontology namespace."""
    norm = normalize_ontology_namespace(namespace).rstrip("/#")
    for domain in resolver.get_artifact_domains():
        owl_iri = resolver.get_iri(domain)
        if owl_iri and owl_iri.rstrip("/#") == norm:
            owl_str = resolver.get_ontology_path(domain)
            ctx_str = resolver.get_context_path(domain)
            owl_p = resolver.to_absolute(owl_str) if owl_str else None
            ctx_p = resolver.to_absolute(ctx_str) if ctx_str else None
            return (
                owl_p if owl_p and owl_p.is_file() else None,
                _context_iri_for_ontology_iri(owl_iri),
                ctx_p if ctx_p and ctx_p.is_file() else None,
            )
    return None, None, None


def _inspect_owl_ontology_identity(
    owl_path: Path, resolver: RegistryResolver
) -> Tuple[str, Optional[str], Optional[Path]]:
    """Extract ``(namespace, context_iri, context_path)`` from a target OWL file."""
    g = Graph(store=FAST_STORE).parse(str(owl_path), format="turtle")
    ont_iri: Optional[str] = None
    for s in g.subjects(RDF.type, OWL.Ontology):
        if isinstance(s, URIRef):
            ont_iri = str(s)
            break
    if ont_iri is None:
        ns_counts: Dict[str, int] = {}
        for cls in g.subjects(RDF.type, OWL.Class):
            if isinstance(cls, URIRef):
                ns_cand = get_namespace(str(cls))
                ns_counts[ns_cand] = ns_counts.get(ns_cand, 0) + 1
        if ns_counts:
            ont_iri = max(ns_counts, key=ns_counts.__getitem__).rstrip("/#")
    if ont_iri is None:
        raise ValueError(f"Could not determine ontology namespace from {owl_path}")

    ns = ont_iri if ont_iri.endswith(("/", "#")) else f"{ont_iri}/"
    _, cat_ctx_iri, cat_ctx_path = _resolve_namespace_artifacts(ns, resolver)
    ctx_iri = cat_ctx_iri or _context_iri_for_ontology_iri(ont_iri)
    ctx_path = cat_ctx_path
    if ctx_path is None and owl_path.name.endswith(".owl.ttl"):
        sibling = owl_path.with_name(
            owl_path.name.removesuffix(".owl.ttl") + ".context.jsonld"
        )
        if sibling.is_file():
            ctx_path = sibling
    return ns, ctx_iri, ctx_path


def _embed_blank_nodes(
    doc: Dict[str, Any], scenario_iri: Optional[str]
) -> Dict[str, Any]:
    """Inline single-use blank nodes from rdflib's flat ``@graph`` JSON-LD into a compact tree."""
    graph_nodes = doc.get("@graph")
    if not isinstance(graph_nodes, list):
        if "hasTag" in doc and not isinstance(doc["hasTag"], list):
            doc["hasTag"] = [doc["hasTag"]]
        return doc

    bnode_map: Dict[str, Dict[str, Any]] = {}
    roots: List[Dict[str, Any]] = []
    for node in graph_nodes:
        nid = node.get("@id")
        if isinstance(nid, str) and nid.startswith("_:"):
            bnode_map[nid] = node
        else:
            roots.append(node)

    ref_counts: Dict[str, int] = {}

    def _count_refs(obj: Any) -> None:
        if isinstance(obj, str) and obj in bnode_map:
            ref_counts[obj] = ref_counts.get(obj, 0) + 1
        elif isinstance(obj, list):
            for item in obj:
                _count_refs(item)
        elif isinstance(obj, dict):
            if set(obj.keys()) == {"@id"} and obj["@id"] in bnode_map:
                ref_counts[obj["@id"]] = ref_counts.get(obj["@id"], 0) + 1
                return
            for k, v in obj.items():
                if k != "@id":
                    _count_refs(v)

    for node in graph_nodes:
        _count_refs(node)

    def _inline(obj: Any, visiting: Set[str]) -> Any:
        if (
            isinstance(obj, str)
            and obj in bnode_map
            and ref_counts.get(obj, 0) == 1
            and obj not in visiting
        ):
            return _inline_node(bnode_map[obj], visiting | {obj})
        if isinstance(obj, list):
            return [_inline(item, visiting) for item in obj]
        if isinstance(obj, dict):
            if (
                set(obj.keys()) == {"@id"}
                and obj["@id"] in bnode_map
                and ref_counts.get(obj["@id"], 0) == 1
                and obj["@id"] not in visiting
            ):
                return _inline_node(bnode_map[obj["@id"]], visiting | {obj["@id"]})
            return {
                k: (_inline(v, visiting) if k != "@id" else v) for k, v in obj.items()
            }
        return obj

    def _inline_node(node: Dict[str, Any], visiting: Set[str]) -> Dict[str, Any]:
        return {k: _inline(v, visiting) for k, v in node.items() if k != "@id"}

    inlined_roots = [_inline(r, set()) for r in roots]
    remaining_bnodes = [
        _inline(n, {nid}) for nid, n in bnode_map.items() if ref_counts.get(nid, 0) != 1
    ]

    top = inlined_roots + remaining_bnodes
    root: Optional[Dict[str, Any]] = None
    if len(top) == 1:
        root = top[0]
    elif scenario_iri:
        for node in top:
            if node.get("@id") == scenario_iri:
                root = node
                break

    if root is not None and len(top) == 1:
        out: Dict[str, Any] = {"@context": doc["@context"]}
        out.update(root)
        if "hasTag" in out and not isinstance(out["hasTag"], list):
            out["hasTag"] = [out["hasTag"]]
        return out

    return {"@context": doc["@context"], "@graph": top}


def graph_to_compact_jsonld(
    graph: Graph,
    *,
    scenario_iri: Optional[str] = None,
    primary_namespace: str = OMB_OPENLABEL_V1_1_NS,
    context_iri: Optional[str] = None,
    context_path: Optional[Path] = None,
) -> Dict[str, Any]:
    """Serialize a lifted OpenLABEL RDF graph into compact OMB JSON-LD via rdflib.

    Delegates W3C JSON-LD 1.1 compaction and datatype coercion to ``rdflib``'s
    standard JSON-LD serializer (using the domain's catalog ``.context.jsonld``
    when available, or a self-contained inline ``@context`` for unaliased ASAM
    graphs), then embeds single-use blank nodes into a readable nested tree.
    """
    primary_ns = (
        primary_namespace
        if primary_namespace.endswith(("/", "#"))
        else f"{primary_namespace}/"
    )
    scen_node: Optional[URIRef] = URIRef(scenario_iri) if scenario_iri else None
    if scen_node is None:
        for s in graph.subjects(RDF.type, URIRef(f"{primary_ns}Scenario")):
            if isinstance(s, URIRef):
                scen_node = s
                break
    if scen_node is None:
        raise ValueError("Graph contains no Scenario root node")

    resolved_ctx_path = context_path
    resolved_ctx_iri = context_iri
    if resolved_ctx_path is None:
        resolver = RegistryResolver(builtin_data_root())
        _, cat_ctx_iri, cat_ctx_path = _resolve_namespace_artifacts(
            primary_ns, resolver
        )
        resolved_ctx_path = cat_ctx_path
        if resolved_ctx_iri is None:
            resolved_ctx_iri = cat_ctx_iri

    if resolved_ctx_path is not None and resolved_ctx_path.is_file():
        ctx_body = json.loads(resolved_ctx_path.read_text(encoding="utf-8"))["@context"]
        raw = json.loads(
            graph.serialize(format="json-ld", context=ctx_body, auto_compact=True)
        )
        raw["@context"] = resolved_ctx_iri or ctx_body
    else:
        inline_ctx: Dict[str, Any] = {
            "@vocab": primary_ns,
            "schema": SCHEMA_NS,
            "xsd": str(XSD),
        }
        raw = json.loads(
            graph.serialize(format="json-ld", context=inline_ctx, auto_compact=True)
        )
        raw["@context"] = inline_ctx

    return _embed_blank_nodes(raw, str(scen_node))


def lift_openlabel(
    source: Path | str | Mapping[str, Any],
    *,
    target_domain: Optional[str] = "openlabel",
    target_namespace: Optional[str] = None,
    migrate_to: Optional[str] = None,
    include_close: bool = False,
    include_approximate: bool = False,
    scenario_iri: Optional[str] = None,
    engine: str = "builtin",
    artifacts: Optional[Sequence[str | Path]] = None,
    root_dir: Optional[Path] = None,
    resolver: Optional[RegistryResolver] = None,
) -> LiftingResult:
    """Lift a raw ASAM OpenLABEL V1.0.0 JSON document to RDF via W3C RML-Core.

    Args:
        source: Path to a raw ASAM OpenLABEL V1.0.0 JSON file, or a parsed dict.
        target_domain: OMB catalog domain to lift into (default ``"openlabel"``,
            i.e. ``v1.1.0-alpha``). Pass ``None`` for raw ASAM V1.0.0 namespace
            (``https://openlabel.asam.net/V1-0-0/ontologies/``, section 8.8.4).
        target_namespace: Explicit target namespace override (takes precedence
            over ``target_domain``).
        migrate_to: Optional target OMB domain (for example ``"openlabel-v2"``)
            or OWL file path to migrate the lifted graph into via W3C SPARQL 1.1
            + SKOS after lifting.
        include_close: Include unambiguous ``skos:closeMatch`` links during migration.
        include_approximate: Include unambiguous ``skos:closeMatch`` / ``broadMatch``
            / ``narrowMatch`` links during migration.
        scenario_iri: Optional explicit IRI for the root Scenario node.
        engine: RML execution engine (``"builtin"`` or ``"morph-kgc"``).
        artifacts: Optional extra artifact directories to register with the catalog.
        root_dir: Optional OMB data root override.
        resolver: Optional pre-configured RegistryResolver to reuse.

    Returns:
        :class:`LiftingResult` containing the materialized ``rdflib.Graph``.
    """
    active_root = (
        Path(root_dir).resolve() if root_dir is not None else builtin_data_root()
    )
    active_resolver = _build_resolver(
        active_root, artifacts=artifacts, resolver=resolver
    )

    source_path: Optional[Path] = None
    if isinstance(source, (Path, str)):
        source_path = Path(source)
        payload = json.loads(source_path.read_text(encoding="utf-8"))
    else:
        payload = source

    owl_paths: List[Path] = []
    asam_owl = active_root / "imports" / "openlabel" / "openlabel.owl.ttl"
    if asam_owl.is_file():
        owl_paths.append(asam_owl)

    resolved_ns = target_namespace
    context_iri: Optional[str] = None
    context_path: Optional[Path] = None
    if resolved_ns is not None:
        ns_owl, context_iri, context_path = _resolve_namespace_artifacts(
            resolved_ns, active_resolver
        )
        if ns_owl is not None:
            owl_paths.insert(0, ns_owl)
    elif target_domain is not None:
        dom_owl, resolved_ns, context_iri, context_path = _resolve_domain_artifacts(
            target_domain, active_root, resolver=active_resolver
        )
        owl_paths.insert(0, dom_owl)

    tables, scen_iri, primary_ns, boundaries, warnings = project_openlabel_to_tables(
        payload,
        scenario_iri=scenario_iri,
        source_path=source_path,
        target_namespace=resolved_ns,
        owl_paths=owl_paths,
    )

    mapping_path = (
        active_root / "mappings" / "openlabel" / "openlabel-v1-lifting.rml.ttl"
    )
    graph = execute_rml(mapping_path, tables, engine=engine)

    result = LiftingResult(
        graph=graph,
        scenario_iri=scen_iri,
        target_namespace=primary_ns,
        context_iri=context_iri,
        context_path=context_path,
        boundaries=boundaries,
        warnings=warnings,
    )

    if migrate_to is not None:
        mig_path = Path(migrate_to)
        if mig_path.is_file():
            target_owl = mig_path
            mig_ns, mig_ctx, mig_ctx_path = _inspect_owl_ontology_identity(
                target_owl, active_resolver
            )
        else:
            target_owl, mig_ns, mig_ctx, mig_ctx_path = _resolve_domain_artifacts(
                migrate_to, active_root, resolver=active_resolver
            )

        # Include all ontology namespaces declared in the source OpenLABEL document
        # so mapped extension-ontology terms are also rewritten during migration.
        doc_namespaces: List[str] = [primary_ns, ASAM_OPENLABEL_V1_NS, SCHEMA_NS]
        raw_onts = (
            payload.get("openlabel", {}).get("ontologies")
            if isinstance(payload, Mapping)
            else None
        )
        if isinstance(raw_onts, dict):
            for entry in raw_onts.values():
                raw_uri = (
                    entry
                    if isinstance(entry, str)
                    else entry.get("uri")
                    if isinstance(entry, dict)
                    else None
                )
                if isinstance(raw_uri, str):
                    norm_ns = normalize_ontology_namespace(raw_uri)
                    if norm_ns not in doc_namespaces:
                        doc_namespaces.append(norm_ns)

        mig_res = migrate_graph(
            result.graph,
            target_owl,
            source_namespaces=doc_namespaces,
            include_close=include_close,
            include_approximate=include_approximate,
            root_dir=active_root,
        )
        result.graph = mig_res.graph
        result.target_namespace = mig_ns
        result.context_iri = mig_ctx
        result.context_path = mig_ctx_path
        result.migration = mig_res
        result.warnings.extend(mig_res.warnings)

    return result


def _run_tests() -> int:
    sample = {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0", "tagged_file": "scenario123.osc"},
            "ontologies": {
                "0": {
                    "uri": "https://openlabel.asam.net/V1-0-0/ontologies/openlabel_ontology_scenario_tags.ttl"
                }
            },
            "tags": {
                "0": {"type": "RoundaboutNormal", "ontology_uid": "0"},
                "1": {
                    "type": "WeatherRain",
                    "ontology_uid": "0",
                    "tag_data": {"num": [{"type": "value", "val": "1.2"}]},
                },
                "16": {
                    "type": "scenarioName",
                    "ontology_uid": "0",
                    "tag_data": {"text": [{"type": "value", "val": "Scenario 123"}]},
                },
            },
        }
    }
    res = lift_openlabel(sample, target_domain=None)
    assert (
        URIRef(res.scenario_iri),
        RDF.type,
        URIRef(ASAM_OPENLABEL_V1_NS + "Scenario"),
    ) in res.graph
    assert (
        URIRef(res.scenario_iri),
        URIRef(ASAM_OPENLABEL_V1_NS + "scenarioName"),
        Literal("Scenario 123", datatype=XSD.string),
    ) in res.graph
    res_v11 = lift_openlabel(sample, target_domain="openlabel")
    compact = res_v11.to_compact_jsonld()
    assert compact["@type"] == "Scenario"
    assert compact["scenarioName"] == "Scenario 123"
    assert len(compact["hasTag"]) == 2
    print("[OK] openlabel_lifter self-tests passed")
    return 0


def main() -> int:
    ensure_utf8_output()
    parser = argparse.ArgumentParser(
        prog="onto-lift",
        description="Lift raw ASAM OpenLABEL V1.0.0 JSON to RDF / compact JSON-LD via W3C RML-Core",
    )
    parser.add_argument(
        "input", nargs="?", help="Path to raw ASAM OpenLABEL V1.0.0 JSON file"
    )
    parser.add_argument("-o", "--output", help="Output file path (defaults to stdout)")
    parser.add_argument(
        "--format",
        choices=["jsonld", "turtle"],
        default="jsonld",
        help="Output format (default: jsonld)",
    )
    parser.add_argument(
        "--target-domain",
        default="openlabel",
        help="OMB catalog domain to lift into (default: openlabel; use 'asam-v1' for raw ASAM namespace)",
    )
    parser.add_argument(
        "--migrate-to",
        default=None,
        help="Optional target OMB domain or OWL file to migrate into via W3C SPARQL 1.1 + SKOS",
    )
    parser.add_argument(
        "--include-close",
        action="store_true",
        help="Apply unambiguous skos:closeMatch links during migration",
    )
    parser.add_argument(
        "--include-approximate",
        action="store_true",
        help="Apply unambiguous skos:closeMatch/broadMatch/narrowMatch links during migration",
    )
    parser.add_argument(
        "--artifacts",
        nargs="+",
        default=None,
        help="Additional artifact directories to register",
    )
    parser.add_argument(
        "--scenario-iri", default=None, help="Override root Scenario IRI"
    )
    parser.add_argument(
        "--engine",
        choices=["builtin", "morph-kgc"],
        default="builtin",
        help="W3C RML execution engine (default: builtin)",
    )
    parser.add_argument("--test", action="store_true", help="Run built-in self-tests")
    parser.add_argument("--verbose", action="store_true", help="Enable debug logging")
    args = parser.parse_args()
    configure_cli_logging(level=logging.DEBUG if args.verbose else logging.INFO)

    if args.test:
        return _run_tests()
    if not args.input:
        parser.print_help()
        return 1

    target_dom = None if args.target_domain == "asam-v1" else args.target_domain
    res = lift_openlabel(
        Path(args.input),
        target_domain=target_dom,
        migrate_to=args.migrate_to,
        include_close=args.include_close,
        include_approximate=args.include_approximate,
        scenario_iri=args.scenario_iri,
        engine=args.engine,
        artifacts=args.artifacts,
    )
    for w in res.warnings:
        logger.warning(w)

    if args.format == "turtle":
        rendered = res.graph.serialize(format="turtle")
    else:
        rendered = (
            json.dumps(res.to_compact_jsonld(), indent=3, ensure_ascii=False) + "\n"
        )

    if args.output:
        Path(args.output).write_text(rendered, encoding="utf-8", newline="\n")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
