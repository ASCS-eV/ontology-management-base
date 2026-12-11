#!/usr/bin/env python3

from __future__ import annotations

import json
from pathlib import Path

import rdflib
from rdflib.collection import Collection
from rdflib.namespace import RDFS, SH, XSD

from omb.api import validate_data

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
ARTIFACTS = ROOT_DIR / "artifacts" / "openlabel-v1.0.0"
SHACL_PATH = ARTIFACTS / "openlabel-v1.0.0.shacl.ttl"
CONTEXT_PATH = ARTIFACTS / "openlabel-v1.0.0.context.jsonld"

OPENLABEL = rdflib.Namespace("https://openlabel.asam.net/V1-0-0/ontologies/")
SCHEMA = rdflib.Namespace("https://schema.org/")


def _shacl_graph() -> rdflib.Graph:
    return rdflib.Graph().parse(SHACL_PATH, format="turtle")


def _datatypes_for_property(
    graph: rdflib.Graph, shape: rdflib.URIRef, prop: rdflib.URIRef
) -> set[rdflib.URIRef]:
    dts: set[rdflib.URIRef] = set()
    for pnode in graph.objects(shape, SH.property):
        if graph.value(pnode, SH.path) != prop:
            continue
        for dt in graph.objects(pnode, SH.datatype):
            if isinstance(dt, rdflib.URIRef):
                dts.add(dt)
        or_list = graph.value(pnode, SH["or"])
        if or_list is not None:
            for branch in Collection(graph, or_list):
                for dt in graph.objects(branch, SH.datatype):
                    if isinstance(dt, rdflib.URIRef):
                        dts.add(dt)
    return dts


def test_road_user_shape_does_not_declare_motion_drive_value() -> None:
    g = _shacl_graph()
    road_user_paths = {
        g.value(p, SH.path) for p in g.objects(OPENLABEL.RoadUserShape, SH.property)
    }
    assert OPENLABEL.motionDriveValue not in road_user_paths


def test_admin_tag_uses_xsd_datetime_and_xsd_string(tmp_path: Path) -> None:
    g = _shacl_graph()
    assert list(g.subjects(SH.datatype, RDFS.Literal)) == []
    assert _datatypes_for_property(
        g, OPENLABEL.AdminTagShape, OPENLABEL.scenarioCreatedDate
    ) == {XSD.dateTime}

    ctx = json.loads(CONTEXT_PATH.read_text(encoding="utf-8"))["@context"]
    assert ctx["scenarioCreatedDate"]["@type"] == "xsd:dateTime"

    bad_date = tmp_path / "bad_date.json"
    bad_date.write_text(
        json.dumps(
            {
                "@context": ["https://openlabel.asam.net/V1-0-0/ontologies/"],
                "@id": "did:web:test.openlabel.net:Tag:bad_date",
                "@type": "Tag",
                "AdminTag": {
                    "@type": "AdminTag",
                    "scenarioCreatedDate": "not-a-date",
                },
            }
        ),
        encoding="utf-8",
    )
    res = validate_data([bad_date], root_dir=ROOT_DIR)
    assert not res.conforms


def test_integer_value_properties_match_asam_owl_datatypes(tmp_path: Path) -> None:
    g = _shacl_graph()
    assert _datatypes_for_property(
        g, OPENLABEL.OddShape, OPENLABEL.laneSpecificationLaneCountValue
    ) == {XSD.positiveInteger}
    for prop in (
        OPENLABEL.subjectVehicleSpeedValue,
        OPENLABEL.trafficAgentDensityValue,
        OPENLABEL.trafficFlowRateValue,
        OPENLABEL.trafficVolumeValue,
    ):
        assert _datatypes_for_property(g, OPENLABEL.OddShape, prop) == {
            XSD.nonNegativeInteger
        }

    ctx = json.loads(CONTEXT_PATH.read_text(encoding="utf-8"))["@context"]
    assert ctx["laneSpecificationLaneCountValue"]["@type"] == "xsd:positiveInteger"
    assert ctx["subjectVehicleSpeedValue"]["@type"] == "xsd:nonNegativeInteger"
    assert ctx["trafficAgentDensityValue"]["@type"] == "xsd:nonNegativeInteger"
    assert ctx["trafficFlowRateValue"]["@type"] == "xsd:nonNegativeInteger"
    assert ctx["trafficVolumeValue"]["@type"] == "xsd:nonNegativeInteger"

    valid_explicit = tmp_path / "valid_explicit_asam_ints.json"
    valid_explicit.write_text(
        json.dumps(
            {
                "@context": [
                    "https://openlabel.asam.net/V1-0-0/ontologies/",
                    {"xsd": "http://www.w3.org/2001/XMLSchema#"},
                ],
                "@id": "did:web:test.openlabel.net:Tag:valid_explicit_ints",
                "@type": "Tag",
                "Odd": {
                    "@type": "Odd",
                    "LaneSpecificationLaneCount": True,
                    "laneSpecificationLaneCountValue": {
                        "@type": "xsd:positiveInteger",
                        "@value": "3",
                    },
                    "SubjectVehicleSpeed": True,
                    "subjectVehicleSpeedValue": {
                        "@type": "xsd:nonNegativeInteger",
                        "@value": "80",
                    },
                    "TrafficAgentDensity": True,
                    "trafficAgentDensityValue": {
                        "@type": "xsd:nonNegativeInteger",
                        "@value": "15",
                    },
                    "TrafficFlowRate": True,
                    "trafficFlowRateValue": {
                        "@type": "xsd:nonNegativeInteger",
                        "@value": "1200",
                    },
                    "TrafficVolume": True,
                    "trafficVolumeValue": {
                        "@type": "xsd:nonNegativeInteger",
                        "@value": "5000",
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    valid_res = validate_data([valid_explicit], root_dir=ROOT_DIR)
    assert valid_res.conforms, valid_res.report_text

    zero_lanes = tmp_path / "zero_lanes.json"
    zero_lanes.write_text(
        json.dumps(
            {
                "@context": ["https://openlabel.asam.net/V1-0-0/ontologies/"],
                "@id": "did:web:test.openlabel.net:Tag:zero_lanes",
                "@type": "Tag",
                "Odd": {
                    "@type": "Odd",
                    "LaneSpecificationLaneCount": True,
                    "laneSpecificationLaneCountValue": 0,
                },
            }
        ),
        encoding="utf-8",
    )
    assert not validate_data([zero_lanes], root_dir=ROOT_DIR).conforms


def test_quantitative_value_shape_is_scoped_and_still_enforced(tmp_path: Path) -> None:
    g = _shacl_graph()
    assert (
        OPENLABEL.QuantitativeValueShape,
        SH.targetClass,
        SCHEMA.QuantitativeValue,
    ) not in g

    unrelated_qv = tmp_path / "unrelated_qv.json"
    unrelated_qv.write_text(
        json.dumps(
            {
                "@context": [
                    "https://openlabel.asam.net/V1-0-0/ontologies/",
                    {"schema": "https://schema.org/"},
                ],
                "@graph": [
                    {
                        "@id": "did:web:test.openlabel.net:Tag:ok_with_other_qv",
                        "@type": "Tag",
                        "Odd": {"@type": "Odd", "HorizontalStraights": True},
                    },
                    {
                        "@id": "did:web:example.org:measurement:1",
                        "@type": "schema:QuantitativeValue",
                        "schema:value": 42,
                    },
                ],
            }
        ),
        encoding="utf-8",
    )
    res_ok = validate_data([unrelated_qv], strict=False, root_dir=ROOT_DIR)
    assert res_ok.conforms, res_ok.report_text

    inverted_range = tmp_path / "inverted_range.json"
    inverted_range.write_text(
        json.dumps(
            {
                "@context": [
                    "https://openlabel.asam.net/V1-0-0/ontologies/",
                    {"schema": "https://schema.org/"},
                ],
                "@id": "did:web:test.openlabel.net:Tag:bad_range",
                "@type": "Tag",
                "Behaviour": {
                    "@type": "Behaviour",
                    "MotionAccelerate": True,
                    "motionAccelerateValue": {
                        "@type": "schema:QuantitativeValue",
                        "schema:minValue": 5.0,
                        "schema:maxValue": 1.0,
                    },
                },
            }
        ),
        encoding="utf-8",
    )
    res_bad = validate_data([inverted_range], root_dir=ROOT_DIR)
    assert not res_bad.conforms


def test_lane_dimensions_range_description_uses_metres() -> None:
    g = _shacl_graph()
    for pnode in g.objects(OPENLABEL.OddShape, SH.property):
        if g.value(pnode, SH.path) != OPENLABEL.laneSpecificationDimensionsValue:
            continue
        or_list = g.value(pnode, SH["or"])
        assert or_list is not None
        descs = [
            str(d)
            for branch in Collection(g, or_list)
            for d in g.objects(branch, SH.description)
        ]
        assert descs and all("km/h" not in d for d in descs)
        assert any("(m)" in d for d in descs)
