"""Render the README overview independently of the six detail figures."""
from .charts import NAVY, TEAL, GOLD, GRAY, read, plt
from matplotlib.patches import Rectangle
import numpy as np
import pandas as pd


def generate():
    daily = read('daily')
    sea = read('benchmarks').query("label == 'SEA' and period == 'All'").iloc[0]
    snow = read('weather').query("dim == 'snow' and label == 'measurable'").iloc[0]
    dates = pd.to_datetime(daily.date)
    snowy = daily.snow_state.eq('measurable')
    fields = ['scheduled', 'observed', 'delayed', 'cancelled']
    for row, subset in [(sea, daily), (snow, daily[snowy])]:
        np.testing.assert_equal(subset.date.nunique(), row.days)
        np.testing.assert_array_equal(subset[fields].sum().values, row[fields].values)
    total, observed, late, canceled = daily[fields].sum()
    counts = np.array([observed - late, late, canceled])
    if (counts < 0).any() or counts.sum() != total:
        raise ValueError('Three departure outcomes must cover every scheduled record')
    shares = counts / total
    coverage = (f'December–February only    •    {dates.min():%Y}–{dates.min().year+1:<4}'
                f' through {dates.max().year-1}–{dates.max():%Y}')
    fig = plt.figure(figsize=(12, 6.1), facecolor='white')

    def label(x, y, text, size=11, color=NAVY, bold=False, align='left'):
        fig.text(x, y, text, fontsize=size, color=color, ha=align, va='center',
                 weight='bold' if bold else 'normal')

    def block(x, y, width, height, color):
        fig.add_artist(Rectangle((x, y), width, height, transform=fig.transFigure,
                                 facecolor=color, edgecolor='none', zorder=0))

    label(.05, .929, 'SEA    /    WINTER OPERATIONS', 10, TEAL, True)
    label(.95, .929, coverage, 10, GRAY, align='right')
    label(.05, .84, 'Winter departures at Sea-Tac', 22, bold=True)
    cards = [
        ('Scheduled departures', f'{total:,}', f'{len(daily)} flight dates'),
        ('Delayed 15+ minutes', f'{sea.delay_pct:.2f}%', f'{late:,} of {observed:,} observed'),
        ('Canceled overall', f'{sea.cancel_pct:.2f}%', f'{canceled:,} of {total:,} scheduled'),
        ('Snow-day cancellations', f'{snow.cancel_pct:.2f}%', f'{snow.cancelled:,} of {snow.scheduled:,} scheduled'),
    ]
    for i, (title, value, detail) in enumerate(cards):
        x = .05 + i * .228
        block(x, .535, .216, .23, '#edf4f7' if i < 3 else '#fbefe9')
        label(x+.012, .718, title, 10.5, bold=True)
        label(x+.012, .647, value, 23, NAVY if i < 3 else GOLD, True)
        label(x+.012, .574, detail, 10, GRAY)

    label(.05, .466, 'Share of all scheduled departures', 13, bold=True)
    colors = [TEAL, NAVY, GOLD]
    labels = ['Departed without a 15+ min delay', 'Departed 15+ min late', 'Canceled']
    ax = fig.add_axes([.05, .365, .90, .065], xlim=(0, 1), ylim=(0, 1))
    ax.set_axis_off()
    left = 0
    for i, (name, color, share) in enumerate(zip(labels, colors, shares)):
        bar = ax.barh(.5, share, left=left, height=1, color=color)[0]
        np.testing.assert_allclose(bar.get_width() * total, counts[i])
        left += share
        x = [.05, .405, .735][i]
        block(x, .295, .012, .024, color)
        label(x+.02, .307, name, 11)
        label(x+.02, .25, f'{counts[i]:,}   ·   {share:.2%}', 14, color, True)

    label(.05, .158, 'The bar includes cancellations. The delay rate uses only operated flights with a valid departure observation.', 10.5, GRAY)
    label(.05, .104, f'Snow-day cancellations cover {snow.days} dates with measurable snowfall. Trace snow is excluded.', 10.5, GRAY)
    label(.05, .043, 'Sources   /   U.S. DOT BTS reporting carriers   •   NOAA Sea-Tac station', 9, GRAY)
    fig.savefig('figures/00_overview.png', dpi=190)
    plt.close(fig)
    print('PASS 00_overview', counts, np.round(shares*100, 2))


if __name__ == '__main__':
    generate()
