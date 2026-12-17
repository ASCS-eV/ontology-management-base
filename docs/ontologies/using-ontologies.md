# Using the Ontologies

The ontologies are published with stable W3ID IRIs and mirrored locally under `artifacts/`.

## W3ID Basics

W3ID provides persistent identifiers that redirect to the current location of the ontology files. Use W3ID IRIs in your data and contexts, not raw GitHub URLs.

Example patterns:

- ENVITED-X (integer versions): `https://w3id.org/ascs-ev/envited-x/{domain}/v{n}`
- ENVITED-X (SemVer and prereleases): `https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha`, `https://w3id.org/ascs-ev/envited-x/openlabel/v2.0.0-alpha`, and `/latest`
- Legacy Gaia-X4PLC-AAD: `https://w3id.org/gaia-x4plcaad/ontologies/{domain}/v{n}`
- Gaia-X development: `https://w3id.org/gaia-x/development#`
- Legacy ASAM OpenLABEL V1.0.0: `https://openlabel.asam.net/V1-0-0/ontologies/`

For the three OpenLABEL domains and how `/openlabel/latest` resolves, see [OpenLABEL Tagging (v1.0, v1.1, v2)](openlabel.md).

## Content Negotiation

W3ID IRIs use [HTTP content negotiation](https://www.w3.org/TR/cooluris/) to serve different representations of the same resource. The response depends on the `Accept` header your client sends:

| Path or `Accept` header | Response | Description |
|---|---|---|
| `Accept: text/turtle` | `ontology.ttl` | OWL ontology definition |
| `Accept: application/ld+json` or `/context` | `context.jsonld` | JSON-LD context |
| `/shapes` (`Accept: text/turtle`) | `shapes.ttl` | Merged SHACL validation shapes |
| `/schema` | `schema.json` | JSON Schema (for domains shipping a structural schema such as `openlabel`) |
| `Accept: text/html` _(browser default)_ | Documentation page | Human-readable class overview |

### Fetching artifacts with `curl`

```bash
# OWL ontology as Turtle
curl -L -H "Accept: text/turtle" https://w3id.org/ascs-ev/envited-x/manifest/v5/

# JSON-LD context via Accept header or /context sub-path
curl -L https://w3id.org/ascs-ev/envited-x/manifest/v5/context

# SHACL shapes
curl -L -H "Accept: text/turtle" https://w3id.org/ascs-ev/envited-x/manifest/v5/shapes

# JSON Schema (OpenLABEL v1.1.0-alpha)
curl -L https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/schema
```

### Fetching artifacts with Python

```python
import requests

response = requests.get(
    "https://w3id.org/ascs-ev/envited-x/manifest/v5/",
    headers={"Accept": "text/turtle"},
    allow_redirects=True,
)
print(response.text)  # Turtle content
```

!!! tip
    RDF tools like **rdflib**, **pyshacl**, and **Apache Jena** automatically send the correct `Accept` header when resolving ontology imports — content negotiation works transparently.

!!! note
    Opening a W3ID IRI in a browser shows the documentation page, not the raw Turtle file. This is expected behavior. Use the `curl` examples above or the `/context` sub-path to fetch machine-readable artifacts directly.

## Files You Will Use

- `*.owl.ttl` defines the ontology vocabulary
- `*.shacl.ttl` defines validation constraints
- `*.context.jsonld` provides JSON-LD prefixes and mappings

## Recommended Consumption Flow

1. Choose the ontology version from `docs/registry.json`.
2. Use the W3ID IRI in your `@context` and `@type` values.
3. Validate data with SHACL shapes before publishing.

## Local Development

For local development, the validator resolves W3ID IRIs using the XML catalogs. You do not need network access to validate data.

