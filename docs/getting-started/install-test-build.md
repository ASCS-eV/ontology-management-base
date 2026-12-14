# Install, Test, Build

This page covers the full setup flow for users and contributors.

## Requirements

- **Python ≥ 3.12** (required — older versions will fail with syntax errors)
- **Git**
- **uv** ([installation guide](https://docs.astral.sh/uv/getting-started/installation/))
- **just** ([installation packages](https://just.systems/man/en/packages.html))

To avoid installing any of these, [run the toolchain in a container](container.md) instead.

## Install

```bash
git clone https://github.com/ASCS-eV/ontology-management-base.git
cd ontology-management-base

git submodule update --init --recursive

# One-command setup (creates .venv, installs dev deps, installs pre-commit hooks)
just setup
```

No activation is required for `just` recipes; they run through `uv run`. Activate the environment only for direct Python or pip commands:

```bash
# Linux / macOS / Git Bash
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1

# Windows CMD
.venv\Scripts\activate.bat
```

## VS Code: Auto-activate virtual environment

Install the Python extension, then select the interpreter for this workspace so terminals auto-activate it.

1. Command Palette → "Python: Select Interpreter" → choose `.venv`.
2. Ensure these settings are enabled:

```json
{
  "python.terminal.activateEnvironment": true,
  "python.venvFolders": [".venv", "venv", "env"]
}
```

## Test

Run the full validation suite:

```bash
just test
```

Run a single domain:

```bash
just test-domain hdmap
```

## Build Documentation

Build the site:

```bash
just docs-build
```

To preview locally (auto-generates docs assets via `hooks/copy_artifacts.py`; see [Contribute](contribute.md#documentation)):

```bash
DOCS_SITE_URL=http://127.0.0.1:8000/ontology-management-base just docs-serve
```

## Common Troubleshooting

- If `pyshacl` is missing, reinstall runtime dependencies with `just install` (or `just setup` for full dev tools).
- If catalogs are missing, run the registry updater:

```bash
just registry-update
```
