WITH base AS (
 SELECT origin, season, flight_date, carrier, dest, dep_hour, cancelled, diverted,
        extract(isodow from flight_date)::int AS weekday,
        CASE WHEN NOT cancelled AND actual_dep IS NOT NULL THEN dep_delay END AS minutes
 FROM ops.flights
), groups AS (
 SELECT b.*, dim, label, period
 FROM base b CROSS JOIN LATERAL (VALUES
    ('airport', origin, 'All'), ('airport', origin, season),
    ('airline',carrier,'All'), ('destination',dest,'All'),
    ('hour',dep_hour::text,'All'), ('weekday',weekday::text,'All'),
    ('month',to_char(flight_date,'MM'),'All'),
    ('grid',weekday||'-'||dep_hour,'All'), ('daily',flight_date::text,season)
 ) AS g(dim,label,period)
 WHERE origin='SEA' OR dim='airport'
)
SELECT dim, label, period, count(distinct flight_date) AS days,
 count(*) AS scheduled, count(*) FILTER (WHERE cancelled) AS cancelled,
 count(*) FILTER (WHERE diverted) AS diverted, count(minutes) AS observed,
 count(*) FILTER (WHERE minutes>=15) AS delayed,
 sum(greatest(minutes,0)::bigint) AS positive_minutes,
 avg(minutes) AS mean_min, percentile_cont(.5) WITHIN GROUP (ORDER BY minutes) AS median_min,
 avg(minutes) FILTER (WHERE minutes>=15) AS late_mean_min
FROM groups GROUP BY dim,label,period ORDER BY dim,period,label;
