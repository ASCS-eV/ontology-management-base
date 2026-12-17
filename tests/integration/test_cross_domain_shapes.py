#!/usr/bin/env python3
"""
Regression tests: one domain's SHACL shapes must not constrain another domain's data.

A shape with ``sh:targetClass`` applies to every instance of that class in the
data graph, whichever domain the instance came from. When a domain borrows a
shared class (``class_uri: sdo:QuantitativeValue`` in LinkML), its closed,
strictly typed shape silently becomes a rule for every other domain that uses
the same class, and valid documents fail as soon as they are validated
together (issue #138).
"""

from collections import defaultdict
from pathlib import Path

from rdflib import Graph
from rdflib.namespace import SH

from omb.api import validate_data

ROOT_DIR = Path(__file__).parent.parent.parent.resolve()
ARTIFACTS_DIR = ROOT_DIR / "artifacts"
DATA_DIR = ROOT_DIR / "tests" / "data"


def test_validate_data_openlabel_family_together_conforms():
    paths = [
        DATA_DIR / "openlabel" / "valid" / "openlabel_instance.json",
        DATA_DIR / "openlabel-v1.0.0" / "valid" / "openlabel-v1.0.0_instance.json",
        DATA_DIR / "openlabel-v2" / "valid" / "openlabel-v2_instance.json",
        DATA_DIR / "scenario" / "valid" / "scenario_instance.json",
        DATA_DIR / "hdmap" / "valid" / "hdmap_instance.json",
    ]

    result = validate_data(paths)

    assert result.conforms, result.report_text


def test_shacl_target_classes_each_owned_by_one_domain():
    domains_by_target: dict[str, set[str]] = defaultdict(set)
    for shacl_path in sorted(ARTIFACTS_DIR.glob("*/*.shacl.ttl")):
        graph = Graph().parse(shacl_path, format="turtle")
        for target in graph.objects(None, SH.targetClass):
            domains_by_target[str(target)].add(shacl_path.parent.name)

    shared = {
        target: sorted(domains)
        for target, domains in domains_by_target.items()
        if len(domains) > 1
    }

    assert not shared, (
        "These classes are targeted by shapes from more than one domain, so each "
        "domain's shape also judges the other domains' data: "
        f"{shared}. Give the borrowing domain its own class IRI and link the "
        "shared class with exact_mappings instead of class_uri."
    )
