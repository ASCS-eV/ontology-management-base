# ASAM OpenLABEL® ontology and JSON schema

**Do not edit any file in this directory.** Everything except this README is copied from the
`asam-openx-standards` submodule by `omb/utils/asam_imports.py`. The copies are byte for byte,
CRLF line endings included. `just asam-imports-check` compares them with their source and fails
when they drift. To change something, change it in the submodule and re-derive:

```bash
git submodule update --init --recursive submodules/asam-openx-standards
just asam-imports
just registry-update
```

## Contents

| File | Copied from | What it is |
|---|---|---|
| `openlabel.owl.ttl` | `standards/asam-openlabel/ontologies/openlabel_ontology_scenario_tags.ttl` | ASAM's scenario tagging ontology |
| `schema/openlabel_json_schema.json` | `standards/asam-openlabel/schema/openlabel_json_schema.json` | ASAM's JSON schema for OpenLABEL annotations |

Both files come from ASAM's OpenLABEL 1.0.0 release. The ontology is an RDFS vocabulary. It
declares 243 classes as `rdfs:Class` and 33 properties as `rdfs:Property`. The schema is a JSON
Schema draft-07 document with 46 definitions. ASAM ships no SHACL shapes for OpenLABEL.

The ontology is named `openlabel.owl.ttl` because `collect_ontology_bundles` in
`omb/utils/file_collector.py` expects `<directory>.owl.ttl`. It has no `owl:Ontology` node.
`KNOWN_IRIS` in `omb/utils/registry_updater.py` supplies its IRI to the catalog.

ASAM ships both files with CRLF line endings. `.gitattributes` and the `mixed-line-ending`
pre-commit hook exempt both files. The `pretty-format-json` hook exempts the schema.

## Provenance

The submodule records where these files came from. See:

- `submodules/asam-openx-standards/standards/asam-openlabel/DELIVERABLES.md` names the release,
  the source URL, the retrieval date and ASAM's ownership.
- `submodules/asam-openx-standards/standards/asam-openlabel/SHA256SUMS` lists the SHA-256 of
  each release file. Both copies here match it.

The release has known errata. Change requests 11 to 15 in the submodule's
`pipeline/asam-change-requests.md` describe them. The copies keep the errata because they are
what ASAM published.

## Why the copy exists

`imports/catalog-v001.xml` maps an ontology IRI to a local file using paths relative to
`imports/`, so it cannot point into the submodule. The copy lets the imports catalog resolve the
OpenLABEL IRI to ASAM's own file. It also means a checkout without `--recurse-submodules` still
has ASAM's files.

## How it is used

`imports/catalog-v001.xml` maps `https://openlabel.asam.net/V1-0-0/ontologies/` to
`openlabel/openlabel.owl.ttl`. `RegistryResolver` loads the file for data that references an IRI
in that namespace.

`artifacts/openlabel-v1.0.0/openlabel-v1.0.0.owl.ttl` is OMB's legacy copy of the same 1,333 triples (with an ontology header of 4 triples), mapped under the same ASAM IRI in `artifacts/catalog-v001.xml`. Newer LinkML-generated OpenLABEL domains live under `artifacts/openlabel/` (`v1.1.0-alpha`, ASAM-compatible) and `artifacts/openlabel-v2/` (`v2.0.0-alpha`, ISO 34503 / PAS 1883:2025 / BSI Flex 1891 / ISO 34504).

## License

ASAM OpenLABEL® is a registered trademark of ASAM e.V. These files are **not** original works of
this project. ASAM permits unrestricted distribution of the standard. The original ASAM license
terms apply. See <https://www.asam.net/license> and `DELIVERABLES.md` in the submodule.
