# Repository Guidelines

Single canonical instructions file for human contributors and AI agents working in `ASCS-eV/ontology-management-base` (the Gaia-X 2.5.0 compliant ontology repository for the ENVITED-X ecosystem).

## Project Structure

- `linkml/` — LinkML source models (`openlabel`, `openlabel-v2`, and domains migrating to LinkML)
- `artifacts/` — Domain OWL ontologies (`.owl.ttl`), SHACL shapes (`.shacl.ttl`), JSON-LD contexts (`.context.jsonld`), JSON Schemas (`.schema.json`), `PROPERTIES.md`, and `artifacts/catalog-v001.xml`
- `imports/` — Base vocabularies (RDF, RDFS, OWL, SKOS) and verbatim ASAM standard imports (`imports/catalog-v001.xml`)
- `mappings/` — Declarative W3C RML-Core lifting (`mappings/openlabel/openlabel-v1-lifting.rml.ttl`) and W3C SPARQL 1.1 SKOS migration (`mappings/sparql/skos-*.rq`) artifacts
- `omb/` — Layered Python package:
  - `api.py` — Supported public Python API (`validate_data`, `validate_graph`, `ValidationSession`, `check_negative_fixtures`, `lift_openlabel`, `migrate_graph`, `LiftingResult`, `MigrationResult`, `FixtureReport`, `FixtureOutcome`)
  - `core/` — Foundations (`constants`, `logging`, `result`, `iri_utils`, `paths`, `negative_fixtures`); no upward imports
  - `utils/` — Catalog I/O (`registry_updater`, `registry_resolver`, `file_collector`), graph loading, context/doc generators (`class_model`, `class_page_generator`, `properties_updater`, `doc_helpers`); depends on `core/`
  - `validators/` — Validation CLI and `shacl/` internals (`ShaclValidator`, schema discovery, inference); depends on `core/` + `utils/`
  - `authhelper/` & `uploaders/` — Optional `[publish]` extra only
- `tests/` — `unit/`, `integration/`, `contract/`, `fixtures/`, domain test data in `tests/data/{domain}/{valid,invalid}/`, and `tests/catalog-v001.xml`
- `scripts/` — `build_w3id_site.py` and `schema_refinement_prover.py`
- `submodules/` — Pinned standards (`asam-openx-standards`, `service-characteristics`, `w3id.org`, `sunrise_ontology`)

## Essential Commands

```bash
just setup                      # Create .venv, install dev deps, install pre-commit hooks
just generate                   # Regenerate LinkML artifacts (LINKML_DOMAINS in justfile)
just generate-domain openlabel-v2
just registry-update            # Refresh docs/registry.json, XML catalogs, config/ontoenv.toml
just docs-generate              # Refresh PROPERTIES.md and docs/ontologies/catalog.md
just test                       # Full validation suite (syntax, coherence, conformance, failing)
just test-domain openlabel-v2   # Validate one domain
just test-unit                  # pytest tests/ -q (with --extra publish)
just test-contract              # Installed-consumer contract tests
just lint                       # pre-commit run --all-files
just format                     # ruff check --fix + ruff format on omb/
DOCS_SITE_URL=http://127.0.0.1:8000/ontology-management-base just docs-serve
```

Installed console entry points: `onto-validate`, `onto-check-conformance`, `onto-check-coherence`, `onto-generate-docs`, `onto-generate-context`, `onto-lift`.

## Architecture & Catalog Rules

1. **Catalog-driven discovery:** Validators never scan the filesystem directly. `registry_updater.py` writes catalogs; `registry_resolver.py` reads catalogs. `file_collector.py` provides shared discovery for catalog building (`registry_updater`) and `--data-paths` hierarchy discovery (`validation_suite`, `api`), never for resolving which schemas a validator loads.
2. **Fail fast:** Raise specific exceptions on missing catalog entries or invalid input; no silent `None` fallbacks.
3. **Validation pipeline:** `check-syntax` -> `check-artifact-coherence` (domain mode only) -> `check-data-conformance` -> `check-failing-tests` (works in both domain mode and `--data-paths` mode; a file is a negative fixture iff a `.expected` snapshot sits beside it; `--update-expected` records snapshots).
4. **Coverage & TBox boundary:** Every validated document must contribute an RDF term targeted by an active SHACL shape. Data documents may extend external namespaces, but may not declare TBox axioms on subjects inside catalog-owned ontology namespaces.
5. **Native LinkML generation & style:** Use `gen-owl`, `gen-shacl`, `gen-jsonld-context`, and `gen-json-schema` natively via `just generate-domain` (no custom pre/post-processing scripts). `.gitattributes` (`eol=lf`) and `justfile` normalize LF line endings automatically across Windows and Linux. Author LinkML schemas per `docs/authoring/linkml-modelling-guidelines.md`: top-of-file `# SPECIFICATION REFERENCES` (with verification status) and `# DESIGN DECISIONS` blocks, section headers, pure prose `description:`, bracketed `[Standard Edition] clause` entries in `comments:` (one per standard), and uniform `see_also:` URLs matching every cited standard. Keep JSON-LD compact: omit nested `@type` on monomorphic objects (rely on RDFS `rdfs:range` inference), use `range: string` + `equals_string_in:` (`sh:in`) for flat non-hierarchical choices in semantic models, and reserve nested `@type` for polymorphic OWL class hierarchies.

## W3ID Namespaces & OpenLABEL Family

- **ASCS-eV:** `w3id.org/ascs-ev/envited-x/{domain}/v{n}` or SemVer prereleases (`.../openlabel/v1.1.0-alpha`, `/v2.0.0-alpha`); supports `/context`, `/shapes`, `/schema`, and `/latest`.
- **Legacy Gaia-X4PLC-AAD:** `w3id.org/gaia-x4plcaad/ontologies/{domain}/v{n}`; migrate to `ascs-ev/envited-x/{domain}/v{n+1}` with `owl:priorVersion` on version bump.
- **OpenLABEL domains:** `imports/openlabel/` (verbatim ASAM V1.0.0), `artifacts/openlabel-v1.0.0/` (legacy wrapper still used by `hdmap/v6` and `scenario/v6`), `artifacts/openlabel/` (`v1.1.0-alpha`, LinkML ASAM-compatible + `openlabel.schema.json`, owns `/openlabel/latest`), and `artifacts/openlabel-v2/` (`v2.0.0-alpha`, breaking ISO 34503 / PAS 1883:2025 / BSI Flex 1891 / ISO 34504 evolution).

## Coding & Testing Conventions

- Python 3.12+, type hints on public APIs, `pathlib.Path` (never `os.path`), `get_logger(__name__)` from `omb.core.logging` (`print()` only for final CLI output), `normalize_path_for_display()` for display paths, `ReturnCodes` from `omb.core.result`.
- Test naming: `test_{function}_{scenario}_{expected}`. Invalid test data requires paired `.expected` files in `tests/data/{domain}/invalid/`.
- Pre-commit hooks (`.pre-commit-config.yaml`): `ruff`, `jsonld-lint`, `turtle-lint`, `generate-linkml`, `update-registry`, `update-properties`, `update-context`, `update-readme`, `pretty-format-json`, `mixed-line-ending`.

## Detailed Reference Instructions

- [.github/instructions/architecture.md](.github/instructions/architecture.md)
- [.github/instructions/coding-standards.md](.github/instructions/coding-standards.md)
- [.github/instructions/validation-workflow.md](.github/instructions/validation-workflow.md)
- [.github/instructions/testing.md](.github/instructions/testing.md)
- [.github/instructions/glossary.md](.github/instructions/glossary.md)

## Commit & Pull Request Policy

- **Sign all commits** with `-s -S` (Signed-off-by + SSH signature).
- **Never include AI attribution** (no `Co-Authored-By` or AI tool mentions in commit messages, PRs, code, or docs).
- **Author must be the human developer** using official company email.
- Conventional commit subjects (`feat:`, `fix:`, `docs:`, `refactor:`, `test:`). PRs follow `.github/pull_request_template.md`.
- When preparing commits/PRs before explicit human confirmation to push, write `.playground/commit-message.md` and `.playground/pr-description.md`.
