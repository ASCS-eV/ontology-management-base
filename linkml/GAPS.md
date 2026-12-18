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
| manifest | G16 (structured `foaf:Person` agents); G19 (presence in OWL anonymous expressions); G21 (anonymous shape `sh:message`); G22 (distinct `owl:versionIRI`) |
| georeference | D17 (PROJ string and frame offset not carried); G16; G19 (the OWL of `GeodeticReferenceSystem` does not state "EPSG code or name"); G20 (`xMin <= xMax`, `yMin <= yMax` enforced via `georeference-bounds.shacl.ttl`); G22 |
| envited-x | G5 (two-hop external manifest path enforced via `envited-x-constraints.shacl.ttl`); G10 (class terms of the context carry the LinkML name, D11); G16; G19; G21; G22 |
| ositrace | D16 (a single-channel `version` holds two versions in one string); G16; G19 (the OWL of `Format` does not state which properties each of its two forms requires); G22 |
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
`manifest:filename` is one path component: a POSIX filename, further
restricted. It holds no slash, as in POSIX, and no backslash, and at least one
character that is neither a dot nor whitespace, so `LICENSE`, `.gitignore` and
`report (final)+v2.pdf` are names while `docs/README.md`, `.` and `..` are
not. Not checked: NUL, which POSIX excludes as well; `xsd:string` has no such
character, but neither the pattern nor pySHACL rejects it. A base32
`manifest:cid` takes its letters in either case, a base16 one is whole bytes
in the letter case of its multibase prefix, and `manifest:mimeType` takes the
top-level types of the IANA registry. A point in time carries a timezone, as
XML Schema `dateTimeStamp` requires: `manifest:timestamp` and the `ositrace`
times (`startTime`, `stopTime`, `time`, `zeroTime`, `creationTime`). The value
is an `xsd:dateTime` whose lexical form ends in the timezone of
`dateTimeStamp`, `Z` or an offset within 14:00 of UTC; a literal typed
`xsd:dateTimeStamp` is not accepted. The pattern meets the lexical form as the
SHACL processor keeps it, and the rest of that form is as strict as the
processor's `xsd:dateTime` check: pySHACL with the pinned rdflib normalises
the value first and so accepts `+0200` as `+02:00`. The requirement is in the
shapes only: OWL 2 has no pattern facet for `xsd:dateTime`, so the OWL range
of these properties is `xsd:dateTime`. A version that ASAM OSI defines as
`major.minor.patch` carries that pattern.

**M17 — Coordinate systems are those of ASAM.** ASAM OpenDRIVE (8.2, 8.5) and
ASAM OSI (coordinate systems, `osi3::GroundTruth`) describe one arrangement,
which `georeference` follows:

| | In ASAM | In `georeference` |
|---|---|---|
| The asset's own coordinates | inertial x/y/z (OpenDRIVE), global (OSI): right-handed after ISO 8855, in metres; with a geographic reference x east, y north, z up (OpenDRIVE 8.2; OSI names easting, northing, up as its default orientation) | not held; `heightSystem` says what z measures |
| Their coordinate reference system | the projection of a PROJ string: `<geoReference>`, `proj_string` | `codeEPSG`, the code of a projected coordinate reference system, or `coordinateSystemName` for a custom projection or a local Cartesian system |
| A geographic position | `osi3::GeodeticPosition`: longitude in [-180, 180] and latitude in [-90, 90], decimal degrees regarding WGS 84 | `LatLonCoordinate` (`hasOrigin`, `hasViewPoint`) with the same unit, datum and ranges |
| The extent | header `west`, `south`, `east`, `north`: minimum and maximum inertial x and y | `BoundingBox`: `xMin`, `yMin`, `xMax`, `yMax` on the same axes |

The bounding box takes its axes from OpenDRIVE (x east, y north) and its values
from OSI: x is a longitude and y a latitude in decimal degrees regarding
WGS 84, bounded like `lon` and `lat`. It is not in the metres of the inertial
system, because an extent in metres can only be placed on the earth with the
projection and the frame offset of that one asset, while an extent in degrees
compares across assets. With `xMin <= xMax` a box does not cross the
antimeridian. A box whose values leave the ranges of a longitude and a
latitude is rejected. Not checked: that values inside those ranges are degrees
and not metres, which an asset centred on its origin may have, and that
longitude and latitude are not swapped. `hasOrigin` is the geographic position
of the origin of the inertial system. OpenDRIVE recommends centring the data
on that origin, so it is often the centre of the asset, but it may lie outside
the bounding box. `codeEPSG` names a coordinate reference system, not a
projection method: 32632 for inertial coordinates in UTM zone 32N, and 4326
only for data given in latitude and longitude.

**M18 — The metadata of a multi-channel trace file sits on the facet it
describes.** ASAM OSI stores it in the MCAP metadata record
`net.asam.osi.trace` and in the metadata map of each channel record. What the
file must hold is required, what it should hold is optional:

| In the file | In `ositrace` |
|---|---|
| `version` | `Format.osiTraceFormatVersion`, required |
| `min_osi_version`, `max_osi_version` | `Format.minOsiVersion`, `Format.maxOsiVersion`, required |
| `min_protobuf_version`, `max_protobuf_version` | `Format.minProtobufVersion`, `Format.maxProtobufVersion`, required |
| `zero_time` | `Format.zeroTime` |
| `creation_time` | `DataSource.creationTime` |
| `authors` | `DataSource.authors`, one value per entity |
| `data_sources` | `DataSource.usedDataSources`, one value per source |
| `description` | `schema:description` (the Gaia-X `description`) of the asset's `envited-x:ResourceDescription` |
| channel `topic` | `Channel.topic`, required |
| name of the channel's schema record (`osi3.SensorView`) | `Channel.messageType` (`SensorView`), required |
| `net.asam.osi.trace.channel.osi_version` | `Channel.osiVersion`, required |
| `net.asam.osi.trace.channel.protobuf_version` | `Channel.protobufVersion`, required |
| `net.asam.osi.trace.channel.description` | `Channel.description` |
| `compression` of each chunk record (MCAP) | `Format.compression`, one value per compression in use; MCAP's empty string is `uncompressed` |
| `channel_message_counts` of the statistics record (MCAP) | `Channel.numberOfMessages` |

Every `Format` states its `fileFormat`, which tells its two forms apart. `OSI`
or `TXTH` has `formatType` and `version` and none of what only a multi-channel
file holds: no channel, no `compression` and none of the five version entries
(ASAM OSI: the single-channel formats "do not contain any additional
information, like meta-data"). `MCAP` has at least one channel and the five
required entries, and neither `formatType` nor `version`: its channels state
their message types and versions. Besides `fileFormat` only `zeroTime` is open
to both forms. That is a choice of this model: a single-channel file does not
hold it, but its timestamps have a time 0 that the publisher may know. It sits
on `Format` as the time base that the timestamps are read against.
`creationTime` is when the recording system started to write, in real time;
`Content.startTime` is the
first moment the trace describes, which may be simulated, and
`manifest:timestamp` belongs to any one file of the asset. A `Channel` is an
OSI channel; an MCAP file may hold further channels without ASAM OSI messages,
which are not described. `numberFrames` follows the ASAM OSI trace file naming
convention: the messages of a single-channel file and, for a multi-channel
file, the largest number of messages in one channel. Not checked: that `topic`
is unique among the channels of a file, that a minimum version does not exceed
its maximum, that `numberOfChannels` equals the number of channels listed, and
that `numberFrames` equals the largest `numberOfMessages`.

The five required entries are conditions of the multi-channel form (M5), so a
description that lacks one is reported as meeting neither form, with both forms
listed, and not with the entry it lacks. A LinkML rule ("if `fileFormat` is
`MCAP`, then ...") reports the entry, but gen-shacl writes a rule as a
SHACL-SPARQL constraint, an optional part of SHACL that not every processor
implements. What a form requires is therefore written as the form, in SHACL
Core, like all shapes of manifest, georeference, envited-x and ositrace; rules
(M6) are for conditions that are not a choice between forms.

**M19 — A rule that a class names and a property applies is written once.**
`envited-x:SimulationManifest` names the rule that a simulation asset's
manifest lists simulation data, documentation, metadata and media, so that the
hand-written domains and `envited-x-constraints.shacl.ttl` can refer to its
shape. `SimulationAsset.hasManifest` applies the same rule to an inline
manifest, which keeps the type `envited-x:Manifest`. In its default naming,
which this build uses (not `--use-native-names`), gen-shacl writes `is_a` in a
range expression as `sh:class`, which requires the type, so both places share
one YAML anchor in `envited-x.yaml`.

---

## Resolved vs. open decisions

- **D5 (Resolved):** `manifest:filePath` is an `xsd:anyURI` literal;
  `manifest:iri`, `manifest:conformsTo`, and `ositrace:validationReport` are IRI
  nodes.
- **R5 (Resolved):** `envited-x` v4 reuses `manifest:isPublic`,
  `manifest:isLicense`, `manifest:isManifest`, and `manifest:isMiscellaneous`.
- **D11 (Resolved):** the JSON-LD context offers the `envited-x` facet base
  classes under their LinkML names (`EnvitedXContent`, `EnvitedXFormat`, ...),
  not under the bare names (`Content`, `Format`, ...), because `alias` applies
  to slots only (G10). Instances type a facet with its prefixed class
  (`ositrace:Content`), so no instance needs the bare term.
- **D12 (Resolved):** `georeference:BoundingBox` is the geographic extent of
  the asset in decimal degrees regarding WGS 84, on the axes of ASAM OpenDRIVE
  and with the values of `osi3::GeodeticPosition` (M17).
- **D13 (Resolved):** an inline manifest keeps the type `envited-x:Manifest`;
  the rule for a simulation asset's manifest is written once and shared by
  `SimulationManifest` and `SimulationAsset.hasManifest` (M19).
- **D14 (Resolved):** `ositrace` requires in the description of a
  multi-channel trace file the metadata entries that ASAM OSI makes mandatory
  in the file and at least one OSI channel, and has a property for each
  recommended entry (M18).
- **D15 (Resolved):** `manifest:filename` is one path component and
  `manifest:timestamp` carries a timezone (M16).
- **D16 (Open):** a single-channel `Format` writes the OSI version and the
  protobuf version in one `version` string (`3.6.0/3.20.0`), the form of the
  `formatType` and `version` pair that the hdmap, scenario, environment-model
  and surface-model format facets have as well, while a `Channel` states them
  apart as `osiVersion` and `protobufVersion` with the `major.minor.patch`
  pattern. `version` has no pattern.
- **D17 (Open):** `georeference` names the coordinate reference system of an
  asset by EPSG code or by name. It carries neither the PROJ string nor the
  frame offset (x, y, z, heading) that ASAM OpenDRIVE (`<geoReference>`,
  `<offset>`) and ASAM OSI (`proj_string`, `proj_frame_offset`) use to place
  inertial coordinates on the earth; they stay in the asset's files.
- **Follow-up outside this repository:** EVES-003 and its example name
  `envited-x:isPublic`, `envited-x:isLicense`, `envited-x:isManifest`,
  `sh:conformsTo` and `skos:note`. In `manifest` v6 and `envited-x` v4 these
  are `manifest:isPublic`, `manifest:isLicense`, `manifest:isManifest`,
  `manifest:conformsTo` and `manifest:note`. The shapes are open, so a link is
  not rejected for carrying `sh:conformsTo` or `skos:note`; a JSON-LD artifact
  link is rejected when it lacks `manifest:conformsTo` or `manifest:note`.

---

## Generator gaps

| | Gap | Status / Consequence |
|---|---|---|
| G3 | gen-shacl narrows slot-level `exactly_one_of` to default range | Open; avoided via class-level `any_of` + explicit exclusions |
| G5 | `path_rule` / multi-hop property paths not rendered by gen-shacl | Open; covered by `envited-x-constraints.shacl.ttl` (two-hop external manifest path) |
| G6 | every class shape gets `sh:targetClass` | Open; benign for non-instantiated shapes |
| G8 | metamodel has no exclusive numeric bounds | **Closed in SHACL** on `manifest:Dimensions` via `minimum_value: 0` + class `none_of` excluding `maximum_value: 0` |
| G10 | `alias` applies to slots only, not classes | Open upstream; the context offers the LinkML names (D11) |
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
