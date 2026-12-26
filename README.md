# Sea-Tac Flight Operations Analytics

**Which factors are associated with disrupted departures at SEA, and where should an Airline Operations Director prioritize mitigation?**

The December 20, 2026 Seattle snowstorm motivated this independent portfolio case study. Detailed flight outcomes for that event are outside the study. The historical window covers December through February in four winters starting in 2022, 2023, 2024 and 2025.

## Data foundation

The [BTS Reporting Carrier On-Time Performance](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ) archives contain 6,512,123 scheduled domestic departures across 361 study dates. Python and pandas aggregate every source row into daily national totals and retain 588,342 departure records in PostgreSQL for four airports.

| Origin | Scheduled records |
|---|---:|
| Seattle–Tacoma (SEA) | 143,579 |
| Portland (PDX) | 54,094 |
| Denver (DEN) | 283,530 |
| Minneapolis–Saint Paul (MSP) | 107,139 |

All SEA departures matched one [NOAA station](https://www.ncei.noaa.gov/cdo-web/datasets/GHCND/stations/GHCND%3AUSW00024233/detail) day without changing the row count. The station series covers 473 days including two weeks on either side of each winter. Daily average temperature is unavailable and one precipitation observation is missing.

## Winter operations analysis

Of 140,366 observed SEA departures, 20.49% left at least 15 minutes late. Cancellations accounted for 2.24% of scheduled departures. The [preliminary analysis](reports/day2/findings.md) compares peer airports, operating patterns and recovery after five historical snow episodes. Only 14 flight dates had measurable snow.

## Reproduce and inspect

Follow [setup](docs/setup.md) to install the pinned dependencies, then run `sh scripts/run_day1.sh` followed by `sh scripts/run_day2.sh`. The [executed notebook](notebooks/01_data_quality.ipynb) profiles completeness by flight status. See the [validation report](docs/data_quality.md), [source manifest](docs/manifest.json) and [metric definitions](docs/kpi_definitions.md).

Peer airports provide context and may differ in network and operating conditions. Daily weather cannot identify conditions at an individual departure. See the [methods](docs/day2_methodology.md) and [executed operations notebook](notebooks/02_winter_operations.ipynb) for denominators and sensitivity checks.
