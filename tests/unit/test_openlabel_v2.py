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
from rdflib.collection import Collection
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
V2_CONTEXT = V2_ARTIFACTS / "openlabel-v2.context.jsonld"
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

UNMAPPED_REMOVED_CLASSES = {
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

MERGED_OR_SPLIT_REMOVED_CLASSES = {
    "IlluminationLowLight",
    "VehicleWheelchair",
    "VehicleMotorcycle",
}


def _local(term: rdflib.term.Node) -> str:
    return str(term).rsplit("/", 1)[-1]


def _write_doc(tmp_path: Path, name: str, payload: dict) -> Path:
    path = tmp_path / name
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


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


@pytest.fixture(scope="module")
def rdfs_strict_session() -> ValidationSession:
    return ValidationSession(inference_mode="rdfs", strict=True, root_dir=ROOT_DIR)


@pytest.fixture(scope="module")
def rdfs_relaxed_session() -> ValidationSession:
    return ValidationSession(inference_mode="rdfs", strict=False, root_dir=ROOT_DIR)


class TestOpenlabelV2Ontology:
    def test_single_inheritance_no_enums_open_shacl_and_no_v1_prefix_leak(
        self, v2_owl: rdflib.Graph, v2_shacl: rdflib.Graph, v2_yaml: dict
    ) -> None:
        assert not v2_yaml.get("enums")

        owl_classes = {
            c for c in v2_owl.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)
        }
        assert len(owl_classes) == len(v2_yaml["classes"])
        assert not [c for c in owl_classes if _local(c).endswith("Enum")]

        multi_parent = {
            _local(cls): sorted(
                _local(p)
                for p in v2_owl.objects(cls, RDFS.subClassOf)
                if isinstance(p, URIRef) and str(p).startswith(str(V2_NS))
            )
            for cls in owl_classes
        }
        assert {k: v for k, v in multi_parent.items() if len(v) > 1} == {}

        assert list(v2_shacl.subjects(SH.closed, Literal(True))) == []
        assert list(v2_shacl.subjects(SH.xone, None)) == []

        ctx = json.loads(V2_CONTEXT.read_text(encoding="utf-8"))["@context"]
        assert "openlabel" not in ctx, "v2 context must not bind openlabel: to v1.1"
        assert ctx["@vocab"] == f"{V2_BASE}/"

    def test_labels_definitions_citations_pure_ascii_and_no_self_exact_match(
        self, v2_owl: rdflib.Graph, v2_yaml: dict
    ) -> None:
        raw_yaml = V2_MODEL.read_text(encoding="utf-8")
        assert [(i, ch) for i, ch in enumerate(raw_yaml) if ord(ch) >= 128] == []
        assert "# SPECIFICATION REFERENCES" in raw_yaml
        assert "# DESIGN DECISIONS" in raw_yaml

        self_matches = [
            (str(s), str(o))
            for s, o in v2_owl.subject_objects(SKOS.exactMatch)
            if str(o).startswith(str(V2_NS))
        ]
        assert self_matches == []

        owl_classes = {
            c for c in v2_owl.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)
        }
        assert [c for c in owl_classes if not list(v2_owl.objects(c, RDFS.label))] == []
        assert [
            c for c in owl_classes if not list(v2_owl.objects(c, SKOS.definition))
        ] == []
        assert [
            _local(c)
            for c in owl_classes
            if not any(
                CITATION_SOURCE_RE.search(str(n)) for n in v2_owl.objects(c, SKOS.note)
            )
        ] == []

        std_urls = {
            "ISO 34501:2022": "https://www.iso.org/standard/78950.html",
            "ISO 34503:2023": "https://www.iso.org/standard/78952.html",
            "ISO 34504:2024": "https://www.iso.org/standard/78953.html",
            "PAS 1883:2025": "https://knowledge.bsigroup.com/products/operational-design-domain-implementation-of-bs-iso-34503-2023-guide",
            "BSI Flex 1891 v1.0:2025-01": "https://knowledge.bsigroup.com/products/behaviour-taxonomy-for-automated-driving-system-ads-applications-specification",
            "ASAM OpenLABEL V1.0.0": "https://www.asam.net/fileadmin/Standards/OpenLABEL/ASAM_OpenLABEL_BS_V1-0-0.html",
        }
        bracket_re = re.compile(
            r"^\[(ISO 3450[1-4]:20\d\d|PAS 1883:2025|BSI Flex 1891 v1\.0:2025-01, draft|ASAM OpenLABEL V1\.0\.0)\] \S"
        )
        for section in ("classes", "slots"):
            for name, item in v2_yaml[section].items():
                comments = item.get("comments") or []
                assert comments, f"{section}.{name} missing comments citation"
                expected_urls = set()
                for c in comments:
                    m = bracket_re.match(c)
                    assert m, f"{section}.{name} malformed citation: {c!r}"
                    std_key = m.group(1).removesuffix(", draft")
                    expected_urls.add(std_urls[std_key])
                actual_urls = set(item.get("see_also") or [])
                assert actual_urls == expected_urls, (
                    f"{section}.{name} see_also mismatch: {actual_urls} != {expected_urls}"
                )

        bad_slot_desc = [
            name
            for name, sdef in v2_yaml["slots"].items()
            if CITATION_IN_PROSE_RE.search(sdef.get("description") or "")
        ]
        assert bad_slot_desc == []

    def test_skos_mappings_removed_classes_and_taxonomy_invariants(
        self, v1_owl: rdflib.Graph, v2_owl: rdflib.Graph, v2_yaml: dict
    ) -> None:
        v1_classes = {
            _local(c)
            for c in v1_owl.subjects(RDF.type, OWL.Class)
            if isinstance(c, URIRef)
        }
        v2_class_nodes = {
            c for c in v2_owl.subjects(RDF.type, OWL.Class) if isinstance(c, URIRef)
        }
        v2_names = {_local(c) for c in v2_class_nodes}
        assert (
            v2_names & (UNMAPPED_REMOVED_CLASSES | MERGED_OR_SPLIT_REMOVED_CLASSES)
            == set()
        )

        mapping_preds = (
            SKOS.exactMatch,
            SKOS.broadMatch,
            SKOS.narrowMatch,
            SKOS.closeMatch,
        )
        v2_to_v1_classes = {
            _local(o)
            for pred in mapping_preds
            for s, o in v2_owl.subject_objects(pred)
            if s in v2_class_nodes and str(o).startswith(V1_NS)
        }
        assert (v1_classes - UNMAPPED_REMOVED_CLASSES) - v2_to_v1_classes == set()
        assert v2_to_v1_classes - v1_classes == set()

        for cls in v2_class_nodes:
            v1_exacts = [
                o
                for o in v2_owl.objects(cls, SKOS.exactMatch)
                if str(o).startswith(V1_NS)
            ]
            assert len(v1_exacts) <= 1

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
            for pred in mapping_preds
            for s, o in v2_owl.subject_objects(pred)
            if s in v2_prop_nodes and str(o).startswith(V1_NS)
        }
        assert v2_to_v1_props == v1_props

        def named_parents(cls_name: str) -> set[str]:
            return {
                _local(p)
                for p in v2_owl.objects(V2_NS[cls_name], RDFS.subClassOf)
                if isinstance(p, URIRef) and str(p).startswith(str(V2_NS))
            }

        assert named_parents("HumanDriver") == {"RoadUserOccupant"}
        assert named_parents("HumanPassenger") == {"RoadUserOccupant"}
        assert named_parents("SurfaceTypeCementConcrete") == {"DrivableAreaSurfaceType"}
        assert named_parents("DaySunElevation") == {"EnvironmentIllumination"}
        assert v2_yaml["slots"]["behaviourActor"]["equals_string_in"] == [
            "SubjectVehicle",
            "TrafficAgent",
        ]
        assert (
            v2_yaml["classes"]["MotionNonVehicle"]["slot_usage"]["behaviourActor"][
                "equals_string"
            ]
            == "TrafficAgent"
        )
        assert v2_yaml["slots"]["trafficSpecialVehicleValue"]["equals_string_in"] == [
            "Ambulance",
            "Police",
            "WorkVehicle",
            "TrafficManagement",
            "FireEngine",
        ]

        low_amb_aliases = {
            str(a) for a in v2_owl.objects(V2_NS.IlluminationLowAmbient, SKOS.altLabel)
        }
        assert "IlluminationLowLight" not in low_amb_aliases
        wheelchair_aliases = {
            str(a) for a in v2_owl.objects(V2_NS.HumanWheelchair, SKOS.altLabel)
        }
        assert "VehicleWheelchair" not in wheelchair_aliases

        ont = URIRef(V2_BASE)
        assert (ont, RDF.type, OWL.Ontology) in v2_owl
        assert str(v2_owl.value(ont, PAV_VERSION)) == "2.0.0-alpha"

        assert (
            V2_NS.trafficVolumeValue,
            SKOS.exactMatch,
            URIRef(f"{V1_NS}trafficVolumeValue"),
        ) in v2_owl
        assert (
            V2_NS.trafficVolumeValue,
            SKOS.closeMatch,
            URIRef("https://openlabel.asam.net/V1-0-0/ontologies/trafficVolumeValue"),
        ) in v2_owl

    def test_owl_datatype_restrictions_match_slot_ranges(
        self, v2_owl: rdflib.Graph, v2_yaml: dict
    ) -> None:
        # OWL 2 §9.4 forbids owl:equivalentClass on built-in XSD datatypes.
        for builtin in (XSD.positiveInteger, XSD.nonNegativeInteger, XSD.decimal):
            assert list(v2_owl.objects(builtin, OWL.equivalentClass)) == []

        type_to_xsd = {
            "decimal": XSD.decimal,
            "integer": XSD.integer,
            "nonNegativeInteger": XSD.nonNegativeInteger,
            "positiveInteger": XSD.positiveInteger,
            "string": XSD.string,
        }
        all_on_datatypes = set(v2_owl.objects(None, OWL.onDatatype))
        assert XSD.float not in all_on_datatypes
        assert XSD.double not in all_on_datatypes
        assert XSD.decimal in all_on_datatypes

        checked_decimal_slots = 0
        for slot_name, sdef in v2_yaml["slots"].items():
            if sdef.get("minimum_value") is None and sdef.get("maximum_value") is None:
                continue
            expected_dt = type_to_xsd[sdef["range"]]
            slot_uri = V2_NS[slot_name]
            # Walk blank nodes reachable from slot rdfs:range
            seen: set[rdflib.term.Node] = set()
            stack = list(v2_owl.objects(slot_uri, RDFS.range))
            found: list[tuple[URIRef, URIRef, URIRef | None]] = []
            while stack:
                node = stack.pop()
                if node in seen:
                    continue
                seen.add(node)
                dt = v2_owl.value(node, OWL.onDatatype)
                wr = v2_owl.value(node, OWL.withRestrictions)
                if isinstance(dt, URIRef) and wr is not None:
                    for item in Collection(v2_owl, wr):
                        for p, o in v2_owl.predicate_objects(item):
                            if isinstance(p, URIRef) and isinstance(o, Literal):
                                found.append((dt, p, o.datatype))
                for _, obj in v2_owl.predicate_objects(node):
                    if isinstance(obj, rdflib.BNode):
                        stack.append(obj)
            assert found, f"Slot {slot_name} missing OWL datatype restriction"
            for dt, _, lit_dt in found:
                assert dt == expected_dt, (
                    f"{slot_name}: owl:onDatatype {dt} != expected {expected_dt}"
                )
                assert lit_dt == expected_dt, (
                    f"{slot_name}: facet literal datatype {lit_dt} != expected {expected_dt}"
                )
            if expected_dt == XSD.decimal:
                checked_decimal_slots += 1
        assert checked_decimal_slots >= 25

    def test_every_bounded_value_slot_matches_its_range_bounds_in_shacl(
        self, v2_yaml: dict
    ) -> None:
        vocab_g = rdflib.Graph().parse(V2_VOCAB_SHACL, format="turtle")
        slots = v2_yaml["slots"]
        types = v2_yaml.get("types", {})

        # QuantitativeValueBoundsShape must target every *Range property via sh:targetObjectsOf (not sh:targetClass).
        expected_range_slots = {
            V2_NS[k] for k, v in slots.items() if v.get("range") == "QuantitativeValue"
        }
        qv_targets = set(
            vocab_g.objects(V2_NS.QuantitativeValueBoundsShape, SH.targetObjectsOf)
        )
        assert (
            list(vocab_g.objects(V2_NS.QuantitativeValueBoundsShape, SH.targetClass))
            == []
        )
        assert qv_targets == expected_range_slots

        # TagConcreteTypeConstraint abstract exclusion list must match abstract: true classes in openlabel-v2.yaml.
        expected_abstract = {
            f"{V2_BASE}/{k}" for k, v in v2_yaml["classes"].items() if v.get("abstract")
        }
        tag_select = str(vocab_g.value(V2_NS.TagConcreteTypeConstraint, SH.select))
        select_iris = {
            m for m in re.findall(rf"<({re.escape(V2_BASE)}/[^>\s]+)>", tag_select)
        }
        assert select_iris == expected_abstract

        for rname in sorted(slots):
            if not rname.endswith("Range"):
                continue
            vname = f"{rname[: -len('Range')]}Value"
            vdef = slots[vname]
            tdef = types.get(vdef.get("range", ""), {})
            expected_lo = vdef.get("minimum_value", tdef.get("minimum_value"))
            expected_hi = vdef.get("maximum_value", tdef.get("maximum_value"))
            if expected_lo is None and expected_hi is None:
                continue
            shapes = list(vocab_g.subjects(SH.targetObjectsOf, V2_NS[rname]))
            assert shapes, f"{rname} missing SHACL Core range bound shape"
            found_lo, found_hi = set(), set()
            for s in shapes:
                for ps in vocab_g.objects(s, SH.property):
                    if vocab_g.value(ps, SH.path) in (V2_NS.minValue, V2_NS.maxValue):
                        lo = vocab_g.value(ps, SH.minInclusive)
                        hi = vocab_g.value(ps, SH.maxInclusive)
                        if lo is not None:
                            found_lo.add(float(lo))
                        if hi is not None:
                            found_hi.add(float(hi))
            if expected_lo is not None:
                assert float(expected_lo) in found_lo, (
                    f"{rname} missing minInclusive {expected_lo}"
                )
            if expected_hi is not None:
                assert float(expected_hi) in found_hi, (
                    f"{rname} missing maxInclusive {expected_hi}"
                )


class TestOpenlabelV2Validation:
    def test_catalog_registration_and_v1_context_swap_migration(
        self, tmp_path: Path, rdfs_strict_session: ValidationSession
    ) -> None:
        assert V2_VOCAB_SHACL.is_file()
        root = ET.parse(ARTIFACTS_CATALOG).getroot()
        ns = {"c": "urn:oasis:names:tc:entity:xmlns:xml:catalog"}
        catalog_entries = {
            elem.attrib["name"]: elem.attrib["uri"]
            for elem in root.findall("c:uri", ns)
        }
        assert (
            catalog_entries.get(f"{V2_BASE}/shapes")
            == "openlabel-v2/openlabel-v2.shacl.ttl"
        )
        assert (
            catalog_entries.get(f"{V2_BASE}/shapes/vocabulary")
            == "openlabel-v2/openlabel-v2-vocabulary.shacl.ttl"
        )

        v1_doc = json.loads(
            (V1_TEST_DATA / "valid" / "openlabel_instance.json").read_text(
                encoding="utf-8"
            )
        )
        swapped = dict(v1_doc)
        swapped["@context"] = f"{V2_BASE}/context"
        swapped_path = _write_doc(tmp_path, "v1_swapped.json", swapped)
        swapped_res = rdfs_strict_session.validate([swapped_path])
        assert not swapped_res.conforms
        undeclared = [
            v for v in swapped_res.violations if "is not a class" in v.message
        ]
        assert len(undeclared) == 1
        assert undeclared[0].value == str(V2_NS.MotorwayManaged)

        migrated = json.loads(json.dumps(swapped))
        for tag in migrated["hasTag"]:
            if tag.get("@type") == "MotorwayManaged":
                tag["@type"] = "RoadTypeMotorwayManaged"
        migrated_path = _write_doc(tmp_path, "v1_migrated.json", migrated)
        migrated_res = rdfs_strict_session.validate([migrated_path])
        assert migrated_res.conforms and migrated_res.return_code == ReturnCodes.SUCCESS

    def test_per_resource_and_artifacts_flag_enforce_vocabulary_shacl(
        self, tmp_path: Path, rdfs_strict_session: ValidationSession, v2_yaml: dict
    ) -> None:
        valid_dir = V2_TEST_DATA / "valid"
        strict_res = rdfs_strict_session.validate(
            [
                valid_dir / "openlabel-v2_instance.json",
                valid_dir / "openlabel-v2_comprehensive_instance.json",
                valid_dir / "openlabel-v2_migrated_realworld_instance.json",
                valid_dir / "openlabel-v2_night_instance.json",
                valid_dir / "openlabel-v2_rural_vru_roundabout_instance.json",
            ],
            per_resource=True,
        )
        assert strict_res.conforms and strict_res.return_code == ReturnCodes.SUCCESS

        seen_classes: set[str] = set()
        seen_slots: set[str] = set()
        seen_actors: set[str] = set()
        seen_special_vehicles: set[str] = set()
        has_min_only = False
        has_max_only = False
        has_multi_owner = False

        def walk(node: object) -> None:
            nonlocal has_min_only, has_max_only, has_multi_owner
            if isinstance(node, dict):
                t = node.get("@type")
                if isinstance(t, str):
                    seen_classes.add(t)
                elif isinstance(t, list):
                    seen_classes.update(t)
                if "minValue" in node and "maxValue" not in node:
                    has_min_only = True
                if "maxValue" in node and "minValue" not in node:
                    has_max_only = True
                if isinstance(node.get("behaviourActor"), str):
                    seen_actors.add(node["behaviourActor"])
                if isinstance(node.get("trafficSpecialVehicleValue"), list):
                    seen_special_vehicles.update(
                        x
                        for x in node["trafficSpecialVehicleValue"]
                        if isinstance(x, str)
                    )
                if (
                    isinstance(node.get("ownerName"), list)
                    and len(node["ownerName"]) > 1
                ):
                    has_multi_owner = True
                for k, v in node.items():
                    if not k.startswith("@"):
                        seen_slots.add(k)
                    walk(v)
            elif isinstance(node, list):
                for item in node:
                    walk(item)

        for fixture in sorted(valid_dir.glob("*.json")):
            walk(json.loads(fixture.read_text(encoding="utf-8")))

        concrete_classes = {
            k for k, v in v2_yaml["classes"].items() if not v.get("abstract")
        }
        assert concrete_classes - seen_classes == {"QuantitativeValue"}
        assert set(v2_yaml["slots"]) - seen_slots == set()
        assert seen_actors == {"SubjectVehicle", "TrafficAgent"}
        assert seen_special_vehicles == {
            "Ambulance",
            "Police",
            "WorkVehicle",
            "TrafficManagement",
            "FireEngine",
        }
        assert has_min_only and has_max_only and has_multi_owner

        report = check_negative_fixtures(
            [V2_TEST_DATA / "invalid" / "fail01_typo_type.json"],
            artifacts=[ROOT_DIR / "artifacts"],
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_batched_vocabulary_guards_and_object_range_hardening(
        self, tmp_path: Path, rdfs_relaxed_session: ValidationSession
    ) -> None:
        ctx = f"{V2_BASE}/context"
        expected_ids = {
            "urn:v2:bare-pred": "is not a property",
            "urn:v2:bare-type": "is not a class",
            "urn:v2:hash-type": "is not a class",
            "urn:v2:hash-pred": "is not a property",
            "urn:v2:query-pred": "is not a property",
            "urn:v2:query-type": "is not a class",
            "urn:v2:empty-tag": "concrete openlabel_v2:Tag subclass",
            "urn:v2:abstract-tag": "concrete openlabel_v2:Tag subclass",
            "urn:v2:abstract-admintag": "concrete openlabel_v2:Tag subclass",
            "urn:v2:abstract-motion-non-vehicle": "concrete openlabel_v2:Tag subclass",
            "urn:v2:v1-curie-tag": "concrete openlabel_v2:Tag subclass",
            "urn:v2:v1-typed-tag": "concrete openlabel_v2:Tag subclass",
            "urn:v2:asam-typed-tag": "concrete openlabel_v2:Tag subclass",
            "urn:v2:tv-val-no-period": "trafficVolumeTimePeriod",
            "urn:v2:tv-range-no-period": "trafficVolumeTimePeriod",
            "urn:v2:bare-actor": "behaviourActor",
            "urn:v2:empty-actor": "behaviourActor",
            "urn:v2:roaduser-specveh": "trafficSpecialVehicleValue",
            "urn:v2:specveh-agenttype": "trafficAgentTypeValue",
            "urn:v2:bare-agenttype": "trafficAgentTypeValue",
            "urn:v2:ego-walking": "behaviourActor",
        }
        doc = _write_doc(
            tmp_path,
            "batched_guards.json",
            {
                "@context": ctx,
                "@id": "did:web:test.openlabel-v2.net:Scenario:batched-guards",
                "@type": "Scenario",
                "hasTag": [
                    {"@id": "urn:v2:bare-pred", "@type": "WeatherRain", V2_BASE: "bad"},
                    {"@id": "urn:v2:bare-type", "@type": V2_BASE},
                    {"@id": V2_BASE},
                    {"@id": "urn:v2:hash-type", "@type": f"{V2_BASE}#FakeClass"},
                    {
                        "@id": "urn:v2:hash-pred",
                        "@type": "WeatherRain",
                        f"{V2_BASE}#fakeProp": 1,
                    },
                    {"@id": f"{V2_BASE}#WeatherRain"},
                    {
                        "@id": "urn:v2:query-pred",
                        "@type": "WeatherRain",
                        f"{V2_BASE}?typo=1": 1,
                    },
                    {"@id": "urn:v2:query-type", "@type": f"{V2_BASE}?fake=1"},
                    {"@id": "urn:v2:empty-tag"},
                    {"@id": "urn:v2:abstract-tag", "@type": "Tag"},
                    {"@id": "urn:v2:abstract-admintag", "@type": "AdminTag"},
                    {
                        "@id": "urn:v2:abstract-motion-non-vehicle",
                        "@type": "MotionNonVehicle",
                    },
                    {"@id": "urn:v2:v1-curie-tag"},
                    {"@id": "urn:v2:v1-typed-tag", "@type": "openlabel_v1:WeatherRain"},
                    {
                        "@id": "urn:v2:asam-typed-tag",
                        "@type": "asam_openlabel:WeatherRain",
                    },
                    {
                        "@id": "urn:v2:tv-val-no-period",
                        "@type": "TrafficVolume",
                        "trafficVolumeValue": [300],
                    },
                    {
                        "@id": "urn:v2:tv-range-no-period",
                        "@type": "TrafficVolume",
                        "trafficVolumeRange": [{"minValue": 200, "maxValue": 400}],
                    },
                    "openlabel_v1:WeatherRain",
                    {
                        "@id": "urn:v2:bare-actor",
                        "@type": "MotionAccelerate",
                        "behaviourActor": "COMPLETELY_BOGUS_GARBAGE_123",
                    },
                    {
                        "@id": "urn:v2:empty-actor",
                        "@type": "MotionAccelerate",
                        "behaviourActor": {},
                    },
                    {
                        "@id": "urn:v2:roaduser-specveh",
                        "@type": "TrafficSpecialVehicle",
                        "trafficSpecialVehicleValue": [{"@type": "RoadUser"}],
                    },
                    {
                        "@id": "urn:v2:specveh-agenttype",
                        "@type": "TrafficAgentType",
                        "trafficAgentTypeValue": [{"@type": "TrafficSpecialVehicle"}],
                    },
                    {
                        "@id": "urn:v2:bare-agenttype",
                        "@type": "TrafficAgentType",
                        "trafficAgentTypeValue": ["VehicleCar"],
                    },
                    {
                        "@id": "urn:v2:ego-walking",
                        "@type": "MotionNonVehicleWalk",
                        "behaviourActor": "SubjectVehicle",
                    },
                ],
            },
        )
        res = rdfs_relaxed_session.validate([doc])
        assert not res.conforms
        by_focus: dict[str, list[str]] = {}
        for v in res.violations:
            by_focus.setdefault(v.focus_node, []).append(v.message)
        for focus_id, snippet in expected_ids.items():
            msgs = by_focus.get(focus_id, [])
            assert any(snippet in m for m in msgs), (
                f"Expected '{snippet}' for {focus_id}, got {msgs}"
            )
        assert any("used as an instance" in m for m in by_focus.get(V2_BASE, []))
        assert any(
            "used as an instance" in m
            for m in by_focus.get(f"{V2_BASE}#WeatherRain", [])
        )

    def test_batched_physical_bounds_and_ergonomics(
        self, tmp_path: Path, rdfs_strict_session: ValidationSession
    ) -> None:
        ctx = f"{V2_BASE}/context"
        valid_ergo = _write_doc(
            tmp_path,
            "valid_ergo.json",
            {
                "@context": ctx,
                "@id": "did:web:test.openlabel-v2.net:Scenario:valid-ergo",
                "@type": "Scenario",
                "ownerName": ["Owner A", "Owner B"],
                "hasTag": [
                    {
                        "@type": "SubjectVehicleSpeed",
                        "subjectVehicleSpeedValue": ["69.5"],
                    },
                    {
                        "@type": "ParticulatesSize",
                        "particulatesSizeValue": ["2.5"],
                        "unitText": "um",
                    },
                    {
                        "@type": "LaneSpecificationLaneCount",
                        "laneSpecificationLaneCountRange": [
                            {"minValue": 2, "maxValue": 4}
                        ],
                    },
                    {"@type": "TrafficVolume"},
                    {
                        "@type": "TrafficVolume",
                        "trafficVolumeValue": [300],
                        "trafficVolumeTimePeriod": "PT15M",
                    },
                ],
            },
        )
        ok_res = rdfs_strict_session.validate([valid_ergo])
        assert ok_res.conforms, ok_res.report_text

        # Point 2: QuantitativeValueBoundsShape must fire even with inference="none".
        inverted_probe = _write_doc(
            tmp_path,
            "inverted_no_inf.json",
            json.loads(
                (V2_TEST_DATA / "invalid" / "fail11_inverted_range.json").read_text(
                    encoding="utf-8"
                )
            ),
        )
        no_inf_res = validate_data(
            [inverted_probe],
            inference_mode="none",
            strict=False,
            root_dir=ROOT_DIR,
        )
        assert not no_inf_res.conforms
        assert any(
            "minValue must be less than or equal to maxValue" in v.message
            for v in no_inf_res.violations
        )

        # Point 3: JSON float in a range must report CONFORMANCE_ERROR (210), never crash with TypeError.
        float_probe = _write_doc(
            tmp_path,
            "float_in_range.json",
            json.loads(
                (
                    V2_TEST_DATA / "invalid" / "fail23_json_float_in_range.json"
                ).read_text(encoding="utf-8")
            ),
        )
        float_res = rdfs_strict_session.validate([float_probe])
        assert not float_res.conforms
        assert float_res.return_code in (
            ReturnCodes.CONFORMANCE_ERROR,
            ReturnCodes.SHACL_VIOLATION,
        )
        assert any(v.path == "minValue" for v in float_res.violations)
        assert any(v.path == "maxValue" for v in float_res.violations)

        bad_ids = [
            "urn:b:inverted-qv",
            "urn:b:neg-speed-range",
            "urn:b:neg-rain",
            "urn:b:cloud-over-8",
            "urn:b:cloud-range-over-8",
            "urn:b:zero-lane-range",
            "urn:b:frac-lane-range",
            "urn:b:sun-999",
            "urn:b:temp-minus-500",
            "urn:b:zero-lane-width",
            "urn:b:neg-accel",
            "urn:b:neg-decel",
        ]
        bad_doc = _write_doc(
            tmp_path,
            "batched_bounds.json",
            {
                "@context": ctx,
                "@id": "did:web:test.openlabel-v2.net:Scenario:batched-bounds",
                "@type": "Scenario",
                "hasTag": [
                    {
                        "@type": "DrivableAreaSpeedLimit",
                        "drivableAreaSpeedLimitRange": [
                            {
                                "@id": "urn:b:inverted-qv",
                                "minValue": 120.0,
                                "maxValue": 30.0,
                            }
                        ],
                    },
                    {
                        "@type": "DrivableAreaSpeedLimit",
                        "drivableAreaSpeedLimitRange": [
                            {
                                "@id": "urn:b:neg-speed-range",
                                "minValue": -10.0,
                                "maxValue": 50.0,
                            }
                        ],
                    },
                    {
                        "@id": "urn:b:neg-rain",
                        "@type": "WeatherRain",
                        "weatherRainValue": [-5.0],
                    },
                    {
                        "@id": "urn:b:cloud-over-8",
                        "@type": "IlluminationCloudiness",
                        "illuminationCloudinessValue": [9.0],
                    },
                    {
                        "@type": "IlluminationCloudiness",
                        "illuminationCloudinessRange": [
                            {
                                "@id": "urn:b:cloud-range-over-8",
                                "minValue": 0.0,
                                "maxValue": 9.0,
                            }
                        ],
                    },
                    {
                        "@type": "LaneSpecificationLaneCount",
                        "laneSpecificationLaneCountRange": [
                            {
                                "@id": "urn:b:zero-lane-range",
                                "minValue": 0,
                                "maxValue": 2,
                            }
                        ],
                    },
                    {
                        "@type": "LaneSpecificationLaneCount",
                        "laneSpecificationLaneCountRange": [
                            {
                                "@id": "urn:b:frac-lane-range",
                                "minValue": "1.5",
                                "maxValue": "2.7",
                            }
                        ],
                    },
                    {
                        "@id": "urn:b:sun-999",
                        "@type": "DaySunElevation",
                        "daySunElevationValue": [999.0],
                    },
                    {
                        "@id": "urn:b:temp-minus-500",
                        "@type": "WeatherAmbientAirTemperature",
                        "weatherAmbientAirTemperatureValue": [-500.0],
                    },
                    {
                        "@id": "urn:b:zero-lane-width",
                        "@type": "LaneSpecificationDimensions",
                        "laneSpecificationDimensionsValue": [0.0],
                    },
                    {
                        "@id": "urn:b:neg-accel",
                        "@type": "MotionAccelerate",
                        "motionAccelerateValue": [-2.0],
                    },
                    {
                        "@id": "urn:b:neg-decel",
                        "@type": "MotionDecelerate",
                        "motionDecelerateValue": [-3.0],
                    },
                ],
            },
        )
        bad_res = rdfs_strict_session.validate([bad_doc])
        assert not bad_res.conforms
        focused = {v.focus_node for v in bad_res.violations}
        for node_id in bad_ids:
            assert node_id in focused, f"Bounds violation missing for {node_id}"

    def test_owlrl_and_both_inference_modes_with_cycle_guard(
        self, tmp_path: Path
    ) -> None:
        ext_owlrl = validate_data(
            [V2_TEST_DATA / "valid" / "openlabel-v2_extensions_instance.json"],
            strict=False,
            inference_mode="owlrl",
            root_dir=ROOT_DIR,
        )
        assert ext_owlrl.conforms and ext_owlrl.return_code == ReturnCodes.SUCCESS

        owlrl_report = check_negative_fixtures(
            [
                V2_TEST_DATA / "invalid" / "fail03_mixed_types.json",
                V2_TEST_DATA / "invalid" / "fail08_value_on_wrong_tag_class.json",
            ],
            inference_mode="owlrl",
            root_dir=ROOT_DIR,
        )
        assert owlrl_report.ok, "\n".join(f.message for f in owlrl_report.failures)

        cycle_and_undef = _write_doc(
            tmp_path,
            "both_mode_batched.json",
            {
                "@context": [
                    f"{V2_BASE}/context",
                    {
                        "rdfs": "http://www.w3.org/2000/01/rdf-schema#",
                        "owl": "http://www.w3.org/2002/07/owl#",
                        "ex": "https://example.org/ext/",
                    },
                ],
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
                        "@id": "did:web:test.openlabel-v2.net:Scenario:both-batched",
                        "@type": "Scenario",
                        "hasTag": [
                            {"@type": ["MotionAccelerate", "WeatherRain"]},
                            {"@type": V2_BASE},
                            {"@type": "WeatherRain", f"{V2_BASE}/typoProp": 1},
                        ],
                    },
                ],
            },
        )
        both_res = validate_data(
            [cycle_and_undef],
            inference_mode="both",
            strict=False,
            root_dir=ROOT_DIR,
        )
        assert not both_res.conforms
        msgs = [v.message for v in both_res.violations]
        assert any("neither is a subclass" in m for m in msgs)
        assert any("is not a class" in m for m in msgs)
        assert any("is not a property" in m for m in msgs)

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

        merged_w3id_ttl = single_shapes.serialize(format="turtle")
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
