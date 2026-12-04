#!/usr/bin/env python3
"""Tests for the OpenLABEL scenario-tagging schemas."""

import json
import os
from pathlib import Path

import jsonschema
import pytest

from omb.core.constants import ASAM_SUBMODULE_HINT

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
ARTIFACTS = ROOT_DIR / "artifacts" / "openlabel-tagging"
SHIPPED_SCHEMA = ARTIFACTS / "openlabel-tagging.schema.json"
MODEL_DIR = ROOT_DIR / "linkml" / "openlabel-tagging"
PROOF_SEEDS = sorted((MODEL_DIR / "proof_seeds").glob("*.json"))
ASAM_OPENLABEL = (
    ROOT_DIR / "submodules" / "asam-openx-standards" / "standards" / "asam-openlabel"
)
ASAM_SCHEMA = ASAM_OPENLABEL / "schema" / "openlabel_json_schema-v1.0.0.json"


def _require_pinned_sources(path: Path, what: str) -> Path:
    if path.exists():
        return path
    if os.environ.get("OMB_REQUIRE_PINNED_SOURCES"):
        raise AssertionError(
            f"{what} is missing while OMB_REQUIRE_PINNED_SOURCES is set. "
            f"{ASAM_SUBMODULE_HINT}"
        )
    pytest.skip(f"{what} not checked out. {ASAM_SUBMODULE_HINT}")


@pytest.fixture(scope="module")
def shipped_schema() -> dict:
    return json.loads(SHIPPED_SCHEMA.read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def asam_schema() -> dict:
    path = _require_pinned_sources(
        ASAM_SCHEMA, "the pinned ASAM OpenLABEL v1.0.0 JSON Schema"
    )
    return json.loads(path.read_text(encoding="utf-8"))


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
}

LINKML_STRICTER = {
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
