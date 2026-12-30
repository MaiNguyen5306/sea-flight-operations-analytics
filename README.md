# Sea-Tac winter departure reliability

**How can Seattle–Tacoma International Airport (SEA) improve winter departures and prepare for weather disruptions?**

SEA’s delay rate was close to the national average, but the December 2022 snowfall episode highlights a recovery challenge. Cancellations rose from **8.53% during snowfall to 37.08% over the next three days**. The first priority for airline operations is to test a recovery handoff between shifts.

![SEA winter overview. Of 143,579 scheduled departures, 111,601 (77.73%) departed without a 15-minute delay, 28,765 (20.03%) left at least 15 minutes late and 3,213 (2.24%) were canceled.](figures/00_overview.png)

**Scope** — Domestic reporting-carrier departures across four winters (December–February, 2022–23 through 2025–26). The stacked bar and cancellation rates use all scheduled departures, including cancellations. The delay rate uses only operated flights with valid departure observations. The snow-day cancellation rate covers 14 dates with measurable snowfall and excludes trace snow.

## SEA’s delay rate was 0.29 percentage points below the national rate

![Airport comparison showing SEA at 20.49% delayed and 2.24% canceled, compared with 20.79% and 2.30% nationally.](figures/01_airports.png)

SEA’s delay rate was 4.14 percentage points above Portland and 3.86 points below Denver. Gaps use unrounded rates. The national benchmark includes SEA, and peer airports differ in network and schedule mix.

![Departure delay and cancellation rates by winter for SEA, Portland, Denver, Minneapolis and the U.S. national benchmark.](figures/02_winters.png)

SEA’s cancellation rate fell from **3.78% in 2022–23** to 0.88% in 2024–25, then rose slightly to **1.24% in 2025–26**.

[View benchmark data](reports/day2/benchmarks.csv)

## Delay counts peaked at 11 a.m., rates at 8 p.m.

![SEA departures delayed 15+ minutes. At 11 AM, 3,146 of 12,532 observed departures were delayed (25.10%). At 8 PM, 1,210 of 4,400 were delayed (27.50%).](figures/03_hourly_comparison.png)

**11 AM is the priority for managing volume.** Test gate readiness checks then, when the most flights were delayed. **8 PM is the priority for investigating risk.** A higher share of flights left late despite the smaller schedule.

Alaska Airlines (AS) recorded the most delays (15,489 across 361 dates). Horizon Air (QX) had the highest eligible rate (31.86%), but appears only in December 2022. Rankings and heatmap cells require at least 500 scheduled and 450 observed departures.

[View weekday/hour heatmap](figures/03_hours.png) · [Compare airline rates and counts](figures/04_airlines.png) · [Explore operational data](reports/day2/operations.csv)

## Delay rates rose 15.80 percentage points on measurable-snow days

On measurable-snow days, **35.29%** of observed departures were delayed (1,964 of 5,565), versus **19.50%** on 323 zero-snow days. The cancellation gap was **5.19 percentage points**. Trace snow forms a separate group.

![SEA delay and cancellation rates for zero, trace and measurable snow. Cancellations ranged from 1.95% on zero-snow days to 7.14% on measurable-snow days.](figures/05_snow.png)

Matching each snow date to zero-snow dates by month and weekday gave a median delay gap of **9.83 percentage points**, with each snow date weighted equally. Flight volumes and schedule mix differed across categories. Twelve of the 14 measurable-snow dates fell in the first winter. Daily station readings cannot establish what caused an individual flight disruption.

## December 2022 cancellations rose after snowfall ended

SEA recorded 33 mm of snow from December 18–21. In the next three days, airlines canceled **492 of 1,327 scheduled departures**. Of the 835 remaining flights, 562 left at least 15 minutes late. Holiday traffic and network disruptions may also have contributed.

![December 2022 departure delay and cancellation rates at SEA. Dec 15–17: 30.58% and 1.28%. Dec 18–21: 49.67% and 8.53%. Dec 22–24: 67.31% and 37.08%.](figures/06_recovery_phases.png)

**Two of five snowfall episodes** totaling at least 25 mm each met the recovery rule. Recovery began on the first of two consecutive days when both rates were no more than two percentage points above their matched zero-snow medians. One recovered episode had partial flight coverage at onset.

The December 18–21 episode remained unresolved through 14 days. Two other follow-ups ended after just two days, one at the February 2023 flight-data boundary and one with renewed snow in February 2025. Recovery times for all three remain unknown.

[View historical recovery timelines](figures/06_recovery.png) · [View detailed recovery analysis](reports/day2/findings.md#recovery-following-measurable-snowfall)

## Proposed 90-day operating pilot

| Priority | Owner and action | Success measures |
|---|---|---|
| 1 · Sustain recovery | Airline station control assigns a recovery owner at each shift handoff after snow ends. | Time to two qualifying days and share of episodes still unresolved. |
| 2 · Prepare for snow | SEA winter operations and airline dispatch test a forecast-triggered readiness review. | Lead time, missed events, false alarms and cancellations by exposure. |
| 3 · Target departures | Gate leads test readiness checks for 11 a.m. departures and review 8 p.m. exceptions. | Delay rates versus comparable untreated departures, cancellations and adjacent-hour performance. |

These proposals have no measured intervention effects or savings. See the [30/60/90-day plan](reports/operating_plan.md) and [detailed findings and sensitivity checks](reports/day2/findings.md).

## Technical skills and workflow

- **Python and pandas** — Verify source checksums and stream 6,512,123 [BTS domestic departure records](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ) in chunks.
- **PostgreSQL and SQL** — Aggregate airport and national benchmarks, join SEA departures to [NOAA station USW00024233](https://www.ncei.noaa.gov/cdo-web/datasets/GHCND/stations/GHCND%3AUSW00024233/detail) by local date and reconcile row counts.
- **Jupyter and Matplotlib** — Compare matched weather dates, test recovery thresholds and generate the overview and eight detailed charts from [reusable aggregates](docs/aggregate_exports.md).

The selected flight-data coverage ends in February 2026. The 112 additional weather dates establish snowfall boundaries only. One precipitation observation and all daily average temperatures are missing.

### Reproduce the analysis

With Python 3.14 and PostgreSQL 17 configured per the [setup guide](docs/setup.md), run from the repository root.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install --only-binary=:all: -r requirements.txt
sh scripts/run_day1.sh
sh scripts/run_day2.sh
```

[Methods and limitations](docs/day2_methodology.md) · [Executed notebook](notebooks/02_winter_operations.ipynb) · [Validation](docs/data_quality.md) · [Source versions and reuse](docs/data_sources.md)
