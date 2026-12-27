# Source register

[Machine-readable manifest](manifest.json) records direct URLs, UTC retrieval timestamps, byte counts and SHA-256 snapshot identifiers. Local dates can differ from UTC. Source files stay outside Git.

## Flights

Use the [BTS Reporting Carrier On-Time Performance table](https://www.transtats.bts.gov/TableInfo.asp?gnoyr_VQ=FGJ) and [field definitions](https://www.transtats.bts.gov/Fields.asp?gnoyr_VQ=FGJ). Each PREZIP file contains a monthly reporting-carrier CSV. All reported domestic rows contribute to national totals. Coverage depends on BTS reporting rules. Marketing-carrier data are excluded.

## Weather

[Seattle Tacoma Airport, WA US](https://www.ncei.noaa.gov/cdo-web/datasets/GHCND/stations/GHCND%3AUSW00024233/detail) is NOAA NCEI GHCN-Daily station USW00024233. The [station file](https://www.ncei.noaa.gov/pub/data/ghcn/daily/all/USW00024233.dly) contains historical monthly element records. Parse the [fixed-width specification](https://www.ncei.noaa.gov/pub/data/ghcn/daily/readme.txt) into daily observations. Keep 14 days around each winter. Observation intervals may differ from midnight-to-midnight airport dates. Station data cannot establish conditions at departure or along the route.

## Reuse

Credit U.S. DOT Bureau of Transportation Statistics and NOAA National Centers for Environmental Information, GHCN-Daily (Menne et al., DOI 10.7289/V5D21VHZ). U.S. federal government works generally fall outside U.S. copyright under [17 USC 105](https://www.law.cornell.edu/uscode/text/17/105). This does not license all third-party contributions. [NCEI documentation](https://www.ncei.noaa.gov/pub/data/cdo/documentation/GHCND_documentation.pdf) notes possible commercial re-export restrictions on international exchange data. This educational case study uses one U.S. station and shares code and compact quality summaries only. Check source-specific notices before redistributing original files or commercial products.

## Carrier display labels

On December 26, 2026, the [BTS on-time airline selector](https://www.transtats.bts.gov/ONTIME/Airline.aspx) was checked for all ten eligible reporting codes. The chart uses common airline names without corporate suffixes. Codes identify the reporting carrier in the historical records. Coverage varies by carrier.

| Code | Airline | Code | Airline |
|---|---|---|---|
| AA | American Airlines | NK | Spirit Airlines |
| AS | Alaska Airlines | OO | SkyWest Airlines |
| DL | Delta Air Lines | QX | Horizon Air |
| F9 | Frontier Airlines | UA | United Airlines |
| HA | Hawaiian Airlines | WN | Southwest Airlines |
