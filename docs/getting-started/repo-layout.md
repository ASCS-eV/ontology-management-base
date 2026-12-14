# Repository Layout

This repository uses a catalog-driven layout for ontologies, imports, and tests.

## Top-Level Structure

```text
linkml/                     LinkML source models and generator options
artifacts/                  Domain ontologies, SHACL shapes, JSON-LD contexts, and PROPERTIES.md
imports/                    Base vocabularies and verbatim ASAM imports
mappings/                   Declarative W3C RML-Core lifting and W3C SPARQL 1.1 SKOS migration artifacts
tests/                      Unit, integration, contract tests, domain data, and fixtures
  catalog-v001.xml          Unified test catalog
omb/                        Python validation library, CLI tools, and generators
scripts/                    W3ID site builder and LinkML refinement prover
hooks/                      MkDocs build hooks (copy_artifacts.py)
config/                     Generated ontoenv.toml ontology environment config
docs/                       MkDocs documentation site and registry.json
submodules/                 Pinned upstream standards (ASAM OpenX, Gaia-X, w3id.org)
justfile                    Canonical task runner recipes
pyproject.toml              Package metadata, CLI entry points, and dependencies
Dockerfile / compose.yaml   Containerized toolchain
```

## Key Files

- `artifacts/catalog-v001.xml` maps domain IRIs to local OWL, SHACL, and context files.
- `imports/catalog-v001.xml` maps base vocabularies and verbatim ASAM imports for inference.
- `tests/catalog-v001.xml` lists test data and fixtures.
- `docs/registry.json` indexes maintained ontologies and versions for discovery.
- `config/ontoenv.toml` is derived from catalogs by `just registry-update`.
- `docs/artifacts/`, `docs/ontologies/classes/`, and `docs/ontologies/properties/` are generated during docs builds and ignored by git.
