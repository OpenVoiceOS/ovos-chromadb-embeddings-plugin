# AGENTS.md

This repository is an `EmbeddingsDB` plugin for OpenVoiceOS that stores vectors in ChromaDB.
The package name is `ovos-chromadb-embeddings-plugin`.

## Map

| Path | Holds |
| :--- | :--- |
| `ovos_chromadb_embeddings/__init__.py` | the plugin: the class `ChromaEmbeddingsDB` |
| `ovos_chromadb_embeddings/version.py` | the version block that the release workflows edit |
| `pyproject.toml` | dependencies and the `opm.embeddings` entry point |
| `test/` | unit tests and end-to-end tests, with a local store in a temporary directory |
| `examples/` | runnable scripts. `remote_server.py` needs a ChromaDB server. |
| `docs/` | user pages. `docs/index.md` gives the order. |
| `docs/check_examples.py` | compares the pages with the source |

## Commands

Set up:

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]'
```

Tests (`.github/workflows/build-tests.yml` and `coverage.yml`):

```bash
.venv/bin/python -m pytest test
```

Lint (`.github/workflows/lint.yml`, which runs `ruff check`):

```bash
ruff check .
```

Docs check (no workflow runs it):

```bash
python3 docs/check_examples.py
```

## Rules

- The tests are in `test/`, the path that `build-tests.yml` and `coverage.yml` give to pytest.
- `opm-check.yml` builds the package and checks the plugin entry point. Keep the entry point in `pyproject.toml`.
- `repo-health.yml` and `release-preview.yml` read `ovos_chromadb_embeddings/version.py`. Keep the `START_VERSION_BLOCK` and `END_VERSION_BLOCK` lines.
- Do not edit `version.py` by hand. `release_workflow.yml` changes it when a pull request merges into `dev`.
- `license_check.yml` and `pip_audit.yml` check the dependencies on each pull request to `dev`.
- Keep `httpx<1.0` in the dependencies. The ChromaDB HTTP client uses `httpx.Limits`.
- When you change a config key, a method signature or the entry point, change the pages and run the docs check.
