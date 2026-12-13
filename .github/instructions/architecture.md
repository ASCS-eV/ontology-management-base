# Architecture

## Module Hierarchy

```
omb/
├── api.py                   # Supported public Python API (validate_data, ValidationSession, check_negative_fixtures)
├── core/                    # Foundation layer (no internal dependencies)
│   ├── constants.py         # FAST_STORE, Extensions, Namespaces
│   ├── result.py            # ReturnCodes, ValidationResult, Violation
│   ├── logging.py           # Centralized logger configuration
│   ├── iri_utils.py         # IRI string manipulation utilities
│   ├── paths.py             # Built-in data root resolution
│   └── negative_fixtures.py # .expected pairing rule
│
├── utils/                   # Utility layer (depends on core/)
│   ├── file_collector.py    # Shared file discovery (catalog building and --data-paths hierarchy)
│   ├── registry_updater.py  # Catalog writer (creates/updates XML catalogs, registry.json, ontoenv.toml)
│   ├── registry_resolver.py # Catalog reader (lookups, path resolution)
│   ├── graph_loader.py      # RDF graph loading utilities
│   ├── doc_helpers.py       # Shared version, anchor, and description helpers
│   ├── class_model.py       # OWL/SHACL class extraction and O(1) ClassIndex
│   ├── class_page_generator.py # Per-class Markdown and Mermaid documentation
│   ├── properties_updater.py # PROPERTIES.md and catalog.md generation
│   ├── context_generator.py # JSON-LD context generation
│   ├── context_resolver.py  # Offline JSON-LD context inlining
│   ├── http_artifact_resolver.py # Optional --remote HTTP fetching
│   └── print_formatter.py   # Output formatting for CLI
│
├── validators/              # Validation layer (depends on core/, utils/)
│   ├── validation_suite.py  # Main CLI orchestrator (onto-validate)
│   ├── syntax_validator.py  # JSON/Turtle syntax checking
│   ├── coherence_validator.py # SHACL↔OWL alignment checking (onto-check-coherence)
│   ├── conformance_validator.py # SHACL data validation (onto-check-conformance)
│   └── shacl/               # SHACL validation internals
│       ├── validator.py     # ShaclValidator class
│       ├── schema_discovery.py # Type→schema mapping
│       └── inference.py     # RDFS/OWL inference
├── authhelper/              # Optional [publish] extra only
└── uploaders/               # Optional [publish] extra only
```

## Dependency Rules

1. **core/** → No internal dependencies (only stdlib + rdflib)
2. **utils/** → May import from `core/`
3. **validators/** → May import from `core/` and `utils/`
4. **Never** import upward (utils cannot import from validators)

## Data Flow

```
User Request
    │
    ├─── --domain manifest ─────┐
    │                           │
    └─── --data-paths ./data/*.json   │
              │                 │
              ▼                 │
    ┌─────────────────────┐     │
    │  registry_updater   │     │
    │ (build temp catalog)│     │
    └─────────────────────┘     │
              │                 │
              ▼                 ▼
    ┌─────────────────────────────┐
    │       XML Catalogs          │
    │ (single source of truth)    │
    │                             │
    │ • artifacts/catalog-v001.xml│
    │ • imports/catalog-v001.xml  │
    │ • tests/catalog-v001.xml    │
    │ • (temp in-memory catalog)  │
    └─────────────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │  registry_resolver  │
    │  (lookup paths)     │
    └─────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │    graph_loader     │
    │  (load RDF files)   │
    └─────────────────────┘
              │
              ▼
    ┌─────────────────────┐
    │     validators      │
    │  (validate data)    │
    └─────────────────────┘
```

## Catalog Structure

### artifacts/catalog-v001.xml

Maps ontology IRIs to local OWL/SHACL/context files:

```xml
<uri name="https://w3id.org/ascs-ev/envited-x/scenario/v6" uri="scenario/scenario.owl.ttl"/>
<uri name="https://w3id.org/ascs-ev/envited-x/scenario/v6/shapes" uri="scenario/scenario.shacl.ttl"/>
```

### imports/catalog-v001.xml

Maps base ontology IRIs (RDF, RDFS, OWL, SKOS) to local copies:

```xml
<uri name="http://www.w3.org/1999/02/22-rdf-syntax-ns#" uri="rdf/rdf.ttl"/>
```

### tests/catalog-v001.xml

Maps test files with metadata (domain, test-type, category):

```xml
<uri name="test:scenario:valid:001" uri="data/scenario/valid/instance.json"
     domain="scenario" test-type="valid" category="test-data"/>
```

## Module Responsibilities

### file_collector.py

- **Purpose**: Shared file discovery for catalog building and `--data-paths` hierarchy discovery
- **Used by**: `registry_updater.py`, `validation_suite.py`, `api.py`, and input-path utilities
- **Never used for**: Deciding which OWL/SHACL schemas a validator loads (that is `registry_resolver.py`'s job)

### registry_updater.py

- **Purpose**: Create and update `docs/registry.json`, XML catalog files, and `config/ontoenv.toml`
- **Key functions**:
  - `update_registry()` - Orchestrate all registry, catalog, and ontoenv updates
  - `generate_xml_catalog()` / `generate_imports_catalog()` / `generate_test_catalog()` - Write XML catalogs
  - `generate_ontoenv()` - Write `config/ontoenv.toml`
- **Uses**: `file_collector.py`

### registry_resolver.py

- **Purpose**: Read catalogs, resolve IRIs to paths
- **Key functions**:
  - `get_ontology_path(domain)` - Get OWL file path
  - `get_shacl_paths(domain)` - Get SHACL file paths
  - `get_test_files(domain, test_type)` - Get test data files
  - `resolve_fixture_iri(iri)` - Resolve did:web: to local fixture
- **Never does**: File system scanning

### graph_loader.py

- **Purpose**: Load RDF files into graphs
- **Key functions**:
  - `load_graph(path)` - Load single file
  - `load_jsonld_files(paths)` - Load JSON-LD with prefix extraction
  - `load_turtle_files(paths)` - Load Turtle files
  - `extract_external_iris(graph)` - Find did:web: references
- **Used by**: validators (after resolver provides paths)
