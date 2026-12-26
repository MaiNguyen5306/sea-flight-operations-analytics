"""Read-only Day 2 analysis. All rates in percent."""
import json
from pathlib import Path
import numpy as np
import pandas as pd
import psycopg
from .database import DB
from .validate_data import validate
from .national import moments
from .prepare_flights import require
from .download_data import MANIFEST, RAW, verify

OUT = Path('reports/day2')
COUNTS = ['scheduled','cancelled','diverted','observed','delayed','positive_minutes']
RATES = ['delay_pct','cancel_pct']


def rates(df):
    result = df.copy()
    for col, numerator, denominator in [('delay_pct','delayed','observed'), ('cancel_pct','cancelled','scheduled')]:
        result[col] = 100 * result[numerator] / result[denominator].replace(0, np.nan)
    return result


def query(db, sql):
    cursor = db.execute(sql)
    return pd.DataFrame(cursor.fetchall(), columns=[c.name for c in cursor.description])


def benchmarks(air, nat):
    raw = pd.read_csv('data/processed/national_days.csv', index_col=0)
    pd.testing.assert_frame_equal(raw, nat[COUNTS], check_names=False)
    bins = pd.read_csv('data/processed/national_bins.csv', index_col=0)
    rows = []
    for season, group in [('All', nat), *nat.groupby('period')]:
        hist = bins[group.source_month.unique()].sum(axis=1)
        counts = group[COUNTS].sum()
        require(hist.sum()==counts.observed and hist[hist.index>=15].sum()==counts.delayed,
                'national delay distribution')
        mean, median = moments(hist)
        rows.append(dict(label='National',period=season,days=len(group),**counts.to_dict(),
                         mean_min=mean,median_min=median))
    bench = rates(pd.concat([air.drop(columns=['dim','late_mean_min']),pd.DataFrame(rows)],ignore_index=True))
    for metric in RATES:
        sea = bench[bench.label=='SEA'].set_index('period')[metric]
        bench['sea_minus_'+metric[:-4]+'_pp'] = bench.period.map(sea)-bench[metric]
    return bench


def weather_summary(days):
    rows = []
    masks = {
        'snow': days.snow_state,
        'precip': np.select([days.precip_mm.isna(),days.precip_mm.ge(10),days.precip_mm.gt(0)],
                            ['missing','10+ mm','>0 to <10 mm'],default='zero or trace'),
        'minimum': np.where(days.min_c.le(0),'freezing','above zero'),
        'maximum': np.where(days.max_c.le(5),'at most 5 C','above 5 C')}
    for dim, labels in masks.items():
        for label, g in days.groupby(labels):
            rows.append(dict(dim=dim,label=label,days=len(g),**g[COUNTS].sum().to_dict()))
    return rates(pd.DataFrame(rows))


def matched(days, trace=False, weekday=True):
    controls = days[days.snow_state.isin(['zero','trace'] if trace else ['zero'])]
    records = []
    for date, row in days[days.snow_state=='measurable'].iterrows():
        subset = controls[controls.index.month==date.month]
        if weekday:
            subset = subset[subset.index.day_of_week==date.weekday()]
        require(len(subset)>=5, 'reference size')
        baseline = subset[RATES].median()
        records.append(dict(date=date, references=len(subset),normal_delay=baseline.delay_pct,
                            normal_cancel=baseline.cancel_pct,delay_gap=row.delay_pct-baseline.delay_pct,
                            cancel_gap=row.cancel_pct-baseline.cancel_pct,
                            schedule_gap=row.scheduled-subset.scheduled.median()))
    return pd.DataFrame(records)


def episodes(weather):
    snow = weather[weather.snow_mm.gt(0)]
    for _, g in snow.groupby(snow.index.to_series().diff().dt.days.gt(1).cumsum()):
        if g.snow_mm.sum()>=25:
            yield g.index.min(),g.index.max(),g.snow_mm.sum()


def recovery_length(window, tolerance):
    ok = (window.delay_pct <= window.normal_delay+tolerance) & (window.cancel_pct <= window.normal_cancel+tolerance)
    for i in range(len(ok)-1):
        if ok.iloc[i:i+2].all() and (ok.index[i+1]-ok.index[i]).days==1:
            return i+1
    return None


def recovery(days, weather):
    delta = pd.Timedelta(days=1)
    normal = days[days.snow_state=='zero']
    refs = normal.groupby([normal.index.month,normal.index.day_of_week])[RATES].median()
    d = days.copy()
    d[['normal_delay','normal_cancel']] = refs.loc[list(zip(d.index.month,d.index.day_of_week))].values
    events, phases, timeline = [], [], []
    for start,end,total in episodes(weather):
        during = d.loc[start:end]
        if during.empty:
            continue
        before = d.loc[start-3*delta:start-delta]
        after = d.loc[end+delta:end+14*delta]
        after = after.loc[after.snow_state.eq('measurable').cumsum().eq(0)]
        event = start.date().isoformat()
        times = {f'days_{t}pp':recovery_length(after,t) for t in [1,2,3]}
        events.append(dict(event=event,end=end.date(),snow_mm=total,flight_days=len(during),
                           partial=len(during)!=(end-start).days+1,followup=len(after),
                           status='recovered' if times['days_2pp'] else 'unresolved',**times))
        for phase,g in [('before',before),('during',during),('after',after.iloc[:3])]:
            if len(g):
                phases.append(dict(event=event,phase=phase,days=len(g),**g[COUNTS].sum().to_dict()))
        timeline.append(pd.concat([before,during,after]).assign(event=event))
    return pd.DataFrame(events), rates(pd.DataFrame(phases)), pd.concat(timeline).reset_index()


def save(name, data):
    data.to_csv(OUT/(name+'.csv'),index=False,float_format='%.8f')


def run():
    OUT.mkdir(exist_ok=True,parents=True)
    meta = json.loads(MANIFEST.read_text())['weather']
    require(verify(RAW/meta['file'],'weather')==meta['sha256'],'NOAA hash')
    with psycopg.connect(dbname=DB) as db:
        db.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY')
        validate(db)
        groups = query(db,Path('sql/day2.sql').read_text())
        nat = query(db,'SELECT flight_date::text AS date,source_month,scheduled,cancelled,diverted,observed,delayed,positive_minutes FROM ops.national ORDER BY 1').set_index('date')
        weather = query(db,'SELECT obs_date AS date,snow_state,snow_mm,precip_mm,min_c,max_c FROM ops.weather ORDER BY 1').set_index('date')
        joined = query(db,'SELECT flight_date::text AS date,count(*) AS n FROM ops.sea_weather GROUP BY 1 ORDER BY 1').set_index('date')
    weather.index = pd.to_datetime(weather.index)
    nat['period'] = (pd.to_datetime(nat.index)-pd.DateOffset(months=6)).strftime('%Y').map(lambda y:y+'-'+str(int(y)+1))
    bench = benchmarks(groups[groups.dim=='airport'],nat)
    ops = rates(groups[~groups.dim.isin(['airport','daily'])].copy())
    ops['eligible'] = ops.scheduled.ge(500) & ops.observed.ge(450)
    daily = rates(groups[groups.dim=='daily'].set_index('label').sort_index())
    require(daily.scheduled.equals(joined.n),'daily weather join')
    daily.index = pd.to_datetime(daily.index).rename('date')
    days = daily.join(weather,validate='one_to_one')
    require(len(days)==361 and len(weather)==473 and days[['snow_state','min_c','max_c']].notna().all().all(),'weather calendar')
    wx = weather_summary(days)
    expected = dict(SEA=143579,PDX=54094,DEN=283530,MSP=107139,National=6512123)
    for airport,n in expected.items():
        b = bench[bench.label==airport].set_index('period')
        require(b.loc['All','scheduled']==n and len(b)==5 and
                (b.loc['All',COUNTS]==b.drop('All')[COUNTS].sum()).all(),airport)
    target = bench[(bench.label=='SEA') & (bench.period=='All')].iloc[0][COUNTS]
    for frame in [days,*[g for _,g in ops.groupby('dim')],*[g for _,g in wx.groupby('dim')]]:
        require((frame[COUNTS].sum()==target).all(),'SEA denominators')
    events, phases, timeline = recovery(days,weather)
    require(len(events)==5 and events.flight_days.sum()==11, 'episode coverage')
    for e in events.itertuples():
        series = timeline[timeline.event==e.event]
        post = series[series.date>pd.Timestamp(e.end)]
        require(len(post)==e.followup and not post.snow_mm.gt(0).any(),'censored timeline')
        successes = post[(post.delay_pct<=post.normal_delay+2) &
                         (post.cancel_pct<=post.normal_cancel+2)].date
        pairs = successes[successes.diff()==pd.Timedelta(days=1)]
        require((pairs.empty and pd.isna(e.days_2pp)) or
                (len(pairs)>0 and (pairs.iloc[0]-pd.Timestamp(e.end)).days-1==e.days_2pp),
                'recovery marker')
    for name,frame in dict(benchmarks=bench,operations=ops,daily=days.reset_index(),weather=wx,
                           matched=matched(days),events=events,phases=phases,timeline=timeline).items():
        save(name,frame)
    print('PASS national daily reconciliation, seasons, SEA dimensions and weather coverage')
    print(bench[bench.period=='All'].round(3).to_string(index=False))
    print(events.to_string(index=False))


if __name__=='__main__':
    run()
