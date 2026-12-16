#!/usr/bin/env python3
"""
Smoke tests for package __init__ modules under omb.
"""

import importlib
import importlib.metadata
import pathlib
import re
import tomllib

import pytest

_REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]


def test_tools_package_version():
    tools = importlib.import_module("omb")
    assert isinstance(tools.__version__, str)


def test_version_is_single_sourced_from_pyproject():
    """The version has one source of truth (pyproject.toml); __version__ derives from it.

    ``omb.__version__`` is read from the installed distribution metadata, which the
    build backend fills in from ``pyproject.toml`` — so all three must agree, and the
    old hardcoded ``2.0.0`` must be gone. If installed metadata and pyproject disagree,
    the editable install is stale: reinstall with ``pip install -e . --no-deps``.
    """
    omb = importlib.import_module("omb")
    installed = importlib.metadata.version("ontology-management-base")
    declared = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text("utf-8"))[
        "project"
    ]["version"]

    assert omb.__version__ == installed, (
        "omb.__version__ must derive from installed metadata"
    )
    assert installed == declared, (
        f"installed metadata ({installed}) != pyproject ({declared}); "
        "reinstall with `pip install -e . --no-deps` after bumping the version"
    )
    assert omb.__version__ != "2.0.0", (
        "the old hardcoded 2.0.0 version drift must be gone"
    )


def test_core_exports():
    core = importlib.import_module("omb.core")
    assert "FAST_STORE" in core.__all__
    assert "ReturnCodes" in core.__all__
    assert "ValidationResult" in core.__all__


def test_utils_exports():
    utils = importlib.import_module("omb.utils")
    for name in ("RegistryResolver", "collect_jsonld_files", "load_graph"):
        assert hasattr(utils, name)


def test_validators_package_import():
    importlib.import_module("omb.validators")


def test_authhelper_package_import():
    importlib.import_module("omb.authhelper")


def test_uploaders_package_import():
    importlib.import_module("omb.uploaders")


def test_shacl_package_import():
    importlib.import_module("omb.validators.shacl")


def _check_rdflib_workarounds_retired(pyproject: dict) -> None:
    floor = None
    for req in pyproject["project"]["dependencies"]:
        name, sep, rest = req.partition(">=")
        if sep and name.strip().lower() == "rdflib":
            floor = tuple(int(x) for x in re.findall(r"\d+", rest.split(",", 1)[0]))
            break
    assert floor is not None, "No rdflib>= floor found in pyproject.toml"
    if floor < (8,):
        return

    from omb.utils import graph_loader

    assert not hasattr(graph_loader, "_parse_jsonld_as_written"), (
        "rdflib>=8.0 is required: once that release has RDFLib/rdflib#3671, #3756 and "
        "#3757, drop the blank node map and the literal rebuild from "
        "omb/utils/graph_loader.py:_parse_jsonld_as_written and rename it. Keep its "
        "Dataset parse: a Graph shows only the default graph (#149)."
    )
    overrides = pyproject.get("tool", {}).get("uv", {}).get("override-dependencies", [])
    assert not any(dep.lower().startswith("rdflib") for dep in overrides), (
        "rdflib>=8.0 is on PyPI: remove the rdflib override from "
        "[tool.uv] override-dependencies in pyproject.toml and re-run `uv lock`."
    )


def test_rdflib_workarounds_retired_once_pypi_floor_reaches_8():
    """Fail once pyproject.toml requires rdflib>=8 so temporary bridges are deleted."""
    pyproject = tomllib.loads((_REPO_ROOT / "pyproject.toml").read_text("utf-8"))
    _check_rdflib_workarounds_retired(pyproject)

    with pytest.raises(AssertionError, match="_parse_jsonld_as_written"):
        _check_rdflib_workarounds_retired(
            {"project": {"dependencies": ["rdflib>=8.0.0"]}}
        )
