WITH daily AS (
 SELECT source_month, sum(scheduled) AS n FROM ops.national GROUP BY 1
), detail AS (
 SELECT source_month,jsonb_object_agg(origin,n) AS counts FROM
 (SELECT source_month,origin,count(*) n FROM ops.flights GROUP BY 1,2) t GROUP BY 1
)
SELECT 'monthly reconciliation' AS test,count(*) AS failures
FROM ops.sources s LEFT JOIN daily USING(source_month) LEFT JOIN detail d USING(source_month)
WHERE s.raw_rows IS DISTINCT FROM daily.n OR s.counts IS DISTINCT FROM d.counts
UNION ALL
SELECT 'weather matches',count(*) FROM ops.sea_weather WHERE obs_date IS NULL
UNION ALL
SELECT 'join cardinality',abs((SELECT count(*) FROM ops.flights WHERE origin='SEA') -
 (SELECT count(*) FROM ops.sea_weather))
UNION ALL
SELECT 'calendar',count(*) FROM ops.flights f LEFT JOIN ops.national n USING(flight_date)
WHERE n.source_month IS DISTINCT FROM f.source_month OR to_char(flight_date,'YYYY-MM')<>f.source_month
 OR f.season<>to_char(flight_date - interval '6 months','YYYY')||'-'||to_char(flight_date + interval '6 months','YYYY')
UNION ALL
SELECT 'station calendar', count(*) FROM ops.weather
WHERE season<>to_char(obs_date - interval '6 months','YYYY')||'-'||to_char(obs_date + interval '6 months','YYYY')
UNION ALL
SELECT 'status and codes',count(*) FROM ops.flights
WHERE (cancelled AND diverted) OR (cancelled <> (cancellation_code IS NOT NULL))
 OR cancellation_code NOT IN ('A','B','C','D') OR dest !~ '^[A-Z]{3}$'
 OR carrier_id<=0 OR origin_id<=0 OR dest_id<=0 OR dep_hour<>scheduled_dep/100%24
UNION ALL
SELECT 'negative cause minutes',count(*) FROM ops.flights
WHERE least(weather_delay,carrier_delay,nas_delay,security_delay,late_aircraft_delay)<0;
