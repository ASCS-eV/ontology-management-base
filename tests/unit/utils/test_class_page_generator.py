"""Tests for the IRI parsing in omb.utils.class_page_generator."""

import pytest
from rdflib import OWL, RDF, Graph, Literal, URIRef

from omb.utils.class_page_generator import (
    ClassInfo,
    PropertyInfo,
    _extract_version_info,
    extract_domain_from_iri,
    render_class_page,
)


@pytest.mark.parametrize(
    ("iri", "domain"),
    [
        ("https://w3id.org/ascs-ev/envited-x/manifest/v5/Manifest", "manifest"),
        ("https://w3id.org/ascs-ev/envited-x/manifest/v5#Manifest", "manifest"),
        ("https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/Tag", "openlabel"),
        ("https://w3id.org/gaia-x/development#Issuer", "gx"),
        ("https://example.org/no-version/Thing", None),
    ],
)
def test_extract_domain_from_iri(iri, domain):
    assert extract_domain_from_iri(iri) == domain


def _ontology(iri: str, version_info: str | None = None) -> Graph:
    g = Graph()
    g.add((URIRef(iri), RDF.type, OWL.Ontology))
    if version_info is not None:
        g.add((URIRef(iri), OWL.versionInfo, Literal(version_info)))
    return g


@pytest.mark.parametrize(
    ("iri", "version"),
    [
        ("https://w3id.org/ascs-ev/envited-x/hdmap/v6", "v6"),
        ("https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha", "v1.1.0-alpha"),
        ("https://example.org/unversioned", "unknown"),
    ],
)
def test_version_falls_back_to_the_ontology_iri(iri, version):
    """Without owl:versionInfo or pav:version the version comes from the IRI."""
    assert _extract_version_info(_ontology(iri)) == version


def test_version_info_wins_over_the_iri():
    g = _ontology("https://w3id.org/ascs-ev/envited-x/hdmap/v6", "6.1.0")
    assert _extract_version_info(g) == "v6.1.0"


def test_render_class_page_links_versioned_domain_sharing_iri_stem():
    ns_v2 = "https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/"
    parent = ClassInfo(
        iri=f"{ns_v2}Behaviour",
        label="Behaviour",
        comment=None,
        domain="openlabel-v2",
        children=[f"{ns_v2}MotionAccelerate"],
    )
    actor = ClassInfo(
        iri=f"{ns_v2}BehaviourActor",
        label="BehaviourActor",
        comment=None,
        domain="openlabel-v2",
    )
    child = ClassInfo(
        iri=f"{ns_v2}MotionAccelerate",
        label="MotionAccelerate",
        comment=None,
        domain="openlabel-v2",
        parents=[f"{ns_v2}Behaviour"],
        properties=[
            PropertyInfo(
                path=f"{ns_v2}behaviourActor",
                name="behaviourActor",
                min_count=None,
                max_count="1",
                description="Actor performing the behaviour.",
                datatype=None,
                class_ref=f"{ns_v2}BehaviourActor",
                node_ref=None,
                provenance=f"{ns_v2}Behaviour",
            )
        ],
    )
    all_classes = {
        "openlabel": {},
        "openlabel-v2": {
            parent.iri: parent,
            actor.iri: actor,
            child.iri: child,
        },
    }
    prop_paths = {
        "openlabel": set(),
        "openlabel-v2": {f"{ns_v2}behaviourActor"},
    }

    page = render_class_page(child, all_classes, {}, "v2.0.0-alpha", prop_paths)

    assert "- [Behaviour](Behaviour.md)" in page
    assert "../../properties/openlabel-v2.md#prop-" in page
    assert "[BehaviourActor](BehaviourActor.md)" in page
    assert "/classes/openlabel/" not in page
    assert "/properties/openlabel.md" not in page


def test_doc_helpers_edge_cases():
    from rdflib import BNode

    from omb.utils.doc_helpers import PAV, best_literal, normalize_version_info
    from omb.utils.properties_updater import _escape_pipes

    assert normalize_version_info("unknown") == "unknown"
    assert normalize_version_info("V2.0.0") == "v2.0.0"
    assert best_literal([BNode("n1"), URIRef("https://example.org/x")]) is None
    assert best_literal([BNode("n1"), Literal("English", lang="en")]) == "English"

    g = Graph()
    ont = URIRef("https://example.org/ont/V1.0.0")
    g.add((ont, RDF.type, OWL.Ontology))
    g.add((ont, OWL.versionInfo, Literal("   ")))
    g.add((ont, PAV.version, Literal("1.2.3")))
    assert _extract_version_info(g) == "v1.2.3"

    assert _escape_pipes("line1\nline2 | col") == "line1 line2 \\| col"


def test_property_domain_does_not_misattribute_external_or_foreign_properties():
    from omb.utils.class_model import ClassIndex

    gx_license = "https://w3id.org/gaia-x/development#license"
    envited_prop = (
        "https://w3id.org/ascs-ev/envited-x/envited-x/v3/hasResourceDescription"
    )
    asam_prop = "https://openlabel.asam.net/V1-0-0/ontologies/hasTag"
    asam_cls = ClassInfo(
        iri="https://openlabel.asam.net/V1-0-0/ontologies/Scenario",
        label="Scenario",
        comment=None,
        domain="openlabel-v1.0.0",
    )
    survey_cls = ClassInfo(
        iri="https://w3id.org/ascs-ev/envited-x/survey/v6/Survey",
        label="Survey",
        comment=None,
        domain="survey",
    )
    idx = ClassIndex.build(
        {
            "survey": {survey_cls.iri: survey_cls},
            "openlabel-v1.0.0": {asam_cls.iri: asam_cls},
        },
        property_paths_by_domain={
            "survey": {gx_license, envited_prop},
            "openlabel-v1.0.0": {asam_prop},
        },
    )

    assert idx.property_domain(gx_license, "survey") is None
    assert idx.property_domain(envited_prop, "survey") is None
    assert idx.property_domain(asam_prop, "openlabel-v1.0.0") == "openlabel-v1.0.0"


def test_render_class_page_prefers_owning_domain_over_alphabetical_sibling():
    ns_manifest = "https://w3id.org/ascs-ev/envited-x/manifest/v5/"
    prop_iri = f"{ns_manifest}hasArtifacts"
    manifest_cls = ClassInfo(
        iri=f"{ns_manifest}Manifest",
        label="Manifest",
        comment=None,
        domain="manifest",
        properties=[
            PropertyInfo(
                path=prop_iri,
                name="artifact links",
                min_count="1",
                max_count=None,
                description="Defines artifact links.",
                datatype=None,
                class_ref=None,
                node_ref=None,
                provenance="direct",
            )
        ],
    )
    all_classes = {
        "envited-x": {},
        "manifest": {manifest_cls.iri: manifest_cls},
    }
    prop_paths = {
        "envited-x": {prop_iri},
        "manifest": {prop_iri},
    }

    page = render_class_page(manifest_cls, all_classes, {}, "v5", prop_paths)

    assert "../../properties/manifest.md#prop-" in page
    assert "../../properties/envited-x.md#prop-" not in page


def test_extract_classes_falls_back_to_skos_definition():
    from rdflib.namespace import SKOS

    from omb.utils.class_page_generator import extract_classes

    g = Graph()
    cls = URIRef("https://example.org/demo/v1/Rain")
    g.add((cls, RDF.type, OWL.Class))
    g.add((cls, SKOS.definition, Literal("Liquid precipitation.", lang="en")))

    extracted = extract_classes(g, "demo")
    assert extracted[str(cls)].comment == "Liquid precipitation."
