"""Tests for scripts/check_owl_dl.py, with the reasoner replaced by a stub."""

import importlib.util
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]


@pytest.fixture
def check_owl_dl():
    spec = importlib.util.spec_from_file_location(
        "check_owl_dl", ROOT_DIR / "scripts" / "check_owl_dl.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class _Resolver:
    def get_ontology_path(self, domain):
        return f"{domain}.owl.ttl"

    def to_absolute(self, path):
        return ROOT_DIR / path

    def get_test_files(self, domain, test_type=None):
        return [ROOT_DIR / "valid.json"]


def _check(module, monkeypatch, consistent, violations, allowed):
    monkeypatch.setattr(
        module,
        "reason",
        lambda binary, files, contexts: {
            "consistent": consistent,
            "owl2_dl": {"violation_count": violations},
        },
    )
    return module.check_domain("oo", _Resolver(), {}, "manifest", allowed)


@pytest.mark.parametrize("violations", [0, 11])
def test_check_domain_at_or_below_baseline_passes(
    check_owl_dl, monkeypatch, violations
):
    result = _check(check_owl_dl, monkeypatch, True, violations, 11)
    assert result["errors"] == []


def test_check_domain_above_baseline_fails(check_owl_dl, monkeypatch):
    result = _check(check_owl_dl, monkeypatch, True, 12, 11)
    assert result["errors"] == ["manifest: 12 OWL 2 DL violations, baseline 11"]


def test_check_domain_without_baseline_fails(check_owl_dl, monkeypatch):
    result = _check(check_owl_dl, monkeypatch, True, 0, None)
    assert len(result["errors"]) == 1


def test_check_domain_inconsistent_fixture_fails(check_owl_dl, monkeypatch):
    result = _check(check_owl_dl, monkeypatch, False, 0, 0)
    assert result["errors"] == ["manifest: inconsistent with valid.json"]


def test_check_domain_undecided_fixture_is_reported_not_failed(
    check_owl_dl, monkeypatch
):
    result = _check(check_owl_dl, monkeypatch, None, 0, 0)
    assert result["errors"] == []
    assert result["undecided"] == 1


def test_run_failing_binary_raises(check_owl_dl, tmp_path):
    import sys

    with pytest.raises(RuntimeError, match="exited with"):
        check_owl_dl._run(sys.executable, tmp_path, "no-such-command")
