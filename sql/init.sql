CREATE SCHEMA ops;
CREATE TABLE ops.sources (
 source_month text PRIMARY KEY, filename text UNIQUE NOT NULL, sha256 text NOT NULL,
 raw_rows integer NOT NULL CHECK(raw_rows>0), counts jsonb NOT NULL
);
CREATE TABLE ops.flights (
 source_month text REFERENCES ops.sources, source_row integer,
 flight_date date NOT NULL, season text NOT NULL, carrier text NOT NULL,
 carrier_id integer NOT NULL, flight_number integer NOT NULL,
 origin text NOT NULL CHECK(origin IN ('SEA','PDX','DEN','MSP')), origin_id integer NOT NULL,
 dest text NOT NULL, dest_id integer NOT NULL,
 scheduled_dep integer NOT NULL, scheduled_arr integer, actual_dep integer, actual_arr integer,
 dep_delay real, arr_delay real, cancelled boolean NOT NULL, diverted boolean NOT NULL,
 cancellation_code text, carrier_delay real, weather_delay real, nas_delay real,
 security_delay real, late_aircraft_delay real, taxi_out real, scheduled_elapsed real,
 actual_elapsed real, distance real, dep_hour smallint NOT NULL CHECK(dep_hour BETWEEN 0 AND 23),
 PRIMARY KEY(source_month,source_row)
);
CREATE INDEX flights_origin_date ON ops.flights(origin,flight_date);
CREATE TABLE ops.national (
 flight_date date PRIMARY KEY, source_month text REFERENCES ops.sources,
 scheduled integer NOT NULL, cancelled integer NOT NULL, diverted integer NOT NULL,
 observed integer NOT NULL, delayed integer NOT NULL, positive_minutes bigint NOT NULL,
 CHECK(delayed BETWEEN 0 AND observed AND observed <= scheduled-cancelled)
);
CREATE TABLE ops.weather (
 obs_date date PRIMARY KEY, season text NOT NULL, snow_mm real, depth_mm real, precip_mm real,
 min_c real, max_c real, avg_c real, wind_ms real, fastest_2min_ms real,
 snow_state text NOT NULL, flags jsonb NOT NULL
);
CREATE VIEW ops.sea_weather AS
 SELECT f.*,w.obs_date,w.snow_mm,w.depth_mm,w.precip_mm,w.min_c,w.max_c,w.avg_c,
 w.wind_ms,w.fastest_2min_ms,w.snow_state,w.flags
 FROM ops.flights f LEFT JOIN ops.weather w ON w.obs_date=f.flight_date WHERE origin='SEA';
