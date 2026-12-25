from pathlib import Path
from .download_data import MONTHS
from .prepare_flights import require
import pandas as pd


def validate(db):
    tests = dict(db.execute(Path('sql/validate.sql').read_text()).fetchall())
    dates = [d.date() for m in MONTHS for d in pd.date_range(m+'-01', periods=pd.Period(m).days_in_month)]
    tests['expected months'] = int([r[0] for r in db.execute(
        'SELECT source_month FROM ops.sources ORDER BY 1')] != MONTHS)
    tests['national coverage'] = int([r[0] for r in db.execute(
        'SELECT flight_date FROM ops.national ORDER BY 1')] != dates)
    tests['origin calendars'] = sum(
        days != len(dates) for (days,) in db.execute(
            'SELECT count(distinct flight_date) FROM ops.flights GROUP BY origin'))
    for test, failures in tests.items():
        print('FAIL' if failures else 'PASS', test, failures)
    require(not any(tests.values()), 'database validation')
    duplicates = db.execute("""SELECT count(*) FROM (SELECT 1 FROM ops.flights
        GROUP BY flight_date,carrier_id,flight_number,origin,dest,scheduled_dep HAVING count(*)>1) d""").fetchone()[0]
    missing = db.execute("""SELECT count(*) FROM ops.flights WHERE NOT cancelled
        AND (dep_delay IS NULL OR actual_dep IS NULL)""").fetchone()[0]
    for label, n in [('repeated schedule keys', duplicates), ('incomplete operated departures', missing)]:
        print('WARN' if n else 'PASS', label, n)
    for field in ['snow_mm', 'depth_mm', 'precip_mm', 'min_c', 'max_c', 'avg_c', 'wind_ms', 'fastest_2min_ms']:
        missing = db.execute(f'SELECT count(*)-count({field}) FROM ops.weather').fetchone()[0]
        print('WARN' if missing else 'PASS', field, 'missing days', missing)
