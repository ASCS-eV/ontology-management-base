#!/usr/bin/env python3
"""
Unit tests for omb.utils.properties_updater.
"""

import html
import json
import re
from pathlib import Path

import pytest
import rdflib

from omb.utils import (
    class_model,
    class_page_generator,
    doc_helpers,
    properties_updater,
)


DECLARED_ONLY_OWL = """
@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix ex: <http://example.org/domain/> .
@prefix other: <http://example.org/other/> .

<http://example.org/domain> a owl:Ontology, other:Header .
other:Header a owl:Class .
other:Described a owl:Class ; rdfs:label "Described here" .
ex:Thing a owl:Class ; rdfs:subClassOf other:Described, ex:Parent .
ex:Parent a owl:Class .
"""
# other:Header is only declared and belongs to another namespace; ex:Parent is only
# declared too, but in the ontology's own namespace.
DESCRIBED = {
    "http://example.org/domain/Parent",
    "http://example.org/domain/Thing",
    "http://example.org/other/Described",
}


def test_extract_class_definitions_declared_only_class_is_left_out(temp_dir: Path):
    """A class an ontology only declares belongs to the ontology that defines it."""
    owl_file = temp_dir / "domain.owl.ttl"
    owl_file.write_text(DECLARED_ONLY_OWL, encoding="utf-8")

    classes = properties_updater.extract_class_definitions(owl_file)

    assert set(classes) == DESCRIBED


def test_extract_classes_declared_only_class_gets_no_page():
    """The class pages follow the same rule as the properties pages."""
    graph = rdflib.Graph().parse(data=DECLARED_ONLY_OWL, format="turtle")

    classes = class_page_generator.extract_classes(graph, "domain")

    assert set(classes) == DESCRIBED


def test_extract_shacl_properties_from_ttl(temp_dir: Path):
    ttl = """@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <http://example.org/> .

ex:Shape a sh:NodeShape ;
  sh:property [
    sh:path ex:prop ;
    sh:minCount 1 ;
    sh:maxCount 2 ;
    sh:description "desc" ;
    sh:datatype ex:Type ;
  ] .
"""
    file_path = temp_dir / "shape.shacl.ttl"
    file_path.write_text(ttl)

    graph = properties_updater.parse_graph(file_path, "turtle")
    props = properties_updater.extract_shacl_properties(graph, "shape.shacl.ttl")

    assert len(props) == 1
    assert str(props[0].path).endswith("prop")
    assert str(props[0].shape).endswith("Shape")
    assert str(props[0].min_count) == "1"
    assert str(props[0].max_count) == "2"
    assert props[0].filename == "shape.shacl.ttl"


PROPERTY_PATHS_TTL = """@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix ex: <http://example.org/> .

ex:Shape a sh:NodeShape ;
  sh:targetClass ex:Thing ;
  sh:property [ sh:path ( ex:first ex:second ) ; sh:minCount 1 ] ,
              [ sh:path [ sh:alternativePath ( ex:first ex:second ) ] ] ,
              [ sh:path ( [ sh:zeroOrMorePath ex:first ] ex:second ) ] ,
              [ sh:path [ sh:inversePath ex:first ] ] .
"""
PROPERTY_PATHS = [
    "^ex:first",
    "ex:first*/ex:second",
    "ex:first/ex:second",
    "ex:first|ex:second",
]


def test_extract_shacl_properties_property_path_is_written_as_sparql_path():
    """A path that is no single property has a blank node, whose label is not stable."""
    runs = []
    for _ in range(2):
        graph = rdflib.Graph().parse(data=PROPERTY_PATHS_TTL, format="turtle")
        props = properties_updater.extract_shacl_properties(graph, "shape.shacl.ttl")
        assert not any(prop.is_predicate for prop in props)
        runs.append(sorted(prop.path for prop in props))

    assert runs == [PROPERTY_PATHS, PROPERTY_PATHS]


def test_render_properties_property_path_is_inline_code_with_its_own_anchor():
    renders = []
    for _ in range(2):
        graph = rdflib.Graph().parse(data=PROPERTY_PATHS_TTL, format="turtle")
        props = properties_updater.extract_shacl_properties(graph, "shape.shacl.ttl")
        prefixes = properties_updater.extract_prefixes(graph)
        renders.append(
            (
                properties_updater.render_properties_table(props, prefixes),
                properties_updater.render_property_anchor_headings(props, prefixes),
            )
        )
    assert renders[0] == renders[1]
    table, headings = renders[0]

    # Markdown stays active inside HTML code and GitHub ends a cell at any pipe, so
    # every such character of a path is a character reference.
    cells = [
        "<code>^ex:first</code>",
        "<code>ex:first&#42;/ex:second</code>",
        "<code>ex:first/ex:second</code>",
        "<code>ex:first&#124;ex:second</code>",
    ]
    anchors = []
    for cell in cells:
        (anchor,) = re.findall(
            rf'<a id="(prop-[a-z0-9-]+)"></a>{re.escape(cell)}', table
        )
        assert f"#### {cell} {{: #{anchor} .property-anchor }}" in headings
        anchors.append(anchor)
    # ex:first/ex:second and ex:first|ex:second share every letter and digit.
    assert len(set(anchors)) == len(cells)
    assert all(row.count("|") == 9 for row in table.splitlines())


@pytest.mark.parametrize(
    "path",
    [
        "ex:a|^<http://example.org/b>",
        "ex:part_of*/ex:sub_class*",
        "ex:__init__/ex:__x__",
        "!(ex:a|ex:b)/ex:c+",
        "ex:a`b`[c](d)\\e",
    ],
)
def test_markdown_code_cell_renders_as_one_cell_of_literal_code(path):
    """Python-Markdown, which builds the documentation site, keeps the cell whole and
    reads no character of the path as Markdown."""
    markdown = pytest.importorskip("markdown")
    cell = doc_helpers.markdown_code_cell(path)

    page = markdown.markdown(
        f"|Path|Count|\n|---|---|\n|{cell}|1|", extensions=["tables", "attr_list"]
    )

    first, second = re.findall(r"<td>(.*?)</td>", page)
    assert second == "1"
    (code,) = re.findall(r"^<code>([^<]*)</code>$", first)
    assert html.unescape(code) == path


def test_render_property_anchor_headings_path_with_underscores_keeps_its_anchor():
    """Markdown reads ``__init__`` in an attribute list as emphasis and drops the id."""
    markdown = pytest.importorskip("markdown")
    prop = properties_updater.ShaclProperty(
        shape="ex:Shape",
        path="ex:__init__/ex:a_b_c",
        min_count=None,
        max_count=None,
        description=None,
        datatype=None,
        node_kind=None,
        filename="shape.shacl.ttl",
        is_predicate=False,
    )

    (heading,) = properties_updater.render_property_anchor_headings([prop], {})
    page = markdown.markdown(heading, extensions=["attr_list", "toc"])

    (anchor,) = re.findall(r'<h4 class="property-anchor" id="(prop-[a-z0-9-]+)">', page)
    assert f'<a id="{anchor}"></a>' in properties_updater.render_properties_table(
        [prop], {}
    )


def test_extract_properties_property_path_names_the_class_page_row():
    graph = rdflib.Graph().parse(data=PROPERTY_PATHS_TTL, format="turtle")
    thing = "http://example.org/Thing"
    classes = {
        thing: class_model.ClassInfo(
            iri=thing, label="Thing", comment=None, domain="ex", parents=[]
        )
    }

    class_model.extract_properties(graph, classes)

    assert sorted((p.path, p.name) for p in classes[thing].properties) == [
        (path, doc_helpers.markdown_code_cell(path)) for path in PROPERTY_PATHS
    ]


def test_prefix_helpers(temp_dir: Path):
    ttl = "@prefix ex: <http://example.org/> .\nex:Thing ex:prop ex:Other .\n"
    file_path = temp_dir / "data.ttl"
    file_path.write_text(ttl)

    graph = properties_updater.parse_graph(file_path, "turtle")
    prefixes = properties_updater.extract_prefixes(graph)
    assert "http://example.org/" in prefixes

    uri = "http://example.org/Thing"
    replaced = properties_updater._replace_with_prefix(
        uri, {"http://example.org/": "ex"}
    )
    assert replaced == ("ex", "Thing")


def test_parse_graph_preserves_authored_schema_prefix(temp_dir: Path):
    ttl = """@prefix schema: <https://schema.org/> .
@prefix ex: <http://example.org/> .

ex:Thing schema:name "Example" .
"""
    file_path = temp_dir / "data.ttl"
    file_path.write_text(ttl)

    graph = properties_updater.parse_graph(file_path, "turtle")
    prefixes = properties_updater.extract_prefixes(graph)

    assert prefixes["https://schema.org/"] == "schema"
    assert "http://schema.org/" not in prefixes


@pytest.fixture
def external_documentation_artifacts(tmp_path):
    artifacts = tmp_path / "caller-artifacts"
    domain = artifacts / "demo"
    domain.mkdir(parents=True)
    (domain / "demo.owl.ttl").write_text(
        "@prefix ex: <https://example.org/demo/> .\n"
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
        'ex: a owl:Ontology; owl:versionInfo "1.2" .\n'
        'ex:Thing a owl:Class; rdfs:label "Straße"@de .\n',
        encoding="utf-8",
    )
    (domain / "demo.shacl.ttl").write_text(
        "@prefix ex: <https://example.org/demo/> .\n"
        "@prefix sh: <http://www.w3.org/ns/shacl#> .\n"
        "ex:Shape a sh:NodeShape; sh:targetClass ex:Thing;\n"
        ' sh:property [ sh:path ex:name; sh:description "Straßenname"@de ] .\n',
        encoding="utf-8",
    )
    return artifacts


def test_main_external_input_creates_complete_documentation(
    external_documentation_artifacts, tmp_path
):
    artifacts = external_documentation_artifacts
    output = tmp_path / "output"
    before = {p: p.read_bytes() for p in artifacts.rglob("*") if p.is_file()}

    assert (
        properties_updater.main(
            ["--artifacts", str(artifacts), "--output", str(output)]
        )
        == 0
    )

    properties = output / "artifacts/demo/PROPERTIES.md"
    assert "Straße" in properties.read_text(encoding="utf-8")
    assert "Straßenname" in properties.read_text(encoding="utf-8")
    catalog = (output / "docs/ontologies/catalog.md").read_text(encoding="utf-8")
    assert "|demo|v1.2|" in catalog
    page = (output / "docs/ontologies/properties/demo.md").read_text(encoding="utf-8")
    assert '--8<-- "artifacts/demo/v1.2/PROPERTIES.md"' in page
    staged = output / "docs/artifacts/demo/v1.2"
    assert (staged / "PROPERTIES.md").read_bytes() == properties.read_bytes()
    for name in ("demo.owl.ttl", "demo.shacl.ttl"):
        assert (staged / name).read_bytes() == (artifacts / "demo" / name).read_bytes()
    assert (output / "docs/ontologies/properties.md").is_file()
    assert {p: p.read_bytes() for p in artifacts.rglob("*") if p.is_file()} == before


def test_main_preserves_existing_catalog_comments(
    external_documentation_artifacts, tmp_path
):
    output = tmp_path / "output"
    catalog = output / "docs/ontologies/catalog.md"
    catalog.parent.mkdir(parents=True)
    catalog.write_text(
        "# Authored introduction\n<!-- custom comment -->\n"
        "<!-- START_REGISTRY_TABLE -->\nstale table\n<!-- END_REGISTRY_TABLE -->\n"
        "Keep this conclusion.\n",
        encoding="utf-8",
    )
    assert (
        properties_updater.main(
            [
                "--artifacts",
                str(external_documentation_artifacts),
                "--output",
                str(output),
            ]
        )
        == 0
    )
    content = catalog.read_text(encoding="utf-8")
    assert content.startswith("# Authored introduction\n<!-- custom comment -->\n")
    assert content.endswith("Keep this conclusion.\n")
    assert "stale table" not in content


def test_update_catalog_missing_markers_preserves_authored_page(tmp_path):
    catalog = tmp_path / "catalog.md"
    catalog.write_text("# Hand-authored catalog", encoding="utf-8")
    with pytest.raises(ValueError, match="markers"):
        properties_updater.update_catalog_table(catalog, "new table", create=True)
    assert catalog.read_text(encoding="utf-8") == "# Hand-authored catalog"


def test_extract_class_definitions_and_consumer_registry_support_skos_and_pav(tmp_path):
    artifacts = tmp_path / "artifacts"
    domain = artifacts / "demo"
    domain.mkdir(parents=True)
    (domain / "demo.owl.ttl").write_text(
        "@prefix ex: <https://example.org/demo/v2/> .\n"
        "@prefix owl: <http://www.w3.org/2002/07/owl#> .\n"
        "@prefix pav: <http://purl.org/pav/> .\n"
        "@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .\n"
        "@prefix skos: <http://www.w3.org/2004/02/skos/core#> .\n"
        "<https://example.org/demo/v2> a owl:Ontology ;\n"
        '  pav:version "2.0.0-alpha" ;\n'
        '  skos:definition "Demo ontology overview."@en .\n'
        'ex:Rain a owl:Class ; rdfs:label "Rain"@en ;\n'
        '  skos:definition "Liquid precipitation."@en .\n',
        encoding="utf-8",
    )
    (domain / "demo.shacl.ttl").write_text(
        "@prefix ex: <https://example.org/demo/v2/> .\n"
        "@prefix sh: <http://www.w3.org/ns/shacl#> .\n"
        "ex:RainShape a sh:NodeShape ; sh:targetClass ex:Rain .\n",
        encoding="utf-8",
    )
    output = tmp_path / "out"
    assert (
        properties_updater.main(
            ["--artifacts", str(artifacts), "--output", str(output)]
        )
        == 0
    )
    md = (output / "artifacts/demo/PROPERTIES.md").read_text(encoding="utf-8")
    assert "Demo ontology overview." in md
    assert "Liquid precipitation." in md
    catalog = (output / "docs/ontologies/catalog.md").read_text(encoding="utf-8")
    assert "|demo|v2.0.0-alpha|" in catalog


@pytest.mark.parametrize("failure", ["missing", "empty", "malformed"])
def test_main_invalid_artifacts_returns_error(
    external_documentation_artifacts, tmp_path, failure
):
    artifacts = external_documentation_artifacts
    if failure == "missing":
        artifacts = tmp_path / "missing"
    elif failure == "empty":
        artifacts = tmp_path / "empty"
        artifacts.mkdir()
    else:
        (artifacts / "demo/demo.shacl.ttl").write_text("not Turtle", encoding="utf-8")
    assert (
        properties_updater.main(
            ["--artifacts", str(artifacts), "--output", str(tmp_path / "output")]
        )
        == 1
    )
    assert not (tmp_path / "output").exists()


def test_main_external_default_output_is_cwd(
    external_documentation_artifacts, tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    assert (
        properties_updater.main(["--artifacts", str(external_documentation_artifacts)])
        == 0
    )
    assert (tmp_path / "generated-docs/docs/ontologies/catalog.md").is_file()
    assert not (external_documentation_artifacts / "demo/PROPERTIES.md").exists()


def test_main_source_defaults_preserve_release_registry(
    external_documentation_artifacts, tmp_path, monkeypatch
):
    source = tmp_path / "source"
    source.mkdir()
    (source / "omb").mkdir()
    (source / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    artifacts = source / "artifacts"
    external_documentation_artifacts.rename(artifacts)
    docs = source / "docs"
    catalog = docs / "ontologies/catalog.md"
    catalog.parent.mkdir(parents=True)
    catalog.write_text(
        "# Contributor catalog\n<!-- preserve me -->\n"
        "<!-- START_REGISTRY_TABLE -->\nold\n<!-- END_REGISTRY_TABLE -->\n",
        encoding="utf-8",
    )
    registry = {
        "ontologies": {
            "demo": {
                "latest": "v99",
                "versions": {
                    "v99": {
                        "files": {
                            "ontology": "artifacts/demo/demo.owl.ttl",
                            "properties": "artifacts/demo/PROPERTIES.md",
                        }
                    }
                },
            }
        },
    }
    registry_path = docs / "registry.json"
    registry_path.write_text(json.dumps(registry), encoding="utf-8")
    original_registry = registry_path.read_bytes()
    monkeypatch.setattr(properties_updater, "ROOT_DIR", source)
    monkeypatch.setattr(properties_updater, "ARTIFACTS_DIR", artifacts)
    monkeypatch.setattr(properties_updater, "REGISTRY_PATH", registry_path)

    assert properties_updater.main([]) == 0

    assert registry_path.read_bytes() == original_registry
    assert (artifacts / "demo/PROPERTIES.md").is_file()
    content = catalog.read_text(encoding="utf-8")
    assert "<!-- preserve me -->" in content
    assert "|demo|v99|" in content
    assert "Version: `v99`" in (docs / "ontologies/properties/demo.md").read_text(
        encoding="utf-8"
    )
