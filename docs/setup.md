# Reproduce Day 1

Run from the repository root on macOS with Python 3.14, curl and a running PostgreSQL 17 server. Use a local role with permission to create a database. Standard libpq settings apply. Keep credentials outside Git.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --dry-run --only-binary=:all: -r requirements.txt
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
.venv/bin/python -m pip check
.venv/bin/python -m unittest discover -s tests
sh scripts/run_day1.sh
```

The workflow checks disk space, downloads uncached files, validates archives and hashes, transforms flights in 75,000-row chunks, prepares station days, loads PostgreSQL and runs validation before committing data. It then counts physical source records independently and executes the notebook. A failed post-load audit leaves the transaction committed for inspection.

For separate steps use the following commands.

```sh
.venv/bin/python -m src.download_data
.venv/bin/python -m src.load_database
psql -X -v ON_ERROR_STOP=1 -d sea_flight_analytics -f sql/validate.sql
.venv/bin/python scripts/audit_sources.py
PATH="$PWD/.venv/bin:$PATH" .venv/bin/python scripts/execute_notebook.py
```

The loader checks pg_database and runs sql/init.sql only on creation. Existing databases without ops.sources are refused. Matching month hashes skip inserts and CSV regeneration. Weather conflicts retain the existing rows and the loader checks every value against the source. Processing changes require a separately reviewed migration. Avoid concurrent runs.

Extend MONTHS in src/download_data.py for future winter months in chronological order. Check weather coverage before adding new months. The NOAA history file grows over time. If a fresh download differs from the pinned snapshot, preserve the previous file and manifest, inspect the new .part file and compare overlapping observations. After review, remove only the affected key from the working manifest and move any cached original to an archive outside the project before rerunning. Changed BTS months already loaded require explicit reconciliation. Never overwrite a prior snapshot.

## Day 2

After the Day 1 load, run `sh scripts/run_day2.sh`. See [methods and output definitions](day2_methodology.md) for the full procedure.
