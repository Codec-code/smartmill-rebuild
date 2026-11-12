# ADR-001: Python Version and Environment Strategy

* **Status:** Accepted
* **Date:** 2026-11-12
* **Deciders:** Muduuli Christian James

## Context
The project requires a reproducible environment for scientific computing (numpy, scipy, pandas, pydantic). We tested the `venv_data` environment using Python 3.14.7 and verified that all required dependencies, including dev tools like `pytest` and `ruff`, have compatible wheels and execute successfully.

## Decision
We will pin the project to Python 3.14.7. The environment will be managed via `venv` and `pip-tools` (via `pyproject.toml`). The virtual environment folder will be named `venv_data` and ignored by Git.

## Consequences
* **Easier:** We can use the latest Python features and performance improvements.
* **Harder:** We must ensure that any future dependencies added to the project have pre-built wheels for Python 3.14, as building from source on Windows can be difficult.
* **Out of scope:** We will not support Python 3.10 or 3.12 unless a critical dependency fails to resolve in the future.