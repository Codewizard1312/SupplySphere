# Changelog

## [1.0.0] - 2026-12-29
### Added
- Reproducible Bronze/Silver/Gold ETL pipeline for real DataCo (180,519 rows) & Olist (112,650 items) datasets with strict source-identity separation.
- Supplementary synthetic enterprise ops generator (`SYN_OPS`, `seed=42`) covering suppliers, contracts, warehouses, POs, quality inspections, inventory snapshots/movements, routes, and disruptions.
- DuckDB analytical backend with 6 modular SQL scripts (CTEs, window functions, Pareto, cohorts, rolling KPIs, DQ validation).
- Chronological ML pipelines: Demand Forecasting (5 models), Zero-Leakage Shipment Delay Prediction (3 models), Lead-Time Estimation (3 models), and Operational Cost Forecasting.
- Inventory Optimization engine (ABC/XYZ, EOQ, parametric Safety Stock, ROP, Stockout Probability) & weighted Supplier Risk Index (0-100).
- Native Power BI Project (`SupplySphere.pbip`) with TMDL semantic model (28 tables + `_Measures` with 144 DAX measures + 6 What-If parameter tables) and PBIR 2.x report (12 main dashboards + Tooltip + Drill-through + Reset Filters bookmark).
- Automated pytest suite, data quality suite, GitHub Actions CI, enterprise documentation, logo, banner & LinkedIn assets.
