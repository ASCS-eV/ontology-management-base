#!/usr/bin/env python3
"""End-to-end tests for W3C RML-Core OpenLABEL lifting and W3C SPARQL 1.1 SKOS migration.

Tests verify observable standards conformance and validation behavior:
1. Normative W3C RML-Core SHACL conformance of mappings/openlabel/openlabel-v1-lifting.rml.ttl
2. Generic W3C RML-Core executor semantics (templates, percent-encoding, joins, datatypes, blanks)
3. Exact RDF isomorphism with ASAM OpenLABEL V1.0.0 section 8.8.4 normative Turtle
4. End-to-end lifting + SHACL validation of all ASAM OpenLABEL Chapter 8 proof seeds
5. Compact JSON-LD round-trip (omits @type: QuantitativeValue, strings for decimals)
6. Negative raw ASAM OpenLABEL JSON cases caught by RDF/SHACL (typos, bad datatypes, bounds)
7. Generic W3C SPARQL 1.1 + SKOS migration (exact/close/broad/narrow/ambiguous/unmapped, zero TBox leak)
8. Public API (validate_graph, ValidationSession.validate_graph) and CLI (onto-lift, onto-validate --lift)
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pytest
from pyshacl import validate as pyshacl_validate
from rdflib import Graph, Literal, URIRef
from rdflib.compare import isomorphic
from rdflib.namespace import OWL, RDF, RDFS, SKOS, XSD

from omb.api import (
    ReturnCodes,
    ValidationSession,
    lift_openlabel,
    migrate_graph,
    validate_data,
    validate_graph,
)
from omb.utils.context_resolver import build_context_url_map
from omb.utils.graph_loader import load_jsonld_files
from omb.utils.openlabel_lifter import (
    ASAM_OPENLABEL_V1_NS,
    OMB_OPENLABEL_V1_1_NS,
    is_asam_openlabel_json,
    main as onto_lift_main,
)
from omb.utils.registry_resolver import RegistryResolver
from omb.utils.rml_executor import execute_rml
from omb.validators.validation_suite import main as onto_validate_main

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
RML_MAPPING = ROOT_DIR / "mappings" / "openlabel" / "openlabel-v1-lifting.rml.ttl"
RML_CORE_SHAPES = ROOT_DIR / "tests" / "fixtures" / "w3c-rml" / "rml-core-shapes.ttl"
RML_PROVENANCE = ROOT_DIR / "tests" / "fixtures" / "w3c-rml" / "PROVENANCE.txt"
PROOF_SEEDS = ROOT_DIR / "linkml" / "openlabel" / "proof_seeds"
V1_1_OWL = ROOT_DIR / "artifacts" / "openlabel" / "openlabel.owl.ttl"


@pytest.fixture(scope="module")
def strict_session() -> ValidationSession:
    return ValidationSession(inference_mode="rdfs", strict=True, root_dir=ROOT_DIR)


@pytest.fixture(scope="module")
def relaxed_session() -> ValidationSession:
    return ValidationSession(inference_mode="rdfs", strict=False, root_dir=ROOT_DIR)


class TestW3CRmlConformance:
    def test_openlabel_rml_mapping_conforms_to_w3c_rml_core_shacl_shapes(self) -> None:
        raw_shapes = RML_CORE_SHAPES.read_bytes()
        recorded = dict(
            line.split(": ", 1)
            for line in RML_PROVENANCE.read_text(encoding="utf-8").splitlines()
            if ": " in line
        )
        assert hashlib.sha256(raw_shapes).hexdigest() == recorded["SHA-256"]

        mapping_text = RML_MAPPING.read_text(encoding="utf-8")
        assert "# SPECIFICATION REFERENCES" in mapping_text
        assert "# DESIGN DECISIONS" in mapping_text

        mapping_g = Graph().parse(str(RML_MAPPING), format="turtle")
        shapes_g = Graph().parse(str(RML_CORE_SHAPES), format="turtle")
        conforms, _, report_text = pyshacl_validate(
            mapping_g, shacl_graph=shapes_g, inference="rdfs", advanced=True
        )
        assert conforms, f"W3C RML-Core SHACL validation failed:\n{report_text}"

    def test_rml_executor_templates_percent_encoding_language_and_joins(self) -> None:
        mapping_ttl = """
        @prefix rml: <http://w3id.org/rml/> .
        @prefix sd:  <https://w3id.org/okn/o/sd#> .
        @prefix ex:  <https://example.org/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

        <#Person> a rml:TriplesMap ;
            rml:logicalSource [
                rml:source [ a sd:DatasetSpecification ; sd:name "people" ] ;
                rml:referenceFormulation rml:DataFrame
            ] ;
            rml:subjectMap [
                rml:template "https://example.org/person/{slug}" ;
                rml:class ex:Person
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:label ;
                rml:objectMap [
                    rml:reference "name" ;
                    rml:languageMap [ rml:reference "lang" ]
                ]
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:worksAt ;
                rml:objectMap [
                    rml:parentTriplesMap <#Org> ;
                    rml:joinCondition [ rml:child "org_id" ; rml:parent "id" ]
                ]
            ] .

        <#Org> a rml:TriplesMap ;
            rml:logicalSource [
                rml:source [ a sd:DatasetSpecification ; sd:name "orgs" ] ;
                rml:referenceFormulation rml:DataFrame
            ] ;
            rml:subjectMap [
                rml:template "https://example.org/org/{id}" ;
                rml:class ex:Org
            ] .
        """
        g = execute_rml(
            Graph().parse(data=mapping_ttl, format="turtle"),
            {
                "people": [
                    {
                        "slug": "ada lovelace",
                        "name": "Ada",
                        "lang": "en",
                        "org_id": "1",
                    },
                    {"slug": "skip", "name": None, "lang": "en", "org_id": "999"},
                ],
                "orgs": [{"id": "1"}],
            },
        )
        ada = URIRef("https://example.org/person/ada%20lovelace")
        org1 = URIRef("https://example.org/org/1")
        assert (ada, RDF.type, URIRef("https://example.org/Person")) in g
        assert (
            ada,
            URIRef("https://example.org/label"),
            Literal("Ada", lang="en"),
        ) in g
        assert (ada, URIRef("https://example.org/worksAt"), org1) in g
        assert (
            URIRef("https://example.org/person/skip"),
            URIRef("https://example.org/label"),
            None,
        ) not in g
        assert (
            URIRef("https://example.org/person/skip"),
            URIRef("https://example.org/worksAt"),
            None,
        ) not in g

    def test_rml_executor_rejects_unknown_engine_and_empty_mapping(self) -> None:
        with pytest.raises(ValueError, match="Unsupported RML engine"):
            execute_rml(RML_MAPPING, {}, engine="unknown")
        with pytest.raises(ValueError, match="no rml:TriplesMap"):
            execute_rml(Graph(), {})

    def test_rml_executor_spec_semantics_template_literals_uri_joins_implicit_tm_and_bnodes(
        self,
    ) -> None:
        mapping_ttl = """
        @prefix rml: <http://w3id.org/rml/> .
        @prefix sd:  <https://w3id.org/okn/o/sd#> .
        @prefix ex:  <https://example.org/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .

        <#Items>
            rml:logicalSource [
                rml:source [ a sd:DatasetSpecification ; sd:name "items" ] ;
                rml:referenceFormulation rml:DataFrame
            ] ;
            rml:subjectMap [ rml:template "https://example.org/item/{id}" ] ;
            rml:predicateObjectMap [
                rml:predicate ex:fullName ;
                rml:objectMap [ rml:template "{first} {last}" ; rml:language "en" ]
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:code ;
                rml:objectMap [ rml:template "ID-{id}" ; rml:datatype xsd:string ]
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:uriTerm ;
                rml:objectMap [ rml:template "https://example.org/u/{first}" ; rml:termType rml:URI ]
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:emptyNote ;
                rml:objectMap [ rml:reference "note" ]
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:noneJoin ;
                rml:objectMap [
                    rml:parentTriplesMap <#Parents> ;
                    rml:joinCondition [ rml:child "fk" ; rml:parent "pk" ]
                ]
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:childMapJoin ;
                rml:objectMap [
                    rml:parentTriplesMap <#Orgs> ;
                    rml:joinCondition [
                        rml:childMap [ rml:reference "org_id" ] ;
                        rml:parentMap [ rml:reference "id" ]
                    ]
                ]
            ] ;
            rml:predicateObjectMap [
                rml:predicate ex:sameSourceNoJoin ;
                rml:objectMap [ rml:parentTriplesMap <#Details> ]
            ] .

        <#Parents> a rml:TriplesMap ;
            rml:logicalSource [ rml:source [ a sd:DatasetSpecification ; sd:name "parents" ] ; rml:referenceFormulation rml:DataFrame ] ;
            rml:subjectMap [ rml:template "https://example.org/parent/{id}" ] .
        <#Orgs> a rml:TriplesMap ;
            rml:logicalSource [ rml:source [ a sd:DatasetSpecification ; sd:name "orgs" ] ; rml:referenceFormulation rml:DataFrame ] ;
            rml:subjectMap [ rml:template "https://example.org/org/{id}" ] .
        <#Details> a rml:TriplesMap ;
            rml:logicalSource [ rml:source [ a sd:DatasetSpecification ; sd:name "items" ] ; rml:referenceFormulation rml:DataFrame ] ;
            rml:subjectMap [ rml:template "https://example.org/detail/{id}" ] .
        <#Bnodes> a rml:TriplesMap ;
            rml:logicalSource [ rml:source [ a sd:DatasetSpecification ; sd:name "bn" ] ; rml:referenceFormulation rml:DataFrame ] ;
            rml:subjectMap [ rml:reference "k" ; rml:termType rml:BlankNode ] ;
            rml:predicateObjectMap [ rml:predicate ex:raw ; rml:objectMap [ rml:reference "k" ] ] .
        """
        mg = Graph().parse(data=mapping_ttl, format="turtle")
        shapes_g = Graph().parse(str(RML_CORE_SHAPES), format="turtle")
        conforms, _, report = pyshacl_validate(
            mg, shacl_graph=shapes_g, inference="rdfs", advanced=True
        )
        assert conforms, report

        out = execute_rml(
            mg,
            {
                "items": [
                    {
                        "id": "1",
                        "first": "Ada L",
                        "last": "Lovelace",
                        "note": "",
                        "fk": "None",
                        "org_id": "o1",
                    },
                    {
                        "id": "2",
                        "first": "Alan",
                        "last": "Turing",
                        "note": None,
                        "fk": "other",
                        "org_id": "o2",
                    },
                ],
                "parents": [{"id": "p1", "pk": None}],
                "orgs": [{"id": "o1"}],
                "bn": [{"k": "a.b"}, {"k": "a_2eb"}, {"k": "a_2e_b"}],
            },
        )
        i1 = URIRef("https://example.org/item/1")
        i2 = URIRef("https://example.org/item/2")
        assert (
            i1,
            URIRef("https://example.org/fullName"),
            Literal("Ada L Lovelace", lang="en"),
        ) in out
        assert (
            i1,
            URIRef("https://example.org/code"),
            Literal("ID-1", datatype=XSD.string),
        ) in out
        assert (
            i1,
            URIRef("https://example.org/uriTerm"),
            URIRef("https://example.org/u/Ada%20L"),
        ) in out
        assert (
            i1,
            URIRef("https://example.org/emptyNote"),
            Literal("", datatype=XSD.string),
        ) in out
        assert not list(out.objects(i2, URIRef("https://example.org/emptyNote")))
        assert not list(out.objects(i1, URIRef("https://example.org/noneJoin")))
        assert (
            i1,
            URIRef("https://example.org/childMapJoin"),
            URIRef("https://example.org/org/o1"),
        ) in out
        assert set(out.objects(i1, URIRef("https://example.org/sameSourceNoJoin"))) == {
            URIRef("https://example.org/detail/1")
        }
        assert set(out.objects(i2, URIRef("https://example.org/sameSourceNoJoin"))) == {
            URIRef("https://example.org/detail/2")
        }
        assert len(set(out.subjects(URIRef("https://example.org/raw"), None))) == 3


class TestAsamOpenlabelLiftingAndValidation:
    def test_asam_section_8_8_4_exact_rdf_isomorphism(self) -> None:
        """Lifting the normative ASAM OpenLABEL V1.0.0 section 8.8.4 JSON example
        must yield an RDF graph isomorphic to the section 8.8.4 normative Turtle."""
        normative_turtle = """
        @prefix asam: <https://openlabel.asam.net/V1-0-0/ontologies/> .
        @prefix xsd:  <http://www.w3.org/2001/XMLSchema#> .
        @prefix data: <https://example.org/data/> .

        data:scenario123 a asam:Scenario ;
            asam:scenarioName "Scenario 123"^^xsd:string ;
            asam:hasTag [ a asam:RoundaboutNormal ] ;
            asam:hasTag [ a asam:WeatherRain ; asam:weatherRainValue "1.2"^^xsd:decimal ] .
        """
        expected = Graph().parse(data=normative_turtle, format="turtle")

        asam_8_8_4_json = {
            "openlabel": {
                "metadata": {
                    "schema_version": "1.0.0",
                    "tagged_file": "../resources/scenarios/scenario123.osc",
                },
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
                        "tag_data": {
                            "text": [{"type": "value", "val": "Scenario 123"}]
                        },
                    },
                },
            }
        }
        assert is_asam_openlabel_json(asam_8_8_4_json)
        lifted = lift_openlabel(
            asam_8_8_4_json,
            target_domain=None,
            scenario_iri="https://example.org/data/scenario123",
            root_dir=ROOT_DIR,
        )
        assert isomorphic(lifted.graph, expected)

    @pytest.mark.parametrize(
        "seed_name",
        [
            "8.1.1_tagging_with_labelling.json",
            "8.2.4_rainfall_value.json",
            "8.2.5_numeric_range.json",
            "8.6_minimal.json",
            "8.7.2_num_custom_properties.json",
            "8.8.1_full_scenario.json",
        ],
    )
    def test_normative_proof_seeds_lift_and_conform_strictly_to_v1_1_shacl(
        self, seed_name: str, strict_session: ValidationSession, tmp_path: Path
    ) -> None:
        lifted = lift_openlabel(
            PROOF_SEEDS / seed_name, target_domain="openlabel", root_dir=ROOT_DIR
        )
        res = strict_session.validate_graph(lifted.graph, label=seed_name)
        assert res.conforms and res.return_code == ReturnCodes.SUCCESS, res.report_text

        # Compact JSON-LD round-trip: omits @type: QuantitativeValue and conforms via validate_data
        compact = lifted.to_compact_jsonld()
        serialized = json.dumps(compact, indent=3)
        assert '"QuantitativeValue"' not in serialized
        out_path = tmp_path / seed_name
        out_path.write_text(serialized + "\n", encoding="utf-8")
        rt_res = strict_session.validate([out_path])
        assert rt_res.conforms and rt_res.return_code == ReturnCodes.SUCCESS, (
            rt_res.report_text
        )

    def test_extension_proof_seeds_preserve_external_namespace_and_conform_relaxed(
        self, relaxed_session: ValidationSession
    ) -> None:
        for seed_name in (
            "8.2.3_tagging_extension.json",
            "8.8.2_ontology_extension.json",
        ):
            lifted = lift_openlabel(
                PROOF_SEEDS / seed_name, target_domain="openlabel", root_dir=ROOT_DIR
            )
            iris = {
                str(n) for n in lifted.graph.all_nodes() if isinstance(n, URIRef)
            } | {str(p) for p in lifted.graph.predicates() if isinstance(p, URIRef)}
            assert any(i.startswith("https://example.org/ontologies/v1/") for i in iris)
            res = relaxed_session.validate_graph(lifted.graph, label=seed_name)
            assert res.conforms, res.report_text

    def test_boundary_list_and_one_sided_or_paired_ranges_are_preserved(
        self, strict_session: ValidationSession
    ) -> None:
        raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {
                    "0": {
                        "uri": "https://openlabel.asam.net/V1-0-0/ontologies/",
                        "boundary_mode": "include",
                        "boundary_list": ["WeatherRain", "HumanPedestrian"],
                    }
                },
                "tags": {
                    "0": {
                        "type": "SubjectVehicleSpeed",
                        "ontology_uid": "0",
                        "tag_data": {
                            "num": [
                                {"type": "min", "val": 69},
                                {"type": "max", "val": 122},
                            ]
                        },
                    },
                    "1": {
                        "type": "WeatherRain",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "min", "val": 1.2}]},
                    },
                    "2": {
                        "type": "LaneSpecificationLaneCount",
                        "ontology_uid": "0",
                        "tag_data": {"vec": [{"type": "values", "val": [2, 3]}]},
                    },
                },
            }
        }
        lifted = lift_openlabel(raw, target_domain="openlabel", root_dir=ROOT_DIR)
        assert len(lifted.boundaries) == 1
        assert lifted.boundaries[0]["boundary_mode"] == "include"
        assert any("boundary_list" in w for w in lifted.warnings)
        res = strict_session.validate_graph(lifted.graph, label="ranges")
        assert res.conforms, res.report_text

    def test_invalid_raw_asam_data_fails_rdf_shacl_validation(
        self, strict_session: ValidationSession
    ) -> None:
        """Semantic errors that pass ASAM JSON Schema MUST fail RDF/SHACL after lifting."""
        # 1. Typo tag class caught by UndeclaredClassShape
        typo_raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {"0": {"type": "WeatherRian", "ontology_uid": "0"}},
            }
        }
        typo_res = strict_session.validate_graph(
            lift_openlabel(typo_raw, target_domain="openlabel", root_dir=ROOT_DIR).graph
        )
        assert not typo_res.conforms
        assert any("is not a class" in v.message for v in typo_res.violations)

        # 2. Bad positiveInteger (lane count 0) + bad dateTime + non-decimal string on WeatherRain
        bad_dt_raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "0": {
                        "type": "scenarioCreatedDate",
                        "ontology_uid": "0",
                        "tag_data": {"text": [{"type": "value", "val": "not-a-date"}]},
                    },
                    "1": {
                        "type": "LaneSpecificationLaneCount",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": 0}]},
                    },
                    "2": {
                        "type": "WeatherRain",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": "heavy"}]},
                    },
                },
            }
        }
        bad_res = strict_session.validate_graph(
            lift_openlabel(
                bad_dt_raw, target_domain="openlabel", root_dir=ROOT_DIR
            ).graph
        )
        assert not bad_res.conforms
        viol_paths = {v.path for v in bad_res.violations}
        assert "scenarioCreatedDate" in viol_paths
        assert "laneSpecificationLaneCountValue" in viol_paths
        assert "weatherRainValue" in viol_paths

    def test_asam_v1_unaliased_reads_rdfs_property_and_migrates_to_v1_1(
        self, strict_session: ValidationSession
    ) -> None:
        raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "0": {
                        "type": "scenarioCreatedDate",
                        "ontology_uid": "0",
                        "tag_data": {
                            "text": [{"type": "value", "val": "2026-01-01T00:00:00Z"}]
                        },
                    },
                    "1": {
                        "type": "LaneSpecificationLaneCount",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": 3}]},
                    },
                    "2": {
                        "type": "SubjectVehicleSpeed",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": 80}]},
                    },
                    "3": {
                        "type": "TrafficAgentType",
                        "ontology_uid": "0",
                        "tag_data": {"text": [{"type": "value", "val": "VehicleCar"}]},
                    },
                },
            }
        }
        lifted_asam = lift_openlabel(raw, target_domain=None, root_dir=ROOT_DIR)
        mig = migrate_graph(lifted_asam.graph, V1_1_OWL, root_dir=ROOT_DIR)
        assert mig.unmapped == []
        assert strict_session.validate_graph(mig.graph, label="asam_to_v11").conforms

        # Explicit target_namespace override resolves catalog OWL datatypes too
        lifted_ns = lift_openlabel(
            raw,
            target_domain=None,
            target_namespace=OMB_OPENLABEL_V1_1_NS,
            root_dir=ROOT_DIR,
        )
        assert strict_session.validate_graph(
            lifted_ns.graph, label="ns_override"
        ).conforms

        # Value-checked XSD integer refinement still rejects invalid 0 for positiveInteger
        raw_zero = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "0": {
                        "type": "LaneSpecificationLaneCount",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": 0}]},
                    }
                },
            }
        }
        mig_zero = migrate_graph(
            lift_openlabel(raw_zero, target_domain=None, root_dir=ROOT_DIR).graph,
            V1_1_OWL,
            root_dir=ROOT_DIR,
        )
        assert not strict_session.validate_graph(mig_zero.graph).conforms

    def test_lifter_edge_cases_sci_decimal_subclass_unit_nulls_empty_and_string_tag_data(
        self, strict_session: ValidationSession
    ) -> None:
        raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "a.b": {
                        "type": "WeatherRain",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": 0.00001}]},
                    },
                    "a_2eb": {
                        "type": "WeatherWind",
                        "ontology_uid": "0",
                        "tag_data": {
                            "vec": [
                                {
                                    "type": "range",
                                    "val": [0.00001, 0.00005],
                                    "unit": "m/s",
                                }
                            ]
                        },
                    },
                    "2": {
                        "type": "RainTypeConvective",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": "2.5"}]},
                    },
                    "3": {
                        "type": "WeatherSnow",
                        "ontology_uid": "0",
                        "tag_data": {"vec": [{"type": "range", "val": [None, 2.5]}]},
                    },
                    "4": {"type": "   ", "ontology_uid": "0"},
                    "5": {
                        "type": "VehicleCar",
                        "ontology_uid": "0",
                        "tag_data": "free note",
                    },
                },
            }
        }
        lifted = lift_openlabel(raw, target_domain="openlabel", root_dir=ROOT_DIR)
        assert any("empty type" in w for w in lifted.warnings)
        assert any("string-form tag_data" in w for w in lifted.warnings)
        res = strict_session.validate_graph(lifted.graph, label="edge_cases")
        assert res.conforms, res.report_text

        # Empty string values must NOT be silently dropped; SHACL catches all three
        raw_empty = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "0": {
                        "type": "scenarioCreatedDate",
                        "ontology_uid": "0",
                        "tag_data": {"text": [{"type": "value", "val": ""}]},
                    },
                    "1": {
                        "type": "WeatherRain",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": ""}]},
                    },
                    "2": {
                        "type": "LaneSpecificationLaneCount",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": ""}]},
                    },
                },
            }
        }
        empty_res = strict_session.validate_graph(
            lift_openlabel(
                raw_empty, target_domain="openlabel", root_dir=ROOT_DIR
            ).graph
        )
        assert not empty_res.conforms and len(empty_res.violations) >= 3

        # Spaces in tag.type must percent-encode safely without crashing Turtle export
        raw_space = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {"0": {"type": "Weather Rain", "ontology_uid": "0"}},
            }
        }
        lifted_space = lift_openlabel(
            raw_space, target_domain="openlabel", root_dir=ROOT_DIR
        )
        assert lifted_space.graph.serialize(format="turtle")
        assert any("percent-encoded" in w for w in lifted_space.warnings)

        # Non-standard extra keys on tag / tag_data emit explicit warnings instead of silent drops
        raw_extra = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "0": {
                        "type": "SubjectVehicleSpeed",
                        "ontology_uid": "0",
                        "subjectVehicleSpeedValue": 60,
                    },
                    "1": {
                        "type": "MotionDecelerate",
                        "ontology_uid": "0",
                        "tag_data": {
                            "entity": "part1",
                            "property": "motionDecelerateValue",
                        },
                    },
                },
            }
        }
        lifted_extra = lift_openlabel(
            raw_extra, target_domain="openlabel", root_dir=ROOT_DIR
        )
        assert any(
            "non-standard top-level key(s)" in w and "subjectVehicleSpeedValue" in w
            for w in lifted_extra.warnings
        )
        assert any(
            "non-standard tag_data key(s)" in w and "entity" in w
            for w in lifted_extra.warnings
        )

        # Chapter 7 labeling-only files with no Chapter 8 tags warn explicitly
        raw_ch7 = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "objects": {"0": {"name": "car1", "type": "car"}},
                "frames": {"0": {}},
            }
        }
        lifted_ch7 = lift_openlabel(
            raw_ch7, target_domain="openlabel", root_dir=ROOT_DIR
        )
        assert any(
            "Chapter 7" in w and "no Chapter 8 'tags'" in w for w in lifted_ch7.warnings
        )

    def test_compact_jsonld_preserves_extension_decimal_owl_path_migration_and_asam_v1_context(
        self, tmp_path: Path
    ) -> None:
        # 1. Extension xsd:decimal round-trip stays xsd:decimal
        ext_raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {
                    "0": "https://openlabel.asam.net/V1-0-0/ontologies/",
                    "1": "https://example.org/ontologies/v1#",
                },
                "tags": {
                    "0": {
                        "type": "RainDropletSize",
                        "ontology_uid": "1",
                        "tag_data": {"num": [{"type": "value", "val": 0.2}]},
                    }
                },
            }
        }
        lifted_ext = lift_openlabel(
            ext_raw, target_domain="openlabel", root_dir=ROOT_DIR
        )
        ext_file = tmp_path / "ext.json"
        ext_file.write_text(
            json.dumps(lifted_ext.to_compact_jsonld()), encoding="utf-8"
        )
        cmap = build_context_url_map(RegistryResolver(ROOT_DIR), ROOT_DIR)
        g_rt, _ = load_jsonld_files([ext_file], ROOT_DIR, context_url_map=cmap)
        vals = [o for _, p, o in g_rt if "rainDropletSizeValue" in str(p)]
        assert vals == [Literal("0.2", datatype=XSD.decimal)]

        # 2. target_domain=None emits inline @context (never 404 URL) with scalar range bounds
        lifted_asam = lift_openlabel(
            PROOF_SEEDS / "8.2.5_numeric_range.json",
            target_domain=None,
            root_dir=ROOT_DIR,
        )
        asam_doc = lifted_asam.to_compact_jsonld()
        assert isinstance(asam_doc["@context"], dict)
        assert "https://openlabel.asam.net/V1-0-0/ontologies/context" not in json.dumps(
            asam_doc
        )

        # 3. migrate_to=<owl_file_path> updates namespace/context and widens nonNegativeInteger -> decimal
        target_owl = tmp_path / "v2.owl.ttl"
        target_owl.write_text(
            """
            @prefix owl: <http://www.w3.org/2002/07/owl#> .
            @prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
            @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
            @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
            @prefix v1: <https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/> .
            @prefix v2: <https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/> .

            <https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha> a owl:Ontology .
            v2:Scenario a owl:Class ; skos:exactMatch v1:Scenario .
            v2:hasTag a owl:ObjectProperty ; skos:exactMatch v1:hasTag .
            v2:SubjectVehicleSpeed a owl:Class ; skos:exactMatch v1:SubjectVehicleSpeed .
            v2:subjectVehicleSpeedValue a owl:DatatypeProperty ;
                rdfs:range [ a rdfs:Datatype ; owl:intersectionOf ( xsd:decimal [ a rdfs:Datatype ; owl:onDatatype xsd:decimal ] ) ] ;
                skos:exactMatch v1:subjectVehicleSpeedValue .
            """,
            encoding="utf-8",
        )
        speed_raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "0": {
                        "type": "SubjectVehicleSpeed",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": 80}]},
                    }
                },
            }
        }
        lifted_v2 = lift_openlabel(
            speed_raw,
            target_domain="openlabel",
            migrate_to=str(target_owl),
            root_dir=ROOT_DIR,
        )
        assert (
            lifted_v2.target_namespace
            == "https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/"
        )
        assert (
            lifted_v2.context_iri
            == "https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha/context"
        )
        speed_vals = [
            o
            for _, p, o in lifted_v2.graph
            if str(p).endswith("subjectVehicleSpeedValue")
        ]
        assert speed_vals == [Literal("80", datatype=XSD.decimal)]
        v2_jld = lifted_v2.to_compact_jsonld()
        assert v2_jld["hasTag"][0]["@type"] == "SubjectVehicleSpeed"


class TestSkosSparqlMigration:
    def test_asam_v1_to_v1_1_migration_via_sparql_conforms_to_shacl(
        self, strict_session: ValidationSession
    ) -> None:
        raw = {
            "openlabel": {
                "metadata": {"schema_version": "1.0.0"},
                "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
                "tags": {
                    "0": {"type": "MotorwayManaged", "ontology_uid": "0"},
                    "1": {
                        "type": "WeatherRain",
                        "ontology_uid": "0",
                        "tag_data": {"num": [{"type": "value", "val": "2.5"}]},
                    },
                },
            }
        }
        asam_lifted = lift_openlabel(raw, target_domain=None, root_dir=ROOT_DIR)
        mig = migrate_graph(
            asam_lifted.graph,
            V1_1_OWL,
            source_namespaces=[ASAM_OPENLABEL_V1_NS],
            root_dir=ROOT_DIR,
        )
        assert mig.unmapped == []
        assert f"{ASAM_OPENLABEL_V1_NS}WeatherRain" in mig.exact_mapped
        assert (
            mig.exact_mapped[f"{ASAM_OPENLABEL_V1_NS}WeatherRain"]
            == f"{OMB_OPENLABEL_V1_1_NS}WeatherRain"
        )
        # Zero TBox triples leaked into migrated data graph
        assert not list(mig.graph.subjects(RDF.type, OWL.Class))
        res = strict_session.validate_graph(mig.graph, label="migrated_v1_to_v1_1")
        assert res.conforms, res.report_text

    def test_skos_migration_distinguishes_exact_close_broad_ambiguous_and_unmapped(
        self,
    ) -> None:
        v1 = "https://example.org/v1/"
        v2 = "https://example.org/v2/"
        data = Graph()
        s = URIRef("urn:test:s1")
        data.add((s, RDF.type, URIRef(v1 + "Scenario")))
        data.add((s, URIRef(v1 + "hasTag"), URIRef("urn:test:t1")))
        data.add((URIRef("urn:test:t1"), RDF.type, URIRef(v1 + "ExactOld")))
        data.add((URIRef("urn:test:t1"), RDF.type, URIRef(v1 + "CloseOld")))
        data.add((URIRef("urn:test:t1"), RDF.type, URIRef(v1 + "BroadOld")))
        data.add((URIRef("urn:test:t1"), RDF.type, URIRef(v1 + "SplitOld")))
        data.add((URIRef("urn:test:t1"), RDF.type, URIRef(v1 + "RemovedOld")))

        owl = Graph()
        owl.add((URIRef(v2 + "Scenario"), SKOS.exactMatch, URIRef(v1 + "Scenario")))
        owl.add((URIRef(v2 + "hasTag"), SKOS.exactMatch, URIRef(v1 + "hasTag")))
        owl.add((URIRef(v2 + "ExactNew"), SKOS.exactMatch, URIRef(v1 + "ExactOld")))
        owl.add((URIRef(v2 + "CloseNew"), SKOS.closeMatch, URIRef(v1 + "CloseOld")))
        owl.add((URIRef(v2 + "BroadNew"), SKOS.broadMatch, URIRef(v1 + "BroadOld")))
        # Ambiguous 1-to-2 mapping: must never be silently guessed
        owl.add((URIRef(v2 + "SplitA"), SKOS.exactMatch, URIRef(v1 + "SplitOld")))
        owl.add((URIRef(v2 + "SplitB"), SKOS.exactMatch, URIRef(v1 + "SplitOld")))

        # Default: lossless exactMatch only
        r_exact = migrate_graph(data, owl, source_namespaces=[v1], root_dir=ROOT_DIR)
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v2 + "ExactNew"),
        ) in r_exact.graph
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v1 + "CloseOld"),
        ) in r_exact.graph
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v1 + "BroadOld"),
        ) in r_exact.graph
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v1 + "SplitOld"),
        ) in r_exact.graph
        assert v1 + "RemovedOld" in r_exact.unmapped
        assert v1 + "SplitOld" in r_exact.unmapped
        assert v1 + "CloseOld" in r_exact.skipped_approximate

        # include_close=True rewrites CloseOld but still skips BroadOld
        r_close = migrate_graph(
            data, owl, source_namespaces=[v1], include_close=True, root_dir=ROOT_DIR
        )
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v2 + "CloseNew"),
        ) in r_close.graph
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v1 + "BroadOld"),
        ) in r_close.graph

        # include_approximate=True rewrites both CloseOld and BroadOld, never ambiguous SplitOld
        r_approx = migrate_graph(
            data,
            owl,
            source_namespaces=[v1],
            include_approximate=True,
            root_dir=ROOT_DIR,
        )
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v2 + "CloseNew"),
        ) in r_approx.graph
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v2 + "BroadNew"),
        ) in r_approx.graph
        assert (
            URIRef("urn:test:t1"),
            RDF.type,
            URIRef(v1 + "SplitOld"),
        ) in r_approx.graph

    def test_skos_migration_handles_deprecated_symmetric_subjects_entities_approx_and_extensions(
        self, tmp_path: Path
    ) -> None:
        v1 = "https://example.org/v1/"
        v2 = "https://example.org/v2/"

        # 1. Deprecated subject in target OWL still migrates
        g1 = Graph()
        g1.add((URIRef("urn:scen:1"), RDF.type, URIRef(v1 + "OldClass")))
        owl_dep = Graph()
        owl_dep.add((URIRef(v2 + "NewClass"), RDF.type, OWL.Class))
        owl_dep.add((URIRef(v2 + "NewClass"), SKOS.exactMatch, URIRef(v1 + "OldClass")))
        owl_dep.add((URIRef(v1 + "OldClass"), RDF.type, OWL.DeprecatedClass))
        r_dep = migrate_graph(g1, owl_dep, source_namespaces=[v1], root_dir=ROOT_DIR)
        assert r_dep.exact_mapped == {v1 + "OldClass": v2 + "NewClass"}
        assert list(r_dep.graph.objects(None, RDF.type)) == [URIRef(v2 + "NewClass")]

        # 2. Symmetric exactMatch (source -> target) migrates; live target never migrates backwards
        owl_sym = Graph()
        owl_sym.add((URIRef(v1 + "OldClass"), SKOS.exactMatch, URIRef(v2 + "NewClass")))
        r_sym = migrate_graph(g1, owl_sym, source_namespaces=[v1], root_dir=ROOT_DIR)
        assert r_sym.exact_mapped == {v1 + "OldClass": v2 + "NewClass"}
        g_already_v2 = Graph()
        g_already_v2.add((URIRef("urn:scen:1"), RDF.type, URIRef(v2 + "NewClass")))
        r_keep = migrate_graph(g_already_v2, owl_dep, root_dir=ROOT_DIR)
        assert list(r_keep.graph.objects(None, RDF.type)) == [URIRef(v2 + "NewClass")]

        # 3. Subject-only vocabulary IRI migrates; external entity object IRIs are not unmapped
        g3 = Graph()
        g3.add((URIRef(v1 + "NamedInd"), RDFS.label, Literal("hello")))
        g3.add(
            (URIRef("urn:scen:1"), RDFS.seeAlso, URIRef("did:web:example.org:doc:1"))
        )
        owl3 = Graph()
        owl3.add((URIRef(v2 + "NamedIndV2"), RDF.type, OWL.NamedIndividual))
        owl3.add((URIRef(v2 + "NamedIndV2"), SKOS.exactMatch, URIRef(v1 + "NamedInd")))
        r3 = migrate_graph(g3, owl3, root_dir=ROOT_DIR)
        assert r3.exact_mapped == {v1 + "NamedInd": v2 + "NamedIndV2"}
        assert URIRef(v2 + "NamedIndV2") in set(r3.graph.subjects())
        assert r3.unmapped == []

        # 4. Single target via close+broad is unambiguous; 1-to-2 closeMatch lands in unmapped
        owl_one = Graph()
        owl_one.add((URIRef(v2 + "NewClass"), SKOS.closeMatch, URIRef(v1 + "OldClass")))
        owl_one.add((URIRef(v2 + "NewClass"), SKOS.broadMatch, URIRef(v1 + "OldClass")))
        r_one = migrate_graph(
            g1,
            owl_one,
            source_namespaces=[v1],
            include_approximate=True,
            root_dir=ROOT_DIR,
        )
        assert r_one.approximate_mapped == {v1 + "OldClass": ("close", v2 + "NewClass")}

        owl_two = Graph()
        owl_two.add((URIRef(v2 + "A"), SKOS.closeMatch, URIRef(v1 + "OldClass")))
        owl_two.add((URIRef(v2 + "B"), SKOS.closeMatch, URIRef(v1 + "OldClass")))
        r_two = migrate_graph(
            g1, owl_two, source_namespaces=[v1], include_close=True, root_dir=ROOT_DIR
        )
        assert v1 + "OldClass" in r_two.unmapped

        # 5. lift_openlabel(migrate_to=...) rewrites mapped extension-ontology terms
        ext_owl = tmp_path / "ext_target.owl.ttl"
        ext_owl.write_text(
            """
            @prefix owl: <http://www.w3.org/2002/07/owl#> .
            @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
            @prefix v1: <https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/> .
            @prefix ext: <https://example.org/ext/v1/> .
            @prefix tgt: <https://example.org/target/v2/> .
            <https://example.org/target/v2> a owl:Ontology .
            tgt:Scenario a owl:Class ; skos:exactMatch v1:Scenario .
            tgt:hasTag a owl:ObjectProperty ; skos:exactMatch v1:hasTag .
            tgt:ParticulatesFog a owl:Class ; skos:exactMatch ext:CustomFog .
            """,
            encoding="utf-8",
        )
        ext_lifted = lift_openlabel(
            {
                "openlabel": {
                    "metadata": {"schema_version": "1.0.0"},
                    "ontologies": {
                        "0": "https://openlabel.asam.net/V1-0-0/ontologies/",
                        "1": "https://example.org/ext/v1/",
                    },
                    "tags": {"0": {"type": "CustomFog", "ontology_uid": "1"}},
                }
            },
            target_domain="openlabel",
            migrate_to=str(ext_owl),
            root_dir=ROOT_DIR,
        )
        assert "https://example.org/target/v2/ParticulatesFog" in {
            str(o) for o in ext_lifted.graph.objects(None, RDF.type)
        }


class TestCliAndApiIntegration:
    def test_onto_lift_and_onto_validate_lift_cli_end_to_end(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        seed = PROOF_SEEDS / "8.8.1_full_scenario.json"
        out_jsonld = tmp_path / "lifted.jsonld"

        monkeypatch.setattr(
            "sys.argv",
            ["onto-lift", str(seed), "-o", str(out_jsonld)],
        )
        assert onto_lift_main() == 0
        assert out_jsonld.is_file()
        assert validate_data([out_jsonld], root_dir=ROOT_DIR).conforms

        # Valid raw ASAM JSON through onto-validate --lift
        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(seed),
                "--lift",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.SUCCESS

        # Invalid raw ASAM JSON through onto-validate --lift must exit 210
        bad_file = tmp_path / "bad_asam.json"
        bad_file.write_text(
            json.dumps(
                {
                    "openlabel": {
                        "metadata": {"schema_version": "1.0.0"},
                        "ontologies": {
                            "0": "https://openlabel.asam.net/V1-0-0/ontologies/"
                        },
                        "tags": {
                            "0": {"type": "NotARealOpenlabelClass", "ontology_uid": "0"}
                        },
                    }
                }
            ),
            encoding="utf-8",
        )
        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(bad_file),
                "--lift",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.CONFORMANCE_ERROR

        # One-shot public validate_graph API works directly on lifted graph
        lifted_ok = lift_openlabel(seed, target_domain="openlabel", root_dir=ROOT_DIR)
        assert validate_graph(lifted_ok.graph, root_dir=ROOT_DIR).conforms

    def test_validate_graph_resolves_fixtures_and_enforces_strict_unresolved_iris(
        self,
    ) -> None:
        hdmap_valid = (
            ROOT_DIR / "tests" / "data" / "hdmap" / "valid" / "hdmap_instance.json"
        )
        cmap = build_context_url_map(RegistryResolver(ROOT_DIR), ROOT_DIR)
        g_hd, _ = load_jsonld_files([hdmap_valid], ROOT_DIR, context_url_map=cmap)
        assert validate_graph(
            g_hd, strict=True, allow_online=False, root_dir=ROOT_DIR
        ).conforms

        g_unres = Graph()
        g_unres.add(
            (URIRef("urn:test:s"), RDF.type, URIRef(OMB_OPENLABEL_V1_1_NS + "Scenario"))
        )
        g_unres.add(
            (
                URIRef("urn:test:s"),
                URIRef(OMB_OPENLABEL_V1_1_NS + "hasTag"),
                URIRef("did:web:nonexistent.example:External:123"),
            )
        )
        res = validate_graph(
            g_unres, strict=True, allow_online=False, root_dir=ROOT_DIR
        )
        assert not res.conforms and res.return_code == ReturnCodes.CONFORMANCE_ERROR
        assert any("unresolved IRI" in e for e in res.errors)

    def test_cli_lift_honors_run_modes_negative_fixtures_mixed_inputs_uppercase_and_strict_unmapped(
        self, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        # 1. Mixed hdmap (with did:web fixture) + raw ASAM OpenLABEL JSON with --lift
        hdmap_valid = (
            ROOT_DIR / "tests" / "data" / "hdmap" / "valid" / "hdmap_instance.json"
        )
        seed_min = PROOF_SEEDS / "8.6_minimal.json"
        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(hdmap_valid),
                str(seed_min),
                "--lift",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.SUCCESS

        # 2. --run check-syntax, --run check-artifact-coherence, negative fixture + --update-expected, uppercase .JSON
        bad_raw = tmp_path / "BAD_RAW.JSON"
        bad_raw.write_text(
            json.dumps(
                {
                    "openlabel": {
                        "metadata": {"schema_version": "1.0.0"},
                        "ontologies": {
                            "0": "https://openlabel.asam.net/V1-0-0/ontologies/"
                        },
                        "tags": {"0": {"type": "NotARealClass", "ontology_uid": "0"}},
                    }
                }
            ),
            encoding="utf-8",
        )
        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(bad_raw),
                "--lift",
                "--run",
                "check-syntax",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.SUCCESS

        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(bad_raw),
                "--lift",
                "--run",
                "check-artifact-coherence",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.GENERAL_ERROR

        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(bad_raw),
                "--lift",
                "--run",
                "check-failing-tests",
                "--update-expected",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.SUCCESS
        assert (tmp_path / "BAD_RAW.expected").is_file()

        # Verify paired negative fixture passes --run all alongside a valid raw file
        (tmp_path / "good.json").write_text(
            seed_min.read_text(encoding="utf-8"), encoding="utf-8"
        )
        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(tmp_path),
                "--lift",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.SUCCESS

        # 3. --domain mode with invalid --migrate-to fails fast
        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--domain",
                "openlabel",
                "--migrate-to",
                "nonexistent-domain-xyz",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.GENERAL_ERROR

        # 4. --strict rejects unmapped migration terms with rc=210
        partial_owl = tmp_path / "partial.owl.ttl"
        partial_owl.write_text(
            """
            @prefix owl: <http://www.w3.org/2002/07/owl#> .
            @prefix skos: <http://www.w3.org/2004/02/skos/core#> .
            @prefix v1: <https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/> .
            @prefix v2: <https://example.org/v2/> .
            <https://example.org/v2> a owl:Ontology .
            v2:Scenario a owl:Class ; skos:exactMatch v1:Scenario .
            v2:hasTag a owl:ObjectProperty ; skos:exactMatch v1:hasTag .
            """,
            encoding="utf-8",
        )
        monkeypatch.setattr(
            "sys.argv",
            [
                "onto-validate",
                "--data-paths",
                str(seed_min),
                "--lift",
                "--migrate-to",
                str(partial_owl),
                "--strict",
                "--offline",
                "--skip-env-check",
            ],
        )
        assert onto_validate_main() == ReturnCodes.CONFORMANCE_ERROR
