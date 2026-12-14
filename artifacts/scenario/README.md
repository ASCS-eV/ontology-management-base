# Scenario Ontology & SHACL Validation

## Overview

This folder enables users to **describe** a Scenario and **check** that the description is valid.

- The **Scenario model** (ontology) defines key concepts relevant to a scenario (e.g., content, data resources).
- The **validation rules** (SHACL) automatically verify a file and report what is missing or incorrect.

It also supports **mixing native scenario content with OpenLABEL annotations** (e.g., tags) in one place.

---

## Capabilities

- Describe a scenario in **JSON-LD**.
- Include **scenario content** and optional **OpenLABEL** content (e.g., tags and flags).
- Run a **validation** that reports whether a file is complete and well-formed.

---

## Contents

- `scenario.owl.ttl`: Scenario OWL ontology (`https://w3id.org/ascs-ev/envited-x/scenario/v6`).
- `scenario.shacl.ttl`: SHACL validation shapes (currently references legacy `openlabel-v1.0.0` shapes for optional OpenLABEL annotations inside `scenario:hasContent`).
- `scenario.context.jsonld`: JSON-LD context.
- `PROPERTIES.md`: generated class and property summary.
- Valid and invalid test instances live under `tests/data/scenario/{valid,invalid}/` (see `tests/data/scenario/valid/scenario_instance.json` for a complete valid example).

## Validation

```bash
just test-domain scenario
```

---

## See Also

- [Ontology Domains](../../docs/ontologies/catalog.md) – Browse all available ontologies
- [Validation Tools](../../docs/validation/tools.md) – Complete validation tool reference
- [Architecture](../../docs/discovery/catalogs.md) – Technical details about the ontology structure
