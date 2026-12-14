# HDMap Ontology & SHACL Validation

## Overview

This folder enables users to **describe** a High-Definition Map (HDMap) and **check** that the description is valid.

- The **HDMap model** (ontology) defines the key concepts relevant to an HD map (road types, lane types, traffic direction, etc.).
- The **validation rules** (SHACL) automatically verify a file and report what is missing or incorrect.

It also supports **mixing standard HDMap content with OpenLABEL annotations** (e.g., ODD information) in one place.

---

## Capabilities

- Describe an HD map in **JSON-LD**.
- Include **map content** (roads/lanes) and optional **OpenLABEL** content (e.g., ODD flags).
- Run a **validation** that reports whether a file is complete and well-formed.

---

## Contents

- `hdmap.owl.ttl`: HDMap OWL ontology (`https://w3id.org/ascs-ev/envited-x/hdmap/v6`).
- `hdmap.shacl.ttl`: SHACL validation shapes (currently references legacy `openlabel-v1.0.0` `openlabel:OddSceneryShape` for optional ODD annotations inside `hdmap:hasContent`).
- `hdmap.context.jsonld`: JSON-LD context.
- `PROPERTIES.md`: generated class and property summary.
- Valid and invalid test instances live under `tests/data/hdmap/{valid,invalid}/` (see `tests/data/hdmap/valid/hdmap_instance.json` for a complete valid example).

## Validation

```bash
just test-domain hdmap
```

---

## Common validation issues

- **Misspelled values**
  - Example: a lane type written as "drivng" instead of "driving".
  - Fix: Use allowed values shown in the examples or documentation.

- **Missing required content**
  - A report indicating a missing section means that section must be added (e.g., an item of type `hdmap:Content` under `hasContent`).

- **Properties in the wrong place**
  - Some shapes are "closed," allowing only listed properties.
  - Fix: Remove extra properties or move them to the correct section.

- **OpenLABEL flags without values**
  - If a flag such as `openlabel:LaneSpecificationDimensions` is set to `true`, and the shape expects a companion value (e.g., `laneSpecificationDimensionsValue`), include that value.

---

## See Also

- [Ontology Domains](../../docs/ontologies/catalog.md) – Browse all available ontologies
- [Validation Tools](../../docs/validation/tools.md) – Complete validation tool reference
- [Architecture](../../docs/discovery/catalogs.md) – Technical details about the ontology structure
