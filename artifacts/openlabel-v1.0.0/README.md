# Legacy OpenLABEL v1.0.0 Ontology and SHACL Validation

> **Legacy domain:** This directory holds the hand-maintained ASAM OpenLABEL V1.0.0 boolean-flag wrapper still imported by `hdmap/v6` and `scenario/v6`. For new scenario tagging use [`artifacts/openlabel/`](../openlabel/) (`v1.1.0-alpha`, ASAM V1.0.0-compatible LinkML model) or [`artifacts/openlabel-v2/`](../openlabel-v2/) (`v2.0.0-alpha`, ISO 34503 / PAS 1883:2025 / BSI Flex 1891 / ISO 34504). See [OpenLABEL Tagging (v1.0, v1.1, v2)](../../docs/ontologies/openlabel.md).

## Contents

- `openlabel-v1.0.0.owl.ttl`: legacy ASAM OpenLABEL V1.0.0 OWL ontology copy.
- `openlabel-v1.0.0.shacl.ttl`: project-authored SHACL shapes for legacy boolean-flag tags.
- `openlabel-v1.0.0.context.jsonld`: JSON-LD context for `https://openlabel.asam.net/V1-0-0/ontologies/`.
- `PROPERTIES.md`: generated summary of OWL classes and SHACL properties.
- Test instances live under `tests/data/openlabel-v1.0.0/{valid,invalid}/`.

## Validation

```bash
just test-domain openlabel-v1.0.0
```

---

## Citation & Licensing

**Citation**

This project uses the OpenLABEL ontology defined by the **ASAM OpenLABEL®** standard.

- Original source: [ASAM OpenLABEL Ontology (TTL)](https://www.asam.net/index.php?eID=dumpFile&t=f&f=4566&token=9d976f840af04adee33b9f85aa3c22f2de4968dd)
- Standard reference: ASAM e.V. _ASAM OpenLABEL Standard Version 1.0.0_. Available at: [https://www.asam.net/standards/detail/openlabel/](https://www.asam.net/standards/detail/openlabel/)

**Licensing**

- The ontology file is used under the license of ASAM, which can be found here: [https://www.asam.net/license](https://www.asam.net/license).
- OpenLABEL® and ASAM are names/marks of ASAM e.V. All rights reserved.

**Disclaimer**

This repository is not affiliated with or endorsed by ASAM. The legal text of the ASAM license is authoritative.

---

## See Also

- [Ontology Domains](../../docs/ontologies/catalog.md) – Browse all available ontologies
- [Validation Tools](../../docs/validation/tools.md) – Complete validation tool reference
- [Architecture](../../docs/discovery/catalogs.md) – Technical details about the ontology structure
