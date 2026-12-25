"""Independent physical line count for the BTS monthly extracts."""
import json
import zipfile
from pathlib import Path

import psycopg

with psycopg.connect(dbname='sea_flight_analytics') as db:
    expected = dict(db.execute('SELECT source_month,raw_rows FROM ops.sources').fetchall())

manifest = json.loads(Path('docs/manifest.json').read_text())
for month, record in manifest.items():
    path = Path('data/raw') / record['file']
    if month == 'weather':
        with path.open('rb') as stream:
            count = sum(1 for line in stream)
    else:
        with zipfile.ZipFile(path) as archive:
            name, = [n for n in archive.namelist() if n.lower().endswith('.csv')]
            with archive.open(name) as stream:
                count = sum(1 for line in stream if line.strip()) - 1
    print(month, count)
    if month != 'weather' and count != expected[month]:
        raise ValueError('FAIL source count ' + month)
