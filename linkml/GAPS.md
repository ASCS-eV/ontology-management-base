# LinkML models — modelling decisions, gaps and open questions

The ontologies are re-modelled in LinkML by **intent**: each hand-written
construct is traced to what it was meant to express, and that intent is modelled
with the LinkML mechanism designed for it. The generators are the only thing
that runs — nothing is pre- or post-processed — so a construct LinkML cannot
express natively shows up either as a companion pure SHACL Core file
(`*-bounds.shacl.ttl` / `*-constraints.shacl.ttl` / `*-vocabulary.shacl.ttl`)
or as a measured gap below, never as a post-processing patch.

## Status

`openlabel`, `manifest`, `georeference`, `envited-x`, `ositrace` and
`simulation-asset` are generated from `linkml/<domain>/<domain>.yaml` by
`just generate` (through `scripts/build_linkml_domain.sh` and
`linkml/<domain>/gen-flags.env`; `openlabel`'s JSON Schema from its structural
schema `openlabel-schema.yaml`); their generated `artifacts/<domain>/` files
are never edited by hand. `simulation-asset` has no hand-written predecessor:
it is a profile of DCAT 3, PROV-O and SPDX 2.3
(`docs/concepts/simulation-asset-core.md`). The other domains remain
hand-written until migrated and import the generated ones.

What the generated artifacts still cannot state natively in LinkML, per domain:

| Domain | Remaining native LinkML limits |
|---|---|
| manifest | D15 (which file names are valid, timestamps without a timezone); G16 (structured `foaf:Person` agents); G19 (presence in OWL anonymous expressions); G21 (anonymous shape `sh:message`); G22 (distinct `owl:versionIRI`) |
| georeference | D12 (bounding box CRS); G16; G19 (the OWL of `GeodeticReferenceSystem` does not state "EPSG code or name"); G20 (`xMin <= xMax`, `yMin <= yMax` enforced via `georeference-bounds.shacl.ttl`); G22 |
| envited-x | D11 (bare class terms); D13 (two statements of the simulation manifest rule); G5 (two-hop external manifest path enforced via `envited-x-constraints.shacl.ttl`); G16; G19; G21; G22 |
| ositrace | D14 (MCAP metadata not modelled in full); G16; G19 (the OWL of `Format` does not state which properties each of its two forms requires); G22 |
| openlabel | G20 (`minValue <= maxValue` in `openlabel-vocabulary.shacl.ttl`); G16; G22 |
| simulation-asset | G16; G22; G25 (shape IRIs in the DCAT, PROV-O and SPDX namespaces); R7 (`dcat:byteSize` typed as `xsd:integer >= 0`) |

The generators come from the ASCS-eV LinkML fork (`envited-x/2026.12.16.3` in
`pyproject.toml` / `uv.lock`). Besides upstream LinkML, the models use:
`has_member` as `sh:qualifiedValueShape`, `range_expression` per value,
class-level boolean expressions, rule-to-SPARQL conversion, `instantiates` on
permissible values, untagged non-linguistic metadata & W3C OWL 2 ontology-IRI
annotations (`owl:priorVersion`), `--no-describe-external-properties`, OWL 2
`owl:onDatatype` / built-in datatype protection (`linkml/linkml#4380`),
`--normalize-prefixes`, and `--diff-stable`.

---

## Modelling mechanisms

**M1 — Dependencies are imported by their `id`.** A class or property owned by
another ontology is never restated locally; its schema is imported by its
absolute ontology IRI (mapped locally in `importmap.json`), avoiding artificial
import-only prefixes in generated JSON-LD contexts. Standalone schemas
(`openlabel`, `manifest`, `georeference`) import only `linkml:types` so standard
LinkML tools (`SchemaView`, `linkml-lint`) load them directly offline.

**M2 — Specialisation is `is_a`, for classes and for slots.** Class `is_a`
yields `rdfs:subClassOf`; slot `is_a` yields `rdfs:subPropertyOf`. Every slot
in a schema imported by other domains carries an explicit `slot_uri` so
importing `slot_usage` blocks always target the owning namespace.

**M3 — Inherit, never restate.** Slots defined upstream (Gaia-X `license`,
`copyrightOwnedBy`, `name`, ...) are listed by name on the extending class, not
redeclared with `slot_uri`. They keep the upstream IRI in every artifact.

**M4 — Name collisions: unique LinkML name, published IRI and JSON term
unchanged.** Where two schemas in an import closure share a local name, `class_uri`
/ `slot_uri` preserve the published IRI (honoured under `--no-use-native-uris`)
and `alias` preserves the JSON-LD term. `envited-x/2026.12.16` ensures no
self-referential or same-namespace `skos:exactMatch` triples are emitted.

**M5 — Choices.** "Inline object or link" is slot-level `any_of` over the two
classes. "One of two profiles" and "at least one of" are class-level `any_of`
with `slot_conditions` (`GeodeticReferenceSystem`, `ositrace:Format`).

**M6 — Conditional constraints are `rules`.** The rule converter translates
conditional-required, conditional-absent, presence-implies-value, and nested
preconditions; `build_linkml_domain.sh` fails fast if `gen-shacl` skips a rule.

**M7 — Flat closed string choices use `range: string` + `equals_string_in:`.**
Following `docs/authoring/linkml-modelling-guidelines.md` Rule 1, flat closed
string vocabularies (`manifest:unit`, `georeference:heightSystem`, and all nine
ASAM OpenDRIVE / ASAM OSI / MCAP value sets in `ositrace`) use `range: string` +
`equals_string_in:` instead of LinkML `enums:`. This emits valid OWL 2 DL
`owl:DatatypeProperty` + `owl:oneOf` data ranges matching SHACL `sh:in` with
zero `#`-fragment OWL enum classes.

**M8 — Native LinkML ontology headers (zero runtime metadata imports, zero DCMI hacks).**
Every LinkML domain (`openlabel`, `manifest`, `georeference`, `envited-x`,
`ositrace`) uses LinkML's standard metamodel header slots: `id`, `name`,
`title` (`dcterms:title`), `description` (`rdfs:comment` / `skos:definition`),
`version` (`pav:version`, untagged), `license` (`dcterms:license`, untagged
string literal per `linkml/linkml#3546`), `source` (`dcterms:source` repository
IRI), `created_by` (`pav:createdBy` ASCS e.V. IRI), `contributors`
(`dcterms:contributor` IRIs), and `see_also` (`rdfs:seeAlso` IRIs including the
SHACL `/shapes` URL and normative specs), plus `annotations` only for W3C OWL 2
`owl:priorVersion` (IRI) and historical `dcterms:creator`. Redundant
`dcterms:references`, semantically backwards `dcterms:conformsTo` on OWL, and
hardcoded future release tags are omitted (also cutting G26 property-punning
clashes with Gaia-X in half). Header completeness and RDF term kinds are
enforced by `tests/integration/test_linkml_models.py`, without shipping a
runtime-imported metaclass ontology.

**M9 — Narrowing is stated where the value sits.** Because inline `manifest:Link`
nodes carry `@type: manifest:Link`, link role/category narrowings sit on the
owning properties (`hasManifestReference`, `hasLicense`, `hasArtifacts`,
`hasReferencedArtifacts`). Class-level constraints on monomorphic nested classes
(`FileMetadata`, `Dimensions`, `BoundingBox`, `LatLonCoordinate`, `Channel`,
`MovingObject`, `Event`, ...) live once on their class shapes and fire via RDFS
`rdfs:range` entailment without duplicating `range_expression` copies.

**M10 — Declare the prefixes a schema's shapes use, and no dead ones.** Only
prefixes actually referenced by the schema are declared (`sdo:` for
`https://schema.org/`, never unused `prov:` or `shex:`).

**M11 — Companion pure SHACL Core files for metamodel limits.** Cross-slot
ordering (`georeference-bounds.shacl.ttl`: `xMin <= xMax`, `yMin <= yMax`) and
two-hop property paths (`envited-x-constraints.shacl.ttl`: external
`SimulationAsset` manifests) live in small, pure W3C SHACL Core companion files,
matching `openlabel-vocabulary.shacl.ttl`.

**M12 — Canonical open vocabularies of named individuals (R5 resolved).**
`manifest:AccessRole` and `manifest:Category` stay open OWL classes. `manifest`
mints the four canonical base individuals (`manifest:isPublic`,
`manifest:isLicense`, `manifest:isManifest`, `manifest:isMiscellaneous`) via
`implements: [owl:NamedIndividual]`. `envited-x` v4 reuses those four canonical
IRIs and mints only its seven domain-specific additions (`isOwner`,
`isRegistered`, `isSimulationData`, `isDocumentation`, `isMedia`, `isMetadata`,
`isValidationReport`).

**M13 — Structural exemption for JSON-LD artifact metadata.** The JSON-LD
artifact condition (`iri`, `note`, `conformsTo` required when
`mimeType == application/ld+json`) sits on `ArtifactLink` and `manifest`'s
artifact properties (`hasLicense`, `hasArtifacts`, `hasReferencedArtifacts`),
leaving `hasManifestReference` exempt by structure.

**M14 — URI references vs resource IRIs (D5 resolved).** `manifest:filePath`
holds relative or remote archive paths as `UriReference` (`xsd:anyURI` literal)
so JSON-LD never resolves relative paths against a local document base. Links
to RDF resources (`manifest:iri`, `manifest:conformsTo`,
`ositrace:validationReport`) are RDF IRI nodes (`range: uri` with
`--xsd-anyuri-as-iri`).

**M15 — A property a class constrains is the domain's own.** Every property of
`manifest:Link` is in the `manifest` namespace, including `manifest:note` and
`manifest:conformsTo`, which map to `skos:note` and `dcterms:conformsTo` with
`broad_mappings`. Neither standard term can carry the constraint itself:
`skos:note` is an annotation property, which OWL 2 DL lets no class expression
restrict (gen-owl refuses it as a condition), and Gaia-X declares
`dcterms:conformsTo` a datatype property with string values, while a link
names the ontologies it conforms to by IRI. SHACL defines no `conformsTo`.

**M16 — Value formats follow the cited standard.** Geographic coordinates
(`lat`, `lon`, the bounding box) are `xsd:double`: `xsd:float` resolves a
longitude to metres only, and JSON-LD reads a JSON number with a fraction as
`xsd:double`. The context terms coerce every number; under a prefixed key
(`"georeference:lat": 52`) a whole number stays an `xsd:integer` and is
rejected. The other real-valued properties (`manifest:width`, `height`,
`depth`, the `ositrace` accuracies) are `xsd:float`, like those of the
hand-written domains. `georeference:state` takes any ISO 3166-2 code (`FR-2A`).
`manifest:filename` may lack an extension (`LICENSE`); a base32 `manifest:cid`
takes its letters in either case, a base16 one is whole bytes in the letter
case of its multibase prefix, and
`manifest:mimeType` takes the top-level types of the IANA registry. The MCAP
metadata of `ositrace` that ASAM OSI defines as `major.minor.patch` carries
that pattern (`osiTraceFormatVersion` is the `version` entry of the
`net.asam.osi.trace` record), and `zeroTime` requires a timezone.

---

## Resolved vs. open decisions

- **D5 (Resolved):** `manifest:filePath` is an `xsd:anyURI` literal;
  `manifest:iri`, `manifest:conformsTo`, and `ositrace:validationReport` are IRI
  nodes.
- **R5 (Resolved):** `envited-x` v4 reuses `manifest:isPublic`,
  `manifest:isLicense`, `manifest:isManifest`, and `manifest:isMiscellaneous`.
- **D11 (Open, low impact):** Renamed `envited-x` facet base classes (M4) lose
  bare JSON-LD context terms (`Content`, `Format`, ...); no instance uses bare
  class names (`alias` is slot-only in LinkML, G10). The context offers the
  LinkML names (`EnvitedXContent`, ...) as terms instead.
- **D12 (Open):** `georeference:BoundingBox` does not say which coordinate
  reference system its x and y values are in. Published assets store WGS 84
  longitude and latitude in degrees there, while `codeEPSG` names the projected
  system of the asset's data. Until that is decided the box has no value
  bounds, and `xMin <= xMax` rejects a box that crosses the antimeridian if x
  is a longitude.
- **D13 (Open):** the rule that a simulation asset's manifest lists simulation
  data, documentation, metadata and media is stated on `SimulationManifest`
  and again on `SimulationAsset.hasManifest`, because inline manifests are
  typed `envited-x:Manifest`. Typing them `envited-x:SimulationManifest` would
  state it once.
- **D14 (Open):** `ositrace` requires less of an MCAP description than ASAM
  OSI requires of the file. The five entries of the `net.asam.osi.trace` record
  (`osiTraceFormatVersion`, the minimum and maximum OSI and protobuf versions)
  and a channel's `protobufVersion` are optional, though mandatory in the file.
  Of the recommended entries, `zero_time` is `zeroTime` and `data_sources`
  corresponds to `usedDataSources` on `DataSource`; `creation_time`,
  `description` and `authors` have no property on `Format`. A single-channel
  `Format` need not state its `fileFormat`.
- **D15 (Open):** `manifest:filename` admits letters, digits, underscore,
  comma, whitespace and hyphen, with dots between such parts, so a name that
  starts with a dot or holds a parenthesis or a plus sign is rejected.
  `manifest:timestamp` needs no timezone, while every `ositrace` timestamp
  requires one.
- **Follow-up outside this repository:** EVES-003 and its example name
  `envited-x:isPublic`, `envited-x:isLicense`, `envited-x:isManifest`,
  `sh:conformsTo` and `skos:note`. In `manifest` v6 and `envited-x` v4 these
  are `manifest:isPublic`, `manifest:isLicense`, `manifest:isManifest`,
  `manifest:conformsTo` and `manifest:note`. The shapes are open, so a link is
  not rejected for carrying `sh:conformsTo` or `skos:note`; a JSON-LD artifact
  link is rejected when it lacks `manifest:conformsTo` or `manifest:note`.

---

## Generator gaps

<<<<<<< HEAD
| | Gap | Status / Consequence |
|---|---|---|
| G3 | gen-shacl narrows slot-level `exactly_one_of` to default range | Open; avoided via class-level `any_of` + explicit exclusions |
| G5 | `path_rule` / multi-hop property paths not rendered by gen-shacl | Open; covered by `envited-x-constraints.shacl.ttl` (two-hop external manifest path) |
| G6 | every class shape gets `sh:targetClass` | Open; benign for non-instantiated shapes |
| G8 | metamodel has no exclusive numeric bounds | **Closed in SHACL** on `manifest:Dimensions` via `minimum_value: 0` + class `none_of` excluding `maximum_value: 0` |
| G10 | `alias` applies to slots only, not classes | Open (D11) |
| G12 | `types.yaml` documents `uri` inconsistently with `shaclgen`/`rdflib_dumper` | Open upstream doc issue |
| G13 | `--exclude-imports` needs referenced prefixes declared locally | Mitigated by M10 + `build_linkml_domain.sh` unexpanded-CURIE gate |
| G14 | unconditional rules without preconditions are skipped | Mitigated by class expressions + `build_linkml_domain.sh` skip gate |
| G15 | slot-level `equals_string` on enum-ranged slots raises in gen-shacl | Mitigated by one-value `NamedIndividual` enums (`EnvitedXManifestCategoryEnum`, `EnvitedXLicenseCategoryEnum`) |
| G16 | metamodel lacks structured `foaf:Person` contributors; `owl:Ontology` `rdfs:label` is `name` | **Non-linguistic `@lang` & OWL 2 `owl:priorVersion` resolved in `envited-x/2026.12.16.3`**; structured agents remain open |
| G17 | gen-owl attached local metadata/ranges to foreign `slot_uri`s | **Resolved in `envited-x/2026.12.16.3`** via `--no-describe-external-properties` |
| G19 | gen-owl omits presence/cardinality inside anonymous class expressions (also when written as `minimum_cardinality`) | Open upstream; SHACL enforces full semantics. In OWL the JSON-LD artifact condition (M13), `GeodeticReferenceSystem`'s "EPSG code or name" and the two forms of `ositrace:Format` keep their value ranges but not what each alternative requires |
| G20 | metamodel lacks cross-slot comparison (`sh:lessThanOrEquals`) | Open upstream; covered by `georeference-bounds.shacl.ttl` and `openlabel-vocabulary.shacl.ttl` |
| G21 | `--message-template` omits `sh:message` on anonymous shapes | Open upstream |
| G22 | metamodel lacks distinct `owl:versionIRI` (`linkml/linkml#768`) | Open upstream; `registry_updater.py` uses versioned ontology IRI cleanly (R6 resolved) |
| G23–G24 | wrong `owl:onDatatype` on facets; `xsd:anyURI owl:equivalentClass xsd:string` | **Resolved in `envited-x/2026.12.15`** (`linkml/linkml#4380`) |
| G25 | `gen-shacl` names shapes after `class_uri`; `--use-native-names` swaps `sh:class` for `sh:node` | Open; `simulation-asset` shapes keep DCAT/PROV-O/SPDX names (`dcat:DatasetShape`, etc.) so `sh:class` checks stay intact |
| G27–G31 | OWL slot-condition range, XSD regex, literal enums, `any_of` property kind, mixed unions | **Resolved** (`envited-x/2026.12.03` + `equals_string_in` adoption per M7) |
| R7 | Oxigraph rewrites derived integer types (`xsd:nonNegativeInteger`, `xsd:int`, …) to `xsd:integer` | Open in store; `simulation-asset` types `dcat:byteSize` as `xsd:integer >= 0` |

---

## Harness

`scripts/compare_artifacts.py` (`just verify-linkml <domain>`) compares a
candidate artifact set against the committed one across five layers (`header`,
`vocab`, `context`, `shacl`, `probe`), plus automated OWL 2 DL & OWL/SHACL
consistency checks (`check_owl_shacl_sanity`: illegal XSD redefinitions, self
`skos:exactMatch`, `#`-fragment enum classes, OWL `ObjectProperty`-vs-literal
contradictions, and language-tagged technical header literals).
