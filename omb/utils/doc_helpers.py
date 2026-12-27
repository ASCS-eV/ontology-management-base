#!/usr/bin/env python3

from __future__ import annotations

import html
import re
from typing import Iterable, Optional

import rdflib
from rdflib import OWL, RDF, RDFS, SKOS, Namespace, URIRef
from rdflib.extras.shacl import parse_shacl_path

from omb.core.iri_utils import VERSION_SEGMENT

PAV = Namespace("http://purl.org/pav/")


def normalize_version_info(value: str) -> str:
    cleaned = value.replace("Version ", "").strip()
    if not cleaned or cleaned.lower() == "unknown":
        return "unknown"
    if cleaned[0] in ("v", "V"):
        return f"v{cleaned[1:]}"
    return f"v{cleaned}"


def extract_version_info(owl_graph: rdflib.Graph) -> str:
    ontology = next(owl_graph.subjects(RDF.type, OWL.Ontology), None)
    if ontology is None:
        return "unknown"

    version_info = best_literal(
        owl_graph.objects(ontology, OWL.versionInfo)
    ) or best_literal(owl_graph.objects(ontology, PAV.version))
    if version_info is not None:
        return normalize_version_info(version_info)

    version_iri = owl_graph.value(ontology, OWL.versionIRI)
    version_iri_str = None
    if isinstance(version_iri, URIRef):
        version_iri_str = str(version_iri)
    elif isinstance(ontology, URIRef):
        version_iri_str = str(ontology)

    if version_iri_str:
        matches = re.findall(
            rf"/({VERSION_SEGMENT})(?=/|#|$)", version_iri_str, re.IGNORECASE
        )
        if matches:
            return normalize_version_info(matches[-1])

    return "unknown"


def anchor_id(value: str) -> str:
    cleaned = "".join(ch if ch.isalnum() or ch in "-_" else "-" for ch in value)
    cleaned = cleaned.strip("-_").lower()
    return cleaned or "property"


def shacl_path_text(graph: rdflib.Graph, path: rdflib.term.Node) -> str:
    """Return a SHACL property path as text that is the same on every run.

    A predicate path is its IRI. Every other path (sequence, alternative, inverse,
    repetition) is headed by a blank node, whose label changes with every parse, so
    it is written as the SPARQL property path it stands for, with the graph's
    prefixes.
    """
    if isinstance(path, URIRef):
        return str(path)
    return parse_shacl_path(graph, path).n3(graph.namespace_manager)


_MARKDOWN_ACTIVE = str.maketrans({ch: f"&#{ord(ch)};" for ch in "|*_`[]\\"})


def markdown_code_cell(text: str) -> str:
    """Return *text* as inline code that is safe inside a Markdown table cell.

    GitHub ends a table cell at a pipe even inside backticks, and Python-Markdown
    prints the backslash of an escaped one. Markdown also stays active inside HTML
    code: the ``*`` of a repeated path would start emphasis. So the code is HTML and
    every character Markdown reads is a character reference.
    """
    return f"<code>{html.escape(text, quote=False).translate(_MARKDOWN_ACTIVE)}</code>"


def best_literal(values: Iterable[object]) -> Optional[str]:
    fallback = None
    for value in values:
        if not isinstance(value, rdflib.term.Literal):
            continue
        text = str(value).strip()
        if not text:
            continue
        if value.language == "en":
            return text
        if fallback is None:
            fallback = text
    return fallback


def extract_description(graph: rdflib.Graph, subject: URIRef) -> Optional[str]:
    return best_literal(graph.objects(subject, RDFS.comment)) or best_literal(
        graph.objects(subject, SKOS.definition)
    )


def extract_ontology_description(graph: rdflib.Graph) -> Optional[str]:
    ontology = next(graph.subjects(RDF.type, OWL.Ontology), None)
    if not isinstance(ontology, URIRef):
        return None
    return extract_description(graph, ontology)
