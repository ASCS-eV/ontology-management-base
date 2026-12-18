# registry.json Index

`docs/registry.json` is the canonical index of maintained ontology domains,
versions, and file paths (artifacts only). Base imports are resolved through
`imports/catalog-v001.xml`.

## Structure

Top-level keys include `version`, `latestRelease`, `generated` (ISO-8601 UTC timestamp), and `ontologies`. Each domain entry provides:

- `namespace` for the owning namespace
- `latest` for the current version
- `iri` for the W3ID base IRI
- `versions` mapping to local files (`ontology`, `shacl`, `jsonld`, `properties`, `instance`)
- `versionInfo` and `versionIri` per version (from `owl:versionInfo` and `owl:versionIRI`; an ontology without `owl:versionIRI` gets its ontology IRI)

Example snippet:

```json
{
  "version": "2.1.0",
  "latestRelease": "v0.5.5",
  "generated": "2026-12-12T00:00:00Z",
  "ontologies": {
    "automotive-simulator": {
      "namespace": "gaia-x4plcaad",
      "iri": "https://w3id.org/gaia-x4plcaad/ontologies/automotive-simulator/v2",
      "latest": "v2",
      "versions": {
        "v2": {
          "releaseTag": "v0.5.5",
          "versionInfo": "v2",
          "versionIri": "https://w3id.org/gaia-x4plcaad/ontologies/automotive-simulator/v2",
          "files": {
            "ontology": "artifacts/automotive-simulator/automotive-simulator.owl.ttl",
            "shacl": [
              "artifacts/automotive-simulator/automotive-simulator.shacl.ttl"
            ],
            "jsonld": "artifacts/automotive-simulator/automotive-simulator.context.jsonld",
            "properties": "artifacts/automotive-simulator/PROPERTIES.md",
            "instance": "tests/data/automotive-simulator/valid/automotive-simulator_instance.json"
          }
        }
      }
    }
  }
}
```

## Quick Searches

List all domain names:

```bash
jq -r '.ontologies | keys[]' docs/registry.json
```

Search domains by IRI substring:

```bash
jq -r '.ontologies | to_entries[] | select(.value.iri | contains("openlabel")) | .key' docs/registry.json
```

## Regeneration

```bash
just registry-update
```
