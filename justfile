# Ontology Management Base — task runner.
#
# One command runner (replaces the old Makefile). Recipes run through `uv`, which
# creates/syncs an isolated `.venv` from pyproject.toml and fetches a compatible
# Python (>=3.12) on demand — no manual venv creation or activation needed.
#
# Quick start:
#   just setup      # create the dev environment + install pre-commit hooks
#   just --list     # see every recipe
#
# Requires `uv` (https://docs.astral.sh/uv/) and `just` (https://just.systems) on PATH.

# Run a command inside the project's dev environment. `--frozen` uses the
# committed uv.lock as-is (no re-resolution — the dev dependency group pins
# linkml from a git branch, which uv would otherwise re-check on every call),
# syncing `.venv` from the lock; `--group dev` selects the PEP 735 dev
# dependency group from the locked graph.
run := "uv run --frozen --group dev"

export PYTHONUTF8 := "1"
export PYTHONIOENCODING := "utf-8"

# LinkML domains that `just generate` builds, in import order: a domain after the
# domains it imports (space-separated; add new domains here). Their artifacts/
# directories are generated, never hand-edited.
LINKML_DOMAINS := "openlabel manifest georeference envited-x ositrace simulation-asset"

# Gaia-X artifact update script (see `just generate-gx`).
GX_UPDATE_SCRIPT := "artifacts/gx/update-from-submodule.sh"

# Default: list all recipes.
default:
    @just --list

# ===== Setup / install =====

# Create the dev environment (.venv + dev deps) and install pre-commit git hooks.
setup:
    uv sync --group dev
    {{run}} pre-commit install
    @echo "[OK] Dev environment ready. Run recipes with: just <recipe>"

# Install the package with runtime dependencies only.
install:
    uv sync --no-default-groups

# Install the package with dev dependencies.
install-dev:
    uv sync --group dev

# ===== Lint / format =====

# Run all pre-commit checks across the whole repo (the CI 'Standards & Syntax' gate).
lint:
    {{run}} pre-commit run --all-files

# Auto-format Python with ruff (check --fix, then format).
format:
    {{run}} ruff check --fix omb/
    {{run}} ruff format omb/

# ===== Generate artifacts (OWL / SHACL / JSON-LD context) =====

# Generate artifacts for every OMB LinkML domain (see `generate-domain`).
generate:
    #!/usr/bin/env bash
    set -euo pipefail
    for domain in {{LINKML_DOMAINS}}; do
        echo "  Processing $domain..."
        "{{just_executable()}}" --justfile "{{justfile()}}" generate-domain "$domain"
    done
    echo "[OK] Artifacts generated"

# The output MUST stay byte-identical to the committed artifacts/ (CI fails on any
# diff). Only the LinkML generators run, in scripts/build_linkml_domain.sh, with the
# per-domain flags of linkml/<domain>/gen-flags.env (and shacl.genopts /
# jsonschema.genopts when present); the script fails if gen-shacl skips a constraint,
# and it forwards the generators' warnings. Change the flags only alongside a reviewed
# artifact re-record.
# Generate artifacts for a single domain, e.g. `just generate-domain openlabel`.
generate-domain domain:
    {{run}} bash scripts/build_linkml_domain.sh "{{domain}}" "artifacts/{{domain}}"

# Build a LinkML domain into a scratch directory, leaving artifacts/ untouched.
build-linkml domain outdir:
    {{run}} bash scripts/build_linkml_domain.sh "{{domain}}" "{{outdir}}"

# Covers the ontology header, vocabulary, JSON-LD context, SHACL verdicts and
# mutation probes derived from the committed shapes. Declared deviations live in
# linkml/<domain>/equivalence-exceptions.yaml; anything else fails the run.
# Check a candidate artifact set against the committed one for equivalence.
compare-linkml domain outdir:
    {{run}} python scripts/compare_artifacts.py --domain {{domain}} --candidate {{outdir}}

# Build a LinkML domain and immediately check it for equivalence.
verify-linkml domain:
    #!/usr/bin/env bash
    set -euo pipefail
    out="$(mktemp -d)"
    trap 'rm -rf "${out}"' EXIT
    {{run}} bash scripts/build_linkml_domain.sh "{{domain}}" "${out}/{{domain}}"
    {{run}} python scripts/compare_artifacts.py --domain {{domain}} --candidate "${out}/{{domain}}"

# Rebuild and sync Gaia-X artifacts from the service-characteristics submodule.
# Optional ref, e.g. `just generate-gx 25.12`.
generate-gx gx_ref="":
    #!/usr/bin/env bash
    set -euo pipefail
    if [ ! -d "submodules/service-characteristics" ]; then
        echo "[ERR] Gaia-X submodule not found at submodules/service-characteristics" >&2
        echo "      Run: git submodule update --init --recursive" >&2
        exit 1
    fi
    {{run}} bash "{{GX_UPDATE_SCRIPT}}" {{gx_ref}}
    echo "[OK] Gaia-X artifacts refreshed"

# ===== Validation suite =====

# Full validation suite: syntax + artifact-coherence + data-conformance + failing.
test: test-syntax test-artifact-coherence test-data-conformance test-failing
    @echo "[OK] Validation test suite complete"

# check-syntax only.
test-syntax:
    {{run}} python -m omb.validators.validation_suite --run check-syntax

# check-artifact-coherence only.
test-artifact-coherence:
    {{run}} python -m omb.validators.validation_suite --run check-artifact-coherence

# check-data-conformance (SHACL) only.
test-data-conformance:
    {{run}} python -m omb.validators.validation_suite --run check-data-conformance

# check-failing-tests (negative snapshots) only.
test-failing:
    {{run}} python -m omb.validators.validation_suite --run check-failing-tests

# Run the pytest unit and integration suite. Installs the optional "publish" extra so
# the uploader/authhelper tests are exercised instead of skipped for a missing keycloak.
test-unit:
    uv run --frozen --group dev --extra publish python -m pytest tests/ -q

# Consumer behavior, also exercised in the development container and installed distributions.
test-contract:
    {{run}} python -m pytest tests/contract -q

# Check every sh:in that models an ASAM enumeration against its pinned source.
# Requires the ASAM standards submodules:
#   git submodule update --init --recursive submodules/asam-openx-standards
validate-enums:
    {{run}} python -m pytest tests/unit/artifacts -q

# Run the pytest unit suite with coverage (HTML + terminal report).
test-cov:
    {{run}} python -m pytest tests/ --cov=omb --cov-report=html --cov-report=term

# Full validation suite for a single domain, e.g. `just test-domain hdmap`.
test-domain domain:
    {{run}} python -m omb.validators.validation_suite --run all --domain "{{domain}}"

# Run the validation suite with arbitrary passthrough args (used by CI). Example:
#   just validate --run check-data-conformance --domain hdmap
validate *args:
    {{run}} python -m omb.validators.validation_suite {{args}}

# Validate a single data file or directory against the catalog, e.g.
#   just validate-file path/to/instance.json
# The file's parent dir is scanned for fixtures. Pass extra flags after the
# path (e.g. --offline, --per-resource, --strict). First-class bare-data
# (--type) support is a later workstream (W5).
validate-file path *extra:
    {{run}} python -m omb.validators.validation_suite --data-paths "{{path}}" {{extra}}

# ===== Documentation =====

# Generate PROPERTIES.md / docs assets.
docs-generate:
    {{run}} python -m omb.utils.properties_updater

# Serve the MkDocs site locally with live reload.
docs-serve:
    {{run}} python -m mkdocs serve

# Build the static MkDocs site.
docs-build:
    {{run}} python -m mkdocs build

# ===== Registry =====

# Update the ontology registry/catalog. Tag defaults to the version in pyproject.toml;
# override with `just registry-update v1.2.3`.
registry-update tag="":
    #!/usr/bin/env bash
    set -euo pipefail
    tag="{{tag}}"
    if [ -z "$tag" ]; then
        tag="v$(sed -n 's/^version = "\(.*\)"/\1/p' pyproject.toml)"
    fi
    echo "[INFO] Updating ontology registry (tag: $tag)..."
    {{run}} python -m omb.utils.registry_updater --release-tag "$tag"
    echo "[OK] Registry update complete"

# ===== Derived ASAM vocabularies =====

# Re-derive imports/opendrive, imports/openlabel and imports/openscenario from the standards submodule.
asam-imports:
    {{run}} python -m omb.utils.asam_imports
    @echo "[INFO] Run 'just registry-update' to register any new files"

# Verify the derived ASAM vocabularies still match the submodule byte-for-byte.
asam-imports-check:
    {{run}} python -m omb.utils.asam_imports --check

# Integration tests for the derived ASAM vocabularies (drift, catalog wiring, coherence).
test-asam-imports:
    {{run}} python -m pytest tests/integration/test_asam_imports.py -q

# Verify that an asam-openx-standards tag points at the commit the submodule is pinned to.
asam-pin-check:
    #!/usr/bin/env bash
    set -euo pipefail
    path=submodules/asam-openx-standards
    pin=$(git rev-parse ":$path")
    url=$(git config -f .gitmodules "submodule.$path.url")
    tags=$(git ls-remote --tags "$url" | awk -v pin="$pin" '$1 == pin { sub(/^refs\/tags\//, "", $2); sub(/\^.*/, "", $2); print $2 }' | paste -sd ' ' -)
    if [ -z "$tags" ]; then
        echo "[ERROR] $path is pinned at $pin, and no tag in $url points at that commit. Pin a dated tag, as imports/README.md describes." >&2
        exit 1
    fi
    echo "[OK] $path is pinned at $pin, tagged $tags"

# Regenerate linkml/openlabel/REFINEMENT_PROOF.md. Its property-based corpus
# depends on the Python and Hypothesis versions, so it is generated with the Python
# CI checks it with (Pinned Standards Drift), in an isolated environment that leaves
# .venv alone.
refinement-proof:
    UV_PYTHON=3.12 uv run --isolated --frozen --group dev python scripts/schema_refinement_prover.py --spec linkml/openlabel/proof_spec.yaml --out linkml/openlabel/REFINEMENT_PROOF.md

# Conformance tests for the OpenLABEL structural schema against the pinned ASAM
# OpenLABEL v1.0.0 JSON Schema and tagging ontology. Skips without the submodule, so
# CI runs this in the job that already pays for the checkout and sets
# OMB_REQUIRE_PINNED_SOURCES=1 to turn those skips into failures.
test-asam-openlabel:
    {{run}} python -m pytest tests/unit/test_openlabel_schema.py tests/unit/test_schema_refinement.py -q

# ===== Cleaning =====

# Remove build artifacts and caches.
clean:
    #!/usr/bin/env bash
    set -euo pipefail
    rm -rf build/ dist/ *.egg-info/ .pytest_cache/ .mypy_cache/
    find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
    find . -type f -name "*.pyc" -delete
    echo "[OK] Cleaned"

# Remove local cache files.
clean-cache:
    rm -f .ontology_iri_cache.json .repo_registry_cache.json
    @echo "[OK] Cache cleared"
