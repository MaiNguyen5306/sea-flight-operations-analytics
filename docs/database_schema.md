# PostgreSQL inventory

Database `sea_flight_analytics`, schema `ops`. See [DDL](../sql/init.sql).

| Relation | Grain and role |
|---|---|
| sources | One source month, keyed by YYYY-MM. Filename, SHA-256, national row count and selected origin counts establish lineage. |
| flights | One SEA, PDX, DEN or MSP departure record. Primary key combines source month and one-based CSV data row. Index on origin and flight date. |
| national | One reporting date across all origins. Daily additive counts support weighted benchmarks. |
| weather | One USW00024233 local date including buffers. Date is unique because the table has a single fixed station. |
| sea_weather | SEA-only left join from flights to weather by scheduled date. Missing matches remain visible. |

Both flight tables reference sources by month. Carrier and airport codes travel with DOT identifiers, so separate lookup tables are unnecessary for this scope. National totals include the four airports. Never add detail back to those totals.
