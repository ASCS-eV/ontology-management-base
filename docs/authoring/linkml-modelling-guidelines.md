# LinkML modelling guidelines

These rules govern the LinkML schemas in `linkml/<domain>/`. A schema states what a construct is meant to express with the LinkML element designed for it. The generators alone produce the generated artifacts: no step adds, removes or rewrites a term of their output.

## Rule 1: model taxonomies as single-parent OWL classes, not enums

Represent semantic taxonomies (weather conditions, road types, road users, manoeuvres) as single-parent `classes:` hierarchies rather than LinkML `enums:`.

- Class hierarchies support RDFS child-to-parent entailment (a query for `WeatherRain` finds `RainTypeDynamic` automatically).
- Instances combine multiple independent tags on `hasTag` cleanly without enum-punning collisions.
- Reserve `enums:` for named individuals (Rule 8) and for structural JSON Schema models (`<domain>-schema.yaml`) where an external file format mandates exact string tokens (for example `include` and `exclude` in `openlabel-schema.yaml`).

## Rule 2: class and slot naming

- **Classes:** singular `UpperCamelCase` nouns (`Scenario`, `WeatherRain`, `QuantitativeValue`). Do not append `Enum` to semantic taxonomy classes.
- **Slots:** `lowerCamelCase` descriptive names (`hasTag`, `weatherRainValue`, `weatherRainRange`).
- **Paired scalar and range slots:** quantify a numeric tag with `{stem}Value` (scalar datatype) and `{stem}Range` (`range: QuantitativeValue`, multivalued). Always pair bounded scalar slots with matching `minValue` and `maxValue` bounds in SHACL. In JSON-LD instances, serialize fractional `xsd:decimal` values as JSON strings (`"3.5"`) per W3C JSON-LD 1.1 section 8.2.2; unquoted JSON floats expand to `xsd:double` scientific notation (`3.5E0`), which is ill-typed under XSD 1.1 `xsd:decimal`.
- **No IRI punning:** never give a class and a slot the same local name.

## Rule 3: keep constraints on your own IRIs

Never attach `domain:` or SHACL constraints to an external `class_uri` or `slot_uri` (such as `schema:QuantitativeValue` or `schema:unitText`).

- A `class_uri` pointing to a shared external class causes your SHACL shape to judge every other domain's instances of that class when validated together.
- A `domain:` on an external `slot_uri` emits an `rdfs:domain` triple that types every other domain's uses of that property.
- A slot that a class requires must not take an annotation property such as `skos:note` as `slot_uri`: OWL 2 DL lets no class expression restrict an annotation property, and `gen-owl` then declares `skos:note` an `owl:DatatypeProperty`.

Define your own local class or slot IRI and link the external concept with a mapping (`exact_mappings`, or `broad_mappings` where the local term is narrower, as `manifest:note` is to `skos:note`):

```yaml
classes:
  QuantitativeValue:
    exact_mappings:
      - sdo:QuantitativeValue
slots:
  unitText:
    exact_mappings:
      - sdo:unitText
    range: string
```

`tests/integration/test_cross_domain_shapes.py` checks cross-domain isolation.

## Rule 4: concrete `any_of` unions on typed object slots

When an object slot targets a superclass that only its subclasses give meaning, OWL `rdfs:range` entails that type onto any blank node or IRI, which would let empty objects `{}` or bare strings pass `sh:class`. Add native LinkML `any_of` over the concrete subclasses so `gen-shacl` emits `sh:or`, and use `slot_usage` on narrower subclasses when only a subset of target classes applies.

Do not set `abstract: true` on a class that other ontologies or extension vocabularies extend (`openlabel:Tag`, `envited-x:Content`): `gen-shacl` rejects an instance of an abstract class unless it also has the type of a subclass that the schema or the data declares.

## Rule 5: honest SKOS mappings and aliases

Link evolved versions to prior vocabularies using truthful W3C SKOS relations:

- `exact_mappings` (`skos:exactMatch`): concepts are interchangeable in both directions. Never emit more than one `exact_mappings` target in the same target namespace (SKOS transitivity collapses distinct targets).
- `broad_mappings` (`skos:broadMatch`): the new class is narrower than the legacy class.
- `narrow_mappings` (`skos:narrowMatch`): the new class is broader than the legacy class.
- `close_mappings` (`skos:closeMatch`): scope or physical units shifted between versions.
- `aliases` (`skos:altLabel`): record only former released identifiers that directly renamed to this class; never put a broader split parent in a narrower child's `aliases`.

## Rule 6: prefix isolation for cross-version mappings

`gen-jsonld-context` emits every prefix declared under `prefixes:` into `<domain>.context.jsonld`. Never bind a short current-sounding prefix (such as `openlabel:`) to an older ontology version inside a newer schema, or compact instance data will resolve that prefix to the older namespace. Use explicit versioned mapping prefixes (for example `openlabel_v1:`).

Declare the prefixes the schema's CURIEs use and those that instance data needs in the context, and no other. Bind `sdo:` to `https://schema.org/`: LinkML's built-in types bind `schema:` to `http://schema.org/`. `gen-owl` and `gen-shacl` write a `class_uri`, `slot_uri` or mapping whose prefix is declared nowhere as an unexpanded CURIE (`<nowhere:Thing>`), without a warning; the build fails on one.

## Rule 7: citations, pure ASCII, and no dead directives

- Keep LinkML YAML pure ASCII.
- Put normative standard citations (`ISO 34503:2023, 10.2.4`, `PAS 1883:2025, 5.2`, `ISO 34504:2024, 4.4.5.3 b)`) in `comments:`, not embedded in prose `description:` strings.
- Omit `inlined: true` and `inlined_as_list: true` on semantic-only models that do not generate a structural JSON Schema (`gen-owl`, `gen-shacl`, and `gen-jsonld-context` ignore them).
- Avoid `range_expression` on `QuantitativeValue` slots when targeting OWL-RL consumers: `gen-owl` translates `range_expression` into anonymous `owl:intersectionOf` ranges that slow OWL-RL reasoning. State what every `QuantitativeValue` must satisfy on the class.

## Rule 8: closed string sets and named individuals

A flat closed set of string values is a `range: string` slot with `equals_string_in:` (`manifest:unit`, `georeference:heightSystem`, the ASAM OpenDRIVE, ASAM OSI and MCAP value sets of `ositrace`). `gen-owl` renders it as an `owl:DatatypeProperty` whose range lists the literals with `owl:oneOf`, and `gen-shacl` as `sh:in` over the same literals. An enum without `meaning`s does not fit data that holds strings: `gen-owl` renders it as a class with one `#`-fragment class per value and its slot as an `owl:ObjectProperty`, while `gen-shacl` lists string literals in `sh:in`.

An open vocabulary of named individuals stays a class (`manifest:AccessRole`, `manifest:Category`). A domain declares its individuals in an enum with `implements: [owl:NamedIndividual]`, where `meaning` is the individual's IRI and `instantiates` the class it belongs to.

- A domain reuses the individuals another domain defines and declares only its own: `envited-x` takes `manifest:isPublic`, `manifest:isLicense`, `manifest:isManifest` and `manifest:isMiscellaneous` from `manifest`.
- A slot narrowed to the individuals of one kind takes a subclass of the vocabulary class as range (`manifest:LicenseCategory`, which the individual `instantiates`). A slot narrowed to a single individual takes a one-value enum (`EnvitedXManifestCategoryEnum`).

## Rule 9: imports and inheritance

- Import a dependency by its ontology IRI (`https://w3id.org/ascs-ev/envited-x/manifest/v6`) and map that IRI to the local schema in `linkml/<domain>/importmap.json`. `gen-owl` writes the same IRI as `owl:imports`, and no import-only prefix reaches the JSON-LD context.
- A schema that depends on no other domain (`openlabel`, `manifest`, `georeference`) imports only `linkml:types`, so `SchemaView` and `linkml-lint` load it offline without an import map.
- Never restate a class or slot that another ontology owns. List an inherited slot by name on the extending class (the Gaia-X `license`, `copyrightOwnedBy`, `name`); it keeps the upstream IRI in every artifact.
- Specialise with `is_a`: on a class it gives `rdfs:subClassOf`, on a slot `rdfs:subPropertyOf`.
- Give every slot an explicit `slot_uri` in a schema that other domains import, so that an importing `slot_usage` targets the owning namespace.

## Rule 10: name collisions

LinkML element names are global across an import closure. Where two schemas of one closure use the same local name, give the element a unique LinkML name and keep what is published:

- `class_uri` and `slot_uri` keep the IRI. The build passes `--no-use-native-uris`, which makes `gen-owl` honour them.
- `alias` keeps the JSON-LD term of a slot (`manifestConformsTo` is `conformsTo` in the context).
- `gen-jsonld-context` reads `alias` on slots only. The context term of a renamed class is its LinkML name (`EnvitedXManifest`, `EnvitedXContent`), mapped to the published IRI, so instances name such a class by its prefixed IRI (`envited-x:Manifest`).

## Rule 11: choices and conditions

- **An inline object or a link to one** is a slot-level `any_of` over the two classes (`hasResourceDescription`: a `ResourceDescription` or a `Link`).
- **One of two forms, or at least one of several properties,** is a class-level `any_of` with `slot_conditions` (`GeodeticReferenceSystem`: an EPSG code or a name; `ositrace:Format`: single-channel or multi-channel). `gen-shacl` renders it as `sh:or`, which is SHACL Core. A node that meets no alternative is reported against the `sh:or` with every alternative listed, not against the property it lacks. `gen-shacl` writes the `description` of an alternative as its `sh:message` (`ositrace:Format`).
- **A condition on another property** ("a JSON-LD artifact states an IRI") is a class-level `any_of` of the negated condition, written with `none_of`, and the consequence (`ArtifactLink`). `gen-shacl` renders it as `sh:or` over `sh:not`. A `rules:` entry states the same, but `gen-shacl` writes a rule as a SHACL-SPARQL constraint, an optional part of SHACL that not every processor implements. The shapes of `manifest`, `georeference`, `envited-x` and `ositrace` use SHACL Core only, and no schema of these domains has a `rules:` entry.
- **A condition that a class names and a slot also applies** is written once and shared through a YAML anchor (`SimulationManifest` and `SimulationAsset.hasManifest` in `envited-x.yaml`).
- **A condition on a resource that a link names** is a `range_expression` on the property that holds the IRI (`SimulationAsset.hasManifest`: the manifest behind `iri`). It is one member of an `any_of` whose other member, a `none_of`, admits an IRI that the validated data does not describe.
- **An order of two properties** ("`xMin` is at most `xMax`") is an annotation with the SHACL property pair constraint on the first slot, in the `slot_usage` of the class (`BoundingBox`: `sh:lessThanOrEquals: georeference:xMax`), and `--include-annotations` in `SHACL_EXTRA_FLAGS`. `gen-shacl` writes it into the property shape. On the slot itself `gen-owl` would write it into the ontology as a text.

The build fails when `gen-shacl` reports that it skipped a rule or a class-level expression. `gen-shacl` leaves out a slot-level `exactly_one_of`, `none_of` and `all_of` and a `path_rule` without a report, so none of them is used: state a choice or a combination at class level.

## Rule 12: state a constraint where the value sits

- What a nested value must satisfy is stated once, on its class (`FileMetadata`, `Dimensions`, `BoundingBox`, `LatLonCoordinate`, `Channel`). The class shape reaches an untyped nested node because the validator applies RDFS inference by default, which types the node by `rdfs:range`.
- A narrowing that depends on where the value hangs is stated on the owning slot with `range_expression`. Every link is a `manifest:Link`, so `hasLicense` requires the license category there and `hasManifestReference` the manifest category. Rule 7 names the exception for `QuantitativeValue` slots.

## Rule 13: URI references and links to resources

- A link to a resource is `range: uri` (`manifest:iri`, `manifest:conformsTo`, `ositrace:validationReport`). Its value is an IRI node in RDF: an `owl:ObjectProperty`, `sh:nodeKind sh:IRI` in the shape and `"@type": "@id"` in the context.
- A file location that may be relative is a type derived from `string` with `uri: xsd:anyURI` (`UriReference` for `manifest:filePath`). It stays an `xsd:anyURI` literal, so a JSON-LD processor never resolves it against the base of the document.

## Rule 14: value formats and patterns

- A slot takes the datatype, the bounds and the lexical form of the standard it cites, and names the clause in `comments:` (Rule 7).
- Anchor a `pattern` at both ends and write it so that a long value that does not match is rejected in linear time: pySHACL matches with Python's `re`, where a pattern such as `.*Z$` takes quadratic time. `test_generated_patterns_reject_a_long_value_quickly` runs every generated `sh:pattern` against long values.
- A `pattern` that excludes a control character names the characters it allows (`manifest:filename`). A character such as NUL cannot stand in an XML Schema or XPath regular expression, so a class that names the excluded characters has no form that every engine reads. A `structured_pattern` with a character class from `settings` keeps such a pattern readable.
- A `pattern` on a slot whose range is not a string type is a SHACL constraint only (`manifest:timestamp`): OWL 2 has no pattern facet for `xsd:dateTime`, and `gen-owl` reports that it leaves the facet out.

## Rule 15: no constraint outside the schema

State a constraint in the schema, not in a script, the data loader, the validator or a hand-written SHACL file. The shapes of `manifest`, `georeference`, `envited-x` and `ositrace` are the generated ones only.

One hand-written file sits next to generated shapes, `artifacts/openlabel/openlabel-vocabulary.shacl.ttl`: no undeclared class or property, no node typed with two unrelated classes, no vocabulary term used as an instance. These are checks on nodes of any class, which an open class shape cannot make; the file states them as SHACL-SPARQL constraints on SHACL-AF SPARQL targets. It declares its own ontology, `<ontology IRI>/shapes/vocabulary`, which imports the domain ontology.

## Rule 16: ontology header

The header of a generated ontology comes from the schema's own metadata elements:

| The header states | Schema element | Triple on the ontology |
|---|---|---|
| The ontology and its version | `id`, with the version as last segment (`.../manifest/v6`) | the ontology IRI |
| Its version label | `version` | `pav:version`, a literal |
| The version it replaces, where there is one | `annotations: owl:priorVersion` | `owl:priorVersion`, an IRI |
| Its short name and its title | `name`, `title` | `rdfs:label`, `dcterms:title` |
| What it describes | `description` | `rdfs:comment`; `skos:definition` in `openlabel`, which keeps the default metadata profile of `gen-owl` |
| Its licence | `license` | `dcterms:license`, a literal that holds the licence IRI |
| The repository it is developed in | `source` | `dcterms:source`, an IRI |
| The organisation that maintains it | `created_by` | `pav:createdBy`, an IRI |
| The team that first wrote it, where it differs | `annotations: dcterms:creator` | `dcterms:creator`, a text |
| Its contributors | `contributors`, one GitHub account each | `dcterms:contributor`, IRIs |
| Its shapes and the specifications it implements | `see_also`, with `<ontology IRI>/shapes` | `rdfs:seeAlso`, IRIs |
| The ontologies it builds on | `imports` | `owl:imports` |

- The ontology IRI carries the version, so the header states no `owl:versionIRI`: it would repeat the ontology IRI.
- The release an ontology version is published with is recorded in `docs/registry.json`, not in the header.
- The header names its shapes with `rdfs:seeAlso`. It states no `dcterms:conformsTo`, because an ontology does not conform to its shapes, and no `dcterms:identifier`, because the ontology IRI is the identifier.

`test_ontology_header_meets_metadata_purpose` checks, for every generated ontology, that it is typed `owl:Ontology` only, which values are IRIs and which are literals without a language tag, and that the three properties named above are absent.
