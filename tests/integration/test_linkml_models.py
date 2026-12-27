#!/usr/bin/env python3
"""Exercise generated LinkML artifacts with rdflib and pySHACL.

FEATURE SET:
  1. Ontology header of all 5 LinkML domains (the ontology is typed owl:Ontology
     only, IRI-valued DCMI/OWL references, untagged version and licence).
  2. Structural invariants of the generated OWL and SHACL graphs (no built-in XSD
     redefinitions, no #-fragment enum classes, no OWL ObjectProperty vs SHACL
     literal contradictions, no self/alias skos:exactMatch loops, no foreign
     property pollution, no leaked context prefixes, offline SchemaView loading for
     standalone schemas). These read the RDF graphs; no OWL 2 DL profile checker
     runs here.
  3. Behavioral SHACL verification of domain constraints (strictly positive
     dimensions, shared manifest individuals, URI literal vs IRI node, SimulationAsset
     external manifest check, georeference geographic & BoundingBox bounds, and
     ositrace single-channel/MCAP mutual exclusion & non-negative quality bounds).

USAGE: pytest tests/integration/test_linkml_models.py
DEPENDENCIES: rdflib, pyshacl, linkml-runtime, pytest.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest
from linkml_runtime.utils.schemaview import SchemaView
from pyshacl import validate
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import DCTERMS, OWL, RDF, RDFS, SH, SKOS, XSD

from omb.utils.context_resolver import (
    build_context_url_map,
    inline_jsonld_with_local_contexts,
    load_jsonld_with_local_contexts,
)
from omb.utils.registry_resolver import RegistryResolver

ROOT = Path(__file__).resolve().parents[2]
M = Namespace("https://w3id.org/ascs-ev/envited-x/manifest/v6/")
E = Namespace("https://w3id.org/ascs-ev/envited-x/envited-x/v4/")
OSI = Namespace("https://w3id.org/ascs-ev/envited-x/ositrace/v7/")
G = Namespace("https://w3id.org/ascs-ev/envited-x/georeference/v6/")
OPENLABEL = Namespace("https://w3id.org/ascs-ev/envited-x/openlabel/v1.1.0-alpha/")
SDO = Namespace("https://schema.org/")
PAV_VERSION = URIRef("http://purl.org/pav/version")
PAV_CREATED_BY = URIRef("http://purl.org/pav/createdBy")

LINKML_DOMAINS = ["openlabel", "manifest", "georeference", "envited-x", "ositrace"]
STANDALONE_LINKML_DOMAINS = ["openlabel", "manifest", "georeference"]

IMPORT_CLOSURE = {
    "manifest": ["manifest"],
    "georeference": ["georeference"],
    "envited-x": ["envited-x", "manifest", "gx"],
    "ositrace": ["ositrace", "envited-x", "georeference", "manifest", "gx"],
    "openlabel": ["openlabel"],
}


@pytest.fixture(scope="module")
def local_models():
    """Load the generated OWL and SHACL of the 4 core domains."""
    shapes, ontology = Graph(), Graph()
    for domain in ("manifest", "georeference", "envited-x", "ositrace"):
        ontology.parse(ROOT / f"artifacts/{domain}/{domain}.owl.ttl")
        shapes.parse(ROOT / f"artifacts/{domain}/{domain}.shacl.ttl")
    return shapes, ontology


def conforms(data: Graph, models, *, inference: str = "none") -> bool:
    """Validate a data graph against generated shapes and named individuals."""
    shapes, ontology = models
    return validate(data + ontology, shacl_graph=shapes, inference=inference)[0]


@pytest.mark.parametrize("domain", LINKML_DOMAINS)
def test_ontology_header_meets_metadata_purpose(domain):
    """The header of every LinkML ontology is typed owl:Ontology only, gives its
    references as IRIs, and its version and licence as literals without a language
    tag."""
    graph = Graph().parse(ROOT / f"artifacts/{domain}/{domain}.owl.ttl")
    ontologies = list(graph.subjects(RDF.type, OWL.Ontology))
    assert len(ontologies) == 1
    ontology = ontologies[0]

    assert set(graph.objects(ontology, RDF.type)) == {OWL.Ontology}
    assert graph.value(ontology, OWL.versionIRI) is None
    # rdfs:seeAlso names the shapes: an ontology does not conform to its shapes
    # (dcterms:conformsTo), and the ontology IRI is the identifier (dcterms:identifier).
    assert graph.value(ontology, DCTERMS.conformsTo) is None
    assert graph.value(ontology, DCTERMS.identifier) is None

    iri_predicates = [
        DCTERMS.source,
        PAV_CREATED_BY,
        DCTERMS.contributor,
        RDFS.seeAlso,
    ]
    if domain != "openlabel":
        iri_predicates.append(OWL.priorVersion)
    for predicate in iri_predicates:
        values = list(graph.objects(ontology, predicate))
        assert values, f"{domain} missing {predicate}"
        assert all(isinstance(v, URIRef) for v in values), (
            f"{domain} {predicate} must be URIRef, got {values!r}"
        )

    assert graph.value(ontology, DCTERMS.source) == URIRef(
        "https://github.com/ASCS-eV/ontology-management-base"
    )
    assert graph.value(ontology, PAV_CREATED_BY) == URIRef("https://www.asc-s.de/")
    see_also_iris = {str(v) for v in graph.objects(ontology, RDFS.seeAlso)}
    assert f"{ontology}/shapes" in see_also_iris

    # The version and the licence are literals without a language tag.
    version = graph.value(ontology, PAV_VERSION) or graph.value(
        ontology, OWL.versionInfo
    )
    assert isinstance(version, Literal) and version.language is None
    lic = graph.value(ontology, DCTERMS.license)
    assert isinstance(lic, Literal) and lic.language is None
    assert str(lic) == "https://www.eclipse.org/legal/epl-2.0/"

    # Human-readable prose metadata must be present.
    assert isinstance(graph.value(ontology, DCTERMS.title), Literal)
    if domain != "openlabel":
        assert isinstance(graph.value(ontology, DCTERMS.creator), Literal)


@pytest.mark.parametrize("domain", LINKML_DOMAINS)
def test_generated_owl_and_shacl_structural_invariants(domain):
    """The OWL and SHACL graphs of every LinkML domain keep the structural invariants
    below."""
    owl = Graph().parse(ROOT / f"artifacts/{domain}/{domain}.owl.ttl")
    shacl = Graph()
    for p in sorted((ROOT / f"artifacts/{domain}").glob("*.shacl.ttl")):
        shacl.parse(p)

    ont = next(owl.subjects(RDF.type, OWL.Ontology))
    own_ns = str(ont) if str(ont).endswith(("/", "#")) else f"{ont}/"

    xsd_redefs = [
        str(s)
        for s, _, _ in owl.triples((None, OWL.equivalentClass, None))
        if isinstance(s, URIRef) and str(s).startswith(str(XSD))
    ]
    assert not xsd_redefs, f"Illegal XSD redefinitions: {xsd_redefs}"

    bad_exact = [
        (str(s), str(o))
        for s, _, o in owl.triples((None, SKOS.exactMatch, None))
        if s == o or (str(s).startswith(own_ns) and str(o).startswith(own_ns))
    ]
    assert not bad_exact, f"Self/same-namespace skos:exactMatch: {bad_exact}"

    hash_enums = [
        str(c)
        for c in owl.subjects(RDF.type, OWL.Class)
        if isinstance(c, URIRef) and str(c).startswith(own_ns) and "#" in str(c)
    ]
    assert not hash_enums, f"Hash-fragment OWL enum classes: {hash_enums}"

    contradictions = []
    for prop in owl.subjects(RDF.type, OWL.ObjectProperty):
        for ps in shacl.subjects(SH.path, prop):
            if shacl.value(ps, SH.datatype) is not None:
                contradictions.append((str(prop), "sh:datatype"))
            in_list = shacl.value(ps, SH["in"])
            if in_list is not None and isinstance(
                shacl.value(in_list, RDF.first), Literal
            ):
                contradictions.append((str(prop), "literal sh:in"))
    assert not contradictions, (
        f"OWL ObjectProperty vs SHACL literal contradictions: {contradictions}"
    )

    for comb in (OWL.intersectionOf, OWL.unionOf):
        for _, _, head in owl.triples((None, comb, None)):
            items, cur = [], head
            while cur and cur != RDF.nil:
                first = owl.value(cur, RDF.first)
                if first is not None:
                    items.append(first)
                cur = owl.value(cur, RDF.rest)
            assert len(items) >= 2, f"{domain} has {len(items)}-operand {comb}"

    non_type_preds = [
        str(p) for p, _ in owl.predicate_objects(SKOS.note) if p != RDF.type
    ]
    assert not non_type_preds, f"{domain} describes skos:note: {non_type_preds}"
    # skos:note stays the annotation property SKOS defines, which no class expression
    # may restrict, and every term used from the SHACL namespace is one SHACL defines.
    for role in (OWL.ObjectProperty, OWL.DatatypeProperty):
        assert (SKOS.note, RDF.type, role) not in owl, f"{domain} retypes skos:note"
    assert (None, OWL.onProperty, SKOS.note) not in owl, f"{domain} restricts skos:note"
    shacl_vocabulary = set(Graph().parse(ROOT / "imports/sh/sh.owl.ttl").subjects())
    undefined = sorted(
        {
            str(term)
            for graph in (owl, shacl)
            for triple in graph
            for term in triple
            if isinstance(term, URIRef) and str(term).startswith(str(SH))
        }
        - {str(term) for term in shacl_vocabulary}
    )
    assert not undefined, f"{domain} uses terms SHACL does not define: {undefined}"

    ctx = json.loads(
        (ROOT / f"artifacts/{domain}/{domain}.context.jsonld").read_text(
            encoding="utf-8"
        )
    )["@context"]
    forbidden = {
        "prov",
        "shex",
        "ontologyheader_ontology",
        "envitedx_ontology",
        "georeference_ontology",
        "gaiax_ontology",
    }
    leaked = sorted(forbidden & set(ctx))
    assert not leaked, f"{domain} context leaks unused/internal prefixes: {leaked}"


@pytest.mark.parametrize("domain", LINKML_DOMAINS)
def test_owl_and_shacl_state_the_same_maximum_counts(domain):
    """A class has the same maximum counts in OWL and in SHACL, its own and inherited ones."""
    ontologies, shapes = Graph(), Graph()
    for imported in IMPORT_CLOSURE[domain]:
        directory = ROOT / f"artifacts/{imported}"
        ontologies.parse(directory / f"{imported}.owl.ttl")
        for path in directory.glob("*.shacl.ttl"):
            shapes.parse(path)

    in_owl = {
        (cls, ontologies.value(restriction, OWL.onProperty), int(count))
        for predicate in (OWL.maxCardinality, OWL.cardinality)
        for restriction, count in ontologies.subject_objects(predicate)
        for cls in ontologies.subjects(RDFS.subClassOf, restriction)
    }
    in_shacl = {
        (cls, shapes.value(property_shape, SH.path), int(count))
        for property_shape, count in shapes.subject_objects(SH.maxCount)
        for shape in shapes.subjects(SH.property, property_shape)
        for cls in shapes.objects(shape, SH.targetClass)
    }

    def maximum(stated, cls, prop):
        ancestors = set(ontologies.transitive_objects(cls, RDFS.subClassOf))
        return min(
            (n for c, p, n in stated if p == prop and c in ancestors), default=None
        )

    own = {
        (cls, prop)
        for cls, prop, _ in in_owl | in_shacl
        if str(cls).startswith(f"https://w3id.org/ascs-ev/envited-x/{domain}/")
    }
    assert own, f"{domain} states no maximum count"
    different = [
        (str(cls), str(prop), maximum(in_owl, cls, prop), maximum(in_shacl, cls, prop))
        for cls, prop in sorted(own)
        if maximum(in_owl, cls, prop) != maximum(in_shacl, cls, prop)
    ]
    assert not different, f"Class, property, OWL and SHACL maximum: {different}"


@pytest.mark.parametrize("domain", sorted(IMPORT_CLOSURE))
def test_restrictions_are_on_declared_properties(domain):
    """OWL 2 DL requires every property of an axiom to be declared in its import closure (§5.8.1)."""
    graphs = [
        Graph().parse(ROOT / f"artifacts/{name}/{name}.owl.ttl")
        for name in IMPORT_CLOSURE[domain]
    ]
    declared = {
        subject
        for graph in graphs
        for kind in (OWL.ObjectProperty, OWL.DatatypeProperty)
        for subject in graph.subjects(RDF.type, kind)
    }
    restricted = set(graphs[0].objects(None, OWL.onProperty))
    assert restricted
    missing = restricted - declared
    assert not missing, sorted(missing)


@pytest.mark.parametrize("domain", STANDALONE_LINKML_DOMAINS)
def test_standalone_schemas_load_offline_with_schemaview(domain):
    """Standalone LinkML schemas must load directly via SchemaView without an import map."""
    sv = SchemaView(str(ROOT / f"linkml/{domain}/{domain}.yaml"))
    assert len(sv.all_classes()) > 0


@pytest.mark.parametrize("domain", ["envited-x", "openlabel"])
def test_context_defines_schema_for_schema_org_https(domain):
    """Data writes schema.org terms as ``schema:``; the models declare ``sdo`` because
    linkml:types holds ``schema`` for http://schema.org/. The context defines both."""
    context = json.loads(
        (ROOT / f"artifacts/{domain}/{domain}.context.jsonld").read_text(
            encoding="utf-8"
        )
    )["@context"]
    assert context["schema"] == context["sdo"] == str(SDO)


@pytest.mark.parametrize(
    ("link_class", "category_enum"),
    [
        ("ExtendedLink", "EnvitedXCategoryEnum"),
        ("EnvitedXManifestLink", "EnvitedXManifestCategoryEnum"),
        ("LicenseLinkReference", "EnvitedXLicenseCategoryEnum"),
        ("ManifestLinkReference", "EnvitedXManifestCategoryEnum"),
    ],
)
def test_envited_x_link_values_keep_their_iri_next_to_other_contexts(
    link_class, category_enum
):
    """The sample data lists contexts after that of envited-x, which replace its `@vocab`."""
    view = SchemaView(str(ROOT / "linkml/envited-x/envited-x.yaml"))
    enums = {"hasAccessRole": "EnvitedXAccessRoleEnum", "hasCategory": category_enum}
    meanings = {
        slot: {
            text: URIRef(view.expand_curie(value.meaning))
            for text, value in view.schema.enums[enum].permissible_values.items()
        }
        for slot, enum in enums.items()
    }
    sample = ROOT / "tests/data/envited-x/valid/envited-x_instance.json"
    link = {
        "@context": json.loads(sample.read_text(encoding="utf-8"))["@context"],
        "@type": link_class,
        **{slot: list(iris) for slot, iris in meanings.items()},
    }
    contexts = build_context_url_map(RegistryResolver(ROOT), ROOT)
    graph = Graph().parse(
        data=inline_jsonld_with_local_contexts(link, contexts), format="json-ld"
    )
    for slot, iris in meanings.items():
        assert set(graph.objects(None, M[slot])) == set(iris.values())


@pytest.fixture(scope="module")
def manifest_data():
    resolver = RegistryResolver(ROOT)
    contexts = build_context_url_map(resolver, ROOT)
    path = ROOT / "tests/data/manifest/valid/manifest_instance.json"
    return Graph().parse(
        data=load_jsonld_with_local_contexts(path, contexts), format="json-ld"
    )


def test_manifest_jsonld_artifact_requires_metadata_but_self_reference_does_not(
    manifest_data, local_models
):
    assert conforms(manifest_data, local_models)
    for field in (M.iri, M.note, M.conformsTo):
        data = Graph() + manifest_data
        artifact = next(
            s for s in data.subjects(field, None) if (None, M.hasArtifacts, s) in data
        )
        data.remove((artifact, field, None))
        assert not conforms(data, local_models), field


def test_manifest_license_category_is_checked_at_the_property(
    manifest_data, local_models
):
    data = Graph() + manifest_data
    license_link = next(data.objects(None, M.hasLicense))
    data.set((license_link, M.hasCategory, M.isMiscellaneous))
    assert not conforms(data, local_models)


@pytest.mark.parametrize(
    "width,height,depth,expected",
    [
        (1.5, 1e-9, None, True),
        (1.5, 2.0, 0.5, True),
        (0.0, 1.0, None, False),
        (-1.0, 1.0, None, False),
        (1.0, 0.0, None, False),
        (1.0, 1.0, 0.0, False),
        (1.0, 1.0, -0.5, False),
    ],
)
def test_manifest_dimensions_require_strictly_positive_values(
    width, height, depth, expected, local_models
):
    """Width, height, and optional depth must be strictly > 0."""
    data = Graph()
    node = URIRef("urn:test:dimensions")
    data.add((node, RDF.type, M.Dimensions))
    data.add((node, M.unit, Literal("metres")))
    data.add((node, M.width, Literal(width, datatype=XSD.float)))
    data.add((node, M.height, Literal(height, datatype=XSD.float)))
    if depth is not None:
        data.add((node, M.depth, Literal(depth, datatype=XSD.float)))
    assert conforms(data, local_models) is expected


FILE_METADATA = """
@prefix m: <https://w3id.org/ascs-ev/envited-x/manifest/v6/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
<urn:test:file> a m:FileMetadata ; m:filePath "./LICENSE"^^xsd:anyURI ;
    m:mimeType "text/plain" .
"""
SHA256_BASE32 = "afkreic6xmosvgr4a5735itquknu2ljf4fon7wohrzlmabepwkkxtih6um"
SHA256_BASE16 = "01551220" + "5e" * 32


@pytest.mark.parametrize(
    "field,value,expected",
    [
        (M.filename, "LICENSE", True),
        (M.filename, "README.md", True),
        (M.filename, "archive.tar.gz", True),
        (M.filename, "-draft notes, v2.txt", True),
        (M.filename, ".gitignore", True),
        (M.filename, "report (final)+v2.pdf", True),
        (M.filename, "Straße [1]_日本語.xodr", True),
        (M.filename, "\U0001f697.xodr", True),
        (M.filename, "docs/README.md", False),
        (M.filename, "docs\\README.md", False),
        (M.filename, "", False),
        (M.filename, " ", False),
        (M.filename, ".", False),
        (M.filename, "..", False),
        (M.filename, "...", False),
        (M.filename, "\0", False),
        (M.filename, "Testfeld\0Niedersachsen.xodr", False),
        (M.filename, "Testfeld\aNiedersachsen.xodr", False),
        (M.filename, "Testfeld\tNiedersachsen.xodr", False),
        (M.filename, "Testfeld\x7fNiedersachsen.xodr", False),
        (M.filename, "Testfeld\x85Niedersachsen.xodr", False),
        (M.cid, "b" + SHA256_BASE32, True),
        (M.cid, "b" + SHA256_BASE32.upper(), True),
        (M.cid, "B" + SHA256_BASE32.upper(), True),
        (M.cid, "B" + SHA256_BASE32, True),
        (M.cid, "f" + SHA256_BASE16, True),
        (M.cid, "F" + SHA256_BASE16.upper(), True),
        (M.cid, "f" + SHA256_BASE16.upper(), False),
        (M.cid, "f" + SHA256_BASE16[:-2], False),
        (M.cid, "f" + SHA256_BASE16 + "0", False),
        (M.cid, "QmYwAPJzv5CZsnA625s3Xf2nemtYgPpHdWEz79ojWnPbdG", False),
    ],
)
def test_file_metadata_file_name_and_cid_forms(field, value, expected, local_models):
    """A file name is one path component: no slash (POSIX filename), backslash or
    control character, and not made of dots and spaces only; an extension is optional
    (EVES-003: LICENSE).
    A base32 CIDv1 takes its letters in either case, a base16 one is whole bytes
    in the letter case of its prefix."""
    data = Graph().parse(data=FILE_METADATA, format="turtle")
    data.add((URIRef("urn:test:file"), field, Literal(value)))
    assert conforms(data, local_models) is expected


@pytest.mark.parametrize(
    "value,expected",
    [
        ("2024-08-19T18:05:00Z", True),
        ("2024-08-19T18:05:00+02:00", True),
        ("2024-08-19T18:05:00-14:00", True),
        ("2024-08-19T18:05:00", False),
        ("2024-08-19T18:05:00+14:30", False),
    ],
)
def test_file_metadata_timestamp_carries_a_timezone(value, expected, local_models):
    """A point in time without a timezone is ambiguous once the asset is exchanged;
    XML Schema dateTimeStamp requires one, Z or an offset within 14:00 of UTC."""
    data = Graph().parse(data=FILE_METADATA, format="turtle")
    data.add(
        (URIRef("urn:test:file"), M.timestamp, Literal(value, datatype=XSD.dateTime))
    )
    assert conforms(data, local_models) is expected


@pytest.mark.parametrize(
    "mime_type,expected",
    [("haptics/hjif", True), ("x-custom/format", True), ("unknown/format", False)],
)
def test_file_metadata_mime_type_has_a_registered_top_level_type(
    mime_type, expected, local_models
):
    data = Graph().parse(data=FILE_METADATA, format="turtle")
    data.set((URIRef("urn:test:file"), M.mimeType, Literal(mime_type)))
    assert conforms(data, local_models) is expected


LINK = """
@prefix m: <https://w3id.org/ascs-ev/envited-x/manifest/v6/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
<urn:test:link> m:hasFileMetadata [ a m:FileMetadata ;
    m:filePath "./file.bin"^^xsd:anyURI ; m:mimeType "application/octet-stream" ] .
"""


@pytest.mark.parametrize(
    "link_class,role,category,expected",
    [
        (E.ExtendedLink, E.isOwner, E.isSimulationData, True),
        (E.ExtendedLink, M.isPublic, M.isMiscellaneous, True),
        (E.ExtendedLink, E.isOwner, E.isUnknown, False),
        (E.ExtendedLink, E.isUnknown, E.isMedia, False),
        (E.LicenseLinkReference, M.isPublic, M.isLicense, True),
        (E.LicenseLinkReference, M.isPublic, E.isMedia, False),
        (E.LicenseLinkReference, E.isUnknown, M.isLicense, False),
        (E.ManifestLink, E.isRegistered, M.isManifest, True),
        (E.ManifestLink, E.isRegistered, M.isLicense, False),
        (E.ManifestLink, E.isUnknown, M.isManifest, False),
        (E.ManifestLinkReference, M.isPublic, M.isManifest, True),
        (E.ManifestLinkReference, M.isPublic, E.isMetadata, False),
        (E.ManifestLinkReference, E.isUnknown, M.isManifest, False),
    ],
)
def test_envited_x_link_classes_use_the_envited_x_vocabulary(
    link_class, role, category, expected, local_models
):
    """Each named link class narrows access role and category on its own."""
    link = URIRef("urn:test:link")
    data = Graph().parse(data=LINK, format="turtle")
    data.add((link, RDF.type, link_class))
    data.add((link, M.hasAccessRole, role))
    data.add((link, M.hasCategory, category))
    data.add((link, M.iri, URIRef("urn:test:manifest")))
    assert conforms(data, local_models) is expected


def test_manifest_link_reference_names_the_manifest_by_iri(local_models):
    link = URIRef("urn:test:link")
    data = Graph().parse(data=LINK, format="turtle")
    data.add((link, RDF.type, E.ManifestLinkReference))
    data.add((link, M.hasAccessRole, M.isPublic))
    data.add((link, M.hasCategory, M.isManifest))
    assert not conforms(data, local_models)
    data.add((link, M.iri, URIRef("urn:test:manifest")))
    assert conforms(data, local_models)


def test_every_manifest_link_property_specialises_has_link():
    owl = Graph().parse(ROOT / "artifacts/manifest/manifest.owl.ttl")
    for prop in (
        M.hasManifestReference,
        M.hasLicense,
        M.hasArtifacts,
        M.hasReferencedArtifacts,
    ):
        assert (prop, RDFS.subPropertyOf, M.hasLink) in owl, prop


def test_envited_x_reuses_canonical_manifest_individuals():
    """envited-x v4 reuses manifest:isPublic/isLicense/isManifest/isMiscellaneous
    rather than minting duplicate envited-x:* IRIs."""
    owl = Graph().parse(ROOT / "artifacts/envited-x/envited-x.owl.ttl")
    for local_name in ("isPublic", "isLicense", "isManifest", "isMiscellaneous"):
        assert (E[local_name], None, None) not in owl, (
            f"Duplicate envited-x:{local_name} minted"
        )
        assert (M[local_name], RDF.type, OWL.NamedIndividual) in owl


def test_simulation_asset_external_manifest_must_satisfy_simulation_manifest(
    local_models,
):
    """An external manifest linked from a SimulationAsset via manifest:Link + manifest:iri
    meets the rule of SimulationManifest even when typed only envited-x:Manifest or
    manifest:Manifest."""
    shapes_with_gx = Graph() + local_models[0]
    shapes_with_gx.parse(ROOT / "artifacts/gx/gx.shacl.ttl")
    ont_with_gx = Graph() + local_models[1]
    ont_with_gx.parse(ROOT / "artifacts/gx/gx.owl.ttl")
    models = (shapes_with_gx, ont_with_gx)

    incomplete = Graph().parse(
        data="""
        @prefix e: <https://w3id.org/ascs-ev/envited-x/envited-x/v4/> .
        @prefix m: <https://w3id.org/ascs-ev/envited-x/manifest/v6/> .
        @prefix gx: <https://w3id.org/gaia-x/development#> .
        @prefix sdo: <https://schema.org/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        <urn:asset> a e:SimulationAsset ;
          e:hasResourceDescription [
            a e:ResourceDescription ;
            sdo:name "Test" ; sdo:description "Desc" ;
            gx:copyrightOwnedBy "Example" ; gx:license "MIT" ; gx:resourcePolicy "allow"
          ] ;
          e:hasManifest [
            a m:Link ; m:hasAccessRole m:isPublic ; m:hasCategory m:isManifest ;
            m:iri <urn:ext-manifest> ; m:note "ext" ;
            m:conformsTo <https://w3id.org/ascs-ev/envited-x/envited-x/v4> ;
            m:hasFileMetadata [ a m:FileMetadata ; m:filePath "./m.json"^^xsd:anyURI ; m:mimeType "application/ld+json" ]
          ] .
        <urn:ext-manifest> a e:Manifest ;
          m:hasManifestReference [ a m:Link ; m:hasAccessRole m:isPublic ; m:hasCategory m:isManifest ;
            m:hasFileMetadata [ a m:FileMetadata ; m:filePath "./m.json"^^xsd:anyURI ; m:mimeType "application/ld+json" ] ] ;
          m:hasLicense [ a m:Link ; m:hasAccessRole m:isPublic ; m:hasCategory m:isLicense ;
            m:hasFileMetadata [ a m:FileMetadata ; m:filePath "./LICENSE"^^xsd:anyURI ; m:mimeType "text/plain" ] ] ;
          m:hasArtifacts [ a m:Link ; m:hasAccessRole m:isPublic ; m:hasCategory e:isSimulationData ;
            m:hasFileMetadata [ a m:FileMetadata ; m:filePath "./a.bin"^^xsd:anyURI ; m:mimeType "application/octet-stream" ] ] .
        """,
        format="turtle",
    )
    assert not conforms(incomplete, models, inference="rdfs")

    manifest = URIRef("urn:ext-manifest")

    def add_artifact(data, category):
        artifact = URIRef(f"{category}-artifact")
        data.add((manifest, M.hasArtifacts, artifact))
        for prop, value in (
            (RDF.type, M.Link),
            (M.hasAccessRole, M.isPublic),
            (M.hasCategory, category),
            (M.hasFileMetadata, URIRef("urn:test:file")),
        ):
            data.add((artifact, prop, value))

    complete = incomplete + Graph().parse(data=FILE_METADATA, format="turtle")
    for category in (E.isDocumentation, E.isMetadata, E.isMedia):
        add_artifact(complete, category)
    assert conforms(complete, models, inference="rdfs")

    complete.set((manifest, RDF.type, M.Manifest))
    assert conforms(complete, models, inference="rdfs")
    other_category = URIRef("urn:test:other-category")
    complete.add((other_category, RDF.type, M.Category))
    add_artifact(complete, other_category)
    assert not conforms(complete, models, inference="rdfs"), (
        "the links of an external manifest use the ENVITED-X categories"
    )

    undescribed = incomplete + Graph()
    undescribed.remove((manifest, None, None))
    assert conforms(undescribed, models, inference="rdfs")


MCAP_FORMAT = """
@prefix o: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/> .
<urn:test:format> a o:Format ; o:fileFormat "MCAP" ;
    o:osiTraceFormatVersion "3.8.0" ;
    o:minOsiVersion "3.6.0" ; o:maxOsiVersion "3.7.0" ;
    o:minProtobufVersion "3.20.0" ; o:maxProtobufVersion "3.21.0" ;
    o:hasChannel <urn:test:channel> .
<urn:test:channel> a o:Channel ; o:topic "t" ; o:messageType "SensorData" ;
    o:osiVersion "3.7.0" ; o:protobufVersion "3.21.0" .
"""


@pytest.mark.parametrize(
    "subject,field",
    [
        ("channel", OSI.topic),
        ("channel", OSI.messageType),
        ("channel", OSI.osiVersion),
        ("channel", OSI.protobufVersion),
        ("format", OSI.fileFormat),
        ("format", OSI.hasChannel),
        ("format", OSI.osiTraceFormatVersion),
        ("format", OSI.minOsiVersion),
        ("format", OSI.maxOsiVersion),
        ("format", OSI.minProtobufVersion),
        ("format", OSI.maxProtobufVersion),
    ],
)
def test_mcap_description_requires_what_the_file_must_hold(
    subject, field, local_models
):
    """ASAM OSI: a multi channel trace file holds at least one OSI channel, the five
    mandatory entries of its net.asam.osi.trace metadata record, and the OSI and
    protobuf version of each channel."""
    data = Graph().parse(data=MCAP_FORMAT, format="turtle")
    assert conforms(data, local_models)
    data.remove((URIRef(f"urn:test:{subject}"), field, None))
    assert not conforms(data, local_models)


@pytest.mark.parametrize(
    "file_format,expected", [("OSI", True), ("TXTH", True), (None, False)]
)
def test_single_channel_format_states_its_file_format(
    file_format, expected, local_models
):
    """fileFormat tells the two forms of a Format apart, so every Format states it."""
    data = Graph().parse(
        data="""
        @prefix o: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/> .
        <urn:test:format> a o:Format ; o:formatType "ASAM OSI SensorData" ;
            o:version "3.7.0/3.20.0" .
        """,
        format="turtle",
    )
    if file_format is not None:
        data.add((URIRef("urn:test:format"), OSI.fileFormat, Literal(file_format)))
    assert conforms(data, local_models) is expected


@pytest.mark.parametrize(
    "field,value",
    [
        (OSI.compression, "zstd"),
        (OSI.osiTraceFormatVersion, "3.8.0"),
        (OSI.minOsiVersion, "3.7.0"),
        (OSI.maxOsiVersion, "3.7.0"),
        (OSI.minProtobufVersion, "3.20.0"),
        (OSI.maxProtobufVersion, "3.20.0"),
    ],
)
def test_single_channel_format_holds_nothing_of_a_multi_channel_file(
    field, value, local_models
):
    """ASAM OSI: the single channel formats hold no meta-data, and only MCAP has
    chunks to compress."""
    data = Graph().parse(
        data="""
        @prefix o: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        <urn:test:format> a o:Format ; o:fileFormat "OSI" ;
            o:formatType "ASAM OSI SensorData" ; o:version "3.7.0/3.20.0" ;
            o:zeroTime "2024-06-03T14:37:10Z"^^xsd:dateTime .
        """,
        format="turtle",
    )
    assert conforms(data, local_models)
    data.add((URIRef("urn:test:format"), field, Literal(value)))
    assert not conforms(data, local_models)


@pytest.mark.parametrize(
    "field,value",
    [(OSI.formatType, "ASAM OSI SensorData"), (OSI.version, "3.7.0/3.21.0")],
)
def test_multi_channel_format_leaves_type_and_version_to_its_channels(
    field, value, local_models
):
    """formatType and version describe the one message stream of a single-channel
    file; the channels of an MCAP file state their own."""
    data = Graph().parse(data=MCAP_FORMAT, format="turtle")
    data.add((URIRef("urn:test:format"), field, Literal(value)))
    assert not conforms(data, local_models)


TIMES = [
    (OSI.Content, OSI.startTime),
    (OSI.Content, OSI.stopTime),
    (OSI.Event, OSI.time),
    (OSI.Format, OSI.zeroTime),
    (OSI.DataSource, OSI.creationTime),
    (M.FileMetadata, M.timestamp),
]


@pytest.mark.parametrize("owner,field", TIMES)
def test_every_point_in_time_ends_in_a_date_time_stamp_timezone(
    owner, field, local_models
):
    """XML Schema dateTimeStamp: Z or an offset within 14:00 of UTC. The value is
    an xsd:dateTime, the type the contexts and Gaia-X use."""

    shapes, ontology = local_models

    def violates(value, datatype=XSD.dateTime):
        # The node holds nothing else, so only results on this property count.
        data = Graph()
        node = URIRef("urn:test:node")
        data.add((node, RDF.type, owner))
        data.add((node, field, Literal(value, datatype=datatype)))
        report = validate(data + ontology, shacl_graph=shapes, inference="none")[1]
        return (None, SH.resultPath, field) in report

    for accepted in ("2024-05-11T13:20:03Z", "2024-05-11T13:20:03.25+14:00"):
        assert not violates(accepted), accepted
    for rejected in ("2024-05-11T13:20:03", "2024-05-11T13:20:03+14:01"):
        assert violates(rejected), rejected
    assert violates("2024-05-11T13:20:03Z", XSD.dateTimeStamp)


def test_ositrace_format_mutual_exclusion_and_quality_and_report_iri(local_models):
    """Single-channel OSI forbids hasChannel; osiTraceFormatVersion is a version;
    Quality accuracies are non-negative; validationReport is an IRI node."""
    hybrid = Graph().parse(
        data="""
        @prefix o: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/> .
        <urn:f> a o:Format ; o:fileFormat "OSI" ; o:formatType "ASAM OSI SensorData" ; o:version "3.7.0" ;
          o:hasChannel [ a o:Channel ; o:topic "t" ; o:messageType "SensorData" ;
            o:osiVersion "3.7.0" ; o:protobufVersion "3.21.0" ] .
        """,
        format="turtle",
    )
    assert not conforms(hybrid, local_models)
    hybrid.remove((URIRef("urn:f"), OSI.hasChannel, None))
    assert conforms(hybrid, local_models), "the channel was the only violation"

    mcap = Graph().parse(data=MCAP_FORMAT, format="turtle")
    assert conforms(mcap, local_models)
    # The name of the metadata record is not the version it carries.
    mcap.set(
        (
            URIRef("urn:test:format"),
            OSI.osiTraceFormatVersion,
            Literal("net.asam.osi.trace"),
        )
    )
    assert not conforms(mcap, local_models)

    bad_qual = Graph().parse(
        data="""
        @prefix o: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        <urn:q> a o:Quality ; o:precision "-0.1"^^xsd:float .
        """,
        format="turtle",
    )
    assert not conforms(bad_qual, local_models)

    iri_report = Graph().parse(
        data="""
        @prefix o: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/> .
        <urn:q> a o:Quality ; o:validationReport <https://example.org/report.xqar> .
        """,
        format="turtle",
    )
    lit_report = Graph().parse(
        data="""
        @prefix o: <https://w3id.org/ascs-ev/envited-x/ositrace/v7/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        <urn:q> a o:Quality ; o:validationReport "https://example.org/report.xqar"^^xsd:anyURI .
        """,
        format="turtle",
    )
    assert conforms(iri_report, local_models)
    assert not conforms(lit_report, local_models)


LONG_VALUES = [
    "a" * 20000 + "!",
    "Z" * 20000 + "a",
    " " * 20000 + "!",
    "1." * 10000 + "!",
    "+00:0" * 4000,
    "b" + "a" * 20000 + "!",
    "f" + "ab" * 10000 + "x",
    "a" * 20000 + "/",
    "a" * 20000 + "\\",
    "." * 20000 + "/",
    "1" * 40000 + "!",
    "x-" * 30000,
    "LicenseRef-" * 8000 + "!",
    "b" * 20000 + "!",
]


@pytest.mark.parametrize("domain", LINKML_DOMAINS)
def test_generated_patterns_reject_a_long_value_quickly(domain):
    """pySHACL matches sh:pattern with Python's re, which backtracks: a pattern such
    as ``.*Z$`` needs quadratic time to reject a long value, seconds for 20,000
    characters."""
    patterns = {
        str(pattern)
        for path in sorted((ROOT / f"artifacts/{domain}").glob("*.shacl.ttl"))
        for pattern in Graph().parse(path).objects(None, SH.pattern)
    }
    started = time.perf_counter()
    for pattern in patterns:
        for value in LONG_VALUES:
            re.search(pattern, value)
    assert time.perf_counter() - started < 2


@pytest.mark.parametrize(
    "subject,field,value,expected",
    [
        ("format", OSI.minOsiVersion, "3.6.0", True),
        ("format", OSI.minOsiVersion, "3.6", False),
        ("format", OSI.maxProtobufVersion, "v3.21.0", False),
        ("channel", OSI.protobufVersion, "3.21.12", True),
        ("channel", OSI.protobufVersion, "latest", False),
        ("format", OSI.zeroTime, "2024-06-03T14:37:10Z", True),
        ("format", OSI.zeroTime, "2024-06-03T14:37:10+02:00", True),
        ("format", OSI.zeroTime, "2024-06-03T14:37:10", False),
    ],
)
def test_mcap_metadata_follows_the_osi_trace_file_format(
    subject, field, value, expected, local_models
):
    """ASAM OSI: versions are major.minor.patch, zero_time carries a timezone."""
    data = Graph().parse(data=MCAP_FORMAT, format="turtle")
    datatype = XSD.dateTime if field == OSI.zeroTime else None
    data.set((URIRef(f"urn:test:{subject}"), field, Literal(value, datatype=datatype)))
    assert conforms(data, local_models) is expected


def test_mcap_chunks_may_differ_in_compression(local_models):
    """MCAP names the compression in each chunk record; ASAM OSI allows a chunk to
    be uncompressed, zstd or lz4."""
    data = Graph().parse(data=MCAP_FORMAT, format="turtle")
    for value in ("zstd", "uncompressed"):
        data.add((URIRef("urn:test:format"), OSI.compression, Literal(value)))
    assert conforms(data, local_models)
    data.add((URIRef("urn:test:format"), OSI.compression, Literal("gzip")))
    assert not conforms(data, local_models)


@pytest.mark.parametrize(
    "creation_time,expected",
    [
        ("2024-09-12T09:15:02+02:00", True),
        ("2024-09-12T07:15:02Z", True),
        ("2024-09-12T09:15:02", False),
    ],
)
def test_trace_origin_creation_time_carries_a_timezone(
    creation_time, expected, local_models
):
    """ASAM OSI recommends creation_time (with a timezone) and authors (a list of
    entities) in the net.asam.osi.trace record; a DataSource takes several
    authors."""
    source = URIRef("urn:test:source")
    data = Graph()
    data.add((source, RDF.type, OSI.DataSource))
    for author in ("Example Simulation Team", "Example Proving Ground Operator"):
        data.add((source, OSI.authors, Literal(author)))
    data.add((source, OSI.creationTime, Literal(creation_time, datatype=XSD.dateTime)))
    assert conforms(data, local_models) is expected


def test_geodetic_reference_and_geographic_bounds(local_models):
    data = Graph().parse(
        data="""
        @prefix g: <https://w3id.org/ascs-ev/envited-x/georeference/v6/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        <urn:test:crs> a g:GeodeticReferenceSystem; g:hasOrigin <urn:test:origin>;
            g:codeEPSG 32632 .
        <urn:test:origin> a g:LatLonCoordinate; g:lat "1.0"^^xsd:double;
            g:lon "2.0"^^xsd:double .
    """,
        format="turtle",
    )
    assert conforms(data, local_models)
    data.remove((URIRef("urn:test:crs"), G.codeEPSG, None))
    assert not conforms(data, local_models)
    data.add(
        (URIRef("urn:test:crs"), G.coordinateSystemName, Literal("local Cartesian"))
    )
    assert conforms(data, local_models)

    bad_coord = Graph().parse(
        data="""
        @prefix g: <https://w3id.org/ascs-ev/envited-x/georeference/v6/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        <urn:c> a g:LatLonCoordinate ; g:lat "95.0"^^xsd:double ; g:lon "0.0"^^xsd:double .
        """,
        format="turtle",
    )
    bad_bbox = Graph().parse(
        data="""
        @prefix g: <https://w3id.org/ascs-ev/envited-x/georeference/v6/> .
        @prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
        <urn:b> a g:BoundingBox ; g:xMin "10.0"^^xsd:double ; g:xMax "5.0"^^xsd:double ;
          g:yMin "1.0"^^xsd:double ; g:yMax "2.0"^^xsd:double .
        """,
        format="turtle",
    )
    assert not conforms(bad_coord, local_models)
    assert not conforms(bad_bbox, local_models)
    for bad, good in ((bad_coord, (G.lat, 85.0)), (bad_bbox, (G.xMin, 1.0))):
        subject = next(bad.subjects(RDF.type, None))
        bad.set((subject, good[0], Literal(good[1], datatype=XSD.double)))
        assert conforms(bad, local_models), "the bound was the only violation"


@pytest.mark.parametrize(
    "x_min,y_min,x_max,y_max,expected",
    [
        (10.7207, 52.2967, 10.7304, 52.3158, True),
        (-180.0, -90.0, 180.0, 90.0, True),
        (10.7207, 52.2967, 10.7207, 52.2967, True),
        (10.7304, 52.2967, 10.7207, 52.3158, False),
        (10.7207, 52.3158, 10.7304, 52.2967, False),
        (10.7207, 52.2967, 180.5, 52.3158, False),
        (10.7207, -90.5, 10.7304, 52.3158, False),
        (617365.4, 5795522.1, 618027.9, 5797659.6, False),
    ],
)
def test_bounding_box_is_a_geographic_extent_in_degrees(
    x_min, y_min, x_max, y_max, expected, local_models
):
    """ASAM axes (x east, y north) with the values of osi3::GeodeticPosition: x is a
    longitude in [-180, 180] and y a latitude in [-90, 90]. Values that leave
    those ranges, as projected metres at UTM scale do, are rejected, and so is a
    minimum greater than its maximum."""
    box = URIRef("urn:test:box")
    data = Graph()
    data.add((box, RDF.type, G.BoundingBox))
    for field, value in (
        (G.xMin, x_min),
        (G.yMin, y_min),
        (G.xMax, x_max),
        (G.yMax, y_max),
    ):
        data.add((box, field, Literal(value)))
    assert conforms(data, local_models) is expected


def test_georeference_coordinates_are_double_precision(local_models):
    """A JSON number with a fraction is an xsd:double in JSON-LD; xsd:float loses metres."""
    coordinate = URIRef("urn:test:coordinate")
    data = Graph()
    data.add((coordinate, RDF.type, G.LatLonCoordinate))
    data.add((coordinate, G.lat, Literal(52.27532946399296)))
    data.add((coordinate, G.lon, Literal(10.685571633942278)))
    assert conforms(data, local_models)
    data.set((coordinate, G.lat, Literal("52.275329", datatype=XSD.float)))
    assert not conforms(data, local_models)


@pytest.mark.parametrize(
    "state,expected",
    [
        ("DE-BY", True),
        ("FR-2A", True),
        ("CZ-20A", True),
        ("DE-", False),
        ("DE-BAYE", False),
    ],
)
def test_project_location_state_is_an_iso_3166_2_code(state, expected, local_models):
    """ISO 3166-2: alpha-2 country code, hyphen, up to three letters or digits."""
    data = Graph().parse(
        data="""
        @prefix g: <https://w3id.org/ascs-ev/envited-x/georeference/v6/> .
        <urn:test:location> a g:ProjectLocation ; g:hasBoundingBox [
            a g:BoundingBox ; g:xMin 1.5e0 ; g:xMax 2.5e0 ; g:yMin 1.5e0 ; g:yMax 2.5e0 ] .
        """,
        format="turtle",
    )
    data.add((URIRef("urn:test:location"), G.state, Literal(state)))
    assert conforms(data, local_models) is expected


def test_openlabel_owns_quantitative_value_mapped_to_schema_org():
    owl = Graph().parse(ROOT / "artifacts/openlabel/openlabel.owl.ttl")
    shapes = Graph().parse(ROOT / "artifacts/openlabel/openlabel.shacl.ttl")
    assert (OPENLABEL.QuantitativeValue, RDF.type, OWL.Class) in owl
    assert (OPENLABEL.QuantitativeValue, SKOS.exactMatch, SDO.QuantitativeValue) in owl
    assert (None, SH.targetClass, OPENLABEL.QuantitativeValue) in shapes
    for field in (OPENLABEL.minValue, OPENLABEL.maxValue):
        assert (field, RDF.type, OWL.DatatypeProperty) in owl
        assert (None, SH.path, field) in shapes


@pytest.mark.skipif(
    os.name == "nt",
    reason="build_linkml_domain.sh is a bash script; on Windows `bash` may be WSL's, outside this environment",
)
def test_skipped_rule_leaves_existing_artifacts_untouched(tmp_path):
    scripts = tmp_path / "scripts"
    scripts.mkdir()
    shutil.copy2(ROOT / "scripts/build_linkml_domain.sh", scripts)
    schema = tmp_path / "linkml/probe"
    schema.mkdir(parents=True)
    (schema / "probe.yaml").write_text("""
 id: https://example.org/probe
 name: probe
 prefixes:
   ex: https://example.org/
   linkml: https://w3id.org/linkml/
 default_prefix: ex
 imports: [linkml:types]
 classes:
   Thing:
     attributes:
       value: {range: string}
     rules:
       - postconditions:
           slot_conditions:
             value: {required: true}
""")
    output = tmp_path / "output"
    output.mkdir()
    for suffix in ("owl.ttl", "shacl.ttl", "context.jsonld"):
        (output / f"probe.{suffix}").write_text("existing artifact\n")
    tools = str(Path(sys.executable).parent)
    result = subprocess.run(
        ["bash", str(scripts / "build_linkml_domain.sh"), "probe", str(output)],
        capture_output=True,
        text=True,
        env={**os.environ, "PATH": f"{tools}{os.pathsep}{os.environ['PATH']}"},
    )
    assert result.returncode != 0
    assert "skipped, because" in result.stderr
    assert all(path.read_text() == "existing artifact\n" for path in output.iterdir())
