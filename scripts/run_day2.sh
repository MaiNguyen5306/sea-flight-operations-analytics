#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export PATH="$PWD/.venv/bin:$PATH"
export MPLCONFIGDIR="${MPLCONFIGDIR:-$PWD/.venv/mpl-cache}"
.venv/bin/python -m src.national
.venv/bin/python -m src.day2
.venv/bin/python -m src.charts
.venv/bin/python -m src.overview
.venv/bin/python -m unittest discover -s tests
for book in notebooks/*.ipynb
do
    .venv/bin/python scripts/execute_notebook.py "$book"
done
