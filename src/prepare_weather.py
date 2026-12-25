import json
from calendar import monthrange
from datetime import date, timedelta

ELEMENTS = dict(SNOW=1, SNWD=1, PRCP=10, TMIN=10, TMAX=10, TAVG=10, AWND=10, WSF2=10)


def season(day):
    year = day.year - (day.month < 7)
    return f'{year}-{year + 1}'


def observations(path, months):
    dates = {date.fromisoformat(m + '-01') + timedelta(days=i)
             for m in months for i in range(-14, monthrange(*map(int, m.split('-')))[1] + 14)}
    rows = {}
    with path.open() as stream:
        for line in stream:
            code = line[17:21]
            if code not in ELEMENTS and not code.startswith('WT'):
                continue
            if len(line.rstrip('\r\n')) != 269 or line[:11] != 'USW00024233':
                raise ValueError('Unexpected GHCN record')
            year, month = int(line[11:15]), int(line[15:17])
            for n in range(monthrange(year, month)[1]):
                day = date(year, month, n + 1)
                if day not in dates:
                    continue
                row = rows.setdefault(day, {})
                if code in row:
                    raise ValueError((day, code))
                cell = line[21+n*8:29+n*8]
                row[code] = (int(cell[:5]), cell[5:])
    if dates != rows.keys():
        raise ValueError('Missing weather dates')
    for day, row in sorted(rows.items()):
        def value(code):
            raw, flags = row.get(code, (-9999, '   '))
            if raw != -9999 and flags[1] == ' ':
                return raw / ELEMENTS.get(code, 1)
        snow = value('SNOW')
        state = ('unavailable' if 'SNOW' not in row else 'missing' if snow is None
                 else 'trace' if row['SNOW'][1][0] == 'T' else 'zero' if snow == 0 else 'measurable')
        yield (day, season(day), *(value(k) for k in ELEMENTS), state, json.dumps(row))
