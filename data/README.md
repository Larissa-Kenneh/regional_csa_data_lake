Medallion Architecture (Bronze / Silver / Gold)

Purpose:
- Bronze: Raw ingested telemetry files (immutable source-of-truth).
- Silver: Cleaned and typed data ready for analytics.
- Gold: Aggregated, business-ready datasets for reporting and ML.

Locations in this repo:
- data/bronze/raw_weather_telemetry/  (raw Parquet files)
- data/silver/clean_weather_telemetry/  (cleaned Parquet)
- data/gold/regional_agriculture_summary/  (aggregates)

Notes:
- These data directories are gitignored because they contain generated files.
- Use `scripts/ingest_to_bronze.py` to populate Bronze, then `scripts/process_lake.py` to build Silver/Gold.
