#!/usr/bin/env python3

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest
import rdflib
import yaml
from rdflib import Literal, URIRef
from rdflib.namespace import OWL, RDF, RDFS, SH, SKOS, XSD

from omb.api import (
    ReturnCodes,
    ValidationSession,
    check_negative_fixtures,
    validate_data,
)

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
ARTIFACTS_CATALOG = ROOT_DIR / "artifacts" / "catalog-v001.xml"

V1_ARTIFACTS = ROOT_DIR / "artifacts" / "openlabel"
V1_OWL = V1_ARTIFACTS / "openlabel.owl.ttl"
V1_TEST_DATA = ROOT_DIR / "tests" / "data" / "openlabel"

V2_MODEL = ROOT_DIR / "linkml" / "openlabel-v2" / "openlabel-v2.yaml"
V2_ARTIFACTS = ROOT_DIR / "artifacts" / "openlabel-v2"
V2_OWL = V2_ARTIFACTS / "openlabel-v2.owl.ttl"
V2_SHACL = V2_ARTIFACTS / "openlabel-v2.shacl.ttl"
V2_VOCAB_SHACL = V2_ARTIFACTS / "openlabel-v2-vocabulary.shacl.ttl"
V2_TEST_DATA = ROOT_DIR / "tests" / "data" / "openlabel-v2"

V1_NS = "https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/"
V2_BASE = "https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha"
V2_NS = rdflib.Namespace(f"{V2_BASE}/")
PAV_VERSION = URIRef("http://purl.org/pav/version")

CITATION_SOURCE_RE = re.compile(
    r"ISO 3450[1-4]:20\d\d|ASAM OpenLABEL V1\.0\.0|PAS 1883:2025|BSI Flex 1891 v1\.0:2025-01"
)
CITATION_IN_PROSE_RE = re.compile(
    r"\b(?:ISO \d{5}|PAS ?1883|BSI Flex \d+|OpenLABEL V?\d|Clause \d|Annex [A-Z]\b|Table \d)"
    r"|\b\d+\.\d+\.\d+\b"
)

REMOVED_LEGACY_CLASSES = {
    "ParticulatesMarine",
    "SurfaceConditionMirage",
    "V2iCellular",
    "V2iSatellite",
    "V2iWifi",
    "V2vCellular",
    "V2vSatellite",
    "V2vWifi",
    "MotionAway",
    "MotionTowards",
    "MotionTurn",
}


def _local(term: rdflib.term.Node) -> str:
    return str(term).rsplit("/", 1)[-1]


def _prop_shape(
    shacl_graph: rdflib.Graph, class_name: str, prop_name: str
) -> rdflib.term.Node:
    matches = [
        p
        for p in shacl_graph.objects(V2_NS[class_name], SH.property)
        if shacl_graph.value(p, SH.path) == V2_NS[prop_name]
    ]
    assert len(matches) == 1, f"Expected 1 property shape for {class_name}.{prop_name}"
    return matches[0]


@pytest.fixture(scope="module")
def v1_owl() -> rdflib.Graph:
    return rdflib.Graph().parse(V1_OWL)


@pytest.fixture(scope="module")
def v2_owl() -> rdflib.Graph:
    return rdflib.Graph().parse(V2_OWL)


@pytest.fixture(scope="module")
def v2_shacl() -> rdflib.Graph:
    return rdflib.Graph().parse(V2_SHACL)


@pytest.fixture(scope="module")
def v2_yaml() -> dict:
    return yaml.safe_load(V2_MODEL.read_text(encoding="utf-8"))


class TestOpenlabelV2Ontology:
    def test_single_inheritance_no_enums_and_open_shacl(
        self, v2_owl: rdflib.Graph, v2_shacl: rdflib.Graph, v2_yaml: dict
    ) -> None:
        assert not v2_yaml.get("enums"), "v2 LinkML model must define zero enums"

        owl_classes = {
            c for c in v2_owl.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)
        }
        assert len(owl_classes) == len(v2_yaml["classes"])
        assert not [c for c in owl_classes if _local(c).endswith("Enum")]

        multi_parent = {}
        for cls in owl_classes:
            parents = [
                p
                for p in v2_owl.objects(cls, RDFS.subClassOf)
                if isinstance(p, URIRef) and str(p).startswith(str(V2_NS))
            ]
            if len(parents) > 1:
                multi_parent[_local(cls)] = sorted(_local(p) for p in parents)
        assert not multi_parent, f"Classes with multiple v2 parents: {multi_parent}"

        assert list(v2_shacl.subjects(SH.closed, Literal(True))) == []
        assert list(v2_shacl.subjects(SH.xone, None)) == []

    def test_no_self_exact_match(self, v2_owl: rdflib.Graph) -> None:
        self_matches = [
            (str(s), str(o))
            for s, o in v2_owl.subject_objects(SKOS.exactMatch)
            if str(o).startswith(str(V2_NS))
        ]
        assert self_matches == []

    def test_labels_definitions_citations_and_pure_ascii(
        self, v2_owl: rdflib.Graph, v2_yaml: dict
    ) -> None:
        raw_yaml = V2_MODEL.read_text(encoding="utf-8")
        non_ascii = [(i, ch) for i, ch in enumerate(raw_yaml) if ord(ch) >= 128]
        assert non_ascii == [], f"Non-ASCII characters in v2 YAML: {non_ascii[:10]}"

        owl_classes = {
            c for c in v2_owl.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)
        }
        missing_label = [
            _local(c) for c in owl_classes if not list(v2_owl.objects(c, RDFS.label))
        ]
        missing_def = [
            _local(c)
            for c in owl_classes
            if not list(v2_owl.objects(c, SKOS.definition))
        ]
        missing_citation = []
        citation_in_desc = []
        for c in owl_classes:
            notes = [str(n) for n in v2_owl.objects(c, SKOS.note)]
            if not any(CITATION_SOURCE_RE.search(n) for n in notes):
                missing_citation.append(_local(c))
            for d in v2_owl.objects(c, SKOS.definition):
                if CITATION_IN_PROSE_RE.search(str(d)):
                    citation_in_desc.append((_local(c), str(d)))

        assert missing_label == []
        assert missing_def == []
        assert missing_citation == []
        assert citation_in_desc == []

        bad_slot_desc = [
            (name, sdef.get("description"))
            for name, sdef in v2_yaml["slots"].items()
            if CITATION_IN_PROSE_RE.search(sdef.get("description") or "")
        ]
        missing_slot_cit = [
            name
            for name, sdef in v2_yaml["slots"].items()
            if not any(
                CITATION_SOURCE_RE.search(c) for c in (sdef.get("comments") or [])
            )
        ]
        assert bad_slot_desc == []
        assert missing_slot_cit == []

    def test_removed_legacy_classes_absent(self, v2_owl: rdflib.Graph) -> None:
        present = {
            _local(c)
            for c in v2_owl.subjects(RDF.type, OWL.Class)
            if isinstance(c, URIRef)
        }
        still_present = sorted(present & REMOVED_LEGACY_CLASSES)
        assert still_present == []

    def test_v1_classes_mapped_via_exact_match(
        self, v1_owl: rdflib.Graph, v2_owl: rdflib.Graph
    ) -> None:
        v1_classes = {
            _local(c)
            for c in v1_owl.subjects(RDF.type, OWL.Class)
            if isinstance(c, URIRef)
        }
        v2_class_nodes = {
            c for c in v2_owl.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)
        }
        v2_to_v1_classes = {
            _local(o)
            for pred in (SKOS.exactMatch, SKOS.broadMatch, SKOS.closeMatch)
            for s, o in v2_owl.subject_objects(pred)
            if s in v2_class_nodes and str(o).startswith(V1_NS)
        }
        expected = v1_classes - REMOVED_LEGACY_CLASSES
        assert expected - v2_to_v1_classes == set()
        assert v2_to_v1_classes - v1_classes == set(), (
            "Dangling openlabel class mapping targets: "
            f"{sorted(v2_to_v1_classes - v1_classes)}"
        )

        for cls in v2_class_nodes:
            v1_exacts = [
                o
                for o in v2_owl.objects(cls, SKOS.exactMatch)
                if str(o).startswith(V1_NS)
            ]
            assert len(v1_exacts) <= 1, (
                f"{_local(cls)} has >1 v1 exactMatch targets (transitive collapse): {v1_exacts}"
            )

        v1_props = {
            _local(p)
            for p in (
                set(v1_owl.subjects(RDF.type, OWL.ObjectProperty))
                | set(v1_owl.subjects(RDF.type, OWL.DatatypeProperty))
            )
            if isinstance(p, URIRef)
        }
        v2_prop_nodes = {
            p
            for p in (
                set(v2_owl.subjects(RDF.type, OWL.ObjectProperty))
                | set(v2_owl.subjects(RDF.type, OWL.DatatypeProperty))
            )
            if isinstance(p, URIRef)
        }
        v2_to_v1_props = {
            _local(o)
            for s, o in v2_owl.subject_objects(SKOS.exactMatch)
            if s in v2_prop_nodes and str(o).startswith(V1_NS)
        }
        assert v2_to_v1_props == v1_props, (
            f"v1 property exactMatch drift: missing={sorted(v1_props - v2_to_v1_props)} "
            f"extra={sorted(v2_to_v1_props - v1_props)}"
        )

        renamed_checks = {
            "BehaviourSignalling": "BehaviourCommunication",
            "MotionTurnabout": "MotionUTurn",
            "HumanMotorcycle": "HumanMotorcyclist",
            "HumanWheelchair": "HumanWheelchairUser",
            "RoadUserHorseRider": "HumanAnimalRider",
            "RoadTypeMotorwayManaged": "MotorwayManaged",
            "IntersectionGradeSeparated": "IntersectionGradeSeperated",
            "IlluminationDaytime": "IlluminationDay",
            "IlluminationNightTime": "LowLightNight",
            "IlluminationLowAmbient": "LowLightAmbient",
            "CommunicationV2I": "CommunicationV2i",
        }
        for v2_name, old_v1 in renamed_checks.items():
            alt_labels = {str(a) for a in v2_owl.objects(V2_NS[v2_name], SKOS.altLabel)}
            exact_matches = {
                str(m) for m in v2_owl.objects(V2_NS[v2_name], SKOS.exactMatch)
            }
            assert old_v1 in alt_labels, f"{v2_name} missing altLabel {old_v1}"
            assert f"{V1_NS}{old_v1}" in exact_matches, (
                f"{v2_name} missing exactMatch to {old_v1}"
            )

        assert (
            V2_NS.IlluminationLowAmbient,
            SKOS.broadMatch,
            URIRef(f"{V1_NS}IlluminationLowLight"),
        ) in v2_owl
        assert (
            V2_NS.HumanWheelchair,
            SKOS.closeMatch,
            URIRef(f"{V1_NS}VehicleWheelchair"),
        ) in v2_owl

    def test_key_v2_hierarchy_and_slots(
        self, v2_owl: rdflib.Graph, v2_shacl: rdflib.Graph
    ) -> None:
        def named_parents(cls: str) -> set[str]:
            return {
                _local(p)
                for p in v2_owl.objects(V2_NS[cls], RDFS.subClassOf)
                if isinstance(p, URIRef) and str(p).startswith(str(V2_NS))
            }

        assert named_parents("BehaviourActor") == set()
        assert named_parents("BehaviourActorSubjectVehicle") == {"BehaviourActor"}
        assert named_parents("BehaviourActorTrafficAgent") == {"BehaviourActor"}
        actor_prop = _prop_shape(v2_shacl, "Behaviour", "behaviourActor")
        assert v2_shacl.value(actor_prop, SH["class"]) == V2_NS.BehaviourActor
        assert v2_shacl.value(actor_prop, SH.maxCount).toPython() == 1

        for child in (
            "RoadUserVehicle",
            "RoadUserNonMotorVehicle",
            "RoadUserHuman",
            "RoadUserAnimal",
            "RoadUserHorseRider",
            "RoadUserSpecialVehicle",
        ):
            assert named_parents(child) == {"RoadUser"}
        for sv in (
            "TrafficAgentSpecialVehicleAmbulance",
            "TrafficAgentSpecialVehiclePolice",
            "TrafficAgentSpecialVehicleWorkVehicle",
            "TrafficAgentSpecialVehicleTrafficManagement",
            "TrafficAgentSpecialVehicleFireEngine",
        ):
            assert named_parents(sv) == {"RoadUserSpecialVehicle"}

        sv_prop = _prop_shape(
            v2_shacl, "TrafficSpecialVehicle", "trafficSpecialVehicleValue"
        )
        assert v2_shacl.value(sv_prop, SH["class"]) == V2_NS.RoadUserSpecialVehicle

        conspicuity_parents = {
            "CommunicationHeadlightFlash": "ExternalWarningSignalling",
            "CommunicationHorn": "ExternalWarningSignalling",
            "CommunicationSignalHazard": "ExternalWarningSignalling",
            "CommunicationSignalLeft": "ExternalIntentSignalling",
            "CommunicationSignalRight": "ExternalIntentSignalling",
            "CommunicationSignalSlowing": "ExternalIntentSignalling",
            "CommunicationWave": "ExternalIntentSignalling",
            "CommunicationSignalEmergency": "ExternalEmergencySignalling",
        }
        for cls, parent in conspicuity_parents.items():
            assert named_parents(cls) == {parent}

        assert named_parents("VehicleCycle") == {"RoadUserNonMotorVehicle"}
        assert named_parents("VehicleTrailer") == {"RoadUserNonMotorVehicle"}
        assert named_parents("DaySunElevation") == {"EnvironmentIllumination"}
        assert named_parents("DaySunPosition") == {"IlluminationDaytime"}

        non_neg_decimal_pairs = [
            ("DrivableAreaSpeedLimit", "drivableAreaSpeedLimit"),
            ("LaneSpecificationSpeedLimit", "laneSpecificationSpeedLimit"),
            ("SpecialStructuresDimensionHeight", "specialStructuresDimensionHeight"),
            ("SpecialStructuresDimensionLength", "specialStructuresDimensionLength"),
            ("SpecialStructuresDimensionWidth", "specialStructuresDimensionWidth"),
            (
                "SpecialStructuresDimensionShoulderWidth",
                "specialStructuresDimensionShoulderWidth",
            ),
            ("ParticulatesIntensity", "particulatesIntensity"),
            ("ParticulatesSize", "particulatesSize"),
            ("TrafficAgentDensity", "trafficAgentDensity"),
            ("TrafficFlowRate", "trafficFlowRate"),
        ]
        for cls, stem in non_neg_decimal_pairs:
            vp = _prop_shape(v2_shacl, cls, f"{stem}Value")
            rp = _prop_shape(v2_shacl, cls, f"{stem}Range")
            assert v2_shacl.value(vp, SH.datatype) == XSD.decimal
            assert v2_shacl.value(vp, SH.minInclusive).toPython() == 0
            assert v2_shacl.value(rp, SH["class"]) == V2_NS.QuantitativeValue

        vol_period = _prop_shape(v2_shacl, "TrafficVolume", "trafficVolumeTimePeriod")
        assert v2_shacl.value(vol_period, SH.datatype) == XSD.string
        assert v2_shacl.value(vol_period, SH.maxCount).toPython() == 1

        for parent_kind in (
            "IntersectionTJunction",
            "IntersectionYJunction",
            "IntersectionCrossroad",
            "IntersectionStaggered",
            "IntersectionGradeSeparated",
        ):
            assert named_parents(f"{parent_kind}Signalised") == {parent_kind}
            assert named_parents(f"{parent_kind}NonSignalised") == {parent_kind}

        temp_val = _prop_shape(
            v2_shacl,
            "WeatherAmbientAirTemperature",
            "weatherAmbientAirTemperatureValue",
        )
        temp_rng = _prop_shape(
            v2_shacl,
            "WeatherAmbientAirTemperature",
            "weatherAmbientAirTemperatureRange",
        )
        assert v2_shacl.value(temp_val, SH.datatype) == XSD.decimal
        assert v2_shacl.value(temp_val, SH.minInclusive) is None
        assert v2_shacl.value(temp_rng, SH["class"]) == V2_NS.QuantitativeValue

        usage_val = _prop_shape(
            v2_shacl, "LaneSpecificationUsage", "laneSpecificationUsageValue"
        )
        assert v2_shacl.value(usage_val, SH.datatype) == XSD.string

    def test_review_hygiene_actor_wording_aliases_and_fixtures(
        self, v2_owl: rdflib.Graph, v2_yaml: dict
    ) -> None:
        classes = v2_yaml["classes"]

        def is_behaviour_subclass(name: str) -> bool:
            cur = classes.get(name, {}).get("is_a")
            while cur:
                if cur == "Behaviour":
                    return True
                cur = classes.get(cur, {}).get("is_a")
            return False

        bad_sv = [
            (n, d.get("description"))
            for n, d in classes.items()
            if is_behaviour_subclass(n)
            and "subject vehicle" in (d.get("description") or "").lower()
        ]
        assert bad_sv == [], f"Behaviour subclasses using 'subject vehicle': {bad_sv}"

        non_id_aliases = [
            (n, a)
            for n, d in classes.items()
            for a in (d.get("aliases") or [])
            if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", a)
        ]
        assert non_id_aliases == [], f"Non-identifier aliases: {non_id_aliases}"

        lane_notes = [
            str(n) for n in v2_owl.objects(V2_NS.LaneSpecificationLaneCount, SKOS.note)
        ]
        assert any("ISO 34504:2024, 4.4.5.3 b)" in n for n in lane_notes)

        for valid_file in sorted((V2_TEST_DATA / "valid").glob("*.json")):
            doc = json.loads(valid_file.read_text(encoding="utf-8"))
            types = {
                t.get("@type") for t in (doc.get("hasTag") or []) if isinstance(t, dict)
            }
            if "IlluminationNightTime" in types:
                assert not (
                    types & {"DaySunElevation", "DaySunPosition", "SunPositionFront"}
                ), f"{valid_file.name} mixes night-time with daytime sun tags"

    def test_v1_remains_isolated(self, v1_owl: rdflib.Graph, v2_owl: rdflib.Graph):
        v1_ont = next(v1_owl.subjects(RDF.type, OWL.Ontology))
        v2_ont = next(v2_owl.subjects(RDF.type, OWL.Ontology))
        assert str(v1_owl.value(v1_ont, PAV_VERSION)) == "1.1.0-alpha"
        assert str(v2_owl.value(v2_ont, PAV_VERSION)) == "2.0.0-alpha"


class TestOpenlabelV2Validation:
    def test_vocabulary_shacl_registered_and_valid_fixtures_conform(self) -> None:
        assert V2_VOCAB_SHACL.is_file()
        root = ET.parse(ARTIFACTS_CATALOG).getroot()
        ns = {"c": "urn:oasis:names:tc:entity:xmlns:xml:catalog"}
        catalog_entries = {
            elem.attrib["name"]: elem.attrib["uri"]
            for elem in root.findall("c:uri", ns)
        }
        assert catalog_entries.get(f"{V2_BASE}/shapes") == (
            "openlabel-v2/openlabel-v2.shacl.ttl"
        )
        assert catalog_entries.get(f"{V2_BASE}/shapes/vocabulary") == (
            "openlabel-v2/openlabel-v2-vocabulary.shacl.ttl"
        )

        valid_dir = V2_TEST_DATA / "valid"
        strict_res = validate_data(
            [
                valid_dir / "openlabel-v2_instance.json",
                valid_dir / "openlabel-v2_comprehensive_instance.json",
            ],
            strict=True,
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert strict_res.conforms and strict_res.return_code == ReturnCodes.SUCCESS

        ext_rdfs = validate_data(
            [valid_dir / "openlabel-v2_extensions_instance.json"],
            strict=False,
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert ext_rdfs.conforms and ext_rdfs.return_code == ReturnCodes.SUCCESS

        ext_owlrl = validate_data(
            [valid_dir / "openlabel-v2_extensions_instance.json"],
            strict=False,
            inference_mode="owlrl",
            root_dir=ROOT_DIR,
        )
        assert ext_owlrl.conforms and ext_owlrl.return_code == ReturnCodes.SUCCESS

    def test_v1_instance_context_swap_flags_only_renamed_terms(
        self, tmp_path: Path
    ) -> None:
        v1_doc = json.loads(
            (V1_TEST_DATA / "valid" / "openlabel_instance.json").read_text(
                encoding="utf-8"
            )
        )
        swapped_doc = dict(v1_doc)
        swapped_doc["@context"] = f"{V2_BASE}/context"
        swapped_path = tmp_path / "v1_with_v2_context.json"
        swapped_path.write_text(json.dumps(swapped_doc, indent=3), encoding="utf-8")

        swapped_res = validate_data(
            [swapped_path],
            strict=False,
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert not swapped_res.conforms
        assert len(swapped_res.violations) == 1
        violation = swapped_res.violations[0]
        assert violation.source_shape == str(V2_NS.UndeclaredClassShape)
        assert violation.value == str(V2_NS.MotorwayManaged)
        assert "MotorwayManaged" in violation.message

        migrated_doc = json.loads(json.dumps(swapped_doc))
        for tag in migrated_doc["hasTag"]:
            if tag.get("@type") == "MotorwayManaged":
                tag["@type"] = "RoadTypeMotorwayManaged"
        migrated_path = tmp_path / "v1_migrated_to_v2.json"
        migrated_path.write_text(json.dumps(migrated_doc, indent=3), encoding="utf-8")

        migrated_res = validate_data(
            [migrated_path],
            strict=True,
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert migrated_res.conforms, migrated_res.report_text
        assert migrated_res.return_code == ReturnCodes.SUCCESS

    def test_negative_fixtures_rdfs(self) -> None:
        invalid_dir = V2_TEST_DATA / "invalid"
        report = check_negative_fixtures(
            [invalid_dir], inference_mode="rdfs", root_dir=ROOT_DIR
        )
        assert len(report.outcomes) == 10
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_per_resource_rdfs_validates_vocabulary_constraints(
        self, tmp_path: Path
    ) -> None:
        valid_dir = V2_TEST_DATA / "valid"
        strict_res = validate_data(
            [
                valid_dir / "openlabel-v2_instance.json",
                valid_dir / "openlabel-v2_comprehensive_instance.json",
            ],
            strict=True,
            inference_mode="rdfs",
            per_resource=True,
            root_dir=ROOT_DIR,
        )
        assert strict_res.conforms and strict_res.return_code == ReturnCodes.SUCCESS

        ext_res = validate_data(
            [valid_dir / "openlabel-v2_extensions_instance.json"],
            strict=False,
            inference_mode="rdfs",
            per_resource=True,
            root_dir=ROOT_DIR,
        )
        assert ext_res.conforms and ext_res.return_code == ReturnCodes.SUCCESS

        fail08_copy = tmp_path / "fail08_copy.json"
        fail08_copy.write_text(
            (
                V2_TEST_DATA / "invalid" / "fail08_value_on_wrong_tag_class.json"
            ).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        fail08_res = validate_data(
            [fail08_copy],
            strict=True,
            inference_mode="rdfs",
            per_resource=True,
            root_dir=ROOT_DIR,
        )
        assert not fail08_res.conforms
        assert len(fail08_res.violations) == 1
        msg = fail08_res.violations[0].message
        assert "WeatherAmbientAirTemperature" in msg and "WeatherRain" in msg

    def test_artifacts_flag_preserves_vocabulary_shacl(self) -> None:
        invalid_dir = V2_TEST_DATA / "invalid"
        report = check_negative_fixtures(
            [invalid_dir],
            artifacts=[ROOT_DIR / "artifacts"],
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert len(report.outcomes) == 10
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_owlrl_enforces_c2_and_shacl_constraints(self) -> None:
        invalid_dir = V2_TEST_DATA / "invalid"
        paths = [
            invalid_dir / name
            for name in (
                "fail03_mixed_types.json",
                "fail05_wrong_behaviour_actor.json",
                "fail06_wrong_special_vehicle.json",
                "fail07_negative_speed_limit.json",
                "fail08_value_on_wrong_tag_class.json",
                "fail10_negative_agent_density.json",
            )
        ]
        report = check_negative_fixtures(
            paths, inference_mode="owlrl", root_dir=ROOT_DIR
        )
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_both_inference_mode_enforces_undeclared_checks(self) -> None:
        invalid_dir = V2_TEST_DATA / "invalid"
        paths = [
            invalid_dir / "fail01_typo_type.json",
            invalid_dir / "fail02_typo_property.json",
        ]
        report = check_negative_fixtures(
            paths, inference_mode="both", root_dir=ROOT_DIR
        )
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_vocabulary_shacl_double_load_does_not_duplicate_violations(
        self, v2_owl: rdflib.Graph
    ) -> None:
        from pyshacl import validate as pyshacl_validate

        from omb.utils.context_resolver import build_context_url_map
        from omb.utils.graph_loader import load_jsonld_files
        from omb.utils.registry_resolver import RegistryResolver
        from omb.validators.shacl.inference import apply_rdfs_inference

        resolver = RegistryResolver(ROOT_DIR)
        context_url_map = build_context_url_map(resolver, ROOT_DIR)
        data, _ = load_jsonld_files(
            [V2_TEST_DATA / "invalid" / "fail08_value_on_wrong_tag_class.json"],
            ROOT_DIR,
            context_url_map=context_url_map,
        )
        inferred, _ = apply_rdfs_inference(data, v2_owl)

        single_shapes = rdflib.Graph()
        single_shapes.parse(V2_SHACL, format="turtle")
        single_shapes.parse(V2_VOCAB_SHACL, format="turtle")

        merged_w3id_shapes = rdflib.Graph()
        merged_w3id_shapes.parse(V2_SHACL, format="turtle")
        merged_w3id_shapes.parse(V2_VOCAB_SHACL, format="turtle")
        merged_w3id_ttl = merged_w3id_shapes.serialize(format="turtle")

        double_shapes = rdflib.Graph()
        double_shapes.parse(data=merged_w3id_ttl, format="turtle")
        double_shapes.parse(V2_VOCAB_SHACL, format="turtle")

        conforms_single, rg_single, _ = pyshacl_validate(
            inferred, shacl_graph=single_shapes, advanced=True
        )
        conforms_double, rg_double, _ = pyshacl_validate(
            inferred, shacl_graph=double_shapes, advanced=True
        )
        single_results = list(rg_single.subjects(RDF.type, SH.ValidationResult))
        double_results = list(rg_double.subjects(RDF.type, SH.ValidationResult))
        assert not conforms_single and not conforms_double
        assert len(single_results) == 1
        assert len(double_results) == len(single_results)

    def test_bare_ontology_iri_rejected_as_predicate_type_and_instance(
        self, tmp_path: Path
    ) -> None:
        ctx = f"{V2_BASE}/context"

        as_predicate = tmp_path / "bare_predicate.json"
        as_predicate.write_text(
            json.dumps(
                {
                    "@context": ctx,
                    "@id": "did:web:test.openlabel-v2.net:Scenario:bare-pred",
                    "@type": "Scenario",
                    "hasTag": [{"@type": "WeatherRain", V2_BASE: "bad"}],
                }
            ),
            encoding="utf-8",
        )
        as_type = tmp_path / "bare_type.json"
        as_type.write_text(
            json.dumps(
                {
                    "@context": ctx,
                    "@id": "did:web:test.openlabel-v2.net:Scenario:bare-type",
                    "@type": "Scenario",
                    "hasTag": [{"@type": V2_BASE}],
                }
            ),
            encoding="utf-8",
        )
        as_instance = tmp_path / "bare_instance.json"
        as_instance.write_text(
            json.dumps(
                {
                    "@context": ctx,
                    "@id": "did:web:test.openlabel-v2.net:Scenario:bare-inst",
                    "@type": "Scenario",
                    "hasTag": [{"@id": V2_BASE}],
                }
            ),
            encoding="utf-8",
        )

        session = ValidationSession(
            inference_mode="rdfs", strict=False, root_dir=ROOT_DIR
        )
        pred_res = session.validate([as_predicate])
        assert not pred_res.conforms
        assert any("is not a property" in v.message for v in pred_res.violations)

        type_res = session.validate([as_type])
        assert not type_res.conforms
        assert any("is not a class" in v.message for v in type_res.violations)

        inst_res = session.validate([as_instance])
        assert not inst_res.conforms
        assert any("used as an instance" in v.message for v in inst_res.violations)

        both_type_res = validate_data(
            [as_type], inference_mode="both", strict=False, root_dir=ROOT_DIR
        )
        assert not both_type_res.conforms
        assert any("is not a class" in v.message for v in both_type_res.violations)

    def test_hash_fragment_iris_rejected_by_vocabulary_guards(
        self, tmp_path: Path
    ) -> None:
        ctx = f"{V2_BASE}/context"
        cases = [
            (
                "hash_type.json",
                {"@type": f"{V2_BASE}#FakeClass"},
                "is not a class",
            ),
            (
                "hash_pred.json",
                {"@type": "WeatherRain", f"{V2_BASE}#fakeProp": 1},
                "is not a property",
            ),
            (
                "hash_inst.json",
                {"@id": f"{V2_BASE}#WeatherRain"},
                "used as an instance",
            ),
        ]
        session = ValidationSession(
            inference_mode="rdfs", strict=True, root_dir=ROOT_DIR
        )
        for fname, tag, expected_msg in cases:
            p = tmp_path / fname
            p.write_text(
                json.dumps(
                    {
                        "@context": ctx,
                        "@id": f"did:web:test.openlabel-v2.net:Scenario:{fname}",
                        "@type": "Scenario",
                        "hasTag": [tag],
                    }
                ),
                encoding="utf-8",
            )
            res = session.validate([p])
            assert not res.conforms, f"{fname} should have failed"
            assert any(expected_msg in v.message for v in res.violations)

    def test_mixed_types_rejects_subclass_cycle_and_equivalent_class(
        self, tmp_path: Path
    ) -> None:
        ctx = [
            f"{V2_BASE}/context",
            {
                "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
                "owl": "http://www.w3.org/2002/07/owl#",
                "ex": "https://example.org/ext/",
            },
        ]
        cycle_doc = tmp_path / "cycle_mixed.json"
        cycle_doc.write_text(
            json.dumps(
                {
                    "@context": ctx,
                    "@graph": [
                        {
                            "@id": "ex:CycleA",
                            "@type": "owl:Class",
                            "rdfs:subClassOf": [
                                {"@id": "ex:CycleB"},
                                {"@id": f"{V2_BASE}/MotionAccelerate"},
                            ],
                        },
                        {
                            "@id": "ex:CycleB",
                            "@type": "owl:Class",
                            "rdfs:subClassOf": [
                                {"@id": "ex:CycleA"},
                                {"@id": f"{V2_BASE}/WeatherRain"},
                            ],
                        },
                        {
                            "@id": "did:web:test.openlabel-v2.net:Scenario:cycle",
                            "@type": "Scenario",
                            "hasTag": [{"@type": ["MotionAccelerate", "WeatherRain"]}],
                        },
                    ],
                }
            ),
            encoding="utf-8",
        )
        res_rdfs = validate_data(
            [cycle_doc], inference_mode="rdfs", strict=False, root_dir=ROOT_DIR
        )
        res_owlrl = validate_data(
            [cycle_doc], inference_mode="owlrl", strict=False, root_dir=ROOT_DIR
        )
        assert not res_rdfs.conforms and not res_owlrl.conforms
        assert any("neither is a subclass" in v.message for v in res_rdfs.violations)
        assert any("neither is a subclass" in v.message for v in res_owlrl.violations)

    def test_quantitative_value_order_and_non_negative_bounds(
        self, tmp_path: Path
    ) -> None:
        ctx = f"{V2_BASE}/context"
        cases = {
            "inverted_qv": {
                "@type": "DrivableAreaSpeedLimit",
                "drivableAreaSpeedLimitRange": [{"minValue": 120.0, "maxValue": 30.0}],
            },
            "neg_speed_range": {
                "@type": "DrivableAreaSpeedLimit",
                "drivableAreaSpeedLimitRange": [{"minValue": -10.0, "maxValue": 50.0}],
            },
            "neg_rain": {
                "@type": "WeatherRain",
                "weatherRainValue": [-5.0],
            },
            "cloudiness_over_8": {
                "@type": "IlluminationCloudiness",
                "illuminationCloudinessValue": [9.0],
            },
            "cloudiness_range_over_8": {
                "@type": "IlluminationCloudiness",
                "illuminationCloudinessRange": [{"minValue": 0.0, "maxValue": 9.0}],
            },
            "zero_lane_range": {
                "@type": "LaneSpecificationLaneCount",
                "laneSpecificationLaneCountRange": [{"minValue": 0, "maxValue": 2}],
            },
        }
        session = ValidationSession(
            inference_mode="rdfs", strict=True, root_dir=ROOT_DIR
        )
        for name, tag in cases.items():
            p = tmp_path / f"{name}.json"
            p.write_text(
                json.dumps(
                    {
                        "@context": ctx,
                        "@id": f"did:web:test.openlabel-v2.net:Scenario:{name}",
                        "@type": "Scenario",
                        "hasTag": [tag],
                    }
                ),
                encoding="utf-8",
            )
            res = session.validate([p])
            assert not res.conforms, f"{name} should have failed bounds check"
