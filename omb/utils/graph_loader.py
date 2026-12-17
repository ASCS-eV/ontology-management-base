#!/usr/bin/env python3
"""
Graph Loader - RDF Graph Loading Utilities

FEATURE SET:
============
1. load_graph - Load single file into graph with auto-format detection
2. load_graphs - Load multiple files into combined graph
3. load_jsonld_files - Load JSON-LD files with prefix extraction
4. load_turtle_files - Load Turtle files into graph
5. load_jsonld_with_context - Load JSON-LD with prefix extraction
6. load_fixtures_for_iris - Resolve and load fixture files for referenced IRIs
7. extract_external_iris - Find referenced IRIs that should be fixture-loaded

FIXTURE/DID RESOLUTION:
=======================
load_fixtures_for_iris implements a catalog-first resolution strategy:

1. Catalog Resolution (Local)
   - Resolves IRIs via RegistryResolver's fixtures catalog
   - Includes DID documents registered via register_did_documents()
   - Fast, offline, deterministic

2. Online Fallback (Optional)
   - For did:web, http://, and https:// IRIs not found in catalog
   - Logs warning but continues validation
   - Enabled by default in the validation pipeline
   - Disable via --offline when fully local-only behavior is required

3. Graceful Handling
   - Unresolved IRIs are collected and returned
   - Warnings logged but validation continues
   - Caller decides how to handle unresolved references

USAGE:
======
    from omb.utils.graph_loader import (
        load_graph,
        load_jsonld_files,
        load_fixtures_for_iris,
    )

    # Load single file
    graph = load_graph(Path("data/instance.json"))

    # Load multiple JSON-LD files
    graph, prefixes = load_jsonld_files(json_files, root_dir)

    # Resolve external references (e.g., did:web: IRIs or locally mapped fixtures)
    external_iris = extract_external_iris(graph)
    loaded, unresolved = load_fixtures_for_iris(
        external_iris, resolver, graph, root_dir
    )

STANDALONE TESTING:
==================
    python3 -m omb.utils.graph_loader [--test] [--verbose] [files...]

DEPENDENCIES:
=============
- rdflib: For RDF graph handling
- oxrdflib (optional): For Oxigraph performance optimization

NOTES:
======
- FAST_STORE is imported from core.constants
- This module consolidates all graph loading logic
- All other modules should delegate graph loading here
"""

import argparse
import json
import re
import sys
from collections import defaultdict, deque
from functools import cache
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, HTTPSHandler, Request, build_opener

import rdflib
from rdflib import XSD, BNode, Dataset, Graph, Literal
from rdflib.graph import DATASET_DEFAULT_GRAPH_ID

from omb.core.constants import FAST_STORE
from omb.core.iri_utils import did_web_to_url, is_did_web
from omb.core.logging import configure_cli_logging, get_logger
from omb.utils.print_formatter import normalize_path_for_display

# Module logger
logger = get_logger(__name__)

# Re-export FAST_STORE for backwards compatibility
__all__ = [
    "FAST_STORE",
    "load_graph",
    "load_graphs",
    "load_jsonld_files",
    "load_turtle_files",
    "load_jsonld_with_context",
    "load_fixtures_for_iris",
    "extract_external_iris",
]


# shortcut: upstream(rdflib<8.0, RDFLib/rdflib#3671, #3756, #3757): drop the blank node map and the literal rebuild once pyproject.toml requires rdflib>=8.0; keep the Dataset parse.
def _parse_jsonld_as_written(
    graph: Graph, source: Optional[str] = None, **kwargs: str
) -> None:
    """Parse JSON-LD into ``graph``: every named graph of it, literals as written.

    JSON-LD 1.1 puts the content of a node's ``@graph``, and each value of a
    ``@container: @graph`` term such as ``proof`` and ``verifiableCredential`` in the
    VC context, in a named graph. A ``Graph`` shows only the default graph, so the
    parse goes to a ``Dataset``, and ``graph`` gets the union of all its graphs:
    validation covers the whole file. A node described in several graphs is
    validated as one node, as pySHACL does when it is given a ``Dataset``. A
    ``Dataset`` given as ``graph`` keeps each triple in its graph instead.

    rdflib builds the literal for a JSON number from the number itself, whatever
    datatype the context gives it, and never checks it against that datatype:
    pySHACL then rejects ``12.5`` as an ``xsd:decimal`` and accepts ``2.5`` as an
    ``xsd:positiveInteger``. rdflib also leaves a string without a datatype
    untyped. RDF 1.1 makes it an ``xsd:string``, as Oxigraph does for the shapes,
    and rdflib compares the two forms unequal, so ``sh:in`` would never match it.
    The parse goes to a scratch dataset and is copied, because removing a literal
    from rdflib's memory store leaves it in the predicate index.

    ``graph`` must not be an Oxigraph graph, which stores every type derived from
    ``xsd:integer`` as ``xsd:integer``.

    rdflib also names a blank node after its label in the file, so ``_:b0`` in two
    files became one node when both went into one graph. A blank node label is local
    to its document (RDF 1.1 Concepts, section 3.4), so the copy gives each
    document's blank nodes fresh names, as an RDF merge does.

    The rebuild can go once a released rdflib has RDFLib/rdflib#3756, which fixes the
    numbers, and RDFLib/rdflib#3757, which fixes the strings; the blank node map once
    it has RDFLib/rdflib#3671.
    """
    parsed = Dataset()
    parsed.parse(source, format="json-ld", **kwargs)
    for prefix, namespace in parsed.namespaces():
        graph.bind(prefix, namespace)
    blank_nodes = defaultdict(BNode)

    def local(term):
        return blank_nodes[term] if isinstance(term, BNode) else term

    keep_graphs = isinstance(graph, Dataset)
    for s, p, o, g in parsed.quads():
        if isinstance(o, Literal) and o.language is None and o.ill_typed is None:
            o = Literal(str(o), datatype=o.datatype or XSD.string)
        triple = (local(s), p, local(o))
        graph.add((*triple, local(g)) if keep_graphs else triple)


# shortcut: upstream(rdflib<8.0, RDFLib/rdflib#3835): drop once pyproject.toml requires rdflib>=8.0.
@cache
def jsonld_graph_containers_supported() -> bool:
    """Whether rdflib puts a ``@container: @graph`` value in a named graph.

    JSON-LD 1.1 puts each value of such a term, such as ``verifiableCredential`` in
    the VC context, in a graph of its own. rdflib 7.6 puts it in the default graph,
    so a document cannot be split into its graphs; RDFLib/rdflib#3835 fixes it.
    """
    probe = Dataset().parse(
        data=json.dumps(
            {
                "@context": {"g": {"@id": "urn:x:g", "@container": "@graph"}},
                "g": {"@id": "urn:x:s", "urn:x:p": "o"},
            }
        ),
        format="json-ld",
    )
    return any(g != DATASET_DEFAULT_GRAPH_ID for *_, g in probe.quads())


def load_graph(
    file_path: Path,
    format: str = "auto",
    store: str = None,
) -> Graph:
    """
    Load single file into graph with auto-format detection.

    Args:
        file_path: Path to the file to load
        format: RDF format ("auto", "json-ld", "turtle", etc.)
        store: RDF store to use (default: rdflib's memory store for JSON-LD,
            auto-detect oxigraph otherwise)

    Returns:
        Graph containing the loaded triples
    """
    path = Path(file_path)

    # Auto-detect format from extension
    if format == "auto":
        suffix = path.suffix.lower()
        if suffix in (".json", ".jsonld"):
            format = "json-ld"
        elif suffix == ".ttl":
            format = "turtle"
        elif suffix in (".rdf", ".xml"):
            format = "xml"
        elif suffix == ".nt":
            format = "nt"
        else:
            format = "turtle"  # Default fallback

    if format == "json-ld":
        graph = Graph(store=store or "default")
        _parse_jsonld_as_written(graph, str(path))
    else:
        graph = Graph(store=store or FAST_STORE)
        graph.parse(str(path), format=format)
    return graph


def load_graphs(
    file_paths: List[Path],
    format: str = "auto",
    store: str = None,
) -> Graph:
    """
    Load multiple files into a combined graph.

    Args:
        file_paths: List of file paths to load
        format: RDF format ("auto" for auto-detection)
        store: RDF store to use

    Returns:
        Graph containing all loaded triples
    """
    if store is None:
        store = FAST_STORE

    combined = Graph(store=store)

    for path in file_paths:
        if not path.exists():
            logger.error("Graph file not found: %s", path)
            raise FileNotFoundError(f"Graph file not found: {path}")
        try:
            temp_graph = load_graph(path, format=format, store="default")
            combined += temp_graph
        except Exception as e:
            logger.error("Failed to load %s: %s", path, e)
            raise RuntimeError(f"Failed to load graph file {path}: {e}") from e

    return combined


def load_jsonld_files(
    files: List[Path],
    root_dir: Path,
    context_url_map: Optional[Dict[str, Path]] = None,
    graph: Optional[Graph] = None,
) -> Tuple[Graph, Dict[str, str]]:
    """
    Load JSON-LD files into a graph with prefix extraction.

    When ``context_url_map`` is provided, remote ``@context`` URLs that
    match entries in the map are inlined from local files before parsing.
    This avoids network fetches for unpublished or unreachable contexts.

    Args:
        files: List of JSON-LD file paths to load
        root_dir: Repository root directory for path normalization
        context_url_map: Optional mapping of context URL → local file path.
            When provided, contexts are inlined before rdflib parsing.
        graph: Graph to load into, a new one if omitted. A ``Dataset`` keeps each
            named graph of the files apart.

    Returns:
        Tuple of (graph, prefixes) where prefixes is a dict of prefix->namespace
    """
    graph = Graph() if graph is None else graph
    prefixes: Dict[str, str] = {}

    for json_file in files:
        rel_path = normalize_path_for_display(json_file, root_dir)

        # Extract prefixes from @context
        try:
            file_prefixes = _extract_prefixes_from_jsonld(json_file)
            prefixes.update(file_prefixes)
        except Exception as e:
            logger.debug("Could not extract prefixes from %s: %s", rel_path, e)

        # Parse into graph, with optional context inlining
        try:
            if context_url_map:
                from omb.utils.context_resolver import (
                    load_jsonld_with_local_contexts,
                )

                json_str = load_jsonld_with_local_contexts(json_file, context_url_map)
                try:
                    file_uri = json_file.resolve().as_uri()
                except OSError:
                    # On Windows, resolve() may call os.getcwd() even for
                    # absolute paths.  Fall back to as_uri() when cwd is
                    # unavailable (e.g. deleted working directory).
                    file_uri = json_file.absolute().as_uri()
                _parse_jsonld_as_written(
                    graph, data=json_str, base=file_uri, publicID=file_uri
                )
            else:
                _parse_jsonld_as_written(graph, str(json_file))
        except Exception as e:
            logger.error("Failed to load %s: %s", rel_path, e)
            err_str = str(e)
            if "HTTP Error" in err_str or "urlopen error" in err_str:
                raise RuntimeError(
                    f"Failed to load {rel_path}: could not fetch remote @context URL.\n"
                    f"  Cause: {e}\n"
                    f"  Hint: Ensure all @context URLs are mapped to local files via "
                    f"--artifacts, or check that the URL is published and reachable."
                ) from e
            if "Invalid IRI" in err_str or isinstance(e, ValueError):
                raise RuntimeError(
                    f"Failed to load {rel_path}: invalid IRI encountered during "
                    f"JSON-LD parsing.\n"
                    f"  Cause: {e}\n"
                    f"  Hint: Check that all @context URLs are mapped to local files "
                    f"via --artifacts. A missing context mapping can cause bare terms "
                    f"to produce invalid IRIs."
                ) from e
            raise

    return graph, prefixes


def load_turtle_files(
    files: List[Path],
    root_dir: Path,
    store: str = None,
) -> Graph:
    """
    Load Turtle files into a graph.

    With the Oxigraph store the files are parsed by Oxigraph's native Turtle
    parser, which is several times faster than rdflib's. Each file's prefixes
    are bound in name order; rdflib binds them in declaration order, which
    only differs when one file maps a namespace to two prefixes.

    Args:
        files: List of Turtle file paths to load
        root_dir: Repository root directory for path normalization
        store: RDF store to use (default: auto-detect oxigraph)

    Returns:
        Graph containing all loaded triples
    """
    if store is None:
        store = FAST_STORE

    graph = Graph(store=store)

    for ttl_file in files:
        rel_path = normalize_path_for_display(ttl_file, root_dir)

        if not ttl_file.exists():
            logger.error("Turtle file not found: %s", rel_path)
            raise FileNotFoundError(f"Turtle file not found: {rel_path}")

        try:
            if store == "oxigraph":
                _load_turtle_natively(graph, ttl_file)
            else:
                graph.parse(str(ttl_file), format="turtle")
        except Exception as e:
            logger.error("Failed to load %s: %s", rel_path, e)
            raise RuntimeError(f"Failed to load {rel_path}: {e}") from e

    return graph


def _load_turtle_natively(graph: Graph, ttl_file: Path) -> None:
    import pyoxigraph

    base = ttl_file.absolute().as_uri()
    graph.parse(str(ttl_file), format="ox-turtle", publicID=base)

    # The ox-turtle plugin binds none of the file's prefixes, and pySHACL
    # renders shape nodes through them, so read them in a second pass.
    parser = pyoxigraph.parse(
        path=ttl_file, format=pyoxigraph.RdfFormat.TURTLE, base_iri=base
    )
    deque(parser, maxlen=0)
    for prefix, namespace in sorted(parser.prefixes.items()):
        graph.bind(prefix, namespace)


def load_jsonld_with_context(file_path: Path) -> Tuple[Graph, Dict[str, str]]:
    """
    Load JSON-LD file with prefix extraction.

    Args:
        file_path: Path to JSON-LD file

    Returns:
        Tuple of (graph, prefixes) where prefixes is dict of prefix->namespace
    """
    graph = Graph()
    _parse_jsonld_as_written(graph, str(file_path))

    prefixes = _extract_prefixes_from_jsonld(file_path)

    return graph, prefixes


class _RefuseRedirects(HTTPRedirectHandler):
    """Turn every 3xx response into an ``HTTPError`` instead of following it."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def _load_online_did_web_document(
    iri: str,
    graph: Graph,
    context_url_map: Optional[Dict[str, Path]] = None,
) -> str:
    """Fetch and load a did:web document into the graph."""
    requested_did = re.split(r"[/?#]", iri, maxsplit=1)[0]
    document_url = did_web_to_url(iri)
    if not document_url:
        raise ValueError(f"Not a did:web identifier: {iri}")

    request = Request(
        document_url,
        headers={
            "Accept": (
                "application/did+ld+json, application/did+json, "
                "application/ld+json, application/json"
            )
        },
    )

    # An opener that does NOT follow redirects, to prevent SSRF via
    # attacker-controlled 3xx responses targeting internal services. Passing a
    # subclass of HTTPRedirectHandler replaces build_opener's default one.
    _no_redirect_opener = build_opener(_RefuseRedirects, HTTPSHandler)

    try:
        with _no_redirect_opener.open(request, timeout=10) as response:
            payload = response.read().decode("utf-8")
    except HTTPError as error:
        error.close()
        if 300 <= error.code < 400:
            raise ValueError(
                f"{document_url} answered {error.code}; did:web redirects are "
                "not followed"
            ) from None
        raise

    did_document = json.loads(payload)
    if not isinstance(did_document, dict):
        raise ValueError(f"Resolved did:web document is not a JSON object: {iri}")
    if did_document.get("id") != requested_did:
        raise ValueError(
            f"Resolved did:web document id mismatch for {iri}: {did_document.get('id')}"
        )
    if context_url_map:
        from omb.utils.context_resolver import inline_jsonld_with_local_contexts

        json_str = inline_jsonld_with_local_contexts(
            did_document,
            context_url_map,
            source_name=document_url,
        )
    else:
        json_str = json.dumps(did_document)

    did_graph = Graph()
    _parse_jsonld_as_written(
        did_graph, data=json_str, base=document_url, publicID=document_url
    )
    if len(did_graph) == 0:
        raise ValueError(
            f"Resolved did:web document produced no RDF triples for {iri}; "
            "plain DID JSON without JSON-LD context is not supported by OMB graph loading"
        )
    graph += did_graph
    return document_url


def load_fixtures_for_iris(
    iris: Set[str],
    resolver: "RegistryResolver",  # noqa: F821 - forward reference
    graph: Graph,
    root_dir: Path,
    context_url_map: Optional[Dict[str, Path]] = None,
    allow_online_fallback: bool = True,
    verbose: bool = False,
    cache: Optional[Dict[str, Optional[Graph]]] = None,
) -> Tuple[int, List[str]]:
    """
    Load fixture files for external IRI references.

    Resolution strategy (catalog-first):
    1. Try to resolve via catalog (local fixtures)
    2. If not found and allow_online_fallback=True, attempt online resolution
    3. Log warning for unresolved IRIs (not an error)

    Args:
        iris: Set of IRIs to resolve
        resolver: RegistryResolver instance
        graph: Graph to load fixtures into
        root_dir: Repository root directory
        context_url_map: Optional mapping of context URL → local file path.
            When provided, fixture JSON-LD is loaded with the same local
            context inlining used for top-level data files.
        allow_online_fallback: If True, attempt online resolution for
            unresolved IRIs, including ``did:web`` documents. Default True.
        verbose: If True, print details about each resolved fixture.
        cache: Optional mapping of IRI → resolved graph, or ``None`` for an IRI
            that could not be resolved. When given, each IRI is resolved at
            most once across calls that share the mapping, so a reference
            repeated in many documents costs one catalog parse or one online
            fetch, not one per document.

    Returns:
        Tuple of (fixtures_loaded_count, list_of_unresolved_iris)
    """
    fixtures_loaded = 0
    unresolved_iris: List[str] = []
    existing_subjects = {str(s) for s in graph.subjects()}

    for iri in sorted(iris):
        # Skip if already in graph
        if iri in existing_subjects:
            if verbose:
                print(f"    ✓ Already in graph: {iri}")
            continue

        if cache is not None and iri in cache:
            resolved = cache[iri]
        else:
            resolved = _resolve_fixture_iri(
                iri,
                resolver,
                root_dir,
                context_url_map=context_url_map,
                allow_online_fallback=allow_online_fallback,
                verbose=verbose,
            )
            if cache is not None:
                cache[iri] = resolved

        if resolved is None:
            unresolved_iris.append(iri)
            continue
        graph += resolved
        fixtures_loaded += 1

    return fixtures_loaded, unresolved_iris


def _resolve_fixture_iri(
    iri: str,
    resolver: "RegistryResolver",  # noqa: F821 - forward reference
    root_dir: Path,
    context_url_map: Optional[Dict[str, Path]],
    allow_online_fallback: bool,
    verbose: bool,
) -> Optional[Graph]:
    """Resolve one IRI to the graph describing it, or ``None`` if unresolved."""
    # Step 1: Try to resolve via catalog (local fixtures)
    fixture_path = resolver.resolve_fixture_iri(iri)
    if fixture_path:
        abs_path = resolver.to_absolute(fixture_path)
        if abs_path.exists():
            try:
                found = Graph()
                if context_url_map:
                    from omb.utils.context_resolver import (
                        load_jsonld_with_local_contexts,
                    )

                    json_str = load_jsonld_with_local_contexts(
                        abs_path, context_url_map
                    )
                    _parse_jsonld_as_written(found, data=json_str)
                else:
                    _parse_jsonld_as_written(found, str(abs_path))
                rel_path = normalize_path_for_display(abs_path, root_dir)
                logger.debug("Loaded fixture: %s for %s", rel_path, iri)
                if verbose:
                    print(f"    ✓ Loaded fixture: {rel_path}")
                return found
            except Exception as e:
                logger.warning("Could not load fixture for %s: %s", iri, e)

    # Step 2: Try online did:web resolution if enabled
    if allow_online_fallback and is_did_web(iri):
        try:
            found = Graph()
            document_url = _load_online_did_web_document(
                iri,
                found,
                context_url_map=context_url_map,
            )
            logger.info("Resolved did:web online: %s via %s", iri, document_url)
            if verbose:
                print(f"    ⚡ Resolved did:web: {iri} -> {document_url}")
            return found
        except Exception as e:
            logger.warning("Could not resolve did:web %s online: %s", iri, e)

    # Step 3: Try online HTTP(S) resolution if enabled
    if allow_online_fallback and iri.startswith(("http://", "https://")):
        try:
            found = Graph()
            _parse_jsonld_as_written(found, iri)
            logger.info("Resolved online: %s", iri)
            if verbose:
                print(f"    ⚡ Resolved online: {iri}")
            return found
        except Exception as e:
            logger.warning("Could not resolve online %s: %s", iri, e)

    # Step 4: Unresolved (warning, not error)
    logger.warning("Unresolved IRI (continuing validation): %s", iri)
    return None


def _extract_prefixes_from_jsonld(file_path: Path) -> Dict[str, str]:
    """
    Extract prefix mappings from a JSON-LD @context.

    Args:
        file_path: Path to JSON-LD file

    Returns:
        Dictionary of prefix -> namespace URI mappings
    """
    with file_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    context = data.get("@context", {})
    prefixes = {}

    if isinstance(context, dict):
        for key, value in context.items():
            if isinstance(value, str) and (value.endswith("#") or value.endswith("/")):
                prefixes[key] = value
    elif isinstance(context, list):
        for ctx in context:
            if isinstance(ctx, dict):
                for key, value in ctx.items():
                    if isinstance(value, str) and (
                        value.endswith("#") or value.endswith("/")
                    ):
                        prefixes[key] = value

    return prefixes


def extract_external_iris(
    graph: Graph,
    resolver: Optional["RegistryResolver"] = None,  # noqa: F821 - forward reference
) -> Set[str]:
    """
    Extract referenced IRIs that should trigger fixture loading.

    By default this preserves the historical behaviour of collecting
    ``did:web:`` IRIs. When a ``resolver`` is provided, the function also
    collects any URIRef that resolves to a locally registered fixture path.
    This allows validation to load referenced local data such as ``did:ethr``
    documents or other fixture resources whose identifiers are present in the
    data graph.

    Args:
        graph: RDF graph to scan
        resolver: Optional registry resolver used to detect locally resolvable
            fixture IRIs beyond ``did:web:``.

    Returns:
        Set of referenced IRIs eligible for fixture loading
    """
    external_iris = set()

    for s, p, o in graph:
        if isinstance(s, rdflib.URIRef):
            subj = str(s)
            if is_did_web(subj) or (resolver and resolver.resolve_fixture_iri(subj)):
                external_iris.add(subj)
        if isinstance(o, rdflib.URIRef):
            obj = str(o)
            if is_did_web(obj) or (resolver and resolver.resolve_fixture_iri(obj)):
                external_iris.add(obj)

    return external_iris


def _run_tests() -> bool:
    """Run self-tests for the module."""
    import tempfile

    print("Running graph_loader self-tests...")
    all_passed = True

    # Test 1: FAST_STORE is defined
    if FAST_STORE not in ("oxigraph", "default"):
        print(f"FAIL: Invalid FAST_STORE value: {FAST_STORE}")
        all_passed = False
    else:
        print(f"PASS: FAST_STORE is '{FAST_STORE}'")

    # Test 2: Create and load JSON-LD file
    with tempfile.TemporaryDirectory() as tmpdir:
        tmppath = Path(tmpdir)

        # Create test JSON-LD file
        jsonld_file = tmppath / "test.json"
        jsonld_content = {
            "@context": {"@vocab": "http://example.org/"},
            "@id": "http://example.org/test",
            "@type": "Thing",
        }
        jsonld_file.write_text(json.dumps(jsonld_content))

        # Test load_graph
        try:
            graph = load_graph(jsonld_file)
            if len(graph) < 1:
                print("FAIL: Graph should have at least 1 triple")
                all_passed = False
            else:
                print("PASS: load_graph JSON-LD")
        except Exception as e:
            print(f"FAIL: load_graph raised exception: {e}")
            all_passed = False

        # Test load_jsonld_files
        try:
            graph, prefixes = load_jsonld_files([jsonld_file], tmppath)
            if len(graph) < 1:
                print("FAIL: load_jsonld_files should have triples")
                all_passed = False
            else:
                print("PASS: load_jsonld_files")
        except Exception as e:
            print(f"FAIL: load_jsonld_files raised exception: {e}")
            all_passed = False

        # Create test Turtle file
        ttl_file = tmppath / "test.ttl"
        ttl_content = """@prefix ex: <http://example.org/> .
ex:subject a ex:Thing .
"""
        ttl_file.write_text(ttl_content)

        # Test load_turtle_files
        try:
            graph = load_turtle_files([ttl_file], tmppath)
            if len(graph) < 1:
                print("FAIL: load_turtle_files should have triples")
                all_passed = False
            else:
                print("PASS: load_turtle_files")
        except Exception as e:
            print(f"FAIL: load_turtle_files raised exception: {e}")
            all_passed = False

        # Test extract_external_iris
        external_graph = Graph()
        external_graph.parse(
            data="""
            @prefix ex: <http://example.org/> .
            <did:web:test.example:subject> a ex:Thing .
            ex:other ex:ref <did:web:test.example:ref> .
            """,
            format="turtle",
        )
        iris = extract_external_iris(external_graph)
        if len(iris) != 2:
            print(f"FAIL: Expected 2 external IRIs, got {len(iris)}")
            all_passed = False
        else:
            print("PASS: extract_external_iris")

    if all_passed:
        print("\nAll tests passed!")
    else:
        print("\nSome tests failed!")

    return all_passed


def main():
    """CLI entry point for graph_loader."""
    configure_cli_logging()
    parser = argparse.ArgumentParser(description="Load and inspect RDF graphs")
    parser.add_argument(
        "files",
        nargs="*",
        help="Files to load",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run self-tests",
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Verbose output",
    )
    parser.add_argument(
        "--format",
        "-f",
        default="auto",
        help="RDF format (auto, json-ld, turtle, etc.)",
    )

    args = parser.parse_args()

    if args.test:
        success = _run_tests()
        sys.exit(0 if success else 1)

    if not args.files:
        parser.print_help()
        sys.exit(1)

    # Load and report
    root_dir = Path.cwd()
    total_triples = 0

    for file_path in args.files:
        path = Path(file_path)
        try:
            graph = load_graph(path, format=args.format)
            triple_count = len(graph)
            total_triples += triple_count

            rel_path = normalize_path_for_display(path, root_dir)
            print(f"{rel_path}: {triple_count} triples")

            if args.verbose:
                for s, p, o in list(graph)[:5]:
                    print(f"  {s} {p} {o}")
                if len(graph) > 5:
                    print(f"  ... and {len(graph) - 5} more")

        except Exception as e:
            display_path = str(file_path).replace("\\", "/")
            print(f"Error loading {display_path}: {e}", file=sys.stderr)

    print(f"\nTotal: {total_triples} triples from {len(args.files)} file(s)")


if __name__ == "__main__":
    main()
