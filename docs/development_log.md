# Development log

## December 24, 2026 Pacific time

Codex inspected the empty project, checked storage and confirmed that sea_flight_analytics was absent from the local PostgreSQL 17.12 server. A binary-only pip dry run resolved dependencies on Apple Silicon Python 3.14.7 before installation in .venv. requirements.txt records installed versions.

The initial archive check expected a single member. BTS also supplies an HTML readme, so the check now requires one CSV and verifies CRCs across all members. Downloads were prefetched concurrently for the initial run and verified through the repository downloader. All 13 snapshots passed. Manifest timestamps reflect verification at ingestion on December 25 UTC.

The preparation code keeps scheduled departures, treats cancellation separately, preserves cause nulls and aggregates national counts before filtering airports. The NOAA parser retains the original selected cells alongside converted measures. The quality notebook focuses on coverage and missingness.

The first load created the dedicated database and ops schema. A cached run passed source counts, database reconciliation and notebook execution. Field coverage revealed missing TAVG and one absent precipitation value. Explicit warning output was added for weather completeness.

## December 25, 2026 Pacific time

Codex added read-only PostgreSQL aggregations and streamed the cached BTS archives to reconstruct national signed delay distributions. The Day 2 workflow reconciled daily counts and generated eight compact exports and six figures. All seven tests passed. Both notebooks executed. The local kernel reported an unencrypted TCP transport warning. Weather completeness warnings remain unchanged. No flight outcomes were inferred for December 2026.
