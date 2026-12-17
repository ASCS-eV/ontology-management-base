# LinkML modelling guidelines

These rules govern LinkML schemas in `linkml/<domain>/`. They reflect the active patterns used in `linkml/openlabel/` and `linkml/openlabel-v2/` and apply to other domain ontologies as they migrate to LinkML.

## Rule 1: model taxonomies as single-parent OWL classes; use string value sets for flat choices

Represent multi-level semantic taxonomies (weather conditions, road types, road users, manoeuvres) as single-parent `classes:` hierarchies so RDFS child-to-parent entailment works (`WeatherRain` finds `RainTypeDynamic`) and independent tags combine cleanly on `hasTag`.

For flat, non-hierarchical closed value sets:

- In OWL/SHACL semantic models (`<domain>.yaml`), use `range: string` with `equals_string_in:` (and `equals_string:` in `slot_usage` when narrowing a subclass). LinkML generates a clean `owl:DatatypeProperty` (no `#`-fragment enum classes), a 1-line JSON-LD context entry, and `sh:datatype xsd:string` + `sh:in (...)` + `sh:nodeKind sh:Literal`, eliminating nested objects and nested `@type` wrappers (`"behaviourActor": "SubjectVehicle"`, `"trafficSpecialVehicleValue": ["Ambulance"]`).
- Reserve LinkML `enums:` for structural JSON Schema models (`<domain>-schema.yaml`) where an external file format mandates exact string tokens (for example `include` and `exclude` in `openlabel-schema.yaml`).

## Rule 1b: compact JSON-LD — omit nested `@type` on monomorphic objects

Keep instance JSON-LD as compact as possible by putting `@type` only where RDF cannot infer the concrete class from the property range:

- **Omit nested `@type` on monomorphic object properties** whose `rdfs:range` is a single concrete class (for example `weatherRainRange` -> `QuantitativeValue`, `hasFormat` -> `Format`). Under default RDFS inference, `rdfs:range` entails `rdf:type` automatically: write `{"minValue": "0.5", "maxValue": "2.5"}`, not `{"@type": "QuantitativeValue", ...}`.
- **Flatten non-hierarchical choices to `range: string` + `equals_string_in:`** (`sh:in`) instead of nested typed objects.
- **Keep nested `@type` only on polymorphic OWL class hierarchies** (`hasTag` -> `Tag` subclasses, `trafficAgentTypeValue` -> `RoadUser` subclasses) where the subtype itself carries the domain meaning and enables RDFS entailment.

## Rule 2: class and slot naming

- **Classes:** singular `UpperCamelCase` nouns (`Scenario`, `WeatherRain`, `QuantitativeValue`). Do not append `Enum` to semantic taxonomy classes.
- **Slots:** `lowerCamelCase` descriptive names (`hasTag`, `weatherRainValue`, `weatherRainRange`).
- **Paired scalar and range slots:** quantify a numeric tag with `{stem}Value` (scalar datatype) and `{stem}Range` (`range: QuantitativeValue`, multivalued). Always pair bounded scalar slots with matching `minValue` and `maxValue` bounds in SHACL. In JSON-LD instances, serialize fractional `xsd:decimal` values as JSON strings (`"3.5"`) per W3C JSON-LD 1.1 section 8.2.2; unquoted JSON floats expand to `xsd:double` scientific notation (`3.5E0`), which is ill-typed under XSD 1.1 `xsd:decimal`.
- **No IRI punning:** never give a class and a slot the same local name.

## Rule 3: keep constraints on your own IRIs (issue #138)

Never attach `domain:` or SHACL constraints to an external `class_uri` or `slot_uri` (such as `schema:QuantitativeValue` or `schema:unitText`).

- A `class_uri` pointing to a shared external class causes your SHACL shape to judge every other domain's instances of that class when validated together.
- A `domain:` on an external `slot_uri` emits an `rdfs:domain` triple that types every other domain's uses of that property.

Define your own local class or slot IRI and link the external concept with `exact_mappings`:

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

When an object slot targets an abstract superclass, OWL `rdfs:range` entails that type onto any blank node or IRI, which would let empty objects `{}` or bare strings pass `sh:class`. Add native LinkML `any_of` over the concrete subclasses so `gen-shacl` emits `sh:or`, and use `slot_usage` on narrower subclasses when only a subset of target classes applies.

## Rule 5: honest SKOS mappings and aliases

Link evolved versions to prior vocabularies using truthful W3C SKOS relations:

- `exact_mappings` (`skos:exactMatch`): concepts are interchangeable in both directions. Never emit more than one `exact_mappings` target in the same target namespace (SKOS transitivity collapses distinct targets).
- `broad_mappings` (`skos:broadMatch`): the new class is narrower than the legacy class.
- `narrow_mappings` (`skos:narrowMatch`): the new class is broader than the legacy class.
- `close_mappings` (`skos:closeMatch`): scope or physical units shifted between versions.
- `aliases` (`skos:altLabel`): record only former released identifiers that directly renamed to this class; never put a broader split parent in a narrower child's `aliases`.

## Rule 6: prefix isolation for cross-version mappings

`gen-jsonld-context` emits every prefix declared under `prefixes:` into `<domain>.context.jsonld`. Never bind a short current-sounding prefix (such as `openlabel:`) to an older ontology version inside a newer schema, or compact instance data will resolve that prefix to the older namespace. Use explicit versioned mapping prefixes (for example `openlabel_v1:`).

## Rule 7: scientific citations, design-decision headers, pure ASCII, and no dead directives

Model LinkML schemas using a hybrid documentation style: YAML `#` comments for human provenance and architectural rationale (readable in source), paired with structured LinkML annotations (`comments:`, `see_also:`, `notes:`) that survive generation into OWL, SHACL, and `PROPERTIES.md`.

- **Top-of-file bibliography (`# SPECIFICATION REFERENCES`):** Place a numbered/keyed bibliography block directly above `prefixes:` listing every cited standard with its bracketed key, full title, edition/date, canonical catalogue URL, local reference path (when applicable), and verification status (distinguishing verified texts from provisional drafts):

  ```yaml
  # ============================================================================
  # SPECIFICATION REFERENCES
  # ============================================================================
  # [ISO 34503:2023]  ISO 34503:2023 - Road Vehicles - Test scenarios for
  #                   automated driving systems - Specification for operational
  #                   design domain
  #                   https://www.iso.org/standard/78952.html
  #                   Status: Verified against ISO/FDIS 34503:2023
  # [BSI Flex 1891 v1.0:2025-01, draft]
  #                   BSI Flex 1891 v1.0:2025-01 - Behaviour taxonomy for ADS
  #                   https://knowledge.bsigroup.com/products/behaviour-taxonomy-for-automated-driving-system-ads-applications-specification
  #                   Status: UNVERIFIED DRAFT - pending published text
  ```

- **Top-of-file rationale (`# DESIGN DECISIONS`):** Document schema-wide architectural choices right below the bibliography (why classes instead of enums, prefix isolation, why SHACL Core bounds live in `<domain>-vocabulary.shacl.ttl`, upstream generator links), plus section dividers (`# === ... ===`) and short `#` rationale notes above non-obvious classes or slots.
- **Structured per-term citations (`comments:` and `see_also:`):** Because LinkML strips YAML `#` comments during generation, put one machine-readable citation per list entry in `comments:` using `[Standard Edition] clause` (for example `[ISO 34503:2023] 10.2.4` or `[BSI Flex 1891 v1.0:2025-01, draft] 5.2.2 a)`). Keep `description:` crisp human prose without raw clause dumps (it renders directly into `PROPERTIES.md` and Class Explorer pages). Populate `see_also:` uniformly with the canonical URL for every standard cited in `comments:`, and use `notes:` (`skos:editorialNote`) only for migration or semantic caveats.
- **Pure ASCII and no dead directives:** Keep LinkML YAML pure ASCII. Omit `inlined: true` and `inlined_as_list: true` on semantic-only models that do not generate a structural JSON Schema (`gen-owl`, `gen-shacl`, and `gen-jsonld-context` ignore them).
- **Avoid `range_expression` on `QuantitativeValue` slots when targeting OWL-RL consumers:** `gen-owl` translates `range_expression` into anonymous `owl:intersectionOf` ranges that slow OWL-RL reasoning. Express shared `QuantitativeValue` range bounds with pure SHACL Core `sh:targetObjectsOf` shapes in `<domain>-vocabulary.shacl.ttl` and pin parity in unit tests.
