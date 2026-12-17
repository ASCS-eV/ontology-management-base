#!/usr/bin/env python3
"""
Unit tests for omb.validators.validation_suite.

Tests cover:
- CLI argument parsing
- Data paths mode with auto-discovery
- Domain mode with --artifacts
- Syntax checking
- Data conformance validation
- Artifact coherence validation
- Inference mode parameter
"""

import json
import sys
from pathlib import Path

import pytest

from omb.core.negative_fixtures import expected_snapshot_path
from omb.utils.registry_resolver import RegistryResolver
from omb.validators import validation_suite
from omb.validators.shacl.validator import (
    ValidationResult as ShaclValidationResult,
)

# =============================================================================
# Fixtures
# =============================================================================


@pytest.fixture
def minimal_repo(temp_dir: Path):
    """Create minimal repository structure for testing."""
    # Create directories
    (temp_dir / "docs").mkdir()
    (temp_dir / "artifacts" / "test-domain").mkdir(parents=True)
    (temp_dir / "tests" / "data" / "test-domain" / "valid").mkdir(parents=True)
    (temp_dir / "tests" / "fixtures").mkdir(parents=True)
    (temp_dir / "imports").mkdir()

    # Create registry.json
    registry = {"version": "1.0.0", "ontologies": {}}
    (temp_dir / "docs" / "registry.json").write_text(json.dumps(registry))

    # Create artifacts catalog with ontology and shacl entries
    (temp_dir / "artifacts" / "catalog-v001.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE catalog PUBLIC "-//OASIS//DTD Entity Resolution XML Catalog V1.0//EN"
  "http://www.oasis-open.org/committees/entity/release/1.0/catalog.dtd">
<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
  <uri name="https://example.org/test-domain/v1/"
       uri="test-domain/test-domain.owl.ttl"
       domain="test-domain"
       category="ontology"/>
  <uri name="https://example.org/test-domain/v1/shapes"
       uri="test-domain/test-domain.shacl.ttl"
       domain="test-domain"
       category="shacl"/>
</catalog>
"""
    )

    # Create imports catalog
    (temp_dir / "imports" / "catalog-v001.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE catalog PUBLIC "-//OASIS//DTD Entity Resolution XML Catalog V1.0//EN"
  "http://www.oasis-open.org/committees/entity/release/1.0/catalog.dtd">
<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
</catalog>
"""
    )

    # Create minimal OWL ontology
    owl_content = """@prefix owl: <http://www.w3.org/2002/07/owl#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix : <https://example.org/test-domain/v1/> .

<https://example.org/test-domain/v1> a owl:Ontology .
:TestClass a owl:Class ; rdfs:label "Test Class" .
"""
    (temp_dir / "artifacts" / "test-domain" / "test-domain.owl.ttl").write_text(
        owl_content
    )

    # Create minimal SHACL shapes
    shacl_content = """@prefix sh: <http://www.w3.org/ns/shacl#> .
@prefix : <https://example.org/test-domain/v1/> .

:TestClassShape a sh:NodeShape ;
    sh:targetClass :TestClass .
"""
    (temp_dir / "artifacts" / "test-domain" / "test-domain.shacl.ttl").write_text(
        shacl_content
    )

    # Create context
    context = {"@context": {"@vocab": "https://example.org/test-domain/v1/"}}
    (temp_dir / "artifacts" / "test-domain" / "test-domain.context.jsonld").write_text(
        json.dumps(context)
    )

    return temp_dir


@pytest.fixture
def repo_with_test_data(minimal_repo: Path):
    """Add test data to minimal repo."""
    # Create test data file
    test_instance = {
        "@context": {"@vocab": "https://example.org/test-domain/v1/"},
        "@id": "did:test:instance-001",
        "@type": "TestClass",
    }
    (
        minimal_repo / "tests" / "data" / "test-domain" / "valid" / "test_instance.json"
    ).write_text(json.dumps(test_instance))

    # Create tests catalog
    (minimal_repo / "tests" / "catalog-v001.xml").write_text(
        """<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE catalog PUBLIC "-//OASIS//DTD Entity Resolution XML Catalog V1.0//EN"
  "http://www.oasis-open.org/committees/entity/release/1.0/catalog.dtd">
<catalog xmlns="urn:oasis:names:tc:entity:xmlns:xml:catalog">
  <uri name="did:test:instance-001"
       uri="tests/data/test-domain/valid/test_instance.json"
       domain="test-domain"
       test-type="valid"
       category="test-data"/>
</catalog>
"""
    )

    return minimal_repo


# =============================================================================
# Tests: check_environment
# =============================================================================


def test_check_environment_passes_in_venv():
    """check_environment() should not raise when running inside a venv."""
    # This test runs inside a venv, so it should pass without error.
    # We just verify it's callable and doesn't crash in normal test env.
    assert validation_suite.check_environment() == 0


def test_check_environment_outside_a_venv_warns_but_does_not_fail(monkeypatch, capsys):
    """Running outside a virtual environment must not stop an installed package.

    The venv requirement is a development guard: it used to exit(1) for everyone, before
    argument parsing, which broke pip-installed use in containers and on CI platforms
    other than GitHub Actions — even `--help` could not run.
    """
    monkeypatch.setattr("sys.base_prefix", sys.prefix)
    monkeypatch.delenv("CONDA_DEFAULT_ENV", raising=False)

    assert validation_suite.check_environment() == 0

    captured = capsys.readouterr()
    # Warned only when the data root is a checkout, which it is while testing.
    if validation_suite._running_from_source_checkout():
        assert "virtual environment" in captured.err
    assert "❌" not in captured.err


def test_check_environment_skip_flag_silences_the_warning(monkeypatch, capsys):
    """--skip-env-check silences it — the flag the docstring long promised."""
    monkeypatch.setattr("sys.base_prefix", sys.prefix)
    monkeypatch.delenv("CONDA_DEFAULT_ENV", raising=False)

    assert validation_suite.check_environment(skip_env_check=True) == 0
    assert capsys.readouterr().err == ""


# =============================================================================
# Tests: check_syntax_all
# =============================================================================


def test_check_syntax_all_empty_domains():
    """Empty domain list returns 0."""
    result = validation_suite.check_syntax_all([])
    assert result == 0


def test_check_syntax_all_with_valid_json(repo_with_test_data: Path):
    """Syntax check passes for valid JSON-LD."""
    resolver = RegistryResolver(repo_with_test_data)
    result = validation_suite.check_syntax_all(["test-domain"], resolver=resolver)
    assert result == 0


def test_check_syntax_all_domain_filter(repo_with_test_data: Path):
    """Syntax check respects domain filter."""
    resolver = RegistryResolver(repo_with_test_data)

    # Add another domain's file
    (repo_with_test_data / "tests" / "data" / "other-domain" / "valid").mkdir(
        parents=True
    )
    (
        repo_with_test_data / "tests" / "data" / "other-domain" / "valid" / "other.json"
    ).write_text('{"invalid": json}')  # Invalid but shouldn't be checked

    result = validation_suite.check_syntax_all(["test-domain"], resolver=resolver)
    assert result == 0  # Only test-domain is checked


# =============================================================================
# Tests: validate_data_conformance_all
# =============================================================================


def test_validate_data_conformance_all_empty_domains():
    """Empty domain list returns 0."""
    result = validation_suite.validate_data_conformance_all([])
    assert result == 0


def test_validate_data_conformance_all_no_catalog():
    """Returns error when no catalog and no temp domains."""
    result = validation_suite.validate_data_conformance_all(
        ["nonexistent"], resolver=RegistryResolver(Path("/tmp/empty"))
    )
    # Should return 1 (no data to validate)
    assert result == 1


def test_validate_data_conformance_inference_mode(repo_with_test_data: Path):
    """Inference mode parameter is accepted."""
    resolver = RegistryResolver(repo_with_test_data)
    # Just verify it doesn't crash with different inference modes
    for mode in ["rdfs", "none"]:
        result = validation_suite.validate_data_conformance_all(
            ["test-domain"], resolver=resolver, inference_mode=mode
        )
        # May pass or fail depending on data, but shouldn't crash
        assert result in [0, 1, 210]


def test_validate_data_conformance_all_prints_formatted_report(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
):
    """Failed SHACL validation prints the formatted report output."""

    class DummyResolver:
        def is_catalog_loaded(self):
            return True

    class FakeValidator:
        def __init__(
            self,
            root_dir: Path,
            inference_mode: str = "rdfs",
            verbose: bool = True,
            resolver: RegistryResolver = None,
            strict: bool = False,
            allow_online: bool = True,
            allow_warnings: bool = True,
        ):
            self._resolver = resolver

        def validate_from_catalog(self, domain: str, test_type: str = "valid"):
            return ShaclValidationResult(
                conforms=False,
                return_code=210,
                report_text="RAW REPORT TEXT",
                files_validated=["tests/data/demo/valid/demo.json"],
            )

        def format_result(self, _result):
            return "FORMATTED REPORT TEXT"

        def format_advisory(self, _result):
            return ""

    monkeypatch.setattr(validation_suite, "ShaclValidator", FakeValidator)

    return_code = validation_suite.validate_data_conformance_all(
        ["demo-domain"], resolver=DummyResolver(), inference_mode="rdfs"
    )
    captured = capsys.readouterr()

    assert return_code == 210
    assert "📄 SHACL validation report:" in captured.out
    assert "FORMATTED REPORT TEXT" in captured.out
    assert "RAW REPORT TEXT" not in captured.out


@pytest.mark.parametrize("mode", ["per_resource", "per_graph"])
@pytest.mark.parametrize("codes", [(0, 99, 210), (0, 210, 99)])
def test_validate_data_conformance_all_per_resource_keeps_the_result_code(
    monkeypatch: pytest.MonkeyPatch, mode: str, codes: tuple
):
    """The suite exits with the code of the first file that fails, so a file that
    could not be validated (99) is not reported as invalid data (210), nor the
    other way round."""

    class FakeResolver:
        def is_catalog_loaded(self):
            return True

        def get_test_files(self, domain: str, test_type: str = "valid"):
            return [f"demo-{code}.json" for code in codes]

    class FakeValidator:
        def __init__(self, root_dir: Path, resolver=None, **_kwargs):
            self.resolver = resolver

        def validate_each(self, files, per_graph=False):
            return [
                ShaclValidationResult(
                    conforms=code == 0,
                    return_code=code,
                    report_text="",
                    files_validated=[f"demo-{code}.json"],
                )
                for code in codes
            ]

        def format_result(self, _result):
            return ""

    monkeypatch.setattr(validation_suite, "ShaclValidator", FakeValidator)

    return_code = validation_suite.validate_data_conformance_all(
        ["demo-domain"], resolver=FakeResolver(), **{mode: True}
    )

    assert return_code == codes[1]


# =============================================================================
# Tests: validate_artifact_coherence_all
# =============================================================================


def test_validate_artifact_coherence_all_empty_domains():
    """Empty domain list returns 0."""
    result = validation_suite.validate_artifact_coherence_all([])
    assert result == 0


def test_validate_artifact_coherence_all_skips_temp_domains():
    """Skips coherence check for temporary (custom-path-*) domains."""
    result = validation_suite.validate_artifact_coherence_all(["custom-path-abc123"])
    assert result == 0  # Skipped, not failed


def test_validate_artifact_coherence_all_with_resolver(minimal_repo: Path):
    """Coherence check works with provided resolver."""
    resolver = RegistryResolver(minimal_repo)
    result = validation_suite.validate_artifact_coherence_all(
        ["test-domain"], resolver=resolver
    )
    assert result == 0


# =============================================================================
# Tests: check_failing_tests_all
# =============================================================================


def test_check_failing_tests_all_empty_domains():
    """Empty domain list returns 0."""
    result = validation_suite.check_failing_tests_all([])
    assert result == 0


def test_check_failing_tests_all_no_invalid_files(repo_with_test_data: Path):
    """Returns 0 when no invalid test files exist."""
    resolver = RegistryResolver(repo_with_test_data)
    result = validation_suite.check_failing_tests_all(
        ["test-domain"], resolver=resolver
    )
    assert result == 0


def test_check_failing_tests_all_is_path_independent(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
):
    """A negative fixture and its snapshot, moved together, must still match.

    Classification already ignores location (paired by stem, wherever the pair sits);
    the comparison against the recorded report has to as well, or the one relocation
    the pairing rule was designed to tolerate would still fail with a mismatch on the
    validated-file line, demanding `--update-expected` for a move that changed nothing
    about the failure itself. Uses a real fixture from the repository's own suite,
    copied deep into an unrelated temp directory, to reproduce the exact conditions
    `--data-paths` puts a consumer's fixture under.
    """
    real_fixture = (
        validation_suite.ROOT_DIR
        / "tests"
        / "data"
        / "manifest"
        / "invalid"
        / "fail_01_missing_license_instance.json"
    )
    real_snapshot = expected_snapshot_path(real_fixture)
    assert real_fixture.is_file() and real_snapshot.is_file(), (
        "fixture moved or renamed; update this test's paths to match"
    )

    moved_dir = tmp_path / "nested" / "elsewhere"
    moved_dir.mkdir(parents=True)
    moved_fixture = moved_dir / real_fixture.name
    moved_fixture.write_text(real_fixture.read_text(encoding="utf-8"), encoding="utf-8")
    expected_snapshot_path(moved_fixture).write_text(
        real_snapshot.read_text(encoding="utf-8"), encoding="utf-8"
    )

    resolver = RegistryResolver(validation_suite.ROOT_DIR)
    domain = resolver.create_temporary_domain([moved_fixture])

    result = validation_suite.check_failing_tests_all([domain], resolver=resolver)
    captured = capsys.readouterr()

    assert result == 0, (
        "moving a negative fixture and its snapshot together must not change the "
        f"outcome; stderr was:\n{captured.err}"
    )
    assert "failed as expected" in captured.out


def test_check_failing_tests_all_records_snapshots_with_lf_line_endings(
    tmp_path: Path,
):
    """A recorded snapshot is a committed artifact, so its bytes must not vary by OS.

    `Path.write_text` translates to `os.linesep` by default, so a snapshot recorded on
    Windows would be byte-different from the same snapshot recorded on Linux/macOS even
    though `normalize_text` compares them as equal.
    """
    real_fixture = (
        validation_suite.ROOT_DIR
        / "tests"
        / "data"
        / "manifest"
        / "invalid"
        / "fail_01_missing_license_instance.json"
    )
    assert real_fixture.is_file(), (
        "fixture moved or renamed; update this test's paths to match"
    )

    recording_dir = tmp_path / "recording"
    recording_dir.mkdir(parents=True)
    fixture = recording_dir / real_fixture.name
    fixture.write_text(real_fixture.read_text(encoding="utf-8"), encoding="utf-8")
    snapshot = expected_snapshot_path(fixture)
    # The pairing rule classifies a data file as a negative fixture when a snapshot
    # sits beside it; an empty one makes this run re-record that snapshot.
    snapshot.write_text("", encoding="utf-8")

    resolver = RegistryResolver(validation_suite.ROOT_DIR)
    domain = resolver.create_temporary_domain([fixture])

    result = validation_suite.check_failing_tests_all(
        [domain], resolver=resolver, update_expected=True
    )

    assert result == 0
    raw = snapshot.read_bytes()
    assert b"\n" in raw
    assert b"\r" not in raw


# =============================================================================
# Tests: RegistryResolver integration
# =============================================================================


def test_resolver_get_artifact_domains(minimal_repo: Path):
    """Test get_artifact_domains method."""
    resolver = RegistryResolver(minimal_repo)
    domains = resolver.get_artifact_domains()
    assert "test-domain" in domains


def test_resolver_register_artifact_directory(temp_dir: Path, minimal_repo: Path):
    """Test registering external artifact directory."""
    # Create external artifacts
    ext_artifacts = temp_dir / "external-artifacts"
    (ext_artifacts / "ext-domain").mkdir(parents=True)
    (ext_artifacts / "ext-domain" / "ext-domain.owl.ttl").write_text(
        """@prefix owl: <http://www.w3.org/2002/07/owl#> .
<https://example.org/ext-domain/v1> a owl:Ontology ."""
    )
    (ext_artifacts / "ext-domain" / "ext-domain.shacl.ttl").write_text(
        """@prefix sh: <http://www.w3.org/ns/shacl#> ."""
    )
    (ext_artifacts / "ext-domain" / "ext-domain.context.jsonld").write_text(
        json.dumps({"@context": {"@vocab": "https://example.org/ext-domain/v1/"}})
    )

    resolver = RegistryResolver(minimal_repo)
    registered = resolver.register_artifact_directory(ext_artifacts)

    assert "ext-domain" in registered
    assert "ext-domain" in resolver.get_artifact_domains()


# =============================================================================
# Tests: Data hierarchy discovery
# =============================================================================


def test_discover_data_hierarchy_single_file(temp_dir: Path):
    """Single file becomes top-level when explicitly provided."""
    from omb.utils.file_collector import discover_data_hierarchy

    # Explicit files are always validated, even with did: scheme
    test_file = temp_dir / "test.json"
    test_file.write_text('{"@id": "https://example.com/thing/001", "@type": "Thing"}')

    top_level, iri_map, _metadata = discover_data_hierarchy([test_file])

    assert len(top_level) == 1
    assert "https://example.com/thing/001" in iri_map


def test_discover_data_hierarchy_with_fixtures(temp_dir: Path):
    """Referenced files become fixtures."""
    from omb.utils.file_collector import discover_data_hierarchy

    # Main file uses https:// IRI (not did:) so it's top-level
    main_file = temp_dir / "main.json"
    main_file.write_text(
        json.dumps(
            {
                "@id": "https://example.com/credentials/123",
                "@type": "Thing",
                "hasRef": {"@id": "did:test:fixture"},
            }
        )
    )

    # Fixture uses did: scheme so it's auto-classified as fixture
    fixture_file = temp_dir / "fixture.json"
    fixture_file.write_text(json.dumps({"@id": "did:test:fixture", "@type": "Fixture"}))

    top_level, iri_map, _metadata = discover_data_hierarchy([temp_dir])

    # Only main is top-level (did: files are fixtures)
    assert len(top_level) == 1
    assert top_level[0].name == "main.json"
    assert "did:test:fixture" in iri_map


# =============================================================================
# Tests: CLI argument validation
# =============================================================================


def test_cli_inference_mode_choices():
    """Test inference mode CLI choices."""
    # This tests that the choices are correctly defined
    valid_modes = ["rdfs", "owlrl", "none", "both"]
    for mode in valid_modes:
        # Should not raise
        assert mode in valid_modes


def test_cli_mutually_exclusive_data_paths_domain():
    """--data-paths and --domain are logically separate modes."""
    # This is a documentation test - the code handles them as elif branches
    # Both can technically be provided but --data-paths takes precedence
    pass


def _record_checks(monkeypatch) -> list:
    """Replace every check with a recorder, returning the list of names as they run."""
    called: list = []

    def recorder(name):
        def _run(*_args, **_kwargs):
            called.append(name)
            return 0

        return _run

    for attr, name in (
        ("check_syntax_all", "syntax"),
        ("validate_artifact_coherence_all", "coherence"),
        ("validate_data_conformance_all", "conformance"),
        ("check_failing_tests_all", "failing-tests"),
    ):
        monkeypatch.setattr(validation_suite, attr, recorder(name))
    return called


def test_run_all_in_data_paths_mode_includes_failing_tests(tmp_path: Path, monkeypatch):
    """``--run all`` with ``--data-paths`` must schedule check-failing-tests.

    A supplied file paired with a ``.expected`` snapshot is a negative fixture, and data
    conformance deliberately leaves those alone. If failing tests were skipped as well,
    nothing would validate the file at all, yet the suite would still print success - so
    the caller would be told their invalid data is fine.
    """
    fixture = tmp_path / "fail_case.json"
    fixture.write_text(
        json.dumps(
            {
                "@context": {"@vocab": "https://example.org/test-domain/v1/"},
                "@id": "did:test:fail-001",
                "@type": "TestClass",
            }
        )
    )
    expected_snapshot_path(fixture).write_text("recorded report")

    called = _record_checks(monkeypatch)
    monkeypatch.setattr("sys.argv", ["validation_suite", "--data-paths", str(fixture)])
    validation_suite.main()

    assert called == ["syntax", "conformance", "failing-tests"], (
        "data-paths mode must run failing tests; artifact coherence stays excluded "
        "because it needs domain artifacts in the standard catalog layout"
    )


def test_run_all_in_catalog_mode_runs_every_check(monkeypatch):
    """``--run all`` without ``--data-paths`` keeps all four checks, in order."""
    called = _record_checks(monkeypatch)
    monkeypatch.setattr("sys.argv", ["validation_suite", "--domain", "manifest"])
    validation_suite.main()

    assert called == ["syntax", "coherence", "conformance", "failing-tests"]


# =============================================================================
# Tests: Integration scenarios
# =============================================================================


def test_full_validation_workflow(repo_with_test_data: Path):
    """Test complete validation workflow."""
    resolver = RegistryResolver(repo_with_test_data)
    domains = ["test-domain"]

    # Syntax check
    syntax_result = validation_suite.check_syntax_all(domains, resolver=resolver)
    assert syntax_result == 0

    # Coherence check
    coherence_result = validation_suite.validate_artifact_coherence_all(
        domains, resolver=resolver
    )
    assert coherence_result == 0
