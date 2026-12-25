# Analytical fields

The ordered FIELDS and COLUMNS lists in [prepare_flights.py](../src/prepare_flights.py) give the exact BTS mapping.

| Fields | Interpretation |
|---|---|
| source_month, source_row | Archive key and original record position excluding header. Join sources for file name. |
| flight_date, season | Origin-local scheduled date and winter year pair. December starts the season. November and March buffers carry the adjacent winter label. |
| carrier, carrier_id, flight_number | Reporting airline code, DOT carrier identifier and reporting flight number. |
| origin, dest, origin_id, dest_id | Three-letter airports and BTS airport identifiers. |
| scheduled_dep, scheduled_arr, actual_dep, actual_arr | Integer HHMM in local airport time. Pad to four digits for display. 2400 is midnight. |
| dep_hour | Scheduled hour 0–23. 2400 maps to 0 while retaining BTS FlightDate for counts and weather. |
| dep_delay, arr_delay | Signed minutes relative to schedule. Negative indicates early. DepDel15 is checked during ingestion. |
| cancelled, diverted, cancellation_code | Boolean flags. A carrier, B weather, C national airspace system, D security. |
| carrier_delay, weather_delay, nas_delay, security_delay, late_aircraft_delay | Reported cause minutes. Null differs from reported zero. |
| taxi_out, scheduled_elapsed, actual_elapsed, distance | Durations in minutes and route distance in miles. |
| scheduled, cancelled, diverted, observed, delayed, positive_minutes | National daily counts and summed positive observed departure minutes. See KPI definitions. |
| obs_date, snow_mm, depth_mm, precip_mm | Station date, new snow, snow on ground and precipitation. SNOW and SNWD are mm. Divide PRCP by ten. |
| min_c, max_c, avg_c, wind_ms, fastest_2min_ms | TMIN, TMAX, TAVG in °C and AWND, WSF2 in m/s after dividing by ten. No imputed averages. |
| flags, snow_state | JSON maps each selected element and WT weather indicator to raw integer and measurement, quality, source characters in order. A nonblank quality character or -9999 yields null. Absent SNOW element means unavailable, rejected or missing value means missing, T means trace, otherwise zero or measurable. |
