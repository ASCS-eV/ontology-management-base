"""Consumer contract, runnable from a copied directory against an installed wheel.

FEATURE SET:
============
Positive/negative validation, CLI parity, SHACL coverage and generator I/O.

USAGE:
======
pytest tests/contract; scripts/verify_wheel_install.py runs installed variants.

NOTES:
======
Fixtures are self-contained and never read the repository's tests/data directory.
"""

import hashlib
import importlib.metadata
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from omb.api import ValidationSession, check_negative_fixtures, validate_data
from omb.utils.graph_loader import jsonld_graph_containers_supported

NS = "https://example.org/widget/v1/"
OWL = f"""@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix w: <{NS}> .
w: a owl:Ontology . w:Widget a owl:Class .
w:SpecialWidget a owl:Class; rdfs:subClassOf w:Widget .
"""
SHAPES = f"""@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix w: <{NS}> .
w:Shape a sh:NodeShape; sh:targetClass w:Widget;
sh:property [sh:path w:serial; sh:minCount 1; sh:message "Serial required"] .
"""
ROAD_NS = "https://example.org/road/v1/"
ROAD_CONTEXT = {
    "@vocab": ROAD_NS,
    "xsd": "http://www.w3.org/2001/XMLSchema#",
    "laneCount": {"@type": "xsd:positiveInteger"},
    "width": {"@type": "xsd:decimal"},
}
ROAD_OWL = f"""@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix r: <{ROAD_NS}> .
r: a owl:Ontology . r:Road a owl:Class .
r:laneCount a owl:DatatypeProperty; rdfs:domain r:Road; rdfs:range xsd:positiveInteger .
r:width a owl:DatatypeProperty; rdfs:domain r:Road; rdfs:range xsd:decimal .
"""
ROAD_SHAPES = f"""@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix r: <{ROAD_NS}> .
r:Shape a sh:NodeShape; sh:targetClass r:Road;
sh:property [sh:path r:laneCount; sh:datatype xsd:positiveInteger; sh:minInclusive 1];
sh:property [sh:path r:width; sh:datatype xsd:decimal] .
"""


@pytest.fixture
def consumer(tmp_path):
    artifacts = tmp_path / "artifacts" / "widget"
    artifacts.mkdir(parents=True)
    (artifacts / "widget.owl.ttl").write_text(OWL, encoding="utf-8")
    (artifacts / "widget.shacl.ttl").write_text(SHAPES, encoding="utf-8")
    (artifacts / "widget.context.jsonld").write_text(
        json.dumps({"@context": {"@vocab": NS}}), encoding="utf-8"
    )
    return tmp_path


def write_data(root, name="item", *, valid=True, kind="Widget", identifier=None):
    path = root / "data" / f"{name}.json"
    path.parent.mkdir(exist_ok=True)
    data = {
        "@context": {"@vocab": NS},
        "@id": identifier or f"urn:item:{name}",
        "@type": kind,
    }
    if valid:
        data["serial"] = "123"
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def write_presentation(root, *credentials, name="presentation", holder=None, kind=None):
    """A presentation whose credentials each sit in a named graph, as in VC 2.0."""
    path = root / "data" / f"{name}.json"
    path.parent.mkdir(exist_ok=True)
    term = {
        "@id": "https://www.w3.org/2018/credentials#verifiableCredential",
        "@type": "@id",
        "@container": "@graph",
        "@context": None,
    }
    data = {
        "@context": {"@vocab": NS, "verifiableCredential": term},
        "@id": "urn:presentation:1",
        "verifiableCredential": [
            {"@context": {"@vocab": NS}, **c} for c in credentials
        ],
    }
    if holder:
        data["https://www.w3.org/2018/credentials#holder"] = {"@id": holder}
    if kind:
        data["@type"] = kind
    path.write_text(json.dumps(data), encoding="utf-8")
    return path


def verdict(path, root, **mode):
    result = validate_data([path], artifacts=[root / "artifacts"], **mode)
    return result.return_code, [(v.focus_node, v.component) for v in result.violations]


# The second credential gives the first credential's widget its serial.
SPLIT_WIDGET = (
    {"@id": "urn:item:1", "@type": "Widget"},
    {"@id": "urn:item:1", "serial": "123"},
)


SPLITS_GRAPHS = pytest.mark.skipif(
    not jsonld_graph_containers_supported(),
    reason="rdflib puts @container: @graph values in the default graph",
)


@SPLITS_GRAPHS
@pytest.mark.parametrize("array", [False, True])
def test_per_graph_validates_each_credential_on_its_own(consumer, array):
    """Also when the document's top level is an array of node objects."""
    path = write_presentation(consumer, *SPLIT_WIDGET)
    if array:
        path.write_text(f"[{path.read_text(encoding='utf-8')}]", encoding="utf-8")
    assert verdict(path, consumer, per_graph=True) == (
        210,
        [("urn:item:1", "MinCountConstraintComponent")],
    )


@SPLITS_GRAPHS
def test_per_graph_validates_the_default_graph_too(consumer):
    path = write_presentation(
        consumer, {"@id": "urn:item:1", "@type": "Widget", "serial": "1"}, kind="Widget"
    )
    assert verdict(path, consumer, per_graph=True) == (
        210,
        [("urn:presentation:1", "MinCountConstraintComponent")],
    )


@pytest.mark.skipif(
    jsonld_graph_containers_supported(),
    reason="rdflib puts @container: @graph values in named graphs",
)
def test_per_graph_refuses_an_rdflib_that_cannot_split_graphs(consumer):
    result = validate_data(
        [write_presentation(consumer, *SPLIT_WIDGET)],
        artifacts=[consumer / "artifacts"],
        per_graph=True,
    )
    assert result.return_code == 99
    assert "RDFLib/rdflib#3835" in result.errors[0]


# A closed widget whose part is a widget.
CLOSED_SHAPES = f"""@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .
@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix w: <{NS}> .
w:Shape a sh:NodeShape; sh:targetClass w:Widget;
sh:closed true; sh:ignoredProperties (rdf:type);
sh:property [sh:path w:serial; sh:minCount 1];
sh:property [sh:path w:part; sh:class w:Widget] .
"""

# The second credential states a property of the widget that its shape does not allow.
CLOSING_WIDGET = (
    {"@id": "urn:item:1", "@type": "Widget", "serial": "1"},
    {"@id": "urn:item:1", "colour": "red"},
)


@pytest.fixture
def closed(consumer):
    (consumer / "artifacts" / "widget" / "widget.shacl.ttl").write_text(
        CLOSED_SHAPES, encoding="utf-8"
    )
    return consumer


@SPLITS_GRAPHS
def test_per_graph_keeps_one_credential_from_closing_another(closed):
    """A property that a second credential states about a widget is not the
    widget's in the first credential, which is secured and verified on its own."""
    path = write_presentation(closed, *CLOSING_WIDGET)
    assert verdict(path, closed) == (210, [("urn:item:1", "ClosedConstraintComponent")])
    assert verdict(path, closed, per_graph=True) == (0, [])


@SPLITS_GRAPHS
def test_the_session_and_the_cli_validate_per_graph(closed):
    path = write_presentation(closed, *CLOSING_WIDGET)
    artifacts = closed / "artifacts"
    session = ValidationSession(artifacts=[artifacts])
    assert session.validate([path], per_graph=True).return_code == 0
    args = ["--run", "check-data-conformance", "--data-paths", path]
    args += ["--artifacts", artifacts, "--offline"]
    assert run_cli(closed, "onto-validate", *args).returncode == 210
    result = run_cli(closed, "onto-validate", *args, "--per-graph")
    assert result.returncode == 0, result.stdout + result.stderr


PRESENTATION = "urn:presentation:1"
# How a document may write its top-level node, the presentation, given the rest of it.
OWN_DOCUMENT = {
    "iri": lambda body: {"@id": PRESENTATION, **body},
    "compact": lambda body: {"@id": "p:1", **body},
    "id-alias": lambda body: {"id": "p:1", **body},
    "type-scoped": lambda body: {"@type": "Scoped", "@id": "s:1", **body},
    "relative": lambda body: {"@id": "1", **body},
    "graph-name": lambda body: {"@id": PRESENTATION, "@graph": [body]},
    "reverse-only": lambda body: {"@id": PRESENTATION, "@reverse": {f"{NS}in": body}},
}


@SPLITS_GRAPHS
@pytest.mark.parametrize(
    "form, link, copy",
    [
        ("iri", PRESENTATION, None),
        ("compact", PRESENTATION, PRESENTATION),
        ("compact", "p:1", None),
        ("id-alias", PRESENTATION, PRESENTATION),
        ("type-scoped", PRESENTATION, PRESENTATION),
        ("relative", "1", "{data}/1"),
        ("graph-name", PRESENTATION, None),
        ("reverse-only", PRESENTATION, None),
    ],
)
def test_per_graph_never_loads_a_document_into_its_own_graphs(closed, form, link, copy):
    """A credential that links to its presentation, by the presentation's IRI or by
    the @id as the presentation writes it, loads neither the presentation nor a
    signed copy that writes the IRI in full. Loaded, either would bring the other
    credential back in. The @id may use a prefix from the context that the
    artifacts map, the @id alias of VC 2.0, a prefix from a type-scoped context or
    the document's base, and the top-level node may have no properties of its own."""
    first, second = CLOSING_WIDGET
    path = write_presentation(closed, first, {**second, "seeAlso": {"@id": link}})
    if copy:
        iri = copy.format(data=path.parent.resolve().as_uri())
        signed = json.loads(path.read_text(encoding="utf-8")) | {"@id": iri}
        (path.parent / "signed").mkdir()
        (path.parent / "signed" / "presentation.json").write_text(
            json.dumps(signed), encoding="utf-8"
        )
    context = {
        "@vocab": NS,
        "id": "@id",
        "p": "urn:presentation:",
        "Scoped": {"@id": f"{NS}Scoped", "@context": {"s": "urn:presentation:"}},
    }
    (closed / "artifacts" / "widget" / "widget.context.jsonld").write_text(
        json.dumps({"@context": context}), encoding="utf-8"
    )
    document = json.loads(path.read_text(encoding="utf-8"))
    body = {"verifiableCredential": document["verifiableCredential"]}
    vc = document["@context"]["verifiableCredential"]
    own = {"@vocab": None, "verifiableCredential": vc}
    top = {"@context": [f"{NS.rstrip('/')}/context", own]}
    path.write_text(json.dumps({**top, **OWN_DOCUMENT[form](body)}), encoding="utf-8")
    assert verdict(path, closed, per_graph=True) == (0, [])


@SPLITS_GRAPHS
def test_per_graph_reports_a_fixture_it_cannot_parse(closed):
    """A fixture that rdflib cannot parse leaves its reference unresolved, as in the
    union, and does not stop the validation."""
    first, second = CLOSING_WIDGET
    link = {"seeAlso": {"@id": "urn:broken:1"}}
    path = write_presentation(closed, first, {**second, **link})
    broken = {"@context": 5, "@id": "urn:broken:1"}
    (path.parent / "broken.json").write_text(json.dumps(broken), encoding="utf-8")
    assert verdict(path, closed, per_graph=True, strict=False) == (0, [])
    result = validate_data([path], artifacts=[closed / "artifacts"], per_graph=True)
    assert "1 unresolved IRI(s): urn:broken:1" in result.report_text


@SPLITS_GRAPHS
def test_per_graph_resolves_the_references_of_each_graph(closed):
    """A node that a second credential describes is still a reference to resolve
    in the first credential, which does not describe it."""
    part = "did:web:part.example"
    write_data(closed, "part", identifier=part)
    path = write_presentation(
        closed,
        {"@id": "urn:item:1", "@type": "Widget", "serial": "1", "part": {"@id": part}},
        {"@id": part, "colour": "red"},
    )
    assert verdict(path, closed) == (210, [("urn:item:1", "ClassConstraintComponent")])
    assert verdict(path, closed, per_graph=True) == (0, [])


@SPLITS_GRAPHS
@pytest.mark.parametrize("array", [False, True])
def test_per_graph_strict_names_each_dangling_reference_once(consumer, array):
    """Strict mode names a reference that no graph of the input describes once,
    however many graphs make it; a holder that the presentation's credential
    describes is no such reference. Also in a document without a top-level node."""
    holder = "did:web:holder.example"
    described = write_presentation(
        consumer, {"@id": holder, "@type": "Widget", "serial": "1"}, holder=holder
    )
    a, b, c = ({"@id": f"did:web:{x}.example"} for x in "abc")
    unresolved = write_presentation(
        consumer,
        {"@id": "urn:item:1", "@type": "Widget", "serial": "1", "seeAlso": [a, b]},
        {"@id": "urn:item:2", "@type": "Widget", "serial": "1", "seeAlso": [a, c]},
        name="unresolved",
        holder=a["@id"],
    )
    if array:
        text = unresolved.read_text(encoding="utf-8")
        unresolved.write_text(f"[{text}]", encoding="utf-8")
    result = validate_data(
        [described, unresolved], artifacts=[consumer / "artifacts"], per_graph=True
    )
    assert result.errors == [
        "Strict mode: 3 unresolved IRI(s): "
        "did:web:a.example, did:web:b.example, did:web:c.example"
    ]


@pytest.fixture
def road(tmp_path):
    artifacts = tmp_path / "artifacts" / "road"
    artifacts.mkdir(parents=True)
    (artifacts / "road.owl.ttl").write_text(ROAD_OWL, encoding="utf-8")
    (artifacts / "road.shacl.ttl").write_text(ROAD_SHAPES, encoding="utf-8")
    (artifacts / "road.context.jsonld").write_text(
        json.dumps({"@context": ROAD_CONTEXT}), encoding="utf-8"
    )
    return tmp_path


def write_road(root, lane_count, named_graph=False):
    path = root / "road.json"
    data = {
        "@id": "https://example.org/road/1",
        "@type": "Road",
        "laneCount": lane_count,
        "width": "3.5",
    }
    if named_graph:  # JSON-LD 1.1: a node's @graph is a named graph
        data = {"@id": "https://example.org/roads", "@graph": [data]}
    path.write_text(json.dumps({"@context": ROAD_CONTEXT, **data}), encoding="utf-8")
    return path


def run_cli(root, command, *args):
    env = dict(os.environ, PYTHONIOENCODING="cp1252", PYTHONDONTWRITEBYTECODE="1")
    if os.environ.get("OMB_EXPECT_INSTALLED"):
        env.pop("PYTHONPATH", None)
        executable = Path(sys.executable).parent / (
            command + (".exe" if os.name == "nt" else "")
        )
        invocation = [str(executable)]
    else:
        # Exercise the declared entry point in source runs; installed runs above
        # invoke the actual console script in an unrelated working directory.
        entry = next(
            e
            for e in importlib.metadata.distribution(
                "ontology-management-base"
            ).entry_points
            if e.name == command
        )
        invocation = [
            sys.executable,
            "-c",
            f"import sys; from {entry.module} import {entry.attr}; sys.exit({entry.attr}())",
        ]
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[2])
    return subprocess.run(
        invocation + list(map(str, args)),
        cwd=root,
        env=env,
        capture_output=True,
        encoding="utf-8",
        timeout=90,
    )


@pytest.mark.parametrize("per_resource", [False, True])
@pytest.mark.parametrize("strict", [False, True])
def test_missing_shapes_never_pass(consumer, per_resource, strict):
    result = validate_data(
        [write_data(consumer)], per_resource=per_resource, strict=strict
    )
    assert not result.conforms and result.return_code == 210
    assert result.shapes_loaded == 0
    assert result.errors and not result.violations  # no verdict was reached


@pytest.mark.parametrize("per_resource", [False, True])
def test_strict_routing_checks_every_input(consumer, per_resource):
    good = write_data(consumer, "good")
    bad = write_data(consumer, "bad", kind="https://unknown.example/Unmapped")
    result = validate_data(
        [good, bad], artifacts=[consumer / "artifacts"], per_resource=per_resource
    )
    assert not result.conforms and result.return_code == 210
    assert "https://unknown.example/Unmapped" in result.types_unrouted
    assert any("https://unknown.example/Unmapped" in error for error in result.errors)


@pytest.mark.parametrize("per_resource", [False, True])
@pytest.mark.parametrize("case", ["empty", "untargeted", "deactivated"])
def test_every_input_needs_active_coverage(consumer, per_resource, case):
    good = write_data(consumer, "good")
    bad = write_data(consumer, "bad", valid=False, kind="Widgte")
    if case == "empty":
        bad.write_text("{}", encoding="utf-8")
    if case == "deactivated":
        shapes = consumer / "artifacts/widget/widget.shacl.ttl"
        shapes.write_text(
            SHAPES.replace("a sh:NodeShape;", "a sh:NodeShape; sh:deactivated true;"),
            encoding="utf-8",
        )
    result = validate_data(
        [good, bad], artifacts=[consumer / "artifacts"], per_resource=per_resource
    )
    assert not result.conforms and result.return_code == 210
    assert result.errors
    assert "bad.json" in result.report_text


@pytest.mark.parametrize("per_resource", [False, True])
@pytest.mark.parametrize("shape", ["property", "implicit", "subject", "object", "node"])
def test_supported_shacl_targets_accept_and_reject(consumer, per_resource, shape):
    body = {
        "property": "w:S a sh:PropertyShape; sh:targetClass w:Widget; sh:path w:serial; sh:minCount 1 .",
        "implicit": "w:S sh:targetClass w:Widget; sh:property [sh:path w:serial; sh:minCount 1] .",
        "subject": 'w:S sh:targetSubjectsOf w:serial; sh:property [sh:path w:serial; sh:hasValue "123"] .',
        "object": 'w:S sh:targetObjectsOf w:serial; sh:in ("123") .',
        "node": "w:S sh:targetNode <urn:item:item>; sh:property [sh:path w:serial; sh:minCount 1] .",
    }[shape]
    component = {
        "property": "MinCountConstraintComponent",
        "implicit": "MinCountConstraintComponent",
        "subject": "HasValueConstraintComponent",
        "object": "InConstraintComponent",
        "node": "MinCountConstraintComponent",
    }[shape]
    (consumer / "artifacts/widget/widget.shacl.ttl").write_text(
        f"@prefix sh: <http://www.w3.org/ns/shacl#> . @prefix w: <{NS}> . {body}",
        encoding="utf-8",
    )
    data = write_data(consumer)
    result = validate_data(
        [data], artifacts=[consumer / "artifacts"], per_resource=per_resource
    )
    assert result.conforms, result.report_text
    assert result.shapes_loaded > 0
    payload = json.loads(data.read_text(encoding="utf-8"))
    if shape in {"subject", "object"}:
        payload["serial"] = "wrong"
    else:
        payload.pop("serial")
    data.write_text(json.dumps(payload), encoding="utf-8")
    result = validate_data(
        [data], artifacts=[consumer / "artifacts"], per_resource=per_resource
    )
    assert not result.conforms and result.return_code == 210
    assert not result.errors  # a real constraint violation, not a coverage failure
    assert [(v.component, v.severity) for v in result.violations] == [
        (component, "Violation")
    ]
    assert all(Path(v.file).name == data.name for v in result.violations)
    if not per_resource:
        assert result.report_graph is not None


@pytest.mark.parametrize("per_resource", [False, True])
def test_violations_name_the_file_they_were_found_in(consumer, per_resource):
    first = write_data(consumer, "first", valid=False)
    second = write_data(consumer, "second", valid=False)
    result = validate_data(
        [second, first], artifacts=[consumer / "artifacts"], per_resource=per_resource
    )
    assert not result.conforms and not result.errors
    assert [Path(v.file).name for v in result.violations] == [
        "first.json",
        "second.json",
    ]
    assert [v.focus_node for v in result.violations] == [
        "urn:item:first",
        "urn:item:second",
    ]


def test_blank_node_labels_stay_in_their_file(consumer):
    """A blank node label is local to its document (#151): merged, the second
    file's ``_:x`` gave the first file's widget its serial."""
    first = write_data(consumer, "first", valid=False, identifier="_:x")
    second = write_data(consumer, "second", identifier="_:x")
    result = validate_data([first, second], artifacts=[consumer / "artifacts"])
    assert [Path(v.file).name for v in result.violations] == ["first.json"]


@pytest.mark.parametrize("mode", ["none", "rdfs", "owlrl", "both"])
@pytest.mark.parametrize("per_resource", [False, True])
def test_subclass_target_coverage(consumer, mode, per_resource):
    data = write_data(consumer, kind="SpecialWidget")
    result = validate_data(
        [data],
        artifacts=[consumer / "artifacts"],
        inference_mode=mode,
        per_resource=per_resource,
    )
    assert result.conforms, result.report_text


@pytest.mark.parametrize("mode", ["none", "rdfs", "owlrl"])
@pytest.mark.parametrize("per_resource", [False, True])
def test_typed_json_numbers_conform_to_sh_datatype(road, mode, per_resource):
    result = validate_data(
        [write_road(road, 2)],
        artifacts=[road / "artifacts"],
        inference_mode=mode,
        per_resource=per_resource,
    )
    assert [str(v) for v in result.violations] == []
    assert result.conforms, result.report_text


@pytest.mark.parametrize("mode", ["none", "rdfs", "owlrl"])
@pytest.mark.parametrize("per_resource", [False, True])
@pytest.mark.parametrize("named_graph", [False, True])
def test_fractional_positive_integer_violates_sh_datatype(
    road, mode, per_resource, named_graph
):
    result = validate_data(
        [write_road(road, 2.5, named_graph)],
        artifacts=[road / "artifacts"],
        inference_mode=mode,
        per_resource=per_resource,
    )
    assert not result.conforms
    assert ("laneCount", "DatatypeConstraintComponent") in {
        (v.path, v.component) for v in result.violations
    }


def test_directory_did_inputs_are_all_checked(consumer):
    paired = write_data(
        consumer, "paired", valid=False, identifier="did:example:paired"
    )
    bad = write_data(
        consumer, "unpaired", valid=False, identifier="did:example:unpaired"
    )
    artifacts = consumer / "artifacts"
    assert check_negative_fixtures([paired], artifacts=[artifacts], update=True).ok
    result = run_cli(
        consumer,
        "onto-validate",
        "--run",
        "all",
        "--data-paths",
        paired.parent,
        "--artifacts",
        artifacts,
        "--offline",
    )
    assert result.returncode == 210, result.stdout + result.stderr
    assert bad.name in result.stdout
    assert not validate_data([paired.parent], artifacts=[artifacts]).conforms


@pytest.mark.parametrize("all_did", [False, True])
def test_first_snapshots_and_mixed_did_snapshot_drift(consumer, all_did):
    first = write_data(
        consumer,
        "first",
        valid=False,
        identifier="did:example:first" if all_did else None,
    )
    second = write_data(
        consumer, "second", valid=False, identifier="did:example:second"
    )
    artifacts = consumer / "artifacts"
    args = [
        "--run",
        "check-failing-tests",
        "--data-paths",
        first.parent,
        "--artifacts",
        artifacts,
        "--offline",
    ]
    recorded = run_cli(consumer, "onto-validate", *args, "--update-expected")
    assert recorded.returncode == 0, recorded.stdout + recorded.stderr
    assert first.with_suffix(".expected").is_file()
    assert second.with_suffix(".expected").is_file()
    assert check_negative_fixtures([first.parent], artifacts=[artifacts]).ok
    second.with_suffix(".expected").write_text("stale", encoding="utf-8")
    assert run_cli(consumer, "onto-validate", *args).returncode != 0
    assert not check_negative_fixtures([first.parent], artifacts=[artifacts]).ok


def test_per_resource_did_directory_and_explicit_sibling_boundary(consumer):
    good = write_data(consumer, identifier="did:example:good")
    assert validate_data(
        [good.parent], artifacts=[consumer / "artifacts"], per_resource=True
    ).conforms
    write_data(consumer, "bad", valid=False)
    result = validate_data(
        [good], artifacts=[consumer / "artifacts"], per_resource=True
    )
    assert result.conforms and len(result.files_validated) == 1


@pytest.mark.parametrize(
    "command",
    [
        "onto-validate",
        "onto-check-conformance",
        "onto-check-coherence",
        "onto-generate-docs",
        "onto-generate-context",
    ],
)
def test_installed_help(consumer, command):
    result = run_cli(consumer, command, "--help")
    assert result.returncode == 0, result.stdout + result.stderr
    assert "usage:" in result.stdout


def test_validation_commands_and_bundled_coherence(consumer):
    data = write_data(consumer)
    for command, args in [
        (
            "onto-validate",
            ["--run", "check-data-conformance", "--data-paths", data, "--offline"],
        ),
        ("onto-check-conformance", [data]),
    ]:
        result = run_cli(
            consumer, command, *args, "--artifacts", consumer / "artifacts"
        )
        assert result.returncode == 0, result.stdout + result.stderr
        assert run_cli(consumer, command, *args).returncode == 210
    result = run_cli(consumer, "onto-check-coherence", "manifest")
    assert result.returncode == 0, result.stdout + result.stderr


def test_generators_write_to_caller_output(consumer):
    import omb

    package = Path(omb.__file__).parent

    def fingerprint():
        return {
            str(p): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in package.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts
        }

    before = fingerprint()
    for command, output, expected in [
        ("onto-generate-context", "contexts", "widget/widget.context.jsonld"),
        ("onto-generate-docs", "documentation", "artifacts/widget/PROPERTIES.md"),
    ]:
        args = ["--artifacts", consumer / "artifacts", "--output", consumer / output]
        if command.endswith("context"):
            args += ["--all"]
        result = run_cli(consumer, command, *args)
        assert result.returncode == 0, result.stdout + result.stderr
        assert (consumer / output / expected).is_file()
        bad = run_cli(
            consumer,
            command,
            "--artifacts",
            consumer / "missing",
            "--output",
            consumer / output,
        )
        assert bad.returncode != 0
    if os.environ.get("OMB_EXPECT_INSTALLED"):
        for command, args, expected in [
            (
                "onto-generate-context",
                ["--domain", "manifest"],
                "generated-contexts/manifest/manifest.context.jsonld",
            ),
            ("onto-generate-docs", [], "generated-docs/docs/ontologies/catalog.md"),
        ]:
            result = run_cli(consumer, command, *args)
            assert result.returncode == 0, result.stdout + result.stderr
            assert (consumer / expected).is_file()
            forbidden = run_cli(consumer, command, *args, "--output", package)
            assert forbidden.returncode == 1
    assert before == fingerprint()


def test_installed_boundary_and_optional_dependency_contract():
    import omb

    if not os.environ.get("OMB_EXPECT_INSTALLED"):
        pytest.skip("installed environment assertion")
    assert "site-packages" in Path(omb.__file__).parts
    assert (Path(omb.__file__).parent / "data/artifacts/catalog-v001.xml").is_file()
    assert (Path(omb.__file__).parent / "py.typed").is_file()
    if os.environ.get("OMB_EXPECT_PUBLISH") == "1":
        import omb.uploaders.fc_upload_with_update
    else:
        assert importlib.util.find_spec("keycloak") is None


def test_negative_fixture_errors_are_reported_without_recording(consumer):
    data = write_data(consumer)
    data.write_text("{broken", encoding="utf-8")
    result = check_negative_fixtures(
        [data], artifacts=[consumer / "artifacts"], update=True
    )
    assert not result.ok and result.failures
    assert not data.with_suffix(".expected").exists()


def test_missing_requested_path_cannot_be_hidden_by_a_valid_one(consumer):
    good = write_data(consumer)
    result = validate_data(
        [good, consumer / "missing.json"], artifacts=[consumer / "artifacts"]
    )
    assert not result.conforms and result.errors
    report = check_negative_fixtures(
        [good, consumer / "missing.json"],
        artifacts=[consumer / "artifacts"],
        update=True,
    )
    assert not report.ok and report.errors


def test_recording_only_conformant_data_does_not_claim_a_negative_fixture(consumer):
    good = write_data(consumer)
    report = check_negative_fixtures(
        [good], artifacts=[consumer / "artifacts"], update=True
    )
    assert not report.ok and report.errors
    assert not good.with_suffix(".expected").exists()


def test_syntax_cli_rejects_malformed_json(consumer):
    data = write_data(consumer)
    data.write_text("{broken", encoding="utf-8")
    result = run_cli(
        consumer,
        "onto-validate",
        "--run",
        "check-syntax",
        "--data-paths",
        data,
        "--offline",
    )
    assert result.returncode == 101, result.stdout + result.stderr


def test_installed_wheel_lifts_and_validates_raw_asam_openlabel_json(consumer):
    from omb.api import lift_openlabel, validate_graph

    raw = {
        "openlabel": {
            "metadata": {"schema_version": "1.0.0", "tagged_file": "wheel_test.osc"},
            "ontologies": {"0": "https://openlabel.asam.net/V1-0-0/ontologies/"},
            "tags": {
                "0": {
                    "type": "scenarioCreatedDate",
                    "ontology_uid": "0",
                    "tag_data": {
                        "text": [{"type": "value", "val": "2025-01-15T10:30:00Z"}]
                    },
                },
                "1": {
                    "type": "LaneSpecificationLaneCount",
                    "ontology_uid": "0",
                    "tag_data": {"num": [{"type": "value", "val": 2}]},
                },
                "2": {
                    "type": "SubjectVehicleSpeed",
                    "ontology_uid": "0",
                    "tag_data": {"num": [{"type": "value", "val": 80}]},
                },
                "3": {
                    "type": "TrafficAgentType",
                    "ontology_uid": "0",
                    "tag_data": {"text": [{"type": "value", "val": "VehicleCar"}]},
                },
                "4": {
                    "type": "WeatherRain",
                    "ontology_uid": "0",
                    "tag_data": {
                        "vec": [{"type": "range", "val": [0.5, 2.5], "unit": "mm/h"}]
                    },
                },
            },
        }
    }
    raw_path = consumer / "raw_openlabel.json"
    raw_path.write_text(json.dumps(raw), encoding="utf-8")

    lifted = lift_openlabel(raw_path, target_domain="openlabel")
    assert '"QuantitativeValue"' not in json.dumps(lifted.to_compact_jsonld())
    res = validate_graph(lifted.graph, label=raw_path.name)
    assert res.conforms, res.report_text

    cli_res = run_cli(
        consumer,
        "onto-validate",
        "--data-paths",
        raw_path,
        "--lift",
        "--offline",
    )
    assert cli_res.returncode == 0, cli_res.stdout + cli_res.stderr

    mig_cli = run_cli(
        consumer,
        "onto-validate",
        "--data-paths",
        raw_path,
        "--lift",
        "--migrate-to",
        "openlabel",
        "--offline",
    )
    assert mig_cli.returncode == 0, mig_cli.stdout + mig_cli.stderr

    lift_cli = run_cli(
        consumer,
        "onto-lift",
        raw_path,
        "--target-domain",
        "asam-v1",
        "--migrate-to",
        "openlabel",
    )
    assert lift_cli.returncode == 0, lift_cli.stdout + lift_cli.stderr
