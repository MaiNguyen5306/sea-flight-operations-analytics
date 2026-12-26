"""Reconstruct signed national delay distributions without storing flight rows."""
import json
import zipfile
from pathlib import Path
import pandas as pd
from .download_data import RAW, MANIFEST, MONTHS, verify
from .prepare_flights import require


def national():
    manifest = json.loads(MANIFEST.read_text())
    counts, bins = [], []
    for month in MONTHS:
        entry = manifest[month]
        path = RAW / entry['file']
        require(verify(path, month) == entry['sha256'], month)
        with zipfile.ZipFile(path) as archive:
            name, = [n for n in archive.namelist() if n.lower().endswith('.csv')]
            fields = ['FlightDate','Cancelled','DepTime','DepDelay','Diverted']
            for f in pd.read_csv(archive.open(name), usecols=fields, chunksize=75000, encoding='latin1'):
                delay = f.DepDelay.where(f.Cancelled.eq(0) & f.DepTime.notna())
                counts.append(pd.DataFrame(dict(date=f.FlightDate, scheduled=1, cancelled=f.Cancelled,
                    diverted=f.Diverted, observed=delay.notna(), delayed=delay.ge(15),
                    positive_minutes=delay.clip(lower=0))).groupby('date').sum())
                bins.append(delay.value_counts().rename(month))
    return (pd.concat(counts).groupby(level=0).sum().astype(int),
            pd.concat(bins, axis=1).T.groupby(level=0).sum().T.sort_index().astype(int))


def moments(hist):
    n = hist.sum()
    cum = hist.cumsum()
    middle = [hist.index[cum.searchsorted(k)] for k in [(n+1)//2, n//2+1]]
    return (hist.index.to_numpy() @ hist.values / n, sum(middle)/2)


if __name__ == '__main__':
    daily, hist = national()
    daily.to_csv('data/processed/national_days.csv')
    hist.to_csv('data/processed/national_bins.csv')
