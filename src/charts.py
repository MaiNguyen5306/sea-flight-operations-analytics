"""Shared chart styling, overview export and detailed figures."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter
import pandas as pd
import numpy as np
from .day2 import OUT, RATES, rates

NAVY, TEAL, GOLD, GRAY = '#123451','#007873','#bb5024','#506882'
COLORS = dict(SEA=TEAL,National=NAVY,DEN=GOLD,MSP='#755899',PDX='#498abe')
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'text.color':NAVY,
    'axes.labelcolor':NAVY,'axes.spines.top':False,'axes.spines.right':False,
    'axes.spines.left':False,'axes.spines.bottom':False,'xtick.color':GRAY,'ytick.color':GRAY,
    'xtick.major.size':0,'ytick.major.size':0,'axes.axisbelow':True,'grid.color':'#dce5ea'})


def read(name):
    data = pd.read_csv(OUT/(name+'.csv'))
    if 'delay_pct' in data:
        np.testing.assert_allclose(data[RATES], rates(data)[RATES],atol=1e-7)
    return data


def canvas(title, subtitle, **kw):
    fig, axes = plt.subplots(figsize=(12,6.75),**kw)
    fig.subplots_adjust(top=.72,bottom=.16,left=.12,right=.955,wspace=.32)
    fig.text(.055,.91,'SEA    /    WINTER OPERATIONS',color=TEAL,weight='bold',fontsize=10)
    fig.text(.055,.825,title,fontsize=21,weight='bold')
    fig.text(.055,.77,subtitle,color=GRAY)
    return fig,axes


def save_overview(fig):
    """Trim the former notes area without rescaling the cards or stacked bar."""
    from matplotlib.transforms import Bbox

    fig.text(.05, .165, 'Sources: BTS · NOAA', fontsize=9, color=GRAY, va='center')
    width, height = fig.get_size_inches()
    bounds = Bbox.from_extents(0, .12 * height, width, height)
    fig.savefig('figures/00_overview.png', dpi=190, bbox_inches=bounds)
    plt.close(fig)


def finish(fig,name,note):
    fig.text(.055,.045,'BTS  /  NOAA     •     Dec–Feb, 2022–23 through 2025–26     |     '+note,fontsize=9,color=GRAY)
    fig.savefig('figures/'+name+'.png',dpi=190)
    plt.close(fig)
    print('PASS',name)


def bars(ax,x,labels,color,title,fmt):
    artist = ax.barh(labels,x,color=color,height=.56)
    np.testing.assert_allclose([p.get_x() for p in artist], 0)
    np.testing.assert_allclose([p.get_width() for p in artist],x)
    ax.bar_label(artist,labels=[fmt.format(v) for v in x],padding=5,fontsize=10)
    ax.set_xlim(0,max(x)*1.32)
    ax.set_title(title,loc='left',fontsize=12,weight='bold',color=NAVY,pad=10)
    ax.xaxis.set_visible(False)


def line(ax,x,y,**kwargs):
    artist, = ax.plot(x,y,**kwargs)
    np.testing.assert_allclose(artist.get_ydata(),y)
    np.testing.assert_array_equal(artist.get_xdata(),x)
    return artist


RATE_PANELS = [
    ('delay_pct', 'Departure delay rate', '15+ minutes late among observed departures'),
    ('cancel_pct', 'Cancellation rate', 'Canceled flights among all scheduled departures'),
]


def airport_chart(b):
    airports = {
        'SEA': 'Seattle (SEA)',
        'National': 'U.S. national',
        'PDX': 'Portland (PDX)',
        'DEN': 'Denver (DEN)',
        'MSP': 'Minneapolis (MSP)',
    }
    all_b = b[b.period=='All'].set_index('label').loc[list(airports)]
    colors = [TEAL, '#58626e', '#94adbf', '#94adbf', '#94adbf']
    fig,axes = plt.subplots(ncols=2, sharey=True, figsize=(12,5.35))
    fig.subplots_adjust(left=.225, right=.965, top=.65, bottom=.12, wspace=.13)
    fig.text(.055,.90,'Winter departure reliability by airport',fontsize=21,weight='bold')
    fig.text(.055,.83,'Pooled departure rates across four winters.',color=GRAY)
    for ax,(metric,title,subtitle) in zip(axes,RATE_PANELS):
        bars(ax,all_b[metric],list(airports.values()),colors,'','{:.2f}%')
        ax.text(0,1.15,title,transform=ax.transAxes,fontsize=14,weight='bold')
        ax.text(0,1.06,subtitle,transform=ax.transAxes,fontsize=10,color=GRAY)
    axes[0].invert_yaxis()
    axes[0].tick_params(axis='y',pad=14)
    axes[0].get_yticklabels()[0].set(color=TEAL,weight='bold')
    fig.text(.055,.045,'Source: BTS · Dec–Feb, 2022–26 · Panels use different scales.',
             fontsize=9,color=GRAY)
    fig.savefig('figures/01_airports.png',dpi=190)
    plt.close(fig)
    print('PASS 01_airports')


def winter_chart(b):
    fig,axes = plt.subplots(ncols=2, figsize=(12,5.6))
    fig.subplots_adjust(left=.12, right=.955, top=.635, bottom=.14, wspace=.32)
    fig.text(.055,.90,'Four winters of departure performance',fontsize=21,weight='bold')
    fig.text(.055,.83,'December–February of each winter.',color=GRAY)
    for ax,(metric,title,subtitle) in zip(axes,RATE_PANELS):
        for label,color in COLORS.items():
            sub = b[(b.label==label)&(b.period!='All')].sort_values('period')
            line(ax,[s[2:4]+'–'+s[-2:] for s in sub.period],sub[metric],color=color,marker='o',
                 lw=3 if label=='SEA' else 1.6,label=label,ls='--' if label=='National' else '-')
        ax.tick_params(axis='x', pad=10)
        ax.grid(axis='y')
        ax.text(0,1.15,title,transform=ax.transAxes,fontsize=14,weight='bold')
        ax.text(0,1.06,subtitle,transform=ax.transAxes,fontsize=10,color=GRAY)
        ax.yaxis.set_major_formatter(PercentFormatter(100,1))
        ax.set_ylim(bottom=0)
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(.5,.83),ncol=5,frameon=False)
    fig.text(.055,.032,'Source: BTS · Panels use different scales.',fontsize=9,color=GRAY)
    fig.savefig('figures/02_winters.png',dpi=190)
    plt.close(fig)
    print('PASS 02_winters')


def hourly_comparison(ops):
    """Compare scheduled local hours using eligible, pooled SEA departures."""
    hours = ops.query("dim == 'hour' and period == 'All' and eligible").set_index('label')
    selected = hours.loc[['11', '20']]
    fig, axes = plt.subplots(ncols=2, sharey=True, figsize=(12, 3.1))
    fig.subplots_adjust(left=.225, right=.965, top=.70, bottom=.08, wspace=.15)
    fig.text(.045, .86, 'SEA departures by scheduled hour', fontsize=19, weight='bold')
    fig.text(.96, .86, 'Local time  ·  Four winters, 2022–26', ha='right', color=GRAY)
    for i, (hour, row) in enumerate(selected.iterrows()):
        time = pd.Timestamp(2000, 1, 1, int(hour)).strftime('%I %p').lstrip('0')
        axes[0].text(-.06, i-.10, time, transform=axes[0].get_yaxis_transform(),
                     ha='right', va='center', weight='bold', fontsize=14)
        axes[0].text(-.06, i+.20, f'{row.observed:,} observed departures',
                     transform=axes[0].get_yaxis_transform(), ha='right', va='center',
                     fontsize=10, color=GRAY)
    for ax, metric, title, fmt in zip(axes, ['delayed', 'delay_pct'],
                                      ['Delayed departures', 'Departure delay rate'],
                                      ['{:,.0f}', '{:.2f}%']):
        values = selected[metric]
        peak = values.eq(hours[metric].max())
        if not peak.any():
            raise ValueError(f'Review hourly comparison after data update: {metric}')
        artist = ax.barh([0, 1], values, height=.46,
                         color=np.where(peak, TEAL, '#94adbf'))
        np.testing.assert_allclose([p.get_x() for p in artist], 0)
        np.testing.assert_allclose([p.get_width() for p in artist], values)
        labels = ax.bar_label(artist, labels=[fmt.format(v) for v in values], padding=7,
                              fontsize=12)
        for label, highlight in zip(labels, peak):
            if highlight:
                label.set(color=TEAL, weight='bold')
        ax.set_xlim(0, values.max()*1.33)
        ax.set_ylim(1.5, -.5)
        ax.set_title(title, loc='left', fontsize=13, color=NAVY, weight='bold', pad=5)
        ax.set_axis_off()
    fig.savefig('figures/03_hourly_comparison.png', dpi=190)
    plt.close(fig)
    print('PASS 03_hourly_comparison')


def snowfall_chart():
    snow = read('weather').query("dim == 'snow'").set_index('label').loc[['zero', 'trace', 'measurable']]
    labels = [f'{name.capitalize()} snow ({days} days)' for name, days in snow.days.items()]
    fig, axes = plt.subplots(ncols=2, sharey=True, figsize=(12, 4.45))
    fig.subplots_adjust(left=.275, right=.97, top=.60, bottom=.14, wspace=.15)
    fig.text(.05, .89, 'SEA disruption rates by snowfall', fontsize=21, weight='bold')
    fig.text(.05, .81, 'Flight-weighted rates by daily snowfall category.', color=GRAY)
    for ax, (metric, title, subtitle) in zip(axes, RATE_PANELS):
        bars(ax, snow[metric], labels, [TEAL, '#8caabb', GOLD], '', '{:.2f}%')
        ax.text(0, 1.19, title, transform=ax.transAxes, fontsize=14, weight='bold')
        ax.text(0, 1.07, subtitle, transform=ax.transAxes, fontsize=10, color=GRAY)
    axes[0].invert_yaxis()
    axes[0].tick_params(axis='y', pad=12)
    fig.text(.05, .045, 'Sources: BTS · NOAA · Panels use different scales.', fontsize=9, color=GRAY)
    fig.savefig('figures/05_snow.png', dpi=190)
    plt.close(fig)
    print('PASS 05_snow')


def generate():
    b = read('benchmarks')
    ops = read('operations').query('eligible')
    airport_chart(b)
    winter_chart(b)
    hourly_comparison(ops)

    titles = ['Delayed 15+ min  /  observed','Canceled  /  scheduled']
    grid = ops[ops.dim=='grid'].copy()
    grid[['dow','hour']] = grid.label.str.split('-',expand=True).astype(int)
    matrix = grid.pivot(index='dow',columns='hour',values='delay_pct').reindex(index=range(1,8),columns=range(24))
    fig,ax = plt.subplots(figsize=(12,6.75))
    fig.subplots_adjust(left=.095, right=.955, top=.795, bottom=.335)
    fig.text(.055,.91,'SEA departure delays by weekday and hour',fontsize=21,weight='bold')
    fig.text(.055,.85,'Percentage of observed departures delayed 15+ minutes.',color=GRAY)
    insufficient = '#dedfe2'
    cmap = LinearSegmentedColormap.from_list('sea',['#edf6f5','#7bc4bc','#007873',NAVY])
    cmap = cmap.with_extremes(bad=insufficient)
    im = ax.imshow(matrix,cmap=cmap,aspect='auto',vmin=0,vmax=35)
    np.testing.assert_allclose(im.get_array().filled(np.nan),matrix)
    for (i,j),v in np.ndenumerate(matrix.values):
        if np.isfinite(v):
            ax.text(j,i,f'{v:.0f}',ha='center',va='center',fontsize=9,color='white' if v>18 else NAVY)
    ax.set_xticks(range(24),[f'{i:02}' for i in range(24)])
    ax.set_yticks(range(7),'Mon Tue Wed Thu Fri Sat Sun'.split())
    ax.tick_params(pad=7)
    ax.set_xlabel('Scheduled departure hour (24-hour local time)',labelpad=10)
    fig.colorbar(im,cax=fig.add_axes([.15,.155,.46,.022]),orientation='horizontal',
                 format=PercentFormatter(100,0))
    fig.legend(handles=[Patch(facecolor=insufficient,label='Insufficient data')],
               loc='center left',bbox_to_anchor=(.68,.155),frameon=False)
    fig.text(.055,.042,'Source: BTS | Four winters, 2022–26',fontsize=10,color=GRAY)
    fig.text(.955,.042,'Minimum per cell: 500 scheduled and 450 observed flights.',
             ha='right',fontsize=10,color=GRAY)
    fig.savefig('figures/03_hours.png',dpi=190)
    plt.close(fig)
    print('PASS 03_hours')

    airlines = ops[ops.dim=='airline'].sort_values('delay_pct')
    # BTS On-Time airline selector. See docs/data_sources.md.
    names = dict(QX='Horizon Air', HA='Hawaiian Airlines', F9='Frontier Airlines',
                 NK='Spirit Airlines', AS='Alaska Airlines', AA='American Airlines',
                 WN='Southwest Airlines', DL='Delta Air Lines', OO='SkyWest Airlines',
                 UA='United Airlines')
    fig,axes = canvas('Horizon had the highest rate, Alaska the most delays',
        'Eligible SEA reporting carriers  •  Horizon Air (QX) appears only in December 2022. Alaska Airlines (AS) spans all 361 dates.',ncols=2)
    fig.subplots_adjust(left=.23, wspace=.27)
    for ax,metric,title,color,fmt in zip(axes,['delay_pct','delayed'],[titles[0],'Delayed flights'],[TEAL,NAVY],['{:.1f}%','{:,.0f}']):
        labels = [f'{names[c]} ({c})' for c in airlines.label] if metric=='delay_pct' else airlines.label
        bars(ax,airlines[metric],labels,color,title,fmt)
    finish(fig,'04_airlines','Minimum 500 scheduled and 450 observed flights per carrier.')

    snowfall_chart()

    recovery_charts()


def recovery_charts():
    events = read('events')
    tl = read('timeline')
    phases = read('phases')
    event = events.set_index('event').loc['2022-12-18']
    phase = phases[phases.event == event.name].set_index('phase').loc[['before', 'during', 'after']]
    start, end = pd.Timestamp(event.name), pd.Timestamp(event.end)
    day = pd.Timedelta(days=1)
    windows = [(start-phase.loc['before','days']*day, start-day), (start, end),
               (end+day, end+phase.loc['after','days']*day)]
    daily = read('daily').set_index('date')
    daily.index = pd.to_datetime(daily.index)
    labels = []
    for (name, row), (first, last) in zip(phase.iterrows(), windows):
        subset = daily.loc[first:last]
        np.testing.assert_equal(len(subset), row.days)
        for field in ['observed', 'delayed', 'scheduled', 'cancelled']:
            np.testing.assert_equal(subset[field].sum(), row[field])
        labels.append(f'{name.title()} snowfall\n{first:%b %d}–{last:%d}')

    fig, ax = plt.subplots(figsize=(12, 5.4))
    fig.subplots_adjust(left=.09, right=.96, top=.73, bottom=.21)
    fig.text(.05, .89, 'SEA departure disruptions in December 2022', fontsize=21, weight='bold')
    x = np.arange(len(phase))
    for metric, offset, color, title in zip(RATES, [-.16, .16], [TEAL, GOLD],
                                            ['Departure delay rate', 'Cancellation rate']):
        group = ax.bar(x+offset, phase[metric], width=.29, color=color, label=title)
        np.testing.assert_allclose([bar.get_height() for bar in group], phase[metric])
        ax.bar_label(group, labels=[f'{v:.2f}%' for v in phase[metric]], padding=5,
                     color=color, weight='bold', fontsize=12)
    ax.set_xticks(x, labels)
    ax.tick_params(axis='both', pad=8)
    ax.set_yticks(range(0, 81, 20))
    ax.set_ylim(0, 80)
    ax.yaxis.set_major_formatter(PercentFormatter(100, 0))
    ax.grid(axis='y')
    ax.legend(loc='lower left', bbox_to_anchor=(0, 1.04), ncol=2, frameon=False, borderaxespad=0)
    fig.text(.05, .046, 'Sources: BTS · NOAA', fontsize=9, color=GRAY)
    fig.text(.96, .046, 'Delays: 15+ minutes among observed departures   ·   Cancellations: all scheduled departures',
             ha='right', fontsize=9, color=GRAY)
    fig.savefig('figures/06_recovery_phases.png', dpi=190)
    plt.close(fig)
    print('PASS 06_recovery_phases')

    from matplotlib.lines import Line2D
    snow, excluded = '#dceaf2', '#eceef0'
    fig, axes = plt.subplots(figsize=(12, 7.6), nrows=len(events), sharex=True, sharey=True)
    fig.subplots_adjust(left=.23, right=.96, hspace=.30, top=.735, bottom=.175)
    fig.text(.05, .92, 'SEA recovery after significant snowfall', fontsize=21, weight='bold')
    handles = [
        Line2D([], [], color=TEAL, marker='o', ms=4, label='Departure delay gap'),
        Line2D([], [], color=GOLD, marker='o', ms=4, label='Cancellation gap'),
        Patch(facecolor=snow, label='Snowfall episode'),
        Patch(facecolor=excluded, label='Excluded follow-up'),
        Line2D([], [], color=GRAY, ls='--', label='Recovery threshold (+2 percentage points)'),
    ]
    fig.legend(handles=handles, loc='upper left', bbox_to_anchor=(.05,.89),
               ncol=3, fontsize=10, frameon=False, borderaxespad=0, columnspacing=2.5)
    fig.text(.17, .757, 'Snowfall onset', ha='right', fontsize=10, weight='bold')
    fig.text(.23, .757, 'Daily rate minus matched zero-snow median (percentage points)', fontsize=10, color=GRAY)
    for ax, e in zip(axes, events.itertuples()):
        g = tl[tl.event == e.event].sort_values('date')
        x = (pd.to_datetime(g.date)-pd.Timestamp(e.end)).dt.days
        ax.axvspan((pd.Timestamp(e.event)-pd.Timestamp(e.end)).days-.5, .5, color=snow)
        if e.followup < 14:
            ax.axvspan(e.followup+.5, 14.5, color=excluded)
        ax.axhline(2, color=GRAY, ls='--', lw=1.2)
        gaps = []
        for metric, base, color in zip(RATES, ['normal_delay','normal_cancel'], [TEAL,GOLD]):
            gap = g[metric]-g[base]
            gaps.append(gap)
            line(ax, x, gap, color=color, marker='o', ms=3, lw=1.6)
        np.testing.assert_array_equal(x[x>0], np.arange(1, e.followup+1))
        ok = (x>0) & (gaps[0]<=2) & (gaps[1]<=2)
        pairs = x[ok & ok.shift(-1, fill_value=False)]
        recovered = not pairs.empty
        np.testing.assert_equal(e.status, 'recovered' if recovered else 'unresolved')
        np.testing.assert_equal(e.days_2pp, pairs.iloc[0] if recovered else np.nan)
        status = f'Recovered day {int(e.days_2pp)}' if recovered else 'Unresolved'
        ax.text(-.082, .5, e.event+(' *' if e.partial else '')+'\n'+status, va='center',
                ha='right', transform=ax.transAxes, fontsize=10, weight='bold')
        ax.set_yticks([0,40])
        ax.tick_params(labelsize=9, pad=4)
    axes[-1].set_xticks(range(-6,15,2))
    axes[-1].set_xlim(-6.5,14.5)
    axes[-1].set_xlabel('Days from final snowfall   ·   Day 0 = final snowfall day', labelpad=7)
    fig.text(.05,.064,'Recovery starts on the first of two consecutive days with both gaps at or below the threshold.',fontsize=10)
    fig.text(.05,.025,'Sources: BTS · NOAA    |    * Partial flight coverage at onset.',fontsize=9,color=GRAY)
    fig.savefig('figures/06_recovery.png', dpi=190)
    plt.close(fig)
    print('PASS 06_recovery')


if __name__=='__main__':
    generate()
