#!/usr/bin/env python3
"""Tests for the OpenLABEL scenario-tagging schemas."""

import json
import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import NamedTuple

import jsonschema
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
from omb.core.constants import ASAM_SUBMODULE_HINT

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
ARTIFACTS = ROOT_DIR / "artifacts" / "openlabel"
ARTIFACTS_CATALOG = ROOT_DIR / "artifacts" / "catalog-v001.xml"
SHIPPED_SCHEMA = ARTIFACTS / "openlabel.schema.json"
SHIPPED_OWL = ARTIFACTS / "openlabel.owl.ttl"
SHIPPED_SHACL = ARTIFACTS / "openlabel.shacl.ttl"
VOCABULARY_SHACL = ARTIFACTS / "openlabel-vocabulary.shacl.ttl"
TEST_DATA_DIR = ROOT_DIR / "tests" / "data" / "openlabel"
MODEL_DIR = ROOT_DIR / "linkml" / "openlabel"
SEMANTIC_MODEL = MODEL_DIR / "openlabel.yaml"
PROOF_SEEDS = sorted((MODEL_DIR / "proof_seeds").glob("*.json"))
ASAM_OPENLABEL = (
    ROOT_DIR / "submodules" / "asam-openx-standards" / "standards" / "asam-openlabel"
)
ASAM_SCHEMA = ASAM_OPENLABEL / "schema" / "openlabel_json_schema.json"
ASAM_ONTOLOGY_TTL = (
    ASAM_OPENLABEL / "ontologies" / "openlabel_ontology_scenario_tags.ttl"
)


def _require_pinned_sources(path: Path, what: str) -> Path:
    if path.exists():
        return path
    if os.environ.get("OMB_REQUIRE_PINNED_SOURCES"):
        raise AssertionError(
            f"{what} is missing while OMB_REQUIRE_PINNED_SOURCES is set. "
            f"{ASAM_SUBMODULE_HINT}"
        )
    pytest.skip(f"{what} not checked out. {ASAM_SUBMODULE_HINT}")


def _local(term: rdflib.term.Node) -> str:
    return str(term).rsplit("/", 1)[-1]


ASAM_NS = "https://openlabel.asam.net/V1-0-0/ontologies/"
# ASAM types its properties as rdfs:Property, a term RDFS does not define (the
# standard one is rdf:Property), so it has to be named explicitly.
ASAM_PROPERTY = URIRef(str(RDFS) + "Property")


class ValueAlternative(NamedTuple):
    datatype_or_class: URIRef
    minimum: int | None = None


ASAM_DATATYPE_RANGES = {
    XSD.decimal: ValueAlternative(XSD.decimal),
    XSD.positiveInteger: ValueAlternative(XSD.positiveInteger, 1),
    XSD.nonNegativeInteger: ValueAlternative(XSD.nonNegativeInteger, 0),
    XSD.dateTime: ValueAlternative(XSD.dateTime),
    RDFS.Literal: ValueAlternative(XSD.string),
}
NUMERIC_RANGES = {XSD.decimal, XSD.positiveInteger, XSD.nonNegativeInteger}


def _value_alternatives(
    shapes: rdflib.Graph, node_shape: URIRef, path: URIRef
) -> set[ValueAlternative]:
    [prop] = [
        p
        for p in shapes.objects(node_shape, SH.property)
        if shapes.value(p, SH.path) == path
    ]
    alternatives = shapes.value(prop, SH["or"])
    branches = Collection(shapes, alternatives) if alternatives else [prop]
    found = set()
    for branch in branches:
        kind = shapes.value(branch, SH.datatype) or shapes.value(branch, SH["class"])
        low = shapes.value(branch, SH.minInclusive)
        found.add(ValueAlternative(kind, None if low is None else low.toPython()))
    return found


@pytest.fixture(scope="module")
def shipped_schema() -> dict:
    return json.loads(SHIPPED_SCHEMA.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def asam_schema() -> dict:
    path = _require_pinned_sources(
        ASAM_SCHEMA, "the pinned ASAM OpenLABEL v1.0.0 JSON Schema"
    )
    return json.loads(path.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def asam_ontology() -> rdflib.Graph:
    path = _require_pinned_sources(
        ASAM_ONTOLOGY_TTL, "the pinned ASAM OpenLABEL tagging ontology"
    )
    return rdflib.Graph().parse(path)


@pytest.fixture(scope="module")
def shipped_owl() -> rdflib.Graph:
    return rdflib.Graph().parse(SHIPPED_OWL)


@pytest.fixture(scope="module")
def shipped_shacl() -> rdflib.Graph:
    return rdflib.Graph().parse(SHIPPED_SHACL)


@pytest.fixture(scope="module")
def published_term(shipped_owl: rdflib.Graph) -> dict[URIRef, URIRef]:
    pairs = [
        (asam, ours)
        for ours, asam in shipped_owl.subject_objects(SKOS.exactMatch)
        if str(asam).startswith(ASAM_NS)
    ]
    mapping = dict(pairs)
    assert len(mapping) == len(pairs), "two published terms map to one ASAM term"
    return mapping


VALID_MINIMAL = {
    "openlabel": {
        "metadata": {"schema_version": "1.0.0"},
        "ontologies": {
            "0": {
                "uri": "https://openlabel.asam.net/V1-0-0/ontologies/openlabel_ontology_scenario_tags.ttl"
            }
        },
        "tags": {
            "0": {"type": "RoadTypeMinor", "ontology_uid": "0"},
            "1": {"type": "HorizontalStraights", "ontology_uid": "0"},
        },
    }
}

VALID_NUMERIC = {
    "openlabel": {
        "metadata": {"schema_version": "1.0.0"},
        "ontologies": {
            "0": {"uri": "https://openlabel.asam.net/V1-0-0/ontologies/openlabel.ttl"}
        },
        "tags": {
            "0": {
                "type": "WeatherRain",
                "ontology_uid": "0",
                "tag_data": {"num": [{"type": "value", "val": 3.1}]},
            }
        },
    }
}

SHARED_INVALID = {
    "missing_metadata": {
        "openlabel": {"tags": {"0": {"type": "WeatherRain", "ontology_uid": "0"}}}
    },
    "missing_tag_type": {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0"},
            "tags": {"0": {"ontology_uid": "0"}},
        }
    },
    "num_val_wrong_type": {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0"},
            "tags": {
                "0": {
                    "type": "WeatherRain",
                    "ontology_uid": "0",
                    "tag_data": {"num": [{"val": "not_a_number"}]},
                }
            },
        }
    },
    "wrong_boundary_mode": {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0"},
            "ontologies": {"0": {"uri": "https://x/o", "boundary_mode": "not_a_mode"}},
            "tags": {"0": {"type": "WeatherRain", "ontology_uid": "0"}},
        }
    },
    "missing_ontology_uid": {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0"},
            "tags": {"0": {"type": "WeatherRain"}},
        }
    },
    "boundary_list_without_boundary_mode": {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0"},
            "ontologies": {
                "0": {"uri": "https://x/o", "boundary_list": ["WeatherRain"]}
            },
            "tags": {"0": {"type": "WeatherRain", "ontology_uid": "0"}},
        }
    },
}

LINKML_STRICTER = {
    "extra_field_on_ontology_entry": {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0"},
            "ontologies": {"0": {"uri": "https://x/o", "extra_field": 1}},
            "tags": {"0": {"type": "WeatherRain", "ontology_uid": "0"}},
        }
    },
    "non_uid_resource_uid_key": {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0"},
            "tags": {
                "0": {
                    "type": "WeatherRain",
                    "ontology_uid": "0",
                    "resource_uid": {"not_a_uid": "ego"},
                }
            },
        }
    },
}


class TestPublishedSchema:
    def test_boundary_mode_enum(self, shipped_schema: dict) -> None:
        defs = shipped_schema["$defs"]
        ref = defs["OntologyEntry"]["properties"]["boundary_mode"]["$ref"]
        assert set(defs[ref.split("/")[-1]]["enum"]) == {"include", "exclude"}


class TestSchemaValidation:
    def test_valid_minimal(self, shipped_schema: dict) -> None:
        jsonschema.validate(VALID_MINIMAL, shipped_schema)

    def test_valid_numeric_tag_data(self, shipped_schema: dict) -> None:
        jsonschema.validate(VALID_NUMERIC, shipped_schema)

    @pytest.mark.parametrize("name", sorted(SHARED_INVALID | LINKML_STRICTER))
    def test_invalid_rejected(self, shipped_schema: dict, name: str) -> None:
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(
                (SHARED_INVALID | LINKML_STRICTER)[name], shipped_schema
            )


class TestOntologyFaithfulness:
    def test_classes_are_asams(
        self,
        asam_ontology: rdflib.Graph,
        shipped_owl: rdflib.Graph,
        published_term: dict,
    ) -> None:
        asam = set(asam_ontology.subjects(RDF.type, RDFS.Class))
        ours = {
            c
            for c in shipped_owl.subjects(RDF.type, OWL.Class)
            if isinstance(c, URIRef)
        }
        missing = sorted(_local(a) for a in asam if published_term.get(a) not in ours)
        renamed = sorted(
            _local(a)
            for a in asam
            if a in published_term and _local(published_term[a]) != _local(a)
        )
        added = sorted(_local(c) for c in ours - {published_term.get(a) for a in asam})
        assert (missing, renamed, added) == ([], [], ["QuantitativeValue"])

    def test_class_tree_is_asams(
        self,
        asam_ontology: rdflib.Graph,
        shipped_owl: rdflib.Graph,
        published_term: dict,
    ) -> None:
        wrong = {}
        for asam_class in asam_ontology.subjects(RDF.type, RDFS.Class):
            # ASAM's roots, Scenario and Tag, are subclasses of rdfs:Class itself.
            expected = {
                published_term[p]
                for p in asam_ontology.objects(asam_class, RDFS.subClassOf)
                if str(p).startswith(ASAM_NS)
            }
            actual = {
                p
                for p in shipped_owl.objects(
                    published_term[asam_class], RDFS.subClassOf
                )
                if isinstance(p, URIRef)
            }
            if actual != expected:
                wrong[_local(asam_class)] = (
                    sorted(map(_local, expected)),
                    sorted(map(_local, actual)),
                )
        assert not wrong, f"class: (ASAM parents, published parents) {wrong}"

    def test_properties_are_asams(
        self,
        asam_ontology: rdflib.Graph,
        shipped_owl: rdflib.Graph,
        published_term: dict,
    ) -> None:
        asam = set(asam_ontology.subjects(RDF.type, ASAM_PROPERTY))
        ours = set(shipped_owl.subjects(RDF.type, OWL.ObjectProperty)) | set(
            shipped_owl.subjects(RDF.type, OWL.DatatypeProperty)
        )
        missing = sorted(_local(a) for a in asam if published_term.get(a) not in ours)
        renamed = sorted(
            _local(a)
            for a in asam
            if a in published_term and _local(published_term[a]) != _local(a)
        )
        added = sorted(_local(p) for p in ours - {published_term.get(a) for a in asam})
        wrong_domain = sorted(
            _local(a)
            for a in asam
            if a in published_term
            and set(shipped_owl.objects(published_term[a], RDFS.domain))
            != {published_term[asam_ontology.value(a, RDFS.domain)]}
        )
        numeric_asam = [
            a for a in asam if asam_ontology.value(a, RDFS.range) in NUMERIC_RANGES
        ]
        assert all(_local(a).endswith("Value") for a in numeric_asam)
        expected_range_names = {
            f"{_local(a)[: -len('Value')]}Range" for a in numeric_asam
        }
        assert (missing, renamed, added, wrong_domain) == (
            [],
            [],
            sorted({"minValue", "maxValue"} | expected_range_names),
            [],
        )

        [interval] = [
            c
            for c in shipped_owl.subjects(RDF.type, OWL.Class)
            if _local(c) == "QuantitativeValue"
        ]
        by_local = {_local(p): p for p in ours}
        wrong_range_props = {}
        for a in numeric_asam:
            range_name = f"{_local(a)[: -len('Value')]}Range"
            range_prop = by_local[range_name]
            expected_domain = {published_term[asam_ontology.value(a, RDFS.domain)]}
            actual_domain = set(shipped_owl.objects(range_prop, RDFS.domain))
            actual_range = set(shipped_owl.objects(range_prop, RDFS.range))
            if actual_domain != expected_domain or actual_range != {interval}:
                wrong_range_props[range_name] = (
                    (sorted(map(_local, expected_domain)), ["QuantitativeValue"]),
                    (
                        sorted(map(_local, actual_domain)),
                        sorted(map(_local, actual_range)),
                    ),
                )
        assert not wrong_range_props, (
            "range property: ((expected domain, range), (actual domain, range)) "
            f"{wrong_range_props}"
        )

    def test_property_ranges_follow_asam(
        self,
        asam_ontology: rdflib.Graph,
        shipped_owl: rdflib.Graph,
        shipped_shacl: rdflib.Graph,
        published_term: dict,
    ) -> None:
        [interval] = [
            c
            for c in shipped_owl.subjects(RDF.type, OWL.Class)
            if _local(c) == "QuantitativeValue"
        ]
        ours = set(shipped_owl.subjects(RDF.type, OWL.ObjectProperty)) | set(
            shipped_owl.subjects(RDF.type, OWL.DatatypeProperty)
        )
        by_local = {_local(p): p for p in ours}
        wrong = {}
        for prop in asam_ontology.subjects(RDF.type, ASAM_PROPERTY):
            asam_range = asam_ontology.value(prop, RDFS.range)
            if asam_range in ASAM_DATATYPE_RANGES:
                expected = {ASAM_DATATYPE_RANGES[asam_range]}
            else:
                expected = {ValueAlternative(published_term[asam_range])}
            domain = published_term[asam_ontology.value(prop, RDFS.domain)]
            [prop_shape] = [
                p
                for p in shipped_shacl.objects(domain, SH.property)
                if shipped_shacl.value(p, SH.path) == published_term[prop]
            ]
            assert shipped_shacl.value(prop_shape, SH["or"]) is None, (
                f"{_local(prop)} unexpectedly uses sh:or"
            )
            actual = _value_alternatives(shipped_shacl, domain, published_term[prop])
            if actual != expected:
                wrong[_local(prop)] = (expected, actual)
            if asam_range in NUMERIC_RANGES:
                range_name = f"{_local(prop)[: -len('Value')]}Range"
                range_actual = _value_alternatives(
                    shipped_shacl, domain, by_local[range_name]
                )
                if range_actual != {ValueAlternative(interval)}:
                    wrong[range_name] = ({ValueAlternative(interval)}, range_actual)
        assert not wrong, f"property: (expected, published) {wrong}"

    def test_no_self_exact_match(self, shipped_owl: rdflib.Graph) -> None:
        self_matches = [
            s for s, o in shipped_owl.subject_objects(SKOS.exactMatch) if s == o
        ]
        assert self_matches == []

    def test_generated_shacl_is_open_and_without_xone(
        self, shipped_shacl: rdflib.Graph
    ) -> None:
        closed_shapes = list(shipped_shacl.subjects(SH.closed, Literal(True)))
        xone_nodes = list(shipped_shacl.subjects(SH.xone, None))
        assert closed_shapes == []
        assert xone_nodes == []

    def test_vocabulary_shacl_registered_and_enforced(self) -> None:
        assert VOCABULARY_SHACL.is_file()
        root = ET.parse(ARTIFACTS_CATALOG).getroot()
        ns = {"c": "urn:oasis:names:tc:entity:xmlns:xml:catalog"}
        catalog_entries = {
            elem.attrib["name"]: elem.attrib["uri"]
            for elem in root.findall("c:uri", ns)
        }
        base = "https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha"
        assert catalog_entries.get(f"{base}/shapes") == (
            "openlabel/openlabel.shacl.ttl"
        )
        assert catalog_entries.get(f"{base}/shapes/vocabulary") == (
            "openlabel/openlabel-vocabulary.shacl.ttl"
        )

        valid_dir = TEST_DATA_DIR / "valid"
        invalid_dir = TEST_DATA_DIR / "invalid"

        ext_rdfs = validate_data(
            [valid_dir / "openlabel_extensions_instance.json"],
            strict=False,
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert ext_rdfs.conforms and ext_rdfs.return_code == ReturnCodes.SUCCESS

        bounds_rdfs = validate_data(
            [valid_dir / "openlabel_bounds_instance.json"],
            strict=True,
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert bounds_rdfs.conforms and bounds_rdfs.return_code == ReturnCodes.SUCCESS

        ext_owlrl = validate_data(
            [valid_dir / "openlabel_extensions_instance.json"],
            strict=False,
            inference_mode="owlrl",
            root_dir=ROOT_DIR,
        )
        assert ext_owlrl.conforms and ext_owlrl.return_code == ReturnCodes.SUCCESS

        invalid_paths = [
            invalid_dir / name
            for name in (
                "fail14_typo_type.json",
                "fail15_orphan_typo.json",
                "fail16_negative_volume.json",
                "fail17_range_on_wrong_tag.json",
                "fail18_typo_property.json",
            )
        ]
        rdfs_report = check_negative_fixtures(
            invalid_paths, inference_mode="rdfs", root_dir=ROOT_DIR
        )
        assert rdfs_report.ok, "\n".join(f.message for f in rdfs_report.failures)

        owlrl_report = check_negative_fixtures(
            [invalid_dir / "fail17_range_on_wrong_tag.json"],
            inference_mode="owlrl",
            root_dir=ROOT_DIR,
        )
        assert owlrl_report.ok, "\n".join(f.message for f in owlrl_report.failures)

    def test_per_resource_rdfs_validates_vocabulary_constraints(
        self, tmp_path: Path
    ) -> None:
        valid_dir = TEST_DATA_DIR / "valid"
        strict_files = [
            valid_dir / "openlabel_bounds_instance.json",
            valid_dir / "openlabel_comprehensive_instance.json",
            valid_dir / "openlabel_instance.json",
        ]
        strict_res = validate_data(
            strict_files,
            strict=True,
            inference_mode="rdfs",
            per_resource=True,
            root_dir=ROOT_DIR,
        )
        assert strict_res.conforms and strict_res.return_code == ReturnCodes.SUCCESS

        ext_res = validate_data(
            [valid_dir / "openlabel_extensions_instance.json"],
            strict=False,
            inference_mode="rdfs",
            per_resource=True,
            root_dir=ROOT_DIR,
        )
        assert ext_res.conforms and ext_res.return_code == ReturnCodes.SUCCESS

        fail01_copy = tmp_path / "fail01_copy.json"
        fail01_copy.write_text(
            (
                TEST_DATA_DIR / "invalid" / "fail01_value_on_wrong_tag_class.json"
            ).read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        fail01_res = validate_data(
            [fail01_copy],
            strict=True,
            inference_mode="rdfs",
            per_resource=True,
            root_dir=ROOT_DIR,
        )
        assert not fail01_res.conforms
        assert len(fail01_res.violations) == 1
        msg = fail01_res.violations[0].message
        assert "HumanDriver" in msg and "MotionDrive" in msg
        assert "is not a property" not in msg and "is not a class" not in msg

    def test_artifacts_flag_preserves_vocabulary_shacl(self) -> None:
        invalid_dir = TEST_DATA_DIR / "invalid"
        report = check_negative_fixtures(
            [invalid_dir],
            artifacts=[ROOT_DIR / "artifacts"],
            inference_mode="rdfs",
            root_dir=ROOT_DIR,
        )
        assert len(report.outcomes) == 18
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_owlrl_c2_matches_minimal_expected_snapshots(self) -> None:
        invalid_dir = TEST_DATA_DIR / "invalid"
        c2_paths = [
            invalid_dir / name
            for name in (
                "fail01_value_on_wrong_tag_class.json",
                "fail07_admin_property_on_tag.json",
                "fail10_traffic_agent_not_a_road_user.json",
                "fail17_range_on_wrong_tag.json",
            )
        ]
        report = check_negative_fixtures(
            c2_paths, inference_mode="owlrl", root_dir=ROOT_DIR
        )
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_both_inference_mode_enforces_undeclared_class_checks(self) -> None:
        invalid_dir = TEST_DATA_DIR / "invalid"
        typo_paths = [
            invalid_dir / "fail14_typo_type.json",
            invalid_dir / "fail15_orphan_typo.json",
        ]
        report = check_negative_fixtures(
            typo_paths, inference_mode="both", root_dir=ROOT_DIR
        )
        assert report.ok, "\n".join(f.message for f in report.failures)

    def test_vocabulary_shacl_double_load_does_not_duplicate_violations(
        self, shipped_owl: rdflib.Graph
    ) -> None:
        from pyshacl import validate as pyshacl_validate

        from omb.utils.context_resolver import build_context_url_map
        from omb.utils.graph_loader import load_jsonld_files
        from omb.utils.registry_resolver import RegistryResolver
        from omb.validators.shacl.inference import apply_rdfs_inference

        resolver = RegistryResolver(ROOT_DIR)
        context_url_map = build_context_url_map(resolver, ROOT_DIR)
        data, _ = load_jsonld_files(
            [TEST_DATA_DIR / "invalid" / "fail01_value_on_wrong_tag_class.json"],
            ROOT_DIR,
            context_url_map=context_url_map,
        )
        inferred, _ = apply_rdfs_inference(data, shipped_owl)

        single_shapes = rdflib.Graph()
        single_shapes.parse(SHIPPED_SHACL, format="turtle")
        single_shapes.parse(VOCABULARY_SHACL, format="turtle")

        merged_w3id_shapes = rdflib.Graph()
        merged_w3id_shapes.parse(SHIPPED_SHACL, format="turtle")
        merged_w3id_shapes.parse(VOCABULARY_SHACL, format="turtle")
        merged_w3id_ttl = merged_w3id_shapes.serialize(format="turtle")

        double_shapes = rdflib.Graph()
        double_shapes.parse(data=merged_w3id_ttl, format="turtle")
        double_shapes.parse(VOCABULARY_SHACL, format="turtle")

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
        base_iri = "https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha"
        ctx = f"{base_iri}/context"

        as_predicate = tmp_path / "bare_predicate.json"
        as_predicate.write_text(
            json.dumps(
                {
                    "@context": ctx,
                    "@id": "did:web:test.openlabel.net:Scenario:bare-pred",
                    "@type": "Scenario",
                    "hasTag": [{"@type": "WeatherRain", base_iri: "bad"}],
                }
            ),
            encoding="utf-8",
        )
        as_type = tmp_path / "bare_type.json"
        as_type.write_text(
            json.dumps(
                {
                    "@context": ctx,
                    "@id": "did:web:test.openlabel.net:Scenario:bare-type",
                    "@type": "Scenario",
                    "hasTag": [{"@type": base_iri}],
                }
            ),
            encoding="utf-8",
        )
        as_instance = tmp_path / "bare_instance.json"
        as_instance.write_text(
            json.dumps(
                {
                    "@context": ctx,
                    "@id": "did:web:test.openlabel.net:Scenario:bare-inst",
                    "@type": "Scenario",
                    "hasTag": [{"@id": base_iri}],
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


_SOURCE = r"(?:ISO 3450[1-4]:20\d\d|ASAM OpenLABEL V1\.0\.0)"
_LOCATOR = r"(?:Clauses? \d+(?:–\d+)?|Term \d+(?:\.\d+)*|\d+(?:\.\d+)*(?: [a-z]\))?(?: \d+\))?)"
_CITATION = rf"{_SOURCE}, {_LOCATOR}(?: \([^()]+\))?"
CITATION_COMMENT = re.compile(rf"{_CITATION}(?:; {_CITATION})*")
CITATION_IN_PROSE = re.compile(
    r"\b(?:ISO \d{5}|PAS ?1883|OpenLABEL V?\d|Clause \d|Annex [A-Z]\b|Table \d)"
    r"|\b\d+\.\d+\.\d+\b"
)


def _semantic_elements() -> list[tuple[str, dict]]:
    model = yaml.safe_load(SEMANTIC_MODEL.read_text(encoding="utf-8"))
    found = []
    for kind in ("classes", "slots", "enums"):
        for name, element in (model.get(kind) or {}).items():
            element = element or {}
            found.append((name, element))
            for value, meta in (element.get("permissible_values") or {}).items():
                found.append((f"{name}.{value}", meta or {}))
            for slot, usage in (element.get("slot_usage") or {}).items():
                found.append((f"{name}.{slot}", usage or {}))
    return found


class TestFieldUsage:
    def test_comments_hold_only_citations(self) -> None:
        wrong = [
            (name, comment)
            for name, element in _semantic_elements()
            for comment in element.get("comments") or []
            if not CITATION_COMMENT.fullmatch(comment)
        ]
        assert not wrong, (
            "A comment in openlabel.yaml is a citation of the clause that "
            "defines the element, e.g. 'ISO 34503:2023, 10.4 a)' or 'ASAM OpenLABEL "
            "V1.0.0, 8.2.1', with an optional ' (gloss)' and several joined by '; '. "
            f"Fix the locator or move the text to notes: {wrong}"
        )

    def test_descriptions_carry_no_citations(self) -> None:
        wrong = [
            (name, element["description"])
            for name, element in _semantic_elements()
            if CITATION_IN_PROSE.search(element.get("description") or "")
        ]
        assert not wrong, (
            "A description in openlabel.yaml defines the concept without "
            f"references. Move the citation to comments: {wrong}"
        )


class TestFunctionalEquivalence:
    SPEC_EXAMPLES = {
        "8.2.5_numeric_set": {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": {"uri": "https://openlabel.asam.net/o.ttl"}},
                "tags": {
                    "0": {
                        "type": "LaneSpecificationLaneCount",
                        "ontology_uid": "0",
                        "tag_data": {"vec": [{"type": "values", "val": [2, 3]}]},
                    }
                },
            }
        },
        "tag_data_string": {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": {"uri": "https://openlabel.asam.net/o.ttl"}},
                "tags": {
                    "0": {
                        "type": "WeatherRain",
                        "ontology_uid": "0",
                        "tag_data": "freeform",
                    }
                },
            }
        },
        "8.2.1_ontology_entry_string": {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/o.ttl"},
                "tags": {"0": {"type": "WeatherRain", "ontology_uid": "0"}},
            }
        },
    }

    @pytest.mark.parametrize("name", sorted(SPEC_EXAMPLES))
    def test_spec_example_valid_in_asam(self, asam_schema: dict, name: str) -> None:
        jsonschema.validate(self.SPEC_EXAMPLES[name], asam_schema)

    @pytest.mark.parametrize("name", sorted(SPEC_EXAMPLES))
    def test_spec_example_valid_in_linkml(
        self, shipped_schema: dict, name: str
    ) -> None:
        jsonschema.validate(self.SPEC_EXAMPLES[name], shipped_schema)

    @pytest.mark.parametrize("seed", PROOF_SEEDS, ids=lambda p: p.stem)
    def test_proof_seed_valid_in_asam(self, asam_schema: dict, seed: Path) -> None:
        jsonschema.validate(json.loads(seed.read_text(encoding="utf-8")), asam_schema)

    @pytest.mark.parametrize("seed", PROOF_SEEDS, ids=lambda p: p.stem)
    def test_proof_seed_valid_in_linkml(self, shipped_schema: dict, seed: Path) -> None:
        jsonschema.validate(
            json.loads(seed.read_text(encoding="utf-8")), shipped_schema
        )

    @pytest.mark.parametrize("name", sorted(SHARED_INVALID))
    def test_shared_invalid_rejected_by_both(
        self, asam_schema: dict, shipped_schema: dict, name: str
    ) -> None:
        data = SHARED_INVALID[name]
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(data, asam_schema)
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(data, shipped_schema)

    @pytest.mark.parametrize("name", sorted(LINKML_STRICTER))
    def test_linkml_stricter_than_asam(
        self, asam_schema: dict, shipped_schema: dict, name: str
    ) -> None:
        data = LINKML_STRICTER[name]
        jsonschema.validate(data, asam_schema)
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(data, shipped_schema)


PASSTHROUGH_SECTIONS = {
    "actions",
    "contexts",
    "coordinate_systems",
    "events",
    "frame_intervals",
    "frames",
    "objects",
    "relations",
    "streams",
}

VALIDATED_SECTIONS = {"metadata", "ontologies", "tags", "resources"}


def _refs_in(spec: dict) -> set:
    """Collect the $refs reachable from a property schema.

    gen-json-schema emits a slot as a direct ``$ref``, an ``items.$ref`` when it
    is multivalued, an inlined dict's ``additionalProperties``, or any of these
    wrapped in an ``anyOf`` with null. It null-wraps inlined-dict values even
    under ``--no-include-null``, and every optional slot without that flag.
    """
    found = set()
    for branch in [spec, *spec.get("anyOf", [])]:
        if "$ref" in branch:
            found.add(branch["$ref"])
        if "$ref" in branch.get("items", {}):
            found.add(branch["items"]["$ref"])
        addl = branch.get("additionalProperties")
        if isinstance(addl, dict):
            found |= _refs_in(addl)
    return found


PASSTHROUGH_MARKER = "#/$defs/Unchecked"


def _is_passthrough(subschema: dict) -> bool:
    return any(r.startswith(PASSTHROUGH_MARKER) for r in _refs_in(subschema))


def unvalidated_sections(document: dict, schema: dict) -> set:
    props = schema["$defs"]["OpenLabel"]["properties"]
    return {name for name in document["openlabel"] if _is_passthrough(props[name])}


class TestProfileScope:
    def test_all_thirteen_asam_properties_declared(
        self, shipped_schema: dict, asam_schema: dict
    ) -> None:
        ours = set(shipped_schema["$defs"]["OpenLabel"]["properties"])
        theirs = set(asam_schema["definitions"]["openlabel"]["properties"])
        assert ours == theirs, f"missing={theirs - ours} extra={ours - theirs}"

    def test_container_stays_closed(self, shipped_schema: dict) -> None:
        assert shipped_schema["$defs"]["OpenLabel"]["additionalProperties"] is False

    def test_passthrough_set_is_exactly_as_pinned(self, shipped_schema: dict) -> None:
        props = shipped_schema["$defs"]["OpenLabel"]["properties"]
        actual = {n for n, s in props.items() if _is_passthrough(s)}
        assert actual == PASSTHROUGH_SECTIONS
        assert set(props) == PASSTHROUGH_SECTIONS | VALIDATED_SECTIONS

    def test_validated_sections_are_not_passthrough(self, shipped_schema: dict) -> None:
        props = shipped_schema["$defs"]["OpenLabel"]["properties"]
        for name in VALIDATED_SECTIONS:
            assert not _is_passthrough(props[name]), f"{name} became passthrough"

    def test_unchecked_section_is_detectably_unconstrained(
        self, shipped_schema: dict
    ) -> None:
        any_value = shipped_schema["$defs"]["UncheckedSection"]
        assert any_value.get("additionalProperties") is True
        assert not any_value.get("properties")
        assert not any_value.get("required")

    def test_frame_intervals_accepts_an_array(self, shipped_schema: dict) -> None:
        doc = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "frame_intervals": [{"frame_start": 0, "frame_end": 9}],
            }
        }
        jsonschema.validate(doc, shipped_schema)

    def test_mixed_tagging_and_labelling_accepted(
        self, shipped_schema: dict, asam_schema: dict
    ) -> None:
        doc = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "tags": {"0": {"type": "WeatherRain", "ontology_uid": "0"}},
                "objects": {"0": {"name": "car1", "type": "car"}},
            }
        }
        jsonschema.validate(doc, asam_schema)
        jsonschema.validate(doc, shipped_schema)

    def test_unvalidated_sections_are_reported(self, shipped_schema: dict) -> None:
        doc = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "tags": {"0": {"type": "WeatherRain", "ontology_uid": "0"}},
                "objects": {"0": {"name": "car1", "type": "car"}},
                "frames": {},
            }
        }
        jsonschema.validate(doc, shipped_schema)
        assert unvalidated_sections(doc, shipped_schema) == {"objects", "frames"}

    def test_pure_tagging_file_reports_nothing_skipped(
        self, shipped_schema: dict
    ) -> None:
        assert unvalidated_sections(VALID_MINIMAL, shipped_schema) == set()

    def test_resources_entries_are_strings(
        self, shipped_schema: dict, asam_schema: dict
    ) -> None:
        doc = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "resources": {"0": "../scenario.xosc"},
                "tags": {
                    "0": {
                        "type": "WeatherRain",
                        "ontology_uid": "0",
                        "resource_uid": {"0": "ego"},
                    }
                },
            }
        }
        jsonschema.validate(doc, asam_schema)
        jsonschema.validate(doc, shipped_schema)
        assert unvalidated_sections(doc, shipped_schema) == set()
