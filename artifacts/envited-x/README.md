# ENVITED-X Core Ontology

## Overview

This folder contains the core **ENVITED-X ontology** (`https://w3id.org/ascs-ev/envited-x/envited-x/v4`), defining the shared wrapper classes (`SimulationAsset`, `SoftwareAsset`, `ServiceAsset`, `CodeAsset`) and GX base resource classes (`ResourceDescription`, `SoftwareResourceBase`, `ServiceOfferingBase`, `CodeArtifactBase`) that integrate domain ontologies with the Gaia-X Trust Framework.

See [Gaia-X Integration Pattern](../../docs/gaiax/gx-integration-pattern.md) and the [ENVITED Ecosystem Specification (EVES-003)](https://ascs-ev.github.io/EVES/EVES-003/eves-003.html).

## Contents

- `envited-x.owl.ttl`: ENVITED-X core OWL ontology.
- `envited-x.shacl.ttl`: SHACL validation shapes.
- `envited-x.context.jsonld`: JSON-LD context.
- `PROPERTIES.md`: generated class and property summary.
- Valid and invalid test instances live under `tests/data/envited-x/{valid,invalid}/`.

## Validation

```bash
just test-domain envited-x
```

---

## Integration with Other Ontologies

ENVITED-X is designed to work with and reference other domain ontologies:

- **HDMap**: Describes high-definition maps
- **Scenario**: Defines simulation scenarios
- **Manifest**: Structures asset packaging and metadata
- **Environment Model**: Captures 3D environment data
- **GX (Gaia-X)**: Integrates with the Gaia-X Trust Framework

These ontologies can be combined in a single asset by using their respective IRIs in the JSON-LD `@context`.

---

## See Also

- [Ontology Domains](../../docs/ontologies/catalog.md) – Browse all available ontologies
- [Validation Tools](../../docs/validation/tools.md) – Complete validation tool reference
- [Architecture](../../docs/discovery/catalogs.md) – Technical details about the ontology structure
- [ENVITED Specification](https://ascs-ev.github.io/EVES/) – Full ENVITED ecosystem documentation
