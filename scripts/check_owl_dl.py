#!/usr/bin/env python3
"""
Check the artifact ontologies against OWL 2 DL, and with their valid fixtures.

Two checks per domain, both answered by Open Ontologies
(https://github.com/fabio-rovai/open-ontologies), a single binary without Java:

1. Profile. The ontology on its own, without its imports, may not have more
   OWL 2 DL violations than ``config/owl-dl-baseline.json`` records.
2. Consistency. The ontology together with each valid fixture of the domain
   may not be inconsistent. A run that cannot decide is reported, not failed.

Imports are not loaded, so a violation in an imported ontology (gx) is not
counted again for each importer, and an inconsistency that needs an axiom of an
imported ontology is not found.

A violation is one undeclared term or one misused construct. ROBOT counts each
axiom that uses the term, so its numbers are higher.

Usage:
    python scripts/check_owl_dl.py [--domain manifest hdmap] [--update-baseline]

The binary is ``open-ontologies`` on PATH, or the path in ``OPEN_ONTOLOGIES``.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any, Dict, List, Optional

from omb.core.logging import configure_cli_logging, get_logger
from omb.core.result import ReturnCodes
from omb.utils.context_resolver import build_context_url_map
from omb.utils.graph_loader import load_jsonld_files
from omb.utils.print_formatter import normalize_path_for_display
from omb.utils.registry_resolver import RegistryResolver

logger = get_logger(__name__)

ROOT_DIR = Path(__file__).parent.parent.resolve()
BASELINE_PATH = ROOT_DIR / "config" / "owl-dl-baseline.json"
RUN_TIMEOUT_SECONDS = 300


def _run(binary: str, data_dir: Path, *args: str) -> str:
    """Run one Open Ontologies command on the store in ``data_dir``."""
    result = subprocess.run(
        [binary, *args, "--no-connect", "--data-dir", str(data_dir)],
        capture_output=True,
        encoding="utf-8",
        env={**os.environ, "OPEN_ONTOLOGIES_STORAGE_MODE": "persistent"},
        timeout=RUN_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"open-ontologies {args[0]} exited with {result.returncode}: "
            f"{(result.stderr or result.stdout).strip()}"
        )
    return result.stdout


def reason(binary: str, files: List[Path], contexts: Dict[str, Path]) -> Dict[str, Any]:
    """Load ``files`` into an empty store and return the OWL 2 DL report.

    ``contexts`` maps the JSON-LD context URLs to the local files.
    """
    with tempfile.TemporaryDirectory() as tmp:
        data_dir = Path(tmp) / "store"
        for index, file in enumerate(files):
            if file.suffix in (".json", ".jsonld"):
                turtle = Path(tmp) / f"fixture-{index}.ttl"
                graph, _ = load_jsonld_files([file], ROOT_DIR, contexts)
                graph.serialize(turtle, format="turtle")
                file = turtle
            _run(binary, data_dir, "load", str(file))
        report = json.loads(_run(binary, data_dir, "reason", "--profile", "owl-dl"))
    # An answer without these keys is no answer, so a KeyError is wanted here.
    report["consistent"], report["owl2_dl"]["violation_count"]
    return report


def check_domain(
    binary: str,
    resolver: RegistryResolver,
    contexts: Dict[str, Path],
    domain: str,
    allowed: Optional[int],
) -> Dict[str, Any]:
    """Check one domain; ``errors`` in the result is empty when it passes."""
    ontology = resolver.to_absolute(resolver.get_ontology_path(domain))
    count = reason(binary, [ontology], contexts)["owl2_dl"]["violation_count"]
    errors: List[str] = []
    if allowed is None:
        errors.append(f"{domain}: no baseline recorded ({count} violations)")
    elif count > allowed:
        errors.append(f"{domain}: {count} OWL 2 DL violations, baseline {allowed}")
    elif count < allowed:
        logger.info(
            "%s: %d violations, baseline %d can be lowered", domain, count, allowed
        )

    fixtures = resolver.get_test_files(domain, test_type="valid")
    undecided = 0
    for fixture in fixtures:
        verdict = reason(binary, [ontology, fixture], contexts)["consistent"]
        if verdict is False:
            errors.append(
                f"{domain}: inconsistent with {normalize_path_for_display(fixture, ROOT_DIR)}"
            )
        elif verdict is None:
            undecided += 1
    return {
        "violations": count,
        "fixtures": len(fixtures),
        "undecided": undecided,
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.strip().splitlines()[0])
    parser.add_argument("--domain", nargs="*", help="domains to check (default: all)")
    parser.add_argument("--update-baseline", action="store_true")
    args = parser.parse_args()
    configure_cli_logging()

    binary = os.environ.get("OPEN_ONTOLOGIES", "open-ontologies")
    resolver = RegistryResolver(ROOT_DIR)
    known = [
        d for d in resolver.get_artifact_domains() if resolver.get_ontology_path(d)
    ]
    domains = args.domain or known
    unknown = sorted(set(domains) - set(known))
    if unknown:
        parser.error(f"no ontology in the catalog for: {', '.join(unknown)}")

    baseline: Dict[str, int] = {}
    if BASELINE_PATH.exists():
        baseline = json.loads(BASELINE_PATH.read_text(encoding="utf-8"))

    errors: List[str] = []
    contexts = build_context_url_map(resolver, ROOT_DIR)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(
            pool.map(
                lambda d: check_domain(binary, resolver, contexts, d, baseline.get(d)),
                domains,
            )
        )
    for domain, result in zip(domains, results):
        if args.update_baseline:
            baseline[domain] = result["violations"]
            result["errors"] = [e for e in result["errors"] if "inconsistent" in e]
        errors += result["errors"]
        print(
            f"{'FAIL' if result['errors'] else 'ok':4} {domain}: "
            f"{result['violations']} violations, {result['fixtures']} valid fixtures"
            f" ({result['undecided']} undecided)"
        )

    if args.update_baseline:
        BASELINE_PATH.write_text(
            json.dumps(dict(sorted(baseline.items())), indent=2) + "\n",
            encoding="utf-8",
        )
    for error in errors:
        print(f"ERROR {error}", file=sys.stderr)
    return ReturnCodes.GENERAL_ERROR if errors else ReturnCodes.SUCCESS


if __name__ == "__main__":
    sys.exit(main())
