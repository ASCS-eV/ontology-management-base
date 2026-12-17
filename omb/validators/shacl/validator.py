#!/usr/bin/env python3
"""
Main SHACL validation orchestrator.

This module provides the ShaclValidator class which orchestrates the complete
SHACL validation pipeline using the modular components.

FEATURES:
=========
- Catalog-based schema discovery (ontologies, SHACL shapes, contexts)
- External artifact directory registration for cross-repository validation
- DID document resolution for linked data with external references:
  1. Catalog-first: resolve via registered fixtures/DID documents
  2. Online fallback: attempt HTTP resolution with warning
  3. Graceful handling: unresolved IRIs log warnings but don't fail validation
- RDFS inference support for proper type hierarchies
- Detailed validation reporting with source focus

USAGE:
======
    from omb.validators.shacl.validator import ShaclValidator
    from omb.utils.registry_resolver import RegistryResolver

    root_dir = Path("/path/to/repo")
    resolver = RegistryResolver(root_dir)
    resolver.register_artifact_directory(Path("/path/to/external/artifacts"))
    validator = ShaclValidator(root_dir=root_dir, resolver=resolver)
    result = validator.validate([Path("data.json")])

For command-line usage, see: omb.validators.validation_suite
"""

import json
import sys
import time
from collections import OrderedDict
from dataclasses import dataclass
from io import StringIO
from pathlib import Path
from typing import AbstractSet, Callable, Dict, List, NamedTuple, Optional, Set, Tuple

import rdflib
from rdflib import RDF, SH, BNode, Dataset, Graph, Literal, URIRef
from rdflib.term import Node

from omb.core.logging import get_logger
from omb.core.result import ValidationResult, Violation
from omb.utils.context_resolver import load_jsonld_with_local_contexts
from omb.utils.graph_loader import (
    FAST_STORE,
    extract_external_iris,
    jsonld_graph_containers_supported,
    load_fixtures_for_iris,
    load_jsonld_files,
    load_turtle_files,
)
from omb.utils.print_formatter import (
    extract_violations,
    format_advisory_results,
    format_shacl_validation_result,
    normalize_path_for_display,
)
from omb.utils.registry_resolver import RegistryResolver

from .inference import MAX_ITERATIONS, apply_rdfs_inference
from .schema_discovery import (
    discover_required_schemas,
    extract_datatype_iris,
    extract_predicates,
    extract_rdf_types,
    get_base_ontology_paths,
)

# Module logger
logger = get_logger(__name__)

# Try to import pyshacl
try:
    from pyshacl import validate
    from pyshacl.shapes_graph import ShapesGraph

    PYSHACL_AVAILABLE = True
except ImportError:
    PYSHACL_AVAILABLE = False

#: Reported in ``ValidationResult.errors`` when pyshacl cannot be imported.
PYSHACL_MISSING = "pyshacl is not installed"


def _one_report(reports: List[Graph], conforms: bool) -> Graph:
    """The SHACL validation reports of several data graphs as one report, which
    conforms when they all do and holds the results of each (SHACL 1.0, 3.6)."""
    merged = Graph()
    for report in reports:
        merged += report
    one = BNode()
    for node in set(merged.subjects(RDF.type, SH.ValidationReport)):
        for result in merged.objects(node, SH.result):
            merged.add((one, SH.result, result))
        merged.remove((node, None, None))
    merged.add((one, RDF.type, SH.ValidationReport))
    merged.add((one, SH.conforms, Literal(conforms)))
    return merged


# An entry under an absolute IRI keeps that IRI unless a context defines that very
# string as a term (JSON-LD 1.1 API, IRI Expansion, steps 5 and 6.2), so its subject
# in the parse is the node that holds it.
_ROOT_PROBE = URIRef("https://omb.invalid/root")


def _root_node(
    path: Path, context_url_map: Optional[Dict[str, Path]]
) -> Optional[URIRef]:
    """The IRI that rdflib gives the top-level node of a JSON-LD document, however
    the document writes its ``@id``: rdflib parses the document with one more entry
    on that node, as the loader reads it."""
    text = (
        load_jsonld_with_local_contexts(path, context_url_map)
        if context_url_map
        else path.read_text(encoding="utf-8")
    )
    document = json.loads(text)
    if not isinstance(document, dict):
        return None
    probe = Graph().parse(
        data=json.dumps({**document, str(_ROOT_PROBE): True}),
        format="json-ld",
        base=path.resolve().as_uri(),
    )
    return next(
        (s for s in probe.subjects(_ROOT_PROBE, None) if isinstance(s, URIRef)), None
    )


class _GraphRun(NamedTuple):
    """The validation of one data graph of a resource."""

    triples: int
    conforms: bool
    report_text: str
    report_graph: Optional[Graph]
    focus_nodes: Set[Node]


@dataclass
class _LoadedSchemas:
    """Parsed schema graphs for one resolved set of ontology and SHACL files."""

    ontology: Graph
    shacl: Graph
    #: ``ontology`` with the RDFS rules applied to itself; filled lazily, only the
    #: per-resource path needs it.
    closed_ontology: Optional[Graph] = None


class SchemaCache(OrderedDict):
    """Bounded least-recently-used store for parsed schemas.

    Parsed ontology and shapes graphs are large, and the number of distinct
    schema sets a long-lived validator meets is not under its control, so an
    unbounded dict would turn input diversity into memory growth. Reads count as
    use, so a schema set that keeps being needed is not displaced by a burst of
    one-off ones.

    Not thread-safe: reads reorder entries. Do not share one instance between
    threads without a lock.
    """

    DEFAULT_MAX_ENTRIES = 8

    def __init__(self, max_entries: int = DEFAULT_MAX_ENTRIES) -> None:
        if max_entries < 1:
            raise ValueError(f"max_entries must be >= 1, got {max_entries}")
        super().__init__()
        self.max_entries = max_entries

    def get(self, key, default=None):
        """Return the entry for ``key`` and mark it most recently used."""
        try:
            value = self[key]
        except KeyError:
            return default
        self.move_to_end(key)
        return value

    def __setitem__(self, key, value) -> None:
        super().__setitem__(key, value)
        self.move_to_end(key)
        while len(self) > self.max_entries:
            self.popitem(last=False)


class ShaclValidator:
    """
    SHACL validation orchestrator using registry-based discovery.

    This class provides a clean interface for validating JSON-LD files
    against SHACL shapes, with automatic schema discovery and RDFS inference.

    Usage:
        validator = ShaclValidator(root_dir)
        result = validator.validate(jsonld_files)
        if not result.conforms:
            print(result.report_text)
    """

    def __init__(
        self,
        root_dir: Path,
        inference_mode: str = "rdfs",
        verbose: bool = True,
        resolver: Optional["RegistryResolver"] = None,
        strict: bool = False,
        allow_online: bool = True,
        enable_http: bool = False,
        allow_warnings: bool = True,
        schema_cache: Optional[Dict] = None,
        lift: bool = False,
        migrate_to: Optional[Path] = None,
        include_close: bool = False,
        include_approximate: bool = False,
    ):
        """
        Initialize the SHACL validator.

        Args:
            root_dir: Repository root directory
            inference_mode: Inference mode (rdfs|owlrl|none|both)
            verbose: Whether to print progress messages
            resolver: Optional pre-configured RegistryResolver. If provided,
                uses this instead of creating a new one. Artifacts should be
                registered on the resolver before passing.
            strict: If True, unresolved IRIs cause validation failure.
            allow_online: If True, attempt HTTP resolution for unresolved IRIs.
            enable_http: If True and no local catalogs, bootstrap via HTTP.
            allow_warnings: If True (default), ``sh:Warning`` and ``sh:Info``
                results are advisory: they are reported but do not make the
                graph non-conformant. pyshacl's own default is the opposite —
                any result at all, including a warning, sets
                ``conforms=False`` — which makes ``sh:severity sh:Warning``
                unusable for "accepted but discouraged" constraints such as
                deprecated enumeration values. Set False to fail on them.
            schema_cache: Optional caller-owned mapping (see :class:`SchemaCache`)
                memoising parsed ontology and shapes graphs. Supplying one lets a
                long-lived caller — see :class:`omb.api.ValidationSession` — pay
                the parse and ontology-inference cost once instead of once per
                validator. Omitted means an instance-private
                :class:`SchemaCache` with the default bound.

                Entries are keyed by the ontology and SHACL files that schema
                discovery resolved for the data — their absolute paths, sizes
                and modification times — plus ``inference_mode``. Discovery runs
                on every call against this validator's own resolver, so
                artifact directories and catalog changes are reflected in the
                key rather than needing to match between validators, and a file
                edited on disk is reloaded instead of served stale.

                Cached graphs are treated as read-only by OMB: inference copies
                them into a new graph and pyshacl receives a private copy of the
                data graph. pyshacl's ``ShapesGraph`` does add a small, fixed set
                of system triples to the shapes graph it is handed, so the cached
                shapes graph is normalised on first use and stable thereafter —
                ``test_validation_session_cached_graphs_stay_stable`` asserts
                exactly that. No validation can therefore influence a later one.
        """
        self.root_dir = Path(root_dir).resolve()
        if resolver and enable_http:
            logger.warning(
                "Both 'resolver' and 'enable_http' provided to ShaclValidator; "
                "'enable_http' is ignored when a pre-built resolver is supplied"
            )
        self.resolver = (
            resolver
            if resolver
            else RegistryResolver(root_dir, enable_http=enable_http)
        )
        self.inference_mode = inference_mode
        self.verbose = verbose
        self.strict = strict
        self.allow_online = allow_online
        self.allow_warnings = allow_warnings
        self._context_url_map: Optional[Dict[str, "Path"]] = None
        self._input_nodes: dict[Path, set] = {}
        self._input_subjects: dict[Path, set] = {}
        self._focus_nodes: set = set()
        self._schema_cache: Dict = (
            schema_cache if schema_cache is not None else SchemaCache()
        )
        # Initialised here (not only in validate()) because the schema loader sets
        # them and a validator may start with either validate() or validate_each().
        self._unresolved_iris: List[str] = []
        self._unresolved_types: Set[str] = set()
        self.lift = lift
        self.migrate_to = migrate_to
        self.include_close = include_close
        self.include_approximate = include_approximate
        self._transform_warnings: List[str] = []
        self._unmapped_migration_terms: List[str] = []

        # Build context URL map from resolver's catalog
        self._build_context_url_map()

    def _build_context_url_map(self) -> None:
        """Build URL-to-local-file mapping for context inlining."""
        from omb.utils.context_resolver import build_context_url_map

        url_map = build_context_url_map(self.resolver, self.root_dir)
        if url_map:
            self._context_url_map = url_map

    def _log(self, message: str) -> None:
        """Print verbose progress if enabled (user-facing output)."""
        if self.verbose:
            print(message, flush=True)

    def _rel_path(self, path: Path) -> str:
        """Convert to repository-relative string for display."""
        return normalize_path_for_display(path, self.root_dir)

    def validate_from_catalog(
        self, domain: str, test_type: str = "valid"
    ) -> ValidationResult:
        """
        Validate files for a domain using catalog-based discovery.

        This is the preferred method for catalog-based workflows. Files are
        discovered via the resolver's catalog entries.

        Args:
            domain: Domain name to validate (e.g., "manifest", "hdmap")
            test_type: Test type filter ("valid", "invalid", or None for all)

        Returns:
            ValidationResult with validation outcome and details
        """
        jsonld_files = self.resolver.get_test_files(domain, test_type=test_type)

        if not jsonld_files:
            message = f"No {test_type} test files found for domain '{domain}'"
            return ValidationResult(
                conforms=False,
                return_code=100,
                report_text=message,
                files_validated=[],
                errors=[message],
            )

        # Convert string paths to Path objects
        file_paths = [Path(f) for f in jsonld_files]
        return self.validate(file_paths)

    def validate(self, jsonld_files: List[Path]) -> ValidationResult:
        """
        Run complete SHACL validation pipeline.

        Args:
            jsonld_files: List of JSON-LD files to validate

        Returns:
            ValidationResult with validation outcome and details
        """
        start_time = time.perf_counter()
        self._unresolved_iris: List[str] = []
        self._unresolved_types: Set[str] = set()

        if not PYSHACL_AVAILABLE:
            return ValidationResult(
                conforms=False,
                return_code=99,
                report_text=f"Error: {PYSHACL_MISSING}",
                files_validated=[self._rel_path(f) for f in jsonld_files],
                errors=[PYSHACL_MISSING],
            )

        # Step 1: Load data
        self._log("Step 1: Loading JSON-LD Data Files...")
        [data_graph], _prefixes = self._load_data(jsonld_files)

        # Strict mode: fail on unresolved IRIs or unmapped migration terms
        if self.strict and self._unresolved_iris:
            unresolved_msg = ", ".join(self._unresolved_iris[:5])
            message = (
                f"Strict mode: {len(self._unresolved_iris)} unresolved IRI(s): "
                f"{unresolved_msg}"
            )
            return ValidationResult(
                conforms=False,
                return_code=210,
                report_text=message,
                files_validated=[self._rel_path(f) for f in jsonld_files],
                errors=[message],
                warnings=list(self._transform_warnings),
            )
        if self.strict and self._unmapped_migration_terms:
            unmapped_msg = ", ".join(self._unmapped_migration_terms[:5])
            message = (
                f"Strict mode: {len(self._unmapped_migration_terms)} unmapped "
                f"term(s) during migration: {unmapped_msg}"
            )
            return ValidationResult(
                conforms=False,
                return_code=210,
                report_text=message,
                files_validated=[self._rel_path(f) for f in jsonld_files],
                errors=[message],
                warnings=list(self._transform_warnings),
            )

        result = self._validate_loaded_graph(
            data_graph, jsonld_files, start_time=start_time
        )
        if self._transform_warnings:
            result.warnings.extend(self._transform_warnings)
        return result

    def validate_graph(
        self, data_graph: Graph, *, label: str = "<graph>"
    ) -> ValidationResult:
        """Validate an in-memory ``rdflib.Graph`` against catalog-discovered SHACL shapes.

        Runs the exact same external fixture resolution, strict-mode check,
        schema discovery, inference, pySHACL evaluation, and coverage guard as
        :meth:`validate`, without requiring the graph to be serialized to a
        temporary file first.
        """
        start_time = time.perf_counter()
        self._unresolved_iris = []
        self._unresolved_types = set()
        self._transform_warnings = []
        self._unmapped_migration_terms = []

        synthetic_path = Path(label)
        if not PYSHACL_AVAILABLE:
            return ValidationResult(
                conforms=False,
                return_code=99,
                report_text=f"Error: {PYSHACL_MISSING}",
                files_validated=[label],
                errors=[PYSHACL_MISSING],
            )

        # Copy caller's graph so resolving external fixtures never mutates it
        work_graph = Graph()
        work_graph += data_graph
        self._input_nodes = {synthetic_path: set(work_graph.all_nodes())}
        self._input_subjects = {synthetic_path: set(work_graph.subjects())}

        self._resolve_external_references(work_graph)
        if self.strict and self._unresolved_iris:
            unresolved_msg = ", ".join(self._unresolved_iris[:5])
            message = (
                f"Strict mode: {len(self._unresolved_iris)} unresolved IRI(s): "
                f"{unresolved_msg}"
            )
            return ValidationResult(
                conforms=False,
                return_code=210,
                report_text=message,
                files_validated=[label],
                errors=[message],
            )

        return self._validate_loaded_graph(
            work_graph, [synthetic_path], start_time=start_time
        )

    def _validate_loaded_graph(
        self,
        data_graph: Graph,
        files: List[Path],
        *,
        start_time: float,
    ) -> ValidationResult:
        # Step 2: Extract types and discover schemas
        self._log("Step 2: Discovering Required Schemas...")
        rdf_types = extract_rdf_types(data_graph)
        predicates = extract_predicates(data_graph)
        datatypes = extract_datatype_iris(data_graph)
        schemas = self._load_schemas(rdf_types, predicates, datatypes)
        ontology_graph, shacl_graph = schemas.ontology, schemas.shacl
        routing = self._routing_metadata(rdf_types, shacl_graph)

        # Strict mode: fail on unresolved @type IRIs
        if self.strict and self._unresolved_types:
            sorted_types = sorted(self._unresolved_types)
            unresolved_msg = ", ".join(sorted_types[:5])
            warnings = [f"Unresolved @type: {t}" for t in sorted_types]
            message = (
                f"Strict mode: {len(self._unresolved_types)} unresolved "
                f"@type IRI(s): {unresolved_msg}"
            )
            return ValidationResult(
                conforms=False,
                return_code=210,
                report_text=message,
                files_validated=[self._rel_path(f) for f in files],
                errors=[message],
                warnings=warnings,
                **routing,
            )

        # Step 3: Apply inference if requested
        self._log(f"Step 3: Applying Inference ({self.inference_mode})...")
        combined_graph, inferred_count = self._apply_inference(
            data_graph, ontology_graph
        )

        # Step 4: Run SHACL validation
        self._log("Step 4: Running SHACL Validation...")
        conforms, report_text, report_graph = self._run_validation(
            combined_graph, ontology_graph, shacl_graph, files=files
        )

        coverage_error = (
            self._coverage_error(files, routing) if report_graph is not None else None
        )
        if coverage_error:
            return coverage_error

        duration = time.perf_counter() - start_time

        return ValidationResult(
            conforms=conforms,
            return_code=0 if conforms else 210,
            report_text=report_text,
            report_graph=report_graph,
            files_validated=[self._rel_path(f) for f in files],
            triples_count=len(combined_graph),
            inferred_count=inferred_count,
            duration_seconds=duration,
            violations=self._violations(report_graph, files),
            **routing,
        )

    def validate_each(
        self, jsonld_files: List[Path], per_graph: bool = False
    ) -> List["ValidationResult"]:
        """Validate each file in isolation, sharing loaded shapes + ontology.

        Per-resource validation: every document is validated against its OWN
        data graph only (no cross-document graph merging). This is the correct
        grain for Verifiable Credentials and DID documents, which legitimately
        reuse the same IRIs (a subject DID, an embedded credential id) across
        files — merging them into one graph conflates distinct resources and
        produces spurious closed-shape / maxCount violations.

        Isolation is between *input documents*. Each document still resolves its
        own external references exactly as :meth:`validate` does, so
        ``validate_each([f])`` and ``validate([f])`` reach the same verdict for
        any single file whose types are reached within the pass budget of
        :meth:`_abox_inference`; per-resource mode changes how several inputs relate to
        each other, never how one document is resolved. A fixture is loaded
        only for an IRI the document references without describing
        (``load_fixtures_for_iris`` skips IRIs that are already subjects), but
        the fixture's file is merged whole, as on the merged path. If that file
        also describes one of the document's own subjects, both descriptions
        meet in one graph, and a conflict between them (two values for a
        ``sh:maxCount 1`` property, say) is reported against the document.

        The data-INDEPENDENT work — parsing the shapes graph and applying the
        RDFS rules to the ontology — is done ONCE and reused across all files, so
        this is dramatically faster than calling ``validate()`` per file (which
        re-parses shapes and re-infers the ontology every time).

        With ``per_graph``, the default graph and each named graph of a JSON-LD
        document are validated as separate data graphs, such as each credential
        of a presentation, which is secured and verified on its own. Each graph
        resolves its own external references. Coverage stays per document, so a
        presentation's default graph may hold only the links to its credentials.
        A shape that follows a link from one graph into another, such as
        ``sh:class`` on a node only another graph types, sees a bare IRI.

        Returns one ValidationResult per input file, in the same order.
        """
        error = None if PYSHACL_AVAILABLE else PYSHACL_MISSING
        if per_graph and error is None:
            error = self._per_graph_error()
        if error:
            return [
                ValidationResult(
                    conforms=False,
                    return_code=99,
                    report_text=f"Error: {error}",
                    files_validated=[self._rel_path(f)],
                    errors=[error],
                )
                for f in jsonld_files
            ]

        # Step 1: Load each file's data in isolation (no other INPUT document is
        # merged in, but each file's own external references are resolved, as on
        # the merged path) and collect the union of types/predicates/datatypes
        # for schema discovery.
        self._log("Step 1: Loading JSON-LD data files (per-resource)...")
        self._unresolved_types = set()
        per_file: List[Tuple[Path, List[Graph], List[str], List[str], List[str]]] = []
        union_types: Set[str] = set()
        union_predicates: Set[str] = set()
        union_datatypes: Set[str] = set()
        # Resolve each external reference once for the whole batch: many
        # documents citing one issuer must not cost one online fetch each.
        fixture_cache: Dict[str, Optional[Graph]] = {}
        for f in jsonld_files:
            # Attribute unresolved references to the file that made them, rather
            # than carrying one file's unresolved IRIs into the next.
            self._unresolved_iris = []
            graphs, _ = self._load_data(
                [f], fixture_cache=fixture_cache, per_graph=per_graph
            )
            per_file.append(
                (
                    f,
                    graphs,
                    list(self._unresolved_iris),
                    list(self._unmapped_migration_terms),
                    list(self._transform_warnings),
                )
            )
            for data_graph in graphs:
                union_types |= extract_rdf_types(data_graph)
                union_predicates |= extract_predicates(data_graph)
                union_datatypes |= extract_datatype_iris(data_graph)

        # Step 2 + 3: Load the union of required schemas and apply the RDFS
        # rules to the ontology ONCE, then reuse across files. Both are
        # data-independent, so they are memoised by the schema files they were
        # built from, in a cache that may be owned by the caller — a
        # session-scoped validator running many validate_each() calls (e.g. a
        # parametrised test suite, or omb.api.ValidationSession) pays the parse +
        # inference cost only once per distinct set of schema files.
        schemas = self._load_schemas(union_types, union_predicates, union_datatypes)
        shacl_graph = schemas.shacl
        closed_ontology = self._closed_ontology(schemas)

        # Step 4: Validate each file's data graph in isolation.
        self._log(f"Step 4: Validating {len(per_file)} resource(s) individually...")
        results: List[ValidationResult] = []
        for f, graphs, unresolved, unmapped_terms, transform_warnings in per_file:
            routing = self._routing_metadata(
                set().union(*map(extract_rdf_types, graphs)), shacl_graph
            )
            if self.strict and unresolved:
                message = (
                    f"Strict mode: {len(unresolved)} unresolved IRI(s): "
                    + ", ".join(unresolved[:5])
                )
                results.append(
                    ValidationResult(
                        conforms=False,
                        return_code=210,
                        report_text=message,
                        files_validated=[self._rel_path(f)],
                        errors=[message],
                        warnings=transform_warnings,
                        **routing,
                    )
                )
                continue
            if self.strict and unmapped_terms:
                message = (
                    f"Strict mode: {len(unmapped_terms)} unmapped term(s) during "
                    f"migration: " + ", ".join(unmapped_terms[:5])
                )
                results.append(
                    ValidationResult(
                        conforms=False,
                        return_code=210,
                        report_text=message,
                        files_validated=[self._rel_path(f)],
                        errors=[message],
                        warnings=transform_warnings,
                        **routing,
                    )
                )
                continue
            if self.strict and routing["types_unrouted"]:
                message = "Strict mode: unresolved @type IRI(s): " + ", ".join(
                    routing["types_unrouted"]
                )
                results.append(
                    ValidationResult(
                        conforms=False,
                        return_code=210,
                        report_text=message,
                        files_validated=[self._rel_path(f)],
                        errors=[message],
                        warnings=transform_warnings,
                        **routing,
                    )
                )
                continue
            runs = [
                self._validate_graph(data_graph, closed_ontology, shacl_graph, f)
                for data_graph in graphs
            ]
            self._focus_nodes = set().union(*(run.focus_nodes for run in runs))
            conforms = all(run.conforms for run in runs)
            reports = [run.report_graph for run in runs]
            if any(report is None for report in reports):
                report_graph = None
            elif len(reports) == 1:
                report_graph = reports[0]
            else:
                report_graph = _one_report(reports, conforms)
            # pySHACL's text of each graph, once per distinct text, in an order that
            # does not depend on the order the store yields the graphs in.
            report_text = "\n".join(sorted({run.report_text for run in runs}))
            coverage_error = (
                self._coverage_error([f], routing) if report_graph is not None else None
            )
            if coverage_error:
                coverage_error.warnings.extend(transform_warnings)
                results.append(coverage_error)
                continue
            results.append(
                ValidationResult(
                    conforms=conforms,
                    return_code=0 if conforms else 210,
                    report_text=report_text,
                    report_graph=report_graph,
                    files_validated=[self._rel_path(f)],
                    triples_count=sum(run.triples for run in runs),
                    violations=self._violations(report_graph, [f]),
                    warnings=transform_warnings,
                    **routing,
                )
            )
        return results

    def _per_graph_error(self) -> Optional[str]:
        """Why this setup cannot validate each graph of a document, if it cannot."""
        if self.migrate_to is not None:
            return (
                "Per-graph validation does not combine with SKOS migration, which "
                "rewrites the document as one graph."
            )
        if not jsonld_graph_containers_supported():
            return (
                "Per-graph validation needs an rdflib that puts each value of a "
                "@container: @graph term, such as verifiableCredential, in a named "
                f"graph (RDFLib/rdflib#3835); rdflib {rdflib.__version__} puts it in "
                "the default graph."
            )
        return None

    def _validate_graph(
        self,
        data_graph: Graph,
        closed_ontology: Graph,
        shacl_graph: Graph,
        data_path: Path,
    ) -> _GraphRun:
        """Infer over one data graph of a resource and validate it."""
        if self.inference_mode == "rdfs":
            combined = self._abox_inference(data_graph, closed_ontology)
            for triple in self._referenced_tbox_declarations(combined, closed_ontology):
                combined.add(triple)
        else:
            combined, _ = self._apply_inference(data_graph, closed_ontology)
        conforms, report_text, report_graph = self._run_validation(
            combined, closed_ontology, shacl_graph, files=[data_path]
        )
        return _GraphRun(
            len(combined), conforms, report_text, report_graph, self._focus_nodes
        )

    def _violations(
        self, report_graph: Optional[Graph], files: List[Path]
    ) -> List[Violation]:
        """The violations in ``report_graph``, each attributed to one of ``files``.

        They populate ``ValidationResult.violations``: every result that counts
        against conformance, which includes warnings when ``allow_warnings`` is
        off. The printed report and the recorded ``.expected`` snapshots are
        rendered from ``report_graph`` by ``format_shacl_validation_result``.
        """
        if report_graph is None:
            return []
        file_of = self._file_locator(files)
        violations = extract_violations(report_graph, file_of=file_of)
        if not self.allow_warnings:
            violations += extract_violations(
                report_graph, advisory=True, file_of=file_of
            )
        return sorted(violations)

    def _file_locator(self, files: List[Path]) -> Callable[[Node], str]:
        """Maps a focus node to the input file(s) holding it, by display name.

        A single validated file holds every violation of its run. Among several
        merged files, the ones describing the node (as a subject) hold it; a node
        no file describes falls back to the files mentioning it at all, and a node
        none mentions, such as one loaded from a resolved fixture, maps to "".
        """
        names = [self._rel_path(f) for f in files]
        if len(names) == 1:
            return lambda node: names[0]
        subjects = [self._input_subjects.get(Path(f), set()) for f in files]
        mentions = [self._input_nodes.get(Path(f), set()) for f in files]

        def file_of(node: Node) -> str:
            owners = [n for n, held in zip(names, subjects) if node in held]
            if not owners:
                owners = [n for n, held in zip(names, mentions) if node in held]
            return ", ".join(sorted(owners))

        return file_of

    def _referenced_individuals(self, data_graph: Graph, closed_ontology: Graph):
        """The ontology's statements about the individuals ``data_graph`` refers to.

        Ontologies declare named individuals — ``manifest:isLicense`` and the
        other category values — that data points at but never describes. SHACL
        evaluates ``sh:class manifest:LicenseCategory`` against the data graph,
        so without these statements a correct reference to an ontology
        individual looks untyped and the constraint fires. The merged path
        never sees this, because it merges the whole ontology; the per-resource
        path has to ask for the same facts explicitly, or the two paths
        disagree about the same document.

        Only referenced nodes are looked up, through the ontology's indexes, so
        this stays proportional to the data rather than to the ontology.
        Classes and predicates are left out: their axioms are TBox, which the
        per-resource path deliberately keeps out of the data graph, and what
        SHACL needs from them is already materialized onto the data by the
        inference around this call.
        """
        from rdflib import RDF, URIRef

        tbox_terms = set(data_graph.predicates()) | set(
            data_graph.objects(None, RDF.type)
        )
        for node in set(data_graph.all_nodes()):
            if isinstance(node, URIRef) and node not in tbox_terms:
                yield from closed_ontology.triples((node, None, None))

    def _referenced_tbox_declarations(self, work: Graph, closed_ontology: Graph):
        from rdflib import URIRef
        from rdflib.namespace import OWL, RDF, RDFS

        for prop in set(work.predicates()):
            if not isinstance(prop, URIRef):
                continue
            for prop_type in (OWL.ObjectProperty, OWL.DatatypeProperty):
                triple = (prop, RDF.type, prop_type)
                if triple in closed_ontology:
                    yield triple
            yield from closed_ontology.triples((prop, RDFS.label, None))

        for cls in set(work.objects(None, RDF.type)):
            if not isinstance(cls, URIRef):
                continue
            for cls_type in (OWL.Class, OWL.ObjectProperty, OWL.DatatypeProperty):
                triple = (cls, RDF.type, cls_type)
                if triple in closed_ontology:
                    yield triple
            yield from closed_ontology.triples((cls, RDFS.label, None))
            for sup in closed_ontology.objects(cls, RDFS.subClassOf):
                if isinstance(sup, URIRef):
                    yield (cls, RDFS.subClassOf, sup)

    def _abox_inference(self, data_graph: Graph, closed_ontology: Graph) -> Graph:
        """Fast ABox RDFS inference over one document's data graph.

        Propagates types and predicates over the (small) *data* graph through
        indexed lookups in the ontology. It applies the same RDFS rules as
        ``apply_rdfs_inference`` to the same nodes (rdfs2 domain, rdfs3 range on
        every non-literal object, blank nodes included, rdfs7 subPropertyOf,
        rdfs9 subClassOf) but without re-scanning the full ontology graph for
        every resource, which is what makes per-resource validation fast.

        The ontology's hierarchy is not transitively closed beforehand (see
        :meth:`_closed_ontology`), so each pass climbs one level of
        ``rdfs:subClassOf`` / ``rdfs:subPropertyOf``. Passes repeat until one
        concludes nothing new, at most ``MAX_ITERATIONS`` times; hitting that
        cap logs a warning.
        """
        from rdflib import RDF, RDFS

        work = Graph()
        work += data_graph
        for triple in self._referenced_individuals(work, closed_ontology):
            work.add(triple)
        for _ in range(MAX_ITERATIONS):
            new = []
            for s, p, o in list(work):
                for sup in closed_ontology.objects(p, RDFS.subPropertyOf):
                    if sup != p and (s, sup, o) not in work:
                        new.append((s, sup, o))
                for cls in closed_ontology.objects(p, RDFS.domain):
                    if (s, RDF.type, cls) not in work:
                        new.append((s, RDF.type, cls))
                if not isinstance(o, Literal):
                    for cls in closed_ontology.objects(p, RDFS.range):
                        if (o, RDF.type, cls) not in work:
                            new.append((o, RDF.type, cls))
            for s, _t, c in list(work.triples((None, RDF.type, None))):
                for sup in closed_ontology.objects(c, RDFS.subClassOf):
                    if sup != c and (s, RDF.type, sup) not in work:
                        new.append((s, RDF.type, sup))
            if not new:
                break
            for triple in new:
                work.add(triple)
        else:
            logger.warning(
                "Per-resource RDFS inference stopped at the %d-pass cap; "
                "deeper rdfs:subClassOf/subPropertyOf chains may be cut off",
                MAX_ITERATIONS,
            )
        return work

    def _load_single_document(
        self, data_path: Path, per_graph: bool = False
    ) -> Tuple[Graph, Dict[str, str], List[str], List[str]]:
        """Load one input file, applying optional W3C RML lifting and/or SKOS migration."""
        if self.lift and data_path.suffix.lower() in (".json", ".jsonld"):
            import json

            from omb.utils.openlabel_lifter import (
                is_asam_openlabel_json,
                lift_openlabel,
            )

            payload = json.loads(data_path.read_text(encoding="utf-8"))
            if is_asam_openlabel_json(payload):
                self._log(
                    f"  🔄 Lifting ASAM OpenLABEL V1.0.0 JSON via W3C RML: {self._rel_path(data_path)}"
                )
                lifted = lift_openlabel(
                    data_path,
                    target_domain="openlabel",
                    migrate_to=str(self.migrate_to) if self.migrate_to else None,
                    include_close=self.include_close,
                    include_approximate=self.include_approximate,
                    root_dir=self.root_dir,
                    resolver=self.resolver,
                )
                unmapped = list(lifted.migration.unmapped) if lifted.migration else []
                return lifted.graph, {}, list(lifted.warnings), unmapped

        document, document_prefixes = load_jsonld_files(
            [data_path],
            self.root_dir,
            context_url_map=self._context_url_map,
            graph=Dataset() if per_graph else None,
        )
        if self.migrate_to is not None:
            from omb.utils.skos_migrator import migrate_graph

            self._log(
                f"  🔄 Migrating via W3C SPARQL 1.1 + SKOS: {self._rel_path(data_path)}"
            )
            mig = migrate_graph(
                document,
                self.migrate_to,
                include_close=self.include_close,
                include_approximate=self.include_approximate,
                root_dir=self.root_dir,
            )
            return mig.graph, document_prefixes, list(mig.warnings), list(mig.unmapped)
        return document, document_prefixes, [], []

    def _fixture_root(self, iri: str) -> Optional[URIRef]:
        """The top-level node of the local fixture for ``iri``, if it has one."""
        fixture = self.resolver.resolve_fixture_iri(iri)
        if not fixture:
            return None
        path = self.resolver.to_absolute(fixture)
        if path not in self._fixture_roots:
            try:
                self._fixture_roots[path] = _root_node(path, self._context_url_map)
            except Exception:  # the fixture loader reports a file it cannot read
                self._fixture_roots[path] = None
        return self._fixture_roots[path]

    def _resolve_external_references(
        self,
        data_graph: Graph,
        fixture_cache: Optional[Dict[str, Optional[Graph]]] = None,
        described: AbstractSet[str] = frozenset(),
        roots: AbstractSet[URIRef] = frozenset(),
    ) -> None:
        """Resolve external IRIs (e.g. ``did:web:``) into ``data_graph`` and track unresolved ones.

        An IRI in ``described``, which another graph of the input describes, does
        not count as unresolved. An IRI whose local fixture has its top-level node
        in ``roots``, the top-level nodes of the documents under validation, is not
        resolved: that fixture is one of them, or a copy, with their other graphs.
        """
        external_iris = {
            iri
            for iri in extract_external_iris(data_graph, resolver=self.resolver)
            if not roots or self._fixture_root(iri) not in roots
        }
        if not external_iris:
            return
        self._log(f"\n  Resolving {len(external_iris)} external references...")
        fixtures_loaded, unresolved = load_fixtures_for_iris(
            external_iris,
            self.resolver,
            data_graph,
            self.root_dir,
            context_url_map=self._context_url_map,
            allow_online_fallback=self.allow_online,
            verbose=self.verbose,
            cache=fixture_cache,
        )
        if fixtures_loaded > 0:
            self._log(f"  Fixtures loaded: {fixtures_loaded}")
            self._log(f"  Updated triples: {len(data_graph)}")
        unresolved = [iri for iri in unresolved if iri not in described]
        if unresolved:
            self._log(f"  ⚠️  Unresolved IRIs ({len(unresolved)}): {unresolved[:3]}...")
            if self.strict:
                self._log(
                    f"  ❌ Strict mode: {len(unresolved)} unresolved IRI(s) cause failure"
                )
                self._unresolved_iris = sorted({*self._unresolved_iris, *unresolved})

    def _load_data(
        self,
        jsonld_files: List[Path],
        fixture_cache: Optional[Dict[str, Optional[Graph]]] = None,
        per_graph: bool = False,
    ) -> Tuple[List[Graph], Dict[str, str]]:
        """Load JSON-LD (or lifted raw OpenLABEL) files and resolve external references.

        Returns the data graphs to validate: the files merged into one, or with
        ``per_graph`` each non-empty graph of each document.
        """
        data_graph = Graph()
        graphs: List[Graph] = [] if per_graph else [data_graph]
        roots: Set[URIRef] = set()
        self._fixture_roots: Dict[Path, Optional[URIRef]] = {}
        prefixes: Dict[str, str] = {}
        self._transform_warnings = []
        self._unmapped_migration_terms = []

        for data_path in jsonld_files:
            document, document_prefixes, doc_warnings, doc_unmapped = (
                self._load_single_document(data_path, per_graph=per_graph)
            )
            parts = (
                [Graph() + part for part in document.graphs() if len(part)]
                if isinstance(document, Dataset)
                else [document]
            )
            for w in doc_warnings:
                self._log(f"  ⚠️  {w}")
            self._transform_warnings.extend(doc_warnings)
            self._unmapped_migration_terms.extend(doc_unmapped)
            # Keep terms from the actual parse (including blank-node identities),
            # before merging references or ontology triples. A different document
            # must not provide validation coverage for an empty/untargeted input.
            self._input_nodes[Path(data_path)] = {
                node for part in parts for node in part.all_nodes()
            }
            self._input_subjects[Path(data_path)] = {
                node for part in parts for node in part.subjects()
            }
            if per_graph:
                graphs += parts
                root = _root_node(Path(data_path), self._context_url_map)
                roots |= {root} if root else set()
            else:
                data_graph += document
            prefixes.update(document_prefixes)

        for i, f in enumerate(jsonld_files, 1):
            self._log(f"  [{i}/{len(jsonld_files)}] Loaded: {self._rel_path(f)}")

        self._log(f"  Data triples: {sum(map(len, graphs))}")
        self._log(f"  Prefixes discovered: {len(prefixes)}")

        # Each graph resolves what it does not describe itself. A node that another
        # graph of the same documents describes is no dangling reference, though,
        # and a graph never loads its own document, which holds the other graphs.
        described = {
            str(s) for f in jsonld_files for s in self._input_subjects[Path(f)]
        }
        for graph in graphs:
            self._resolve_external_references(
                graph,
                fixture_cache=fixture_cache,
                described=described,
                roots=roots,
            )
        return graphs, prefixes

    @staticmethod
    def _file_signature(path: Path) -> Tuple[str, int, int]:
        """Identify ``path`` and the version of it currently on disk."""
        try:
            stat = path.stat()
        except OSError:
            # Left to the loader, which raises the descriptive error.
            return (str(path), -1, -1)
        return (str(path), stat.st_mtime_ns, stat.st_size)

    def _load_schemas(
        self,
        rdf_types: Set[str],
        predicates: Set[str],
        datatypes: Set[str],
    ) -> _LoadedSchemas:
        """Discover the schemas the data needs and load them, reusing parsed graphs.

        Discovery only consults the catalogs, so it runs on EVERY call against
        this validator's own resolver. That is what keeps unresolved-type
        reporting, artifact directories and catalog changes correct without any
        of them having to be cached. Only the expensive part — parsing the
        resolved files — is memoised, keyed by those files.

        The key is deliberately the files and not the IRIs found in the data.
        Documents that use different optional properties, or none at all, still
        resolve to the same ontologies and shapes, and must share one entry
        instead of each parsing and retaining its own copy. It holds:

        * each file's absolute path, size and modification time, so a schema
          edited on disk is reloaded rather than served stale, and validators
          registered with different artifact directories can never collide;
        * ``inference_mode``, which decides whether the cached ontology has the
          RDFS rules applied or is the raw ontology (see :meth:`_closed_ontology`).

        Not keyed, because it cannot change what is parsed: ``strict`` and
        ``allow_online`` only affect how unresolved data is reported or fetched,
        and ``root_dir`` is only used to display paths.

        Returned graphs are shared, not copied. OMB's own consumers treat them as
        read-only — inference builds a new graph and pyshacl is handed a private
        copy of the data graph — and the one in-place write that does occur
        (pyshacl's ``ShapesGraph`` adding its system triples to the shapes graph)
        is fixed and idempotent, so it settles on first use rather than
        accumulating. Reuse therefore cannot leak state between validations.
        """
        self._log(f"  Types found: {len(rdf_types)}")
        if self.verbose:
            for rdf_type in sorted(rdf_types):
                self._log(f"    {rdf_type}")

        used_iris = set(rdf_types) | set(predicates) | set(datatypes)

        # Discover required schemas
        ontology_paths, shacl_paths, unresolved_types = discover_required_schemas(
            rdf_types, self.resolver, used_iris=used_iris
        )

        if unresolved_types:
            self._unresolved_types = unresolved_types
            for ut in sorted(unresolved_types):
                logger.warning("Unresolved @type IRI: %s", ut)
                self._log(f"  ⚠️  Unresolved @type: {ut}")

        # Add base ontologies filtered by actual usage
        base_paths = get_base_ontology_paths(self.root_dir, used_iris=used_iris)
        all_ontology_paths = sorted(set(ontology_paths + base_paths))

        ontology_files = [self.resolver.to_absolute(p) for p in all_ontology_paths]
        shacl_files = [self.resolver.to_absolute(p) for p in shacl_paths]

        key = (
            self.inference_mode,
            tuple(self._file_signature(path) for path in ontology_files),
            tuple(self._file_signature(path) for path in shacl_files),
        )
        schemas = self._schema_cache.get(key)

        # Guarded rather than left to _log: f-strings are built before _log can
        # discard them, and len() on a six-figure oxigraph graph is not free. On
        # a cache hit that accounting would otherwise cost more than everything
        # this method just did.
        if self.verbose:
            verb = "Reusing cached" if schemas is not None else "Loading"
            self._log(f"\n  {verb} {len(ontology_files)} ontology files:")
            for path in ontology_files:
                self._log(f"    {self._rel_path(path)}")
            self._log(f"\n  {verb} {len(shacl_files)} SHACL files:")
            for path in shacl_files:
                self._log(f"    {self._rel_path(path)}")

        if schemas is None:
            schemas = _LoadedSchemas(
                ontology=load_turtle_files(ontology_files, self.root_dir),
                shacl=load_turtle_files(shacl_files, self.root_dir),
            )
            self._schema_cache[key] = schemas

        if self.verbose:
            self._log(f"\n  Ontology triples: {len(schemas.ontology)}")
            self._log(f"  SHACL triples: {len(schemas.shacl)}")

        return schemas

    def _closed_ontology(self, schemas: _LoadedSchemas) -> Graph:
        """The ontology with the RDFS rules applied to its own statements.

        Computed once per cached schema entry. This types the ontology's named
        individuals; it does not materialize transitive ``rdfs:subClassOf`` /
        ``rdfs:subPropertyOf`` triples (see :mod:`.inference`), so
        :meth:`_abox_inference` still climbs the hierarchy one level per pass.

        Kept on the entry rather than in a second cache so one eviction drops
        both, and computed lazily because only the per-resource path
        (:meth:`validate_each`) needs it. Under any other
        inference mode the raw ontology is what that path uses.
        """
        if schemas.closed_ontology is None:
            if self.inference_mode == "rdfs":
                self._log("Step 3: Applying RDFS rules to the ontology (once)...")
                schemas.closed_ontology, _ = apply_rdfs_inference(
                    Graph(store=FAST_STORE), schemas.ontology
                )
            else:
                schemas.closed_ontology = schemas.ontology

        return schemas.closed_ontology

    def _routing_metadata(self, rdf_types, shacl_graph):
        """Compute shape/type-routing metadata for the report model.

        Pure/read-only: derives report data from the discovered types and the
        loaded SHACL graph. Does NOT affect pass/fail. Computed independently of
        the per-resource schema cache so it is correct on cache hits too.
        """
        from rdflib import URIRef
        from rdflib.namespace import SH

        target = sorted(str(t) for t in rdf_types)
        unrouted = sorted(
            str(t)
            for t in rdf_types
            if self.resolver.resolve_type_to_domain(t) is None
            and not self.resolver.is_imported_namespace(t)
        )
        unrouted_set = set(unrouted)
        routed = [t for t in target if t not in unrouted_set]
        shapes_loaded = len(list(ShapesGraph(shacl_graph, logger=logger).shapes))
        per_type = {
            t: len(set(shacl_graph.subjects(SH.targetClass, URIRef(t)))) for t in target
        }
        return {
            "shapes_loaded": shapes_loaded,
            "target_types": target,
            "types_routed": routed,
            "types_unrouted": unrouted,
            "per_type_shape_count": per_type,
        }

    def _apply_inference(
        self, data_graph: Graph, ontology_graph: Graph
    ) -> Tuple[Graph, int]:
        """Apply RDFS inference based on configured mode."""
        if self.inference_mode == "rdfs":
            combined, inferred = apply_rdfs_inference(data_graph, ontology_graph)
            self._log(f"  Inferred {inferred} new triples")
            self._log(f"  Total triples: {len(combined)}")
            return combined, inferred
        elif self.inference_mode in ("owlrl", "both"):
            # Use pyshacl's built-in inference
            combined = Graph()
            combined += data_graph
            return combined, 0
        else:
            # No inference
            combined = Graph()
            combined += data_graph
            combined += ontology_graph
            return combined, 0

    def _uncovered_files(self, files: List[Path]) -> List[Path]:
        return [
            f
            for f in files
            if not (self._input_nodes.get(Path(f), set()) & self._focus_nodes)
        ]

    def _collect_coverage_focus_nodes(
        self,
        shacl_graph: Graph,
        validation_graph: Graph,
        files: Optional[List[Path]],
    ) -> None:
        from rdflib.namespace import SH

        shapes = ShapesGraph(shacl_graph, logger=logger)
        custom_target_shapes = []
        for shape in shapes.shapes:
            if shape.deactivated:
                continue
            if (shape.node, SH.target, None) in shacl_graph:
                custom_target_shapes.append(shape)
            else:
                self._focus_nodes.update(shape.focus_nodes(validation_graph))

        if files is None or self._uncovered_files(files):
            for shape in custom_target_shapes:
                shape.set_advanced(True)
                self._focus_nodes.update(shape.focus_nodes(validation_graph))

    def _run_validation(
        self,
        data_graph: Graph,
        ontology_graph: Graph,
        shacl_graph: Graph,
        files: Optional[List[Path]] = None,
    ) -> Tuple[bool, str, Optional[Graph]]:
        """Run SHACL validation using pyshacl."""
        # Work on a private memory graph. In-place validation leaves pySHACL's
        # inferred/rule-derived triples available for its own target discovery.
        validation_graph = Graph()
        validation_graph += data_graph
        self._focus_nodes = set()

        try:
            conforms, results_graph, results_text = validate(
                validation_graph,
                shacl_graph=shacl_graph,
                ont_graph=(
                    ontology_graph if self.inference_mode in ("owlrl", "both") else None
                ),
                inference=(
                    self.inference_mode if self.inference_mode != "rdfs" else None
                ),
                abort_on_first=False,
                advanced=True,
                js=False,
                meta_shacl=False,
                allow_warnings=self.allow_warnings,
                inplace=True,
            )

            self._collect_coverage_focus_nodes(shacl_graph, validation_graph, files)

            if conforms:
                self._log("  SHACL constraints conform; checking input coverage")
            else:
                self._log("  Validation FAILED")

            return conforms, results_text, results_graph

        except Exception as e:
            error_msg = f"Validation error: {e}"
            self._log(f"  {error_msg}")
            return False, error_msg, None

    def _coverage_error(
        self, files: List[Path], routing: dict
    ) -> Optional[ValidationResult]:
        """Reject input documents with no active SHACL target in their RDF terms.

        SHACL focus nodes are discovered by pySHACL after inference, including
        property shapes, implicit node shapes and non-class targets. Coverage is
        per document; it is not a claim that every triple or property is constrained.
        """
        uncovered = [self._rel_path(f) for f in self._uncovered_files(files)]
        if not files:
            uncovered = ["(no input files)"]
        if not uncovered:
            return None
        if routing["shapes_loaded"] == 0:
            types = routing.get("target_types") or []
            if types:
                shown = ", ".join(types[:3]) + (" ..." if len(types) > 3 else "")
                message = (
                    "No SHACL shapes were loaded, so nothing could be validated "
                    f"(unresolved @type IRI(s): {shown}). Register the artifacts "
                    "that define these types (--artifacts <dir>, or artifacts=[...]). "
                )
            else:
                # No shapes AND no types: the input contributed no RDF at all, so
                # there is nothing for --artifacts to route, and asking for the
                # artifacts that define the supplied types would point at a fix
                # that cannot work. The usual cause is a document that is not
                # JSON-LD -- it declares no @context/@type -- such as a raw ASAM
                # OpenLABEL file, whose format is described by a JSON Schema rather
                # than by SHACL.
                message = (
                    "No RDF type was found in the input and no SHACL shapes were "
                    "loaded, so nothing could be validated. This happens when a "
                    "document is not JSON-LD: it declares no @context and no @type, "
                    "so it contributes no RDF terms for SHACL to target. Registering "
                    "artifacts (--artifacts) cannot help, because there are no types "
                    "to route. Supply JSON-LD data, or validate this file against the "
                    "structural JSON Schema for its format instead. "
                )
        else:
            message = "No active SHACL target covered these input documents. "
        message += "Unvalidated files: " + ", ".join(uncovered)
        return ValidationResult(
            conforms=False,
            return_code=210,
            report_text=message,
            files_validated=[self._rel_path(f) for f in files],
            errors=[message],
            **routing,
        )

    def format_result(self, result: ValidationResult) -> str:
        """
        Format validation result for console output.

        Args:
            result: ValidationResult to format

        Returns:
            Formatted string output
        """
        output_buffer = StringIO()
        # A failing result whose violations live in ``report_graph`` renders from
        # that graph, and passing ``report_text`` too would duplicate it inside the
        # byte-compared ``.expected`` snapshots. A failure without a graph (a
        # coverage or routing error) has no other diagnostic, so pass it through.
        format_shacl_validation_result(
            result.conforms,
            result.files_validated,
            "" if result.report_graph is not None else result.report_text,
            result.report_graph,
            exit_code=None,
            file=output_buffer,
        )
        return output_buffer.getvalue()

    def format_advisory(self, result: ValidationResult) -> str:
        """
        Format the advisory (``sh:Warning``/``sh:Info``) part of a result.

        Kept separate from :meth:`format_result` so advisory output reaches the
        console without becoming part of the ``.expected`` snapshots that
        ``check-failing-tests`` compares byte for byte.

        Returns:
            Formatted advisory section, or an empty string if there is none.
        """
        return format_advisory_results(result.report_graph, result.files_validated)


def validate_data_conformance(
    jsonld_files: List[Path],
    root_dir: Path,
    inference_mode: str = "rdfs",
    debug: bool = False,
    logfile: Optional[Path] = None,
    artifact_dirs: Optional[List[Path]] = None,
) -> Tuple[int, str]:
    """
    Main validation entry point (backwards compatible).

    This function provides a backwards-compatible interface for the
    refactored SHACL validation system.

    Args:
        jsonld_files: List of JSON-LD files to validate
        root_dir: Repository root directory
        inference_mode: Inference mode for validation
        debug: Enable debug logging
        logfile: Optional log file path
        artifact_dirs: Additional artifact directories to register
            for schema discovery and context inlining.

    Returns:
        Tuple of (return_code, output_message)
    """
    root_dir = Path(root_dir).resolve()

    # Set up logging level if debug requested
    if debug:
        import logging

        logging.getLogger("omb").setLevel(logging.DEBUG)

    # Print header
    print("=" * 80)
    print("SHACL VALIDATION (Registry-Based)")
    print("=" * 80)

    if FAST_STORE == "oxigraph":
        print("Performance: Oxigraph (oxrdflib) is active")
    else:
        print("Performance: Using default rdflib store")

    if not PYSHACL_AVAILABLE:
        error_msg = "Error: pyshacl is not installed"
        print(error_msg, file=sys.stderr)
        return 99, error_msg

    resolver = RegistryResolver(root_dir)
    if artifact_dirs:
        for artifact_dir in artifact_dirs:
            artifact_path = Path(artifact_dir).resolve()
            if artifact_path.is_dir():
                registered = resolver.register_artifact_directory(artifact_path)
                if registered:
                    print(
                        f"📦 Registered artifact domains: {', '.join(registered)}",
                        flush=True,
                    )
            else:
                path_display = normalize_path_for_display(artifact_path, root_dir)
                print(
                    f"⚠️  Warning: Artifact directory does not exist: {path_display}",
                    file=sys.stderr,
                    flush=True,
                )

    # Initialize validator
    print(f"\nRepository Root: {root_dir.as_posix()}")
    validator = ShaclValidator(
        root_dir,
        inference_mode=inference_mode,
        verbose=True,
        resolver=resolver,
    )

    info = validator.resolver.get_registry_info()
    print(f"Registry Domains: {info['domains_available']}")

    print(f"\nJSON-LD Files to Validate: {len(jsonld_files)}")
    for i, f in enumerate(jsonld_files[:5], 1):
        rel_path = normalize_path_for_display(f, root_dir)
        print(f"   {i}. {rel_path}")
    if len(jsonld_files) > 5:
        print(f"   ... and {len(jsonld_files) - 5} more")

    # Run validation
    result = validator.validate(jsonld_files)

    # Format and print output
    formatted_output = validator.format_result(result)
    print(formatted_output)

    return result.return_code, formatted_output
