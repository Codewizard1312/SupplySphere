# Data Directory Guide

- `data/raw/dataco/` — Original DataCo Smart Supply Chain CSV (CC BY 4.0, gitignored; fetch via `python scripts/download_data.py`).
- `data/raw/olist/` — Original 9 Olist Brazilian E-Commerce CSVs (MIT, gitignored; fetch via `python scripts/download_data.py`).
- `data/processed/silver/` — Cleaned, source-separated Parquet tables (gitignored).
- `data/processed/gold/` — 28 business-ready star-schema tables (Parquet + CSV) consumed by Power BI (`DataRoot`).
- `data/processed/supplysphere.duckdb` — Local DuckDB analytical database.
- `data/synthetic/` — Reproducible synthetic enterprise operations CSVs (`seed=42`, `is_synthetic=True`).
- `data/sample/` — Lightweight ≤500-row sample CSVs committed to Git for fast CI validation.
