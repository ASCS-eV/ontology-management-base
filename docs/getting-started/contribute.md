# Contribute

This guide describes how to add or update ontologies, shapes, and test data.

## Workflow

Choose the authoring path that matches your domain:

- **LinkML domains** (`openlabel`, `openlabel-v2`, and domains migrated under `linkml/`): edit `linkml/{domain}/{domain}.yaml` and run `just generate-domain {domain}`. See [Authoring with LinkML](../authoring/linkml-workflow.md).
- **Hand-authored domains** (not yet migrated to LinkML): edit `artifacts/{domain}/{domain}.owl.ttl`, `artifacts/{domain}/{domain}.shacl.ttl`, and regenerate `artifacts/{domain}/{domain}.context.jsonld` with `onto-generate-context`.

Then complete these steps for any domain:

1. Add valid instances under `tests/data/{domain}/valid/` and invalid fixtures with matching `.expected` snapshots under `tests/data/{domain}/invalid/` (record snapshots with `just validate --run check-failing-tests --domain {domain} --update-expected`).
2. Update catalogs and registry with `just registry-update`.
3. Run validation, unit tests, and pre-commit checks.

## Catalog and Registry Updates

Run the updater to regenerate `docs/registry.json`, XML catalogs, and `config/ontoenv.toml`:

```bash
just registry-update
```

This updates:

- `docs/registry.json`
- `artifacts/catalog-v001.xml`
- `imports/catalog-v001.xml`
- `tests/catalog-v001.xml`
- `config/ontoenv.toml`

## Validation and Tests

```bash
just test-domain {domain}
just test-unit
just lint
```

## Documentation

Preview docs locally (auto-generates docs assets):

```bash
DOCS_SITE_URL=http://127.0.0.1:8000/ontology-management-base just docs-serve
```

Hook flow (via `hooks/copy_artifacts.py`):

1. The hook runs `properties_updater` and `class_page_generator` (`DOCS_SITE_URL` is optional and only affects local diagram links).
2. `properties_updater` writes tracked `artifacts/<domain>/PROPERTIES.md`, generates `docs/ontologies/properties/<domain>.md` (ignored by git), builds `docs/ontologies/properties.md`, and refreshes `docs/ontologies/catalog.md`.
3. `class_page_generator` writes `docs/ontologies/classes/<domain>/*.md` and uses `DOCS_SITE_URL` for local diagram links.
4. The hook copies `artifacts/<domain>/` into `docs/artifacts/<domain>/<versionInfo>/` and adds example instances from `tests/data/`.
5. Generated folders (`docs/artifacts/`, `docs/ontologies/classes/`, `docs/ontologies/properties/`) are ignored by git.

## Releasing

See the [Release Process](../ecosystem/release-process.md) guide for how maintainers
create tagged releases and publish documentation.

## Review Checklist

- Ontology IRI and version are consistent
- SHACL shapes import the ontology
- Context points to the correct W3ID namespace
- Tests cover both valid and invalid cases
- Catalogs and registry are up to date
