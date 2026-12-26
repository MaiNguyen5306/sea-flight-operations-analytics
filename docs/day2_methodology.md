# Winter operations analysis

## Population and reconciliation

Use the [Day 1 definitions](kpi_definitions.md) and origin-local scheduled dates across four December–February windows. [SQL](../sql/day2.sql) groups all four airports and SEA operational slices in a read-only transaction. Cancellations divide by scheduled departures. Departure delays of at least 15 minutes divide by operated records with actual time and signed delay. Include diversions that meet these conditions. No operated SEA records lack either field. Negative signed minutes count toward both mean and continuous median. Late-flight severity is mean signed minutes conditional on a 15+ minute delay.

Sum counts before division. Do not average daily or carrier rates. Benchmark gaps subtract each comparison from SEA in percentage points. The national population includes all four airports. To obtain national signed means and medians, [stream verified archives](../src/national.py) into monthly minute-frequency tables. Pool bins before taking the weighted mean and the middle one or two order statistics. Compare all six additive measures to PostgreSQL on each date. Archive data are read-only.

Rank groups and display heatmap cells with at least 500 scheduled and 450 observed departures. This limits small-denominator variation while retaining lower-frequency markets. It does not control for aircraft, route length, time, schedule changes or correlated delays. Severity rankings can still have relatively few delayed flights. The full operations export retains smaller groups marked ineligible. Hour is scheduled local time with 2400 assigned to 00. Day 1 status and missingness checks run before analysis.

## Weather and matching

Aggregate SEA by day and join one station date per day. Reconcile against ops.sea_weather. Only 361 flight dates enter performance rates. Use 112 extra station dates solely to establish episode boundaries. The precipitation contrast uses zero including trace, above zero to below 10 mm, and at least 10 mm. Keep December 15, 2025 separate as missing. Compare daily lows at or below freezing with warmer lows, and highs at or below 5 °C with warmer highs. These descriptive thresholds distinguish colder or wetter days without claiming hazard levels. TAVG is unavailable. Weather dimensions overlap.

Compare measurable snow with confirmed zero snow. Trace gets its own group. Zero snow can still include rain, ice or wind. Separate from pooled flight rates, compare each measurable date to medians of zero-snow daily rates for the same calendar month and weekday across all winters. Report median paired differences, giving each exposed day equal weight. The notebook tests including trace controls, dropping weekday matching, excluding December 18–January 2 exposed dates and omitting the first winter. Shared reference days, serial dependence, season imbalance and holiday schedules limit inference. There is no random assignment or independent flight-level significance test.

## Episode rules

Define an episode as consecutive measurable-snow days totaling at least 25 mm, roughly an inch. Select by weather alone and require overlap with flight coverage. This excludes storms entirely outside flight months and does not identify freezing rain without snowfall. Use the full episode snow total even for a partial flight window. Compare available scheduled days in the three calendar days before, during, and up to three after. Before windows can include prior snow and are descriptive. The February 5, 2025 comparison overlaps February 2. Do not add phase counts across episodes.

Recovery starts on the first of two consecutive post-event dates with both rates at most two percentage points above their respective month-weekday reference medians. This allows modest daily variation and requires confirmation. Day 1 is the day after the last snow day. Test one and three points as alternatives. Stop after 14 days, at a flight boundary or before any further measurable snow, whichever comes first. A blank time means unresolved within observation. It does not establish how long disruption persisted or what caused it.

## Reproduction and exports

Complete [setup](setup.md) first. Refresh the virtual environment with the current requirements and run from the repository root.

```sh
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
sh scripts/run_day2.sh
```

The script rebuilds ignored national intermediates, queries PostgreSQL, writes aggregate CSVs, checks chart values, executes tests and refreshes both notebooks. No source or database writes are required. The historical totals checked in code must be reviewed when extending coverage.

[CSV exports](../reports/day2/) use ISO dates, percentages on a 0–100 scale and blank undefined values. Keep label as text for month codes. Read benchmarks by label and period (All pools seasons), operations by dimension and label (weekday Monday=1, grid weekday-hour), weather by dimension and exposure, daily by date, matched by snow date, events by onset, phases by onset and phase, and timeline by onset and date. Positive minutes sum positive observed departure delays. Schedule gaps are flight counts. Days_1pp through days_3pp measure time under alternative tolerances. Daily rates in the timeline are unadjusted. Subtract normal_delay or normal_cancel for the plotted differences.
