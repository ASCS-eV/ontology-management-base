# Ontology Management Base - AI Assistant Instructions

Read [AGENTS.md](../AGENTS.md) as the single authoritative instructions file for this repository (commands, catalog architecture, LinkML authoring, W3ID namespaces, coding conventions, and signed commit policy).

## ASAM Standards Reference (submodule)

Standards live in `submodules/asam-openx-standards/standards/` (see its `AGENTS.md`). Key references:
- `standards/asam-opendrive/map-uml-enumerations.md` and `03-terms-and-definitions.md`
- `standards/asam-openodd/06-02-*` through `06-08-*`
- `standards/asam-openlabel/INDEX.md` and `08-scenario-tagging.md`
- `ENUMERATIONS.yaml` and `CROSS_REFERENCES.md`

Ontologies are searchable metadata descriptors (not full file data models). Apply the property test: *"What natural language search query does this property enable?"* Cite normative sources in `comments:` (LinkML), `sh:description` (SHACL), or `dcterms:source` (OWL).
