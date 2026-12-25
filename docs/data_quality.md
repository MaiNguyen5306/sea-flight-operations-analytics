# Day 1 validation

The December 24, 2026 local run used Python 3.14.7, pandas 3.1.2, psycopg 3.3.11 and PostgreSQL 17.12. See the [executed profile](../notebooks/01_data_quality.ipynb) for monthly totals and field-level nulls by status.

| Result | Check | Observed |
|---|---|---|
| PASS | Source integrity | 12 monthly ZIPs with one CSV each and one NOAA station file. Checksums matched on replay. |
| PASS | National population | 6,512,123 CSV records excluding headers matched scheduled counts on 361 dates. Every monthly total reconciled. |
| PASS | Detail | 588,342 retained rows matched per-month origin counts. All four airports covered every study date. |
| PASS | Identity | 588,342 distinct date, carrier ID, flight number, origin, destination and scheduled time combinations. No deletion. |
| PASS | Flight status | 12,580 canceled, 1,620 diverted and 574,142 other records. No missing operated departure observations. |
| PASS | Delay and time | DepDel15 agreed with signed delay at the 15-minute threshold for observed departures. 71 actual departures used 2400, none scheduled. |
| PASS | Integration | 143,579 SEA records before and after joining. No missing or repeated station dates. All season labels reconciled. |
| PASS | Weather | 16,359 monthly element lines in the full station file yielded 473 selected days. Snowfall classified as 425 zero, 30 trace and 18 measurable. |
| WARN | Precipitation | December 15, 2025 is coded -9999. Leave it null. |
| WARN | Temperature | No usable TAVG on 473 days. Minimum and maximum temperatures are complete. |

All weather windows start November 17 and end March 14. Only December through February have flight data. Snow depth and both wind measures are complete. Weather warnings concern fields, not absent dates.

The loader stops on material integrity failures. Repeated schedule keys and missing operated departure observations trigger review while retaining source identity. Identifier checks cover format and positive IDs, without independent historical registry matching. Cancellations may have actual timestamps, diversions may lack normal arrival fields and cause minutes are conditional. Preserve these values as supplied. A successful rerun validates existing monthly loads without inserting duplicate rows.
