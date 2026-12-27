# Aggregate data guide

The [eight CSVs](../reports/day2/) are static outputs from `sh scripts/run_day2.sh`. Each row is an aggregate. Use UTF-8, preserve ISO dates as local calendar dates, keep identifiers as text and parse blank numbers as null. Boolean fields use True and False. No credentials or database access are needed to read these files.

## Files and intended views

| Export | Unique row key | Fields and intended use |
|---|---|---|
| [benchmarks](../reports/day2/benchmarks.csv) | label + period | Airport code or National, winter or All. Use counts, rates and signed delays for airport comparisons and trends. sea_minus_delay_pp and sea_minus_cancel_pp subtract the selected benchmark from SEA. |
| [operations](../reports/day2/operations.csv) | dim + label + period | SEA across All winters. Choose airline, destination, hour, weekday, month or grid for rankings or a heatmap. Includes signed delays, late_mean_min and eligible. |
| [daily](../reports/day2/daily.csv) | date | One SEA flight date. Daily counts, rates, delay statistics and station fields for a calendar or detail view. dim is daily and period is the winter. |
| [weather](../reports/day2/weather.csv) | dim + label | One snow, precip, minimum or maximum category. Use counts, days and rates for exposure comparisons. Preserve missing precipitation as a separate category. |
| [matched](../reports/day2/matched.csv) | date | One measurable-snow flight date. references counts controls. Display normal rates, delay_gap and cancel_gap in percentage points and schedule_gap in flights versus control medians. |
| [events](../reports/day2/events.csv) | event | One qualifying episode, keyed by onset. end is inclusive. snow_mm is the full episode total. flight_days counts observed dates and partial flags incomplete episode coverage. followup counts eligible days after the episode. status uses days_2pp. days_1pp and days_3pp are sensitivity cases. |
| [phases](../reports/day2/phases.csv) | event + phase | Counts and rates during the episode or up to three available days before or after. Absent phases have no observations. Use for comparison tables. |
| [timeline](../reports/day2/timeline.csv) | event + date | Daily fields plus event onset and matched normal rates for recovery lines. Plot daily rate minus baseline. Join events by event for end dates and follow-up limits. |

## Field conventions

- **Dimensions.** label stores a code or category. Hours use scheduled local time 0–23, weekdays Monday 1 through Sunday 7, months 12, 01 or 02. Grid labels combine weekday-hour. eligible requires 500 scheduled and 450 observed departures. Display carrier names with reporting codes and coverage days.
- **Counts.** days counts represented dates. scheduled includes canceled flights. cancelled and diverted are status counts. observed counts operated departures with actual time and signed delay, including diversions. delayed counts observed departures at least 15 minutes late. positive_minutes sums positive departure minutes.
- **Percentages.** delay_pct is 100 × delayed / observed. cancel_pct is 100 × cancelled / scheduled. Recompute from counts over disjoint rows. A zero denominator yields null. Keep full precision for differences before rounding.
- **Delay minutes.** mean_min and median_min include early departures as negative values. late_mean_min averages delayed flights only. Never average medians or combine subgroup means without their denominators.
- **Station fields.** snow_state distinguishes measurable, trace and zero. snow_mm and precip_mm are daily millimeters. min_c and max_c are daily Celsius temperatures. Only events uses episode totals. There are no flight rows for the 112 station buffer dates.
- **Recovery.** normal_delay and normal_cancel are medians of zero-snow daily percentages matched by calendar month and weekday. days_1pp, days_2pp and days_3pp count to the first of two qualifying days at each tolerance. Blank times mean unresolved within the observed window. Display followup and partial alongside status.

Select one dimension and one period before aggregating. National includes the four airports. All includes the four winters. Dates can recur across episode windows. Use daily for unique SEA totals. These exports cannot answer arbitrary intersections such as carrier by snow category. See [methods](day2_methodology.md) and [reuse guidance](data_sources.md).
