# OpenLABEL tagging ontologies

This repository ships four OpenLABEL artifacts across three namespaces. Pick the one that matches your tool chain and standard requirements.

## Which OpenLABEL should you use

| Location | Catalog domain | Version and IRI | Source of truth | Use when |
|---|---|---|---|---|
| `imports/openlabel/` | Base import | `1.0.0`, `https://openlabel.asam.net/V1-0-0/ontologies/` | Byte-for-byte copy from `submodules/asam-openx-standards` | You need the verbatim ASAM OpenLABEL V1.0.0 RDFS ontology (243 classes, 33 properties) or normative draft-07 JSON Schema. No SHACL shapes. |
| `artifacts/openlabel-v1.0.0/` | `openlabel-v1.0.0` | `v1.0.0`, `https://openlabel.asam.net/V1-0-0/ontologies/` | Hand-maintained legacy wrapper | You validate `hdmap/v6` or `scenario/v6` metadata that still imports the legacy boolean-flag SHACL shapes. |
| `artifacts/openlabel/` | `openlabel` | `v1.1.0-alpha`, `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha` | `linkml/openlabel/openlabel.yaml` and `openlabel-schema.yaml` | You want class-based RDF tagging strictly compatible with ASAM OpenLABEL V1.0.0, or you validate raw ASAM OpenLABEL JSON files with `openlabel.schema.json`. |
| `artifacts/openlabel-v2/` | `openlabel-v2` | `v2.0.0-alpha`, `https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha` | `linkml/openlabel-v2/openlabel-v2.yaml` | You want the expanded taxonomy aligned with ISO 34503:2023, PAS 1883:2025, BSI Flex 1891, and ISO 34504:2024 and can accept breaking class renames from ASAM V1.0.0. |

## Key publishing and compatibility rules

- **W3ID `/latest` stays on `v1.1.0-alpha`.** `scripts/build_w3id_site.py` publishes `openlabel/v1.1.0-alpha/` and `openlabel/v2.0.0-alpha/` side by side while keeping `https://w3id.org/ascs-ev/envited-x/openlabel/latest/` on `v1.1.0-alpha` (including `schema.json` via `/schema`).
- **Prefix-free JSON-LD migration.** Both `openlabel` (`v1.1.0-alpha`) and `openlabel-v2` (`v2.0.0-alpha`) use unprefixed compact JSON-LD with one full `@context` IRI. Migrating a `v1.1.0-alpha` dataset to `v2.0.0-alpha` requires changing that one `@context` line and running `onto-validate`, which flags every removed or renamed tag.
- **No structural JSON Schema in `v2.0.0-alpha`.** `openlabel` (`v1.1.0-alpha`) ships `openlabel.schema.json` for raw ASAM OpenLABEL JSON files (verified by `linkml/openlabel/REFINEMENT_PROOF.md`). `openlabel-v2` ships only the RDF semantic model (OWL, SHACL, JSON-LD context).
- **Cross-domain coupling.** `hdmap/v6` and `scenario/v6` still reference `openlabel-v1.0.0` in their `hasContent` shapes. Do not mix `openlabel` (`v1.1.0-alpha`) or `openlabel-v2` tags inside `hdmap/v6` or `scenario/v6` `hasContent` blocks until those domains bump versions.

## Next steps

- Migrating from `v1.1.0-alpha` to `v2.0.0-alpha` or reviewing ISO/PAS/Flex coverage: [OpenLABEL v2 migration guide](openlabel-v2-migration.md).
- Understanding how LinkML open shapes, SHACL-AF vocabulary checks (C1a to C3), and the JSON Schema refinement proof work: [OpenLABEL schema modelling](../authoring/openlabel-modeling.md).
- Browsing classes and slots: [openlabel properties](properties/openlabel.md), [openlabel-v2 properties](properties/openlabel-v2.md), [openlabel-v1.0.0 properties](properties/openlabel-v1.0.0.md).
