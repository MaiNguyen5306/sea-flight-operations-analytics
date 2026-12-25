import zipfile
from collections import Counter
import pandas as pd

AIRPORTS = ['SEA', 'PDX', 'DEN', 'MSP']
FIELDS = """FlightDate Reporting_Airline DOT_ID_Reporting_Airline Flight_Number_Reporting_Airline
Origin OriginAirportID Dest DestAirportID CRSDepTime CRSArrTime DepTime ArrTime DepDelay ArrDelay
Cancelled Diverted CancellationCode CarrierDelay WeatherDelay NASDelay SecurityDelay LateAircraftDelay
TaxiOut CRSElapsedTime ActualElapsedTime Distance DepDel15""".split()
COLUMNS = """flight_date carrier carrier_id flight_number origin origin_id dest dest_id
scheduled_dep scheduled_arr actual_dep actual_arr dep_delay arr_delay cancelled diverted cancellation_code
carrier_delay weather_delay nas_delay security_delay late_aircraft_delay taxi_out scheduled_elapsed
actual_elapsed distance dep_del15""".split()


def require(condition, label):
    if not condition:
        raise ValueError('FAIL ' + label)


def process(path, month, output):
    totals, counts = [], Counter()
    rows = 0
    year = int(month[:4]) - (month[-2:] != '12')
    archive = zipfile.ZipFile(path)
    csv = next(n for n in archive.namelist() if n.lower().endswith(".csv"))
    for raw in pd.read_csv(archive.open(csv), usecols=FIELDS, chunksize=75000, encoding='latin1',
                           keep_default_na=False, na_values=[''], dtype={'Reporting_Airline': 'str', 'CancellationCode': 'str'}):
        f = raw[FIELDS].rename(columns=dict(zip(FIELDS, COLUMNS)))
        f.flight_date = pd.to_datetime(f.flight_date)
        require(f.flight_date.dt.to_period('M').eq(month).all(), month)
        for name in ['origin', 'dest', 'carrier']:
            pattern = '[A-Z0-9]{2,3}(_[0-9]+)?' if name == 'carrier' else '[A-Z]{3}'
            require(f[name].str.fullmatch(pattern, na=False).all(), name)
        for name in ['carrier_id', 'origin_id', 'dest_id', 'flight_number']:
            require((f[name] > 0).all(), name)
        for name in ['cancelled', 'diverted']:
            require(f[name].isin([0, 1]).all(), name)
            f[name] = f[name].astype(bool)
        require(not (f.cancelled & f.diverted).any(), 'status overlap')
        for name in ['scheduled_dep', 'scheduled_arr', 'actual_dep', 'actual_arr']:
            t = f[name].astype('Int64')
            require(((t.between(0, 2359) & (t % 100 < 60)) | t.eq(2400)).all(), name)
            f[name] = t
        require(f.scheduled_dep.notna().all(), 'schedule')
        valid = ~f.cancelled & f.dep_delay.notna() & f.actual_dep.notna()
        delayed = valid & f.dep_delay.ge(15)
        require(f.loc[valid, 'dep_del15'].eq(delayed[valid]).all(), 'DepDel15')
        totals.append(pd.DataFrame(dict(flight_date=f.flight_date, scheduled=1,
            cancelled=f.cancelled, diverted=f.diverted, observed=valid, delayed=delayed,
            positive_minutes=f.dep_delay.where(valid, 0).clip(lower=0))).groupby('flight_date').sum())
        selected = f[f.origin.isin(AIRPORTS)].drop(columns='dep_del15')
        counts.update(selected.origin)
        selected.insert(0, 'source_month', month)
        selected.insert(1, 'source_row', selected.index + 1)
        selected.insert(3, 'season', f'{year}-{year+1}')
        selected['dep_hour'] = selected.scheduled_dep // 100 % 24
        selected.to_csv(output, index=False, header=False)
        rows += len(f)
    archive.close()
    daily = pd.concat(totals).groupby(level=0).sum().astype('int64')
    require(daily.index.equals(pd.date_range(month+'-01', periods=pd.Period(month).days_in_month)),
            'national calendar')
    require(daily.scheduled.sum() == rows and set(counts) == set(AIRPORTS), 'population')
    daily.insert(0, 'source_month', month)
    return rows, counts, daily
