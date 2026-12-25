import json
from pathlib import Path
from .database import connect
from .download_data import download, MONTHS, RAW
from .prepare_flights import process, require
from .prepare_weather import observations
from .validate_data import validate


def run():
    records = download()
    weather = list(observations(RAW / records['weather']['file'], MONTHS))
    db, new = connect()
    with db:
        if new:
            db.execute(Path('sql/init.sql').read_text())
            db.commit()
        with db.cursor() as cursor:
            for month in MONTHS:
                meta = records[month]
                existing = db.execute('SELECT sha256 FROM ops.sources WHERE source_month=%s', (month,)).fetchone()
                if existing:
                    require(existing[0] == meta['sha256'], 'changed month')
                    continue
                path = Path('data/processed') / (month + '.csv')
                with path.open('w') as output:
                    rows, counts, daily = process(RAW / meta['file'], month, output)
                db.execute('INSERT INTO ops.sources VALUES (%s,%s,%s,%s,%s)',
                           (month, meta['file'], meta['sha256'], rows, json.dumps(counts)))
                with cursor.copy('COPY ops.flights FROM STDIN (FORMAT csv)') as copy, path.open('rb') as stream:
                    while block := stream.read(1048576):
                        copy.write(block)
                with cursor.copy('COPY ops.national FROM STDIN (FORMAT csv)') as copy:
                    copy.write(daily.to_csv(header=False))
                print(month, rows, counts, flush=True)
            cursor.executemany('INSERT INTO ops.weather VALUES (' + ','.join(['%s']*12) +
                               ') ON CONFLICT DO NOTHING', weather)
            loaded = db.execute('SELECT * FROM ops.weather ORDER BY obs_date').fetchall()
            require(loaded == [(*r[:-1], json.loads(r[-1])) for r in weather], 'weather reconciliation')
            validate(db)


if __name__ == '__main__':
    run()
