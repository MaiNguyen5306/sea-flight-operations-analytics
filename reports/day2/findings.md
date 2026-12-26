# SEA winter operations | Preliminary findings

[Methods](../../docs/day2_methodology.md) · [Executed analysis](../../notebooks/02_winter_operations.ipynb) · [All benchmarks](benchmarks.csv)

## Airport and seasonal context

Of 143,579 SEA departures scheduled, 3,213 were canceled. All 140,366 operated flights had a departure observation, including 489 diversions. Of those observed, 28,765 departed at least 15 minutes late. The signed mean of 10.53 minutes and median of −2 minutes illustrate the influence of long delays.

| Comparison | Scheduled | Delay % | Cancel % | SEA gap in delay (pp) | SEA gap in cancellations (pp) |
|---|---:|---:|---:|---:|---:|
| SEA | 143,579 | 20.49 | 2.24 | — | — |
| PDX | 54,094 | 16.35 | 2.58 | +4.14 | −0.34 |
| DEN | 283,530 | 24.36 | 2.07 | −3.86 | +0.16 |
| MSP | 107,139 | 18.93 | 1.95 | +1.57 | +0.29 |
| National | 6,512,123 | 20.79 | 2.30 | −0.29 | −0.06 |

Differences use unrounded rates. The national comparison includes SEA. Peer airports have different traffic patterns and network roles.

| SEA winter | Scheduled | Delay % | Cancel % | Mean minutes | Median minutes |
|---|---:|---:|---:|---:|---:|
| 2022–23 | 36,824 | 22.76 | 3.78 | 13.14 | −1 |
| 2023–24 | 35,589 | 18.38 | 3.00 | 9.25 | −2 |
| 2024–25 | 35,216 | 19.35 | 0.88 | 8.82 | −2 |
| 2025–26 | 35,950 | 21.40 | 1.24 | 10.87 | −1 |

[Airport comparison](../../figures/01_airports.png) · [Winter trend](../../figures/02_winters.png)

## Frequency, volume and severity

Among the ten eligible reporting carriers, QX had the highest delay rate (535 of 1,679 observed, 31.86%). AS had the highest count (15,489 of 65,936, 23.49%). AA had the longest mean delay among delayed flights (95.48 minutes). These unadjusted rankings reflect the mix of flights operated.

Among 57 eligible destinations, LIH had the highest rate (27.82%) and ANC the most delayed flights (1,594). The highest eligible hourly rate was 20:00–20:59 (27.50%). The largest count was at 11:00–11:59 (3,146). The 05:00 hour had a 7.00% delay rate but its 181 delayed flights averaged 107.30 minutes late.

Sunday had the highest rate (22.70%) and Friday the most delays (4,674). December had the highest rate (24.26%) and count (12,357). Each comparison pools winters and uses the documented volume thresholds.

[Operations](operations.csv) · [Hour and weekday](../../figures/03_hours.png) · [Airlines](../../figures/04_airlines.png)

## Weather associations

| Exposure | Days | Scheduled | Delay % | Cancel % |
|---|---:|---:|---:|---:|
| Zero snowfall | 323 | 128,145 | 19.50 | 1.95 |
| Trace snowfall | 24 | 9,441 | 25.17 | 2.99 |
| Measurable snow | 14 | 5,993 | 35.29 | 7.14 |

The median snow-day gap against zero-snow days in the same month and weekday was +9.83 percentage points for delays and +5.86 for cancellations. Excluding exposed days in the holiday window reduced the delay gap to +8.36 points. Month-only matching gave +12.48 points. Snow days had a median 30.5 additional scheduled flights relative to their comparison medians. Twelve of 14 snow days occurred in the first winter, limiting generalization.

On 51 days with at least 10 mm of precipitation, 23.46% of observed departures were delayed versus 18.33% on 148 zero or trace days. One day lacked precipitation. For 85 days with a low at or below freezing, the delay rate was 24.61% versus 19.26% on 276 warmer days. For 46 days with highs at or below 5 °C it was 30.30% versus 19.11% on 315 warmer days. Daily averages were unavailable. The same flights can appear in several weather contrasts. Station measurements cannot distinguish local effects from disruption elsewhere.

[Weather groups](weather.csv) · [Daily comparisons](matched.csv) · [Snowfall chart](../../figures/05_snow.png)

## Recovery following measurable snowfall

| Episode | Snow | Outcome under the two-point rule |
|---|---:|---|
| Nov 29–Dec 4, 2022 | 115 mm | Day 1, Dec 5. Flight coverage starts Dec 1, with no pre-event comparison. |
| Dec 18–21, 2022 | 33 mm | Unresolved through 14 days. |
| Feb 26, 2023 | 41 mm | Unresolved after two days at the flight boundary. |
| Feb 2, 2025 | 30 mm | Unresolved after two days before renewed snowfall. |
| Feb 5, 2025 | 28 mm | Day 2, Feb 7. A one-point tolerance moves this to day 3. |

For December 18–21, 2022, the delay rate rose from 30.58% in the prior three days to 49.67% during the episode and 67.31% over the following three days. Cancellation rates were 1.28%, 8.53% and 37.08%. The post-event delay denominator fell to 835 observed flights from 1,327 scheduled. Holiday demand, other weather and network effects may overlap. The timing does not establish attribution.

[Phase counts and rates](phases.csv) · [Threshold sensitivity](events.csv) · [Timeline](../../figures/06_recovery.png)
