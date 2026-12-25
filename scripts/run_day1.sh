#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
.venv/bin/python -m src.load_database
.venv/bin/python scripts/audit_sources.py
.venv/bin/python scripts/execute_notebook.py
