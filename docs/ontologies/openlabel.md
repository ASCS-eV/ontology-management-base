# OpenLABEL tagging ontologies

This repository ships three OpenLABEL artifacts across two namespaces. Pick the one that matches your tool chain and standard requirements.

## Which OpenLABEL should you use

| Location | Catalog domain | Version and IRI | Source of truth | Use when |
|---|---|---|---|---|
| `imports/openlabel/` | Base import | `1.0.0`, `https://openlabel.asam.net/V1-0-0/ontologies/` | Byte-for-byte copy from `submodules/asam-openx-standards` | You need the verbatim ASAM OpenLABEL V1.0.0 RDFS ontology (243 classes, 33 properties) or normative draft-07 JSON Schema. No SHACL shapes. |
| `artifacts/openlabel-v1.0.0/` | `openlabel-v1.0.0` | `v1.0.0`, `https://openlabel.asam.net/V1-0-0/ontologies/` | Hand-maintained legacy wrapper | You validate `hdmap/v6` or `scenario/v6` metadata that still imports the legacy boolean-flag SHACL shapes. |
| `artifacts/openlabel/` | `openlabel` | `v1.1.0-alpha`, `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha` | `linkml/openlabel/openlabel.yaml` and `openlabel-schema.yaml` | You want class-based RDF tagging strictly compatible with ASAM OpenLABEL V1.0.0, or you validate raw ASAM OpenLABEL JSON files with `openlabel.schema.json`. |

## Key publishing and compatibility rules

- **W3ID `/latest` points to `v1.1.0-alpha`.** `scripts/build_w3id_site.py` publishes `openlabel/v1.1.0-alpha/` and mirrors it at `https://w3id.org/ascs-ev/envited-x/openlabel/latest/` (including `schema.json` via `/schema`).
- **Prefix-free JSON-LD.** `openlabel` (`v1.1.0-alpha`) uses unprefixed compact JSON-LD with one full `@context` IRI (`.../openlabel/v1.1.0-alpha/context`), so future version upgrades are a single-line `@context` swap.
- **Cross-domain coupling.** `hdmap/v6` and `scenario/v6` still reference `openlabel-v1.0.0` in their `hasContent` shapes. Do not mix `openlabel` (`v1.1.0-alpha`) tags inside `hdmap/v6` or `scenario/v6` `hasContent` blocks until those domains bump versions.

## Next steps

- Understanding how LinkML open shapes, SHACL-AF vocabulary checks (C1a to C3), and the JSON Schema refinement proof work: [OpenLABEL schema modelling](../authoring/openlabel-modeling.md).
- Browsing classes and slots: [openlabel properties](properties/openlabel.md), [openlabel-v1.0.0 properties](properties/openlabel-v1.0.0.md).
