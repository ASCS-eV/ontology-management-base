# OpenLABEL scenario tagging LinkML modeling

## Overview

This directory holds the LinkML sources for the ASAM OpenLABEL scenario tagging profile. Two hand-written schemas describe it.

| Schema | Purpose | Generates |
|--------|---------|-----------|
| `openlabel.yaml` | Semantic model (ASAM tagging ontology) | OWL ontology, open SHACL shapes, JSON-LD context |
| `openlabel-schema.yaml` | Structural model (file format) | JSON Schema for ASAM OpenLABEL V1.0.0 files |

A companion hand-written shapes file, `artifacts/openlabel/openlabel-vocabulary.shacl.ttl`, enforces vocabulary checks that LinkML cannot express.

## Architecture

```
linkml/openlabel/openlabel.yaml (semantic model)
+ linkml/openlabel/shacl.genopts (--non-closed)
  - Scenario (hasTag and administration properties)
  - 243 ASAM tag classes and class tree
  - 33 ASAM properties with exact ASAM datatypes (18 numeric {stem}Value slots)
  - 18 {stem}Range object properties (QuantitativeValue, multivalued, inlined)
  - QuantitativeValue (minValue, maxValue)
  generates:
    artifacts/openlabel/openlabel.owl.ttl
    artifacts/openlabel/openlabel.shacl.ttl
    artifacts/openlabel/openlabel.context.jsonld

artifacts/openlabel/openlabel-vocabulary.shacl.ttl (hand-written)
  - registered at https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/shapes/vocabulary
  - SHACL-AF vocabulary checks C1a, C1b, C2, and C3

linkml/openlabel/openlabel-schema.yaml (structural model)
+ linkml/openlabel/jsonschema.genopts (--no-include-null --closed)
  - OpenLabelFile, OpenLabel, Metadata, OntologyEntry, TagEntry, TagData,
    BooleanVal, NumVal, TextVal, VecVal, Attributes, ResourceUid, ResourceEntry
  - UncheckedSection, UncheckedUidEntry, UncheckedFrameEntry (passthrough)
  generates:
    artifacts/openlabel/openlabel.schema.json
```

## How the two models relate

The semantic model is ASAM's scenario tagging ontology in the form of spec 8.8.4. A `Scenario` links to its tags with `hasTag`, each tag is an instance of an ASAM tag class, administration tags are properties of the `Scenario`, and a value tag carries its values in the properties defined for its class. The model keeps ASAM's 243 classes, class tree, and 33 properties under ASAM's local names, with `exact_mappings` to ASAM's IRIs.

Each of the 18 numeric value slots is split into two properties on its owning tag class.

- `{stem}Value` keeps ASAM's local name and exact datatype (`xsd:decimal` for 13 properties, `xsd:positiveInteger` with minimum 1 for 1 property, and `xsd:nonNegativeInteger` with minimum 0 for 4 properties).
- `{stem}Range` is a multivalued, inlined object property with range `QuantitativeValue` (`minValue`, `maxValue`).

Per ASAM OpenLABEL V1.0.0 spec 8.2.5, a tag may carry multiple point values, multiple ranges, or both together. The model therefore imposes no cross-slot exclusion between `{stem}Value` and `{stem}Range`.

The generated SHACL shapes in `artifacts/openlabel/openlabel.shacl.ttl` are open. `linkml/openlabel/shacl.genopts` passes `--non-closed` to `gen-shacl`, and `Tag` has no `exactly_one_of` rule (so the output contains no `sh:closed true` and no `sh:xone`). Instance documents can declare inline ontology extensions (such as `rdfs:subClassOf` subclasses or independent extension tags) and extra properties outside this namespace. Validating documents with inline extension classes from an unregistered namespace (such as `ex:ToucanCrossing`) under strict mode (the default in `omb.api.validate_data` and `--strict` on the CLI) requires passing `strict=False` or registering the extension ontology via `--artifacts` (or `artifacts=[...]`), because strict mode flags unregistered `@type` IRIs.

Because the generated shapes are open, `artifacts/openlabel/openlabel-vocabulary.shacl.ttl` (registered under `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/shapes/vocabulary`) enforces four namespace-scoped checks so typos and cross-branch misuse still fail validation. See [Two validation paths](#two-validation-paths). `tests/unit/test_openlabel_schema.py::TestOntologyFaithfulness` checks the published OWL and SHACL artifacts against the pinned ASAM ontology and runs real SHACL validation against the vocabulary shapes.

The structural model describes how tags serialize in an ASAM OpenLABEL JSON file. The two models do not depend on each other. As in ASAM, `tag.type` is any string. A file may take tags from its own ontology extension (spec 8.2.3 and 8.8.2), and a file that references any ontology, even an unreachable one, can still be valid OpenLABEL JSON. Whether a tag names a class of its ontology is a question for that ontology, asked on the tags in RDF form (see [Two validation paths](#two-validation-paths)). An ODD boundary (an ontology's `boundary_list` paired with `boundary_mode`) lives only in the structural model. The ontology describes what a scenario is tagged with, and under the open-world assumption it cannot state what an ODD excludes.

## Scope

The structural schema validates the tagging sections of the `openlabel` object (`metadata`, `ontologies`, `tags`, and `resources`, which `tag.resource_uid` refers to). Spec 8.1.1 lets tagging data and labelling data share a file, and ASAM closes the `openlabel` object, so the profile also accepts the labelling sections (`objects`, `frames`, `actions`, `events`, `contexts`, `relations`, `streams`, `coordinate_systems`, and `frame_intervals`) without validating their content.

- Each labelling section is typed by a definition of the Unchecked family (`UncheckedSection`, `UncheckedUidEntry`, or `UncheckedFrameEntry`).
- Keys are still checked wherever ASAM constrains them (numeric UID or UUID in the UID-keyed sections, and frame number in `frames`). ASAM leaves the keys of `streams` and `coordinate_systems` open.
- Each entry of the UID-keyed sections and of `frames` must still be an object, except that the generator currently also admits `null` there (the `null_optional` relaxation below), and each `frame_intervals` item must be an object. The entries of `streams` and `coordinate_systems` are content of their `UncheckedSection` and are not checked at all.
- A consumer can list the sections it did not check by collecting the properties of `openlabel` whose schema references a `#/$defs/Unchecked...` definition.

A valid result means valid as a tagging file, not that every section was checked.

## Functional equivalence proof

### Machine-checked refinement proof

`REFINEMENT_PROOF.md` is generated by `scripts/schema_refinement_prover.py` from `proof_spec.yaml` and gated by `tests/unit/test_schema_refinement.py`. It tests the falsifiable relation

> **L = A|τ refined by Δ, relaxed by Λ**

where `A` is the normative ASAM JSON Schema (`submodules/asam-openx-standards/standards/asam-openlabel/schema/openlabel_json_schema.json`), `A|τ` is its projection onto the tagging scope (the `$ref` closure of `metadata`, `ontologies`, `tags`, and `resources`, derived rather than asserted), `L` is the published LinkML-generated schema, `Δ` is the set of intended strengthenings, and `Λ` is the set of declared relaxations.

The proof has three pillars (scope projection, a structural gap table, and a differential oracle). The oracle's corpus starts from the seeds in `proof_seeds/` (the spec's chapter-8 examples and a tagging file that also carries every labelling section per spec 8.1.1) and their mutations. Mutations drop every member and item, type-swap every value (containers included), inject an unexpected member into every object, and re-key every member to a key no schema allows. Instances generated from `L` and from `A|τ` by `hypothesis-jsonschema` complete the corpus. Generation runs in a separate worker process so local imports do not alter Hypothesis's constant pool, giving the same corpus from the command line, from pytest, and in CI.

The gap table compares each in-scope ASAM definition with the LinkML class used in its place (the entry class of a UID-keyed map or the object branch of a string-or-object definition) and lists every strengthening it finds. A row in which `L` is looser fails the gate, because a whole definition cannot be bound to a location.

The soundness gate fails on a single instance that `L` accepts and `A` rejects for a reason, or at a location, outside `Λ`. It also fails when the corpus is empty or smaller than requested, when a seed glob matches nothing, when an instance cannot be validated, and when a declared relaxation is not needed at every location it names.

Every relaxation in `Λ` is bound to where it may occur.

| Relaxation | Allowed at | Why |
|------------|------------|-----|
| `unchecked_section` | Content below a `$ref` into the Unchecked family | By design, the labelling sections are accepted without validating their content (see [Scope](#scope)). Keys and entry types that the profile still checks are not covered. |
| `simple_dict_object_form` | `openlabel.tags.*.resource_uid.*`, `openlabel.resources.*` | LinkML expressivity limit. An inlined simple dict (an identifier plus one required value) also accepts the object form of its value, while ASAM accepts only the string. |
| `null_optional` | Entries of `actions`, `contexts`, `events`, `frames`, `objects`, and `relations` | Generator defect. `gen-json-schema` adds a `null` alternative to inlined-dict values whose range has no required slot, ignoring `--no-include-null`. |

`key_pattern` is never declared. Every UID-keyed section enforces ASAM's key patterns (`pattern` on the identifier slot, emitted as `propertyNames`, plus `--closed` on the root), so an instance accepted on a bad key fails the gate.

Regenerate the report after any change to the schemas, the submodule, or the Python or Hypothesis version that CI uses.

```bash
just refinement-proof
```

The property-based corpus is reproducible only under the Python and Hypothesis versions the report names, so `just refinement-proof` runs under Python 3.12 in an isolated environment.

The gate needs the ASAM submodule. It skips without the submodule, and fails when `OMB_REQUIRE_PINNED_SOURCES` is set (CI's Pinned Standards Drift job, via `just test-asam-openlabel`). It also checks that `REFINEMENT_PROOF.md` is current. Under other Python or Hypothesis versions that comparison skips unless `OMB_REQUIRE_PINNED_SOURCES` is set. The prover's own mechanics are unit-tested on synthetic schemas in `tests/unit/test_schema_refinement_prover.py`, which runs in every job.

### Curated spec examples

The chapter-8 examples are cross-validated against both schemas by `tests/unit/test_openlabel_schema.py::TestFunctionalEquivalence`. `SPEC_EXAMPLES` and every file in `proof_seeds/` accept in both schemas, `SHARED_INVALID` reject in both, and `LINKML_STRICTER` accept in ASAM and reject here.

| Test case | ASAM schema | Profile | Verdict |
|-----------|-------------|---------|---------|
| Valid minimal tagging (spec 8.6) | ACCEPT | ACCEPT | Equivalent |
| Valid numeric range `vec.val: [3.4, 3.7]` (spec 8.2.5) | ACCEPT | ACCEPT | Equivalent |
| Valid numeric set `vec.val: [2, 3]` (spec 8.2.5) | ACCEPT | ACCEPT | Equivalent |
| Valid numeric `tag_data` (spec 8.2.4) | ACCEPT | ACCEPT | Equivalent |
| Valid `tag_data` as string | ACCEPT | ACCEPT | Equivalent |
| Valid ontology entry as string (spec 8.2.1) | ACCEPT | ACCEPT | Equivalent |
| Valid tag from an ontology extension, `ToucanCrossing` (spec 8.2.3) | ACCEPT | ACCEPT | Equivalent |
| Valid administration tag from an extension, `projectReference` (spec 8.8.2) | ACCEPT | ACCEPT | Equivalent |
| Valid `num` with `coordinate_system` and custom properties (spec 8.7.2) | ACCEPT | ACCEPT | Equivalent |
| Invalid missing `metadata` | REJECT | REJECT | Equivalent |
| Invalid missing `tag.type` | REJECT | REJECT | Equivalent |
| Invalid `num.val` wrong type | REJECT | REJECT | Equivalent |
| Invalid wrong `boundary_mode` | REJECT | REJECT | Equivalent |
| Invalid missing `tag.ontology_uid` | REJECT | REJECT | Equivalent |
| Invalid `boundary_list` without `boundary_mode` | REJECT | REJECT | Equivalent |
| Invalid extra field on object-form ontology entry | ACCEPT | REJECT | Profile stricter |
| Invalid non-UID key in `tag.resource_uid` | ACCEPT | REJECT | Profile stricter |

## Where the profile is stricter than ASAM

| Aspect | ASAM JSON Schema | Profile |
|--------|------------------|---------|
| Object-form ontology entries | Open (`additionalProperties: true`) | Closed (`additionalProperties: false`) |
| `uid` member inside a `tag` or `ontologies` entry | Unconstrained (the objects are open) | Must match the UID pattern |
| `tag.resource_uid` keys | Unconstrained non-UID keys allowed | Numeric UID or UUID (`propertyNames`) |
| `frame_intervals` items | Unconstrained (ASAM's schema writes `item` for `items`) | Objects |
| `metadata`, `tag` | Open | Open (ASAM's designated extension points) |

Both schemas require `metadata.schema_version` (`1.0.0`), `tag.type`, `tag.ontology_uid`, the `uri` of an object-form ontology entry, and the `val` of every data entry. Both constrain `metadata.tagged_file` to a string, restrict `ontologies.*.boundary_mode` to `include` or `exclude`, require `boundary_mode` whenever `boundary_list` is present (ASAM via `dependencies`, LinkML via a class `rules` entry emitting `if`/`then`), and constrain `num.type`, `vec.type`, `text.type`, and `boolean.type` to the same values. `tag_data` is closed in both, while `boolean`, `num`, `text`, and `vec` entries are open in both (spec Tables 27 to 30). Where ASAM's value is a plain string (`resources` and `tag.resource_uid`), the profile is looser instead (see `simple_dict_object_form` above).

## Two validation paths

| Layer | Artifact | What it validates |
|-------|----------|-------------------|
| Structure | `openlabel.schema.json` (structural model) | An ASAM OpenLABEL JSON file (keys, types, required fields, `boundary_list` dependency) |
| Semantics (core) | `openlabel.shacl.ttl` (generated, open shapes) | Tags as RDF: exact ASAM datatypes and bounds on `{stem}Value`, `QuantitativeValue` on `{stem}Range`, cardinalities, and required `minValue` or `maxValue` |
| Semantics (vocabulary) | `openlabel-vocabulary.shacl.ttl` (hand-written, `.../v1.1.0-alpha/shapes/vocabulary`) | Namespace integrity (C1a, C1b, C2, and C3) across open shapes and inline extensions |
| Reasoning | `openlabel.owl.ttl` (semantic model) | The class tree (`RainTypeDynamic` is a `WeatherRain`), property domains, and property ranges |

The two paths take different inputs. An ASAM OpenLABEL file is plain JSON, not JSON-LD. It carries no `@context` or `@type`, contributes no RDF, and is validated by the JSON Schema. SHACL validates tags in the ontology's own JSON-LD form, as in `tests/data/openlabel/`. Adding a `@context` to an ASAM file does not turn it into that form, and translating an ASAM file's tags into RDF is not part of this profile.

### Vocabulary SHACL checks (C1a through C3)

`artifacts/openlabel/openlabel-vocabulary.shacl.ttl` is registered in `artifacts/catalog-v001.xml` under `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/shapes/vocabulary` alongside `openlabel.shacl.ttl`. It defines four `sh:NodeShape` checks scoped to the `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/` namespace.

- **C1a (`UndeclaredPropertyShape`).** Every predicate in the `openlabel/v1.1.0-alpha/` namespace on any focus node must be declared as an `owl:ObjectProperty` or `owl:DatatypeProperty`. This catches typos such as `weatherRainValeu`, unmapped keys that expand through `@vocab`, and class IRIs used as predicates.
- **C1b (`UndeclaredClassShape`).** Every `rdf:type` in the `openlabel/v1.1.0-alpha/` namespace must be declared as an `owl:Class`. This catches typo class names such as `WeatherRian`, including on orphan nodes.
- **C2 (`MixedTypesShape`).** No node may hold two `openlabel/v1.1.0-alpha/` classes where neither is an `rdfs:subClassOf` descendant of the other. Because ASAM's class hierarchy is a tree, pairwise comparability enforces single-branch membership across asserted and domain/range-inferred types (catching values or ranges placed on the wrong tag class, admin properties on tags, and non-`RoadUser` values on `trafficAgentTypeValue`) while allowing inline `rdfs:subClassOf` extensions and independent extension tags.
- **C3 (`TermAsInstanceShape`).** No IRI in the `openlabel/v1.1.0-alpha/` namespace may appear as an instance focus node (for example, passing a class IRI directly as a `hasTag` value).

> **Engine and inference requirements.** C1a through C3 select candidate nodes with SHACL-AF `sh:SPARQLTarget`. A SHACL-Core-only engine ignores `sh:SPARQLTarget` shapes and will not enforce C1a through C3. Validation also relies on RDFS entailment (or OWL-RL), as ASAM's own ontology does, so that property domains, property ranges, and subclass relationships materialize before C2 and tag shapes run. Running with `--inference-mode none` is out of scope.

## Usage

Generate OWL, open SHACL shapes, JSON-LD context, and JSON Schema from LinkML.

```bash
just generate-domain openlabel
```

Validate RDF/JSON-LD instances against both SHACL files and the OWL ontology.

```bash
just validate --domain openlabel
```

Validate an ASAM OpenLABEL JSON file against the published JSON Schema.

```bash
python -c "
import json, jsonschema
schema = json.load(open('artifacts/openlabel/openlabel.schema.json'))
jsonschema.validate(json.load(open('my_tagging_file.json')), schema)
print('Valid!')
"
```

> **Toolchain.** Generation uses the `linkml` version pinned in `pyproject.toml` (`dev` dependency group). `just generate-domain` reads per-domain flags from `linkml/<domain>/shacl.genopts` (here `--non-closed`) for `gen-shacl` and from `linkml/<domain>/jsonschema.genopts` (here `--no-include-null --closed`) for `gen-json-schema`. A domain without those files gets LinkML's defaults. Regeneration overwrites only generated artifacts and leaves `openlabel-vocabulary.shacl.ttl` unchanged.

## Identifiers

The semantic model's IRI is `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha`, with schema `version` set to `1.1.0-alpha`. It owns the `openlabel` domain under the full SemVer path segment `v1.1.0-alpha`. The classes keep ASAM's local names under this ASCS-eV namespace and link to ASAM's IRIs with `exact_mappings`. The legacy hand-written ASAM v1.0.0 ontology remains under `artifacts/openlabel-v1.0.0/` with its original catalog IRI `https://openlabel.asam.net/V1-0-0/ontologies/`, so `RegistryResolver.resolve_type_to_domain` routes each namespace unambiguously.

The hand-written vocabulary shapes file declares the ontology IRI `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/shapes/vocabulary` and imports `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha`.

The structural model's `id`, `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/schema`, is the JSON Schema `$id`. It identifies the JSON Schema rather than an ontology IRI, and the schema is not registered in the artifact catalog.

## File inventory

```
linkml/openlabel/
├── openlabel.yaml            Semantic model (ASAM tagging ontology)
├── openlabel-schema.yaml     Structural model (file format)
├── shacl.genopts             gen-shacl flags (--non-closed)
├── jsonschema.genopts        gen-json-schema flags (--no-include-null --closed)
├── proof_spec.yaml           Refinement-proof spec (scope, Delta, Lambda, justifications)
├── proof_seeds/              Seeds: chapter-8 examples and a combined tagging/labelling file
├── REFINEMENT_PROOF.md       Generated refinement proof
└── SCHEMA_MODELING.md        This file

artifacts/openlabel/
├── openlabel.owl.ttl                Generated OWL 2 ontology
├── openlabel.shacl.ttl              Generated open SHACL shapes
├── openlabel-vocabulary.shacl.ttl   Hand-written SHACL-AF vocabulary checks (C1a to C3)
├── openlabel.context.jsonld         Generated JSON-LD context
├── openlabel.schema.json            Generated JSON Schema
└── PROPERTIES.md                    Generated property documentation

scripts/schema_refinement_prover.py          Refinement prover (independent of OpenLABEL)
tests/unit/test_openlabel_schema.py          Ontology faithfulness, vocabulary SHACL, and JSON Schema tests
tests/unit/test_schema_refinement.py         Refinement proof gate
tests/unit/test_schema_refinement_prover.py  Prover unit tests
```

To prove another JSON Schema to LinkML migration, add a `proof_spec.yaml` next to its model. The gate picks up every `linkml/*/proof_spec.yaml`.
