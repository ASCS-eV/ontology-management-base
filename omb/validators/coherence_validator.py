#!/usr/bin/env python3
"""
Coherence Validator - SHACL Target Class vs OWL Class Validation

Validates that SHACL shape target classes are defined in the corresponding
OWL ontology. This ensures alignment between shapes and ontology definitions.

FEATURE SET:
============
1. validate_artifact_coherence - Validate SHACL targets match OWL definitions
2. extract_ontology_classes - Extract class definitions from OWL files
3. extract_shacl_classes - Extract target classes from SHACL files
4. get_base_ontology_class_iris - Load class IRIs from base/imported ontologies

USAGE:
======
    from omb.validators.coherence_validator import (
        validate_artifact_coherence,
        extract_ontology_classes,
    )

    # Validate single domain
    code, msg = validate_artifact_coherence("manifest")

    # Extract classes from ontology
    classes = extract_ontology_classes("artifacts/manifest/manifest.owl.ttl")

STANDALONE TESTING:
==================
    python3 -m omb.validators.coherence_validator [--test] domain [owl_dir] [imports_dir]

DEPENDENCIES:
=============
- rdflib: For RDF graph handling

NOTES:
======
- A domain OWL class matches a SHACL target by lowercase local name
- A class from an ontology in imports/ matches a SHACL target only by full IRI
"""

import argparse
import functools
import sys
from pathlib import Path
from typing import AbstractSet, Set, Tuple

from rdflib import OWL, RDF, RDFS, Graph, Namespace, URIRef

from omb.core.iri_utils import get_local_name
from omb.core.logging import configure_cli_logging, get_logger
from omb.core.paths import builtin_data_root
from omb.core.result import ReturnCodes
from omb.utils.print_formatter import (
    ensure_utf8_output,
    format_artifact_coherence_result,
    normalize_path_for_display,
)
from omb.utils.registry_resolver import RegistryResolver

# Module logger
logger = get_logger(__name__)

# Define SHACL namespace
SH = Namespace("http://www.w3.org/ns/shacl#")


def extract_class_iris_from_graph(graph: Graph) -> Set[str]:
    """
    Extract the IRIs of all OWL and RDFS classes in a graph.

    Args:
        graph: RDF graph to scan

    Returns:
        Set of class IRIs
    """
    return {
        str(cls)
        for class_type in (OWL.Class, RDFS.Class)
        for cls in graph.subjects(RDF.type, class_type)
        if isinstance(cls, URIRef)
    }


def extract_classes_from_graph(graph: Graph) -> Set[str]:
    """
    Extract local names of all classes (OWL and RDFS) from a graph.

    Args:
        graph: RDF graph to scan

    Returns:
        Set of lowercase class local names
    """
    return {
        get_local_name(iri, lowercase=True)
        for iri in extract_class_iris_from_graph(graph)
    }


def extract_shacl_target_iris_from_file(shacl_file: str) -> Set[str]:
    """
    Extract SHACL target class IRIs from a single SHACL file.

    Both forms of class-based targeting defined by SHACL Core are collected:

    - **explicit** - ``sh:targetClass`` (Sec. 2.1.3.1)
    - **implicit** - a shape that is itself a class, i.e. an ``sh:NodeShape`` that is also an
      ``rdfs:Class`` or ``owl:Class``.  Such a shape "is a SHACL instance of ``sh:NodeShape``
      and ``rdfs:Class``" and targets all instances of itself (Sec. 2.1.3.1, "Implicit Class
      Targets").

    The implicit form carries no ``sh:targetClass`` triple, so a check looking only for that
    predicate reports no targets at all for shapes written this way, and passes vacuously.

    Args:
        shacl_file: Path to SHACL file

    Returns:
        Set of target class IRIs
    """
    shacl_graph = Graph()
    shacl_graph.parse(shacl_file, format="turtle")

    target_iris = {str(cls) for cls in shacl_graph.objects(None, SH.targetClass)}

    for shape in shacl_graph.subjects(RDF.type, SH.NodeShape):
        if (shape, RDF.type, RDFS.Class) in shacl_graph or (
            shape,
            RDF.type,
            OWL.Class,
        ) in shacl_graph:
            target_iris.add(str(shape))

    return target_iris


def extract_shacl_classes_from_file(shacl_file: str) -> Set[str]:
    """
    Extract SHACL target classes from a single SHACL file.

    Args:
        shacl_file: Path to SHACL file

    Returns:
        Set of lowercase target class local names
    """
    return {
        get_local_name(iri, lowercase=True)
        for iri in extract_shacl_target_iris_from_file(shacl_file)
    }


def extract_shacl_classes(directory: str) -> Set[str]:
    """
    Extract SHACL target classes from all SHACL files in a directory.

    .. deprecated::
        Use ``resolver.get_shacl_paths(domain)`` with
        ``extract_shacl_classes_from_file()`` instead.

    Args:
        directory: Path to directory containing SHACL files

    Returns:
        Set of lowercase target class local names
    """
    raise NotImplementedError(
        "extract_shacl_classes() bypasses catalog-driven discovery and is no longer "
        "supported. Use RegistryResolver.get_shacl_paths(domain) together with "
        "extract_shacl_classes_from_file()."
    )


def extract_ontology_classes(ontology_file: str) -> Set[str]:
    """
    Extract class definitions from an ontology file.

    Args:
        ontology_file: Path to OWL ontology file

    Returns:
        Set of lowercase class local names
    """
    ontology_graph = Graph()
    ontology_graph.parse(ontology_file, format="turtle")

    return extract_classes_from_graph(ontology_graph)


def get_base_ontology_class_iris(resolver: RegistryResolver) -> frozenset[str]:
    """
    Load class IRIs from base ontologies listed in imports/catalog-v001.xml.

    Cached per distinct set of base ontology files.

    Args:
        resolver: RegistryResolver instance

    Returns:
        Class IRIs from base ontologies
    """
    return _class_iris_of_ontologies(
        tuple(resolver.to_absolute(p) for p in resolver.get_base_ontology_paths())
    )


@functools.cache
def _class_iris_of_ontologies(ontology_files: tuple[Path, ...]) -> frozenset[str]:
    class_iris = set()
    for path in ontology_files:
        if not path.exists():
            continue
        try:
            g = Graph()
            g.parse(str(path), format="turtle")
            class_iris.update(extract_class_iris_from_graph(g))
        except Exception as e:
            logger.warning("Could not parse base ontology %s: %s", path, e)
    return frozenset(class_iris)


def _is_defined(
    target_iri: str,
    domain_local_names: Set[str],
    imported_class_iris: AbstractSet[str],
    in_domain_namespace: bool,
) -> bool:
    if get_local_name(target_iri, lowercase=True) in domain_local_names:
        return True
    return not in_domain_namespace and target_iri in imported_class_iris


def validate_artifact_coherence(
    domain: str,
    root_dir: Path = None,
    resolver: RegistryResolver = None,
    known_issues: Set[str] = None,
) -> Tuple[int, str]:
    """
    Validate that all target classes in SHACL shapes are defined in ontology.

    Args:
        domain: Ontology domain name (e.g., "hdmap", "manifest")
        root_dir: Repository root directory for path normalization
        resolver: Optional pre-configured RegistryResolver (with registered artifacts)
        known_issues: Optional set of lowercase class names to treat as known
            upstream issues.  These are excluded from the missing-class count
            and logged as warnings instead of errors.

    Returns:
        Tuple of (return_code, message) where return_code is 0 for success
    """
    root_dir = root_dir or Path.cwd()
    resolver = resolver if resolver else RegistryResolver(root_dir)

    ontology_rel = resolver.get_ontology_path(domain)
    shacl_rels = resolver.get_shacl_paths(domain)

    if not ontology_rel:
        message = (
            f"No ontology file found for '{domain}'. "
            "Target class validation cannot proceed."
        )
        return ReturnCodes.COHERENCE_ERROR, message

    if not shacl_rels:
        message = (
            f"No SHACL file found for '{domain}'. "
            "Target class validation cannot proceed."
        )
        return ReturnCodes.COHERENCE_ERROR, message

    ontology_file = resolver.to_absolute(ontology_rel)
    shacl_files = [resolver.to_absolute(p) for p in shacl_rels]

    if not ontology_file.exists():
        # Normalize paths for display
        ont_display = normalize_path_for_display(ontology_file, root_dir)
        message = (
            f"No ontology file found: {ont_display}. "
            "Target class validation cannot proceed."
        )
        return ReturnCodes.COHERENCE_ERROR, message

    missing_shacl = [p for p in shacl_files if not p.exists()]
    if missing_shacl:
        # Normalize paths for display
        missing_display = ", ".join(
            normalize_path_for_display(p, root_dir) for p in missing_shacl
        )
        message = (
            f"No SHACL file found: {missing_display}. "
            "Target class validation cannot proceed."
        )
        return ReturnCodes.COHERENCE_ERROR, message

    # Normalize paths for display (used in summary output)
    ont_display = normalize_path_for_display(ontology_file, root_dir)

    base_class_iris = get_base_ontology_class_iris(resolver)

    # Extract classes from ontology
    ontology_classes = extract_ontology_classes(str(ontology_file))

    # Combine local classes with base classes
    valid_classes = ontology_classes.union(
        get_local_name(iri, lowercase=True) for iri in base_class_iris
    )

    # Extract SHACL target classes
    shacl_targets = set()
    for shacl_file in shacl_files:
        shacl_targets.update(extract_shacl_target_iris_from_file(str(shacl_file)))

    undefined_targets = {
        iri
        for iri in shacl_targets
        if not _is_defined(
            iri,
            ontology_classes,
            base_class_iris,
            in_domain_namespace=resolver.resolve_type_to_domain(iri) == domain,
        )
    }
    shacl_classes_lower = {get_local_name(iri, lowercase=True) for iri in shacl_targets}

    matches = {
        get_local_name(iri, lowercase=True) for iri in shacl_targets - undefined_targets
    }
    missing_classes = {get_local_name(iri, lowercase=True) for iri in undefined_targets}

    # Check against pure local classes for "extra" reporting
    local_classes_lower = {cls.lower() for cls in ontology_classes}
    extra_classes = local_classes_lower - shacl_classes_lower

    # Filter known upstream issues from missing classes
    known = known_issues or set()
    known_missing = missing_classes & known
    real_missing = missing_classes - known

    summary = format_artifact_coherence_result(
        ont_display,
        len(valid_classes),
        len(shacl_classes_lower),
        matches,
        real_missing,
        extra_classes,
    )

    if known_missing:
        known_list = ", ".join(sorted(known_missing))
        summary += f"\n⚠️  Known upstream issue(s) excluded from failure: {known_list}"

    if real_missing:
        return ReturnCodes.COHERENCE_ERROR, summary

    return ReturnCodes.SUCCESS, summary


def _run_tests() -> bool:
    """Run self-tests for the module."""
    import tempfile

    print("Running coherence_validator self-tests...")
    all_passed = True

    # Test 1: get_local_name with hash (uses centralized iri_utils)
    result = get_local_name("http://example.org/ontology#MyClass", lowercase=True)
    if result != "myclass":
        print(f"FAIL: get_local_name hash - expected 'myclass', got '{result}'")
        all_passed = False
    else:
        print("PASS: get_local_name with hash")

    # Test 2: get_local_name with slash (uses centralized iri_utils)
    result = get_local_name("http://example.org/ontology/MyClass", lowercase=True)
    if result != "myclass":
        print(f"FAIL: get_local_name slash - expected 'myclass', got '{result}'")
        all_passed = False
    else:
        print("PASS: get_local_name with slash")

    # Test 3: Extract classes from graph
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        owl_file = tmppath / "test.owl.ttl"
        owl_file.write_text(
            """@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix : <http://example.org/> .

:MyClass a owl:Class ;
    rdfs:label "My Class" .

:OtherClass a owl:Class .
"""
        )

        classes = extract_ontology_classes(str(owl_file))
        if "myclass" not in classes or "otherclass" not in classes:
            print(f"FAIL: extract_ontology_classes - got {classes}")
            all_passed = False
        else:
            print("PASS: extract_ontology_classes")

        # Test 4: Extract SHACL classes
        shacl_file = tmppath / "test.shacl.ttl"
        shacl_file.write_text(
            """@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix : <http://example.org/> .

:MyClassShape a sh:NodeShape ;
    sh:targetClass :MyClass .
"""
        )

        shacl_classes = extract_shacl_classes_from_file(str(shacl_file))
        if "myclass" not in shacl_classes:
            print(f"FAIL: extract_shacl_classes - got {shacl_classes}")
            all_passed = False
        else:
            print("PASS: extract_shacl_classes")

    if all_passed:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed!")

    return all_passed


def main() -> int:
    """CLI entry point for coherence_validator. Returns a process exit code."""
    configure_cli_logging()
    ensure_utf8_output()
    parser = argparse.ArgumentParser(
        prog="onto-check-coherence",
        description="Validate SHACL target classes match OWL class definitions.",
    )
    parser.add_argument("domain", nargs="?", help="Ontology domain name")
    parser.add_argument(
        "--root",
        type=Path,
        default=None,
        help="Root of OMB's built-in data (default: the data shipped with the "
        "installed package, or the repository root in a source checkout)",
    )
    parser.add_argument("--test", action="store_true", help="Run self-tests")

    args = parser.parse_args()

    if args.test:
        return ReturnCodes.SUCCESS if _run_tests() else ReturnCodes.GENERAL_ERROR

    if not args.domain:
        parser.print_help()
        return ReturnCodes.GENERAL_ERROR

    # Not cwd: an installed package runs from the consumer's working directory, which
    # holds no catalogs, so the default produced "no ontology file found" for every
    # domain OMB actually ships.
    root_dir = args.root.resolve() if args.root else builtin_data_root()

    return_code, message = validate_artifact_coherence(args.domain, root_dir=root_dir)

    if return_code != 0:
        print(message, file=sys.stderr)
    else:
        print(message)
    return return_code


if __name__ == "__main__":
    raise SystemExit(main())
