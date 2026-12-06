# Base Ontologies

Vendored copies of the base vocabularies the ontologies in `artifacts/` build on
(RDF, RDFS, OWL, SKOS, schema.org, DCTerms, PROV, FOAF, DID, VC, …), resolved
locally through `imports/catalog-v001.xml` so validation runs offline and
byte-stably.

All of these were downloaded from the sources named in their respective contexts.
**They are not original works of this project**; the original terms and licenses of
each vocabulary apply. Please refer to the individual license terms.

## The ASAM vocabularies are derived, not maintained

`imports/opendrive/`, `imports/openlabel/` and `imports/openscenario/` are the exception to
everything above. They are not downloaded from a source named in a context. They are
**derived from the `asam-openx-standards` submodule** and must never be edited in place. Each
has a README of its own. OpenDRIVE and OpenSCENARIO each hold an OWL ontology, SHACL shapes
and ASAM's normative XML schema. OpenLABEL holds ASAM's RDFS ontology and JSON schema. ASAM
ships no OpenLABEL shapes.

| | Source of truth |
|---|---|
| Normative XML and JSON schemas | `submodules/asam-openx-standards/standards/*/schema/` |
| Generated OWL + SHACL | `submodules/asam-openx-standards/standards/*/generated/` |
| OpenLABEL ontology | `submodules/asam-openx-standards/standards/asam-openlabel/ontologies/` |

The submodule is where provenance lives — standard, version, deliverable, source URL,
retrieval date, SHA-256 checksums, ASAM's ownership and redistribution notice — together
with the matching specification prose and the pipeline that produced the OWL and SHACL.

The submodule is pinned to a dated tag of `asam-openx-standards`, such as `2026.12.07`.
`just asam-pin-check` fails when no tag points at the pinned commit, and CI runs it.
To bump the submodule, check out a newer tag and re-derive:

```bash
git submodule update --init --recursive submodules/asam-openx-standards
git -C submodules/asam-openx-standards fetch --tags origin
git -C submodules/asam-openx-standards checkout <tag>
git add submodules/asam-openx-standards
just asam-pin-check                       # verify that a tag points at the new pin; CI runs this
just asam-imports                         # copy from the submodule
just asam-imports-check                   # verify byte-for-byte; CI runs this
just registry-update                      # register in catalog-v001.xml
```

`tests/integration/test_asam_imports.py` fails if the copies and the submodule disagree,
so a submodule bump that was not followed by a sync cannot pass unnoticed.

Code that needs the **normative schemas** must reference them through
`omb.core.constants` (`ASAM_OPENDRIVE_SCHEMA_DIR`, `ASAM_OPENSCENARIO_SCHEMA_FILE`),
which point at the submodule, never as literal paths, and must tolerate their absence:
there they exist only once the submodule is initialised. The copies under `imports/` are
committed and so are always present.
