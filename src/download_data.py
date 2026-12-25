"""Run from the repository root."""
import hashlib
import json
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

MONTHS = [f'{y + (m != 12)}-{m:02}' for y in range(2022, 2026) for m in (12, 1, 2)]
RAW = Path('data/raw')
MANIFEST = Path('docs/manifest.json')
URLS = {m: 'https://transtats.bts.gov/PREZIP/On_Time_Reporting_Carrier_On_Time_Performance_1987_present_'
        + m.replace('-0', '_').replace('-', '_') + '.zip' for m in MONTHS}
URLS['weather'] = 'https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USW00024233.dly'


def verify(path, key):
    if key == 'weather':
        if not path.read_bytes().startswith(b'USW00024233'):
            raise ValueError(path)
    else:
        with zipfile.ZipFile(path) as z:
            if sum(n.lower().endswith('.csv') for n in z.namelist()) != 1 or z.testzip():
                raise ValueError(path)
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def download():
    RAW.mkdir(parents=True, exist_ok=True)
    records = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    curl = ['curl', '-fsSL', '--retry', '4', '--retry-all-errors', '--max-time', '240']
    sizes = {}
    for key, url in URLS.items():
        path = RAW / url.split('/')[-1]
        if not path.exists():
            headers = subprocess.check_output(curl + ['-I', url], text=True)
            sizes[key] = int(headers.lower().split('content-length:')[-1].split()[0])
    free = shutil.disk_usage(RAW).free
    print('Bytes', sizes, 'Free', free, flush=True)
    if free < sum(sizes.values()) + 2_000_000_000:
        raise OSError('Insufficient space')
    for key, url in URLS.items():
        path = RAW / url.split('/')[-1]
        if not path.exists():
            tmp = path.with_suffix('.part')
            subprocess.run(curl + ['-o', tmp, url], check=True)
            if tmp.stat().st_size != sizes[key]:
                raise ValueError(key)
            digest = verify(tmp, key)
            if key in records and digest != records[key]['sha256']:
                raise ValueError(f'Review revised source {key} before updating manifest')
            tmp.rename(path)
            records[key] = dict(url=url, file=path.name, bytes=path.stat().st_size,
                                sha256=digest, retrieved=datetime.now(timezone.utc).isoformat())
            MANIFEST.write_text(json.dumps(records, indent=2) + '\n')
        if path.stat().st_size != records[key]['bytes'] or verify(path, key) != records[key]['sha256'] or records[key]['url'] != url:
            raise ValueError(path)
        print('PASS', key, flush=True)
    return records


if __name__ == '__main__':
    download()
