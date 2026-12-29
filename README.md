<p align="center">
  <img src="assets/logo/supplysphere_logo.svg" alt="SupplySphere Logo" width="420" />
</p>

<h1 align="center">SupplySphere — Global Supply Chain Intelligence Platform</h1>

<p align="center">
  <strong>Enterprise-Grade Power BI Project (.pbip / PBIR / TMDL) • Medallion Python ETL • DuckDB SQL • Predictive ML • What-If Scenario Simulation</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Power%20BI-.pbip%20%7C%20PBIR%20%7C%20TMDL-F2C811?style=for-the-badge&logo=powerbi&logoColor=black" alt="Power BI" />
  <img src="https://img.shields.io/badge/DAX-144%20Measures-22D3EE?style=for-the-badge" alt="DAX" />
  <img src="https://img.shields.io/badge/Python-ETL%20%26%20ML-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/DuckDB-SQL%20Analytics-FFF000?style=for-the-badge&logo=duckdb&logoColor=black" alt="DuckDB" />
  <img src="https://img.shields.io/badge/Tests-16%20pytest%20%7C%2024%20DQ-22C55E?style=for-the-badge" alt="Tests" />
  <img src="https://img.shields.io/badge/License-MIT-3B82F6?style=for-the-badge" alt="MIT" />
</p>

---

## Project Banner

<p align="center">
  <img src="assets/linkedin/SupplySphere_LinkedIn_Thumbnail.png" alt="SupplySphere Overview" width="100%" />
</p>

---

## Overview

**SupplySphere** is an end-to-end, zero-cloud-cost enterprise supply chain intelligence platform built for global operations analytics, supplier risk management, inventory optimization, predictive demand planning, pre-delivery shipment delay prediction, and interactive P&L scenario simulation.

It unites **two real open-source datasets** — **DataCo Smart Supply Chain** (180,519 rows, CC BY 4.0) and **Olist Brazilian E-Commerce** (112,650 order items across 98,666 orders, MIT) — strictly separated by source identity (`DATACO` / `DC-` vs `OLIST` / `OL-`), alongside clearly labeled, seed-reproducible **synthetic enterprise operations data** (`SYN_OPS`, `seed=42`) covering suppliers, contracts, purchase orders, warehouses, inventory snapshots, quality inspections, routes, and disruptions.

---

## Key Platform Metrics (Verified)

| Metric | Value |
|---|---:|
| Real Order Line Items (`FactOrderItems`) | **293,169** (180,519 DataCo + 112,650 Olist) |
| Real Unique Orders (`FactOrders`) | **164,418** (65,752 DataCo + 98,666 Olist) |
| Semantic Model Tables (TMDL) | **28 data tables + `_Measures` + 6 What-If** (`35` `.tmdl` files) |
| Relationships | **49** (`oneToMany`, single-direction; active + inactive date links) |
| Non-Duplicative DAX Measures | **144** across 13 display folders |
| Report Pages | **12 main dashboards** (1600×900) + 1 Tooltip + 1 Drill-through |
| Native PBIR Visuals | **412** (zero canvas overflows) |
| Automated Validation | **24/24 DQ checks** • **10/10 SQL checks** • **16/16 pytest** • **6/6 PBIP checks** |

---

## System Architecture

```mermaid
flowchart LR
  subgraph Sources["Data Sources"]
    DC["DataCo CSV (CC BY 4.0)\n180,519 rows"]
    OL["Olist 9 CSVs (MIT)\n112,650 items"]
    SY["Synthetic Ops Engine\nseed=42 (SYN_OPS)"]
  end

  subgraph Lake["Local Medallion Pipeline (Zero Cost)"]
    BR["Bronze Layer\nValidation + SHA-256"]
    SI["Silver Layer\nClean, Dedup, Standardize\nDC- / OL- Separated"]
    GL["Gold Layer\n12 Dims + 13 Facts\nParquet + CSV"]
  end

  subgraph Engine["SQL, ML & Optimization"]
    DB["DuckDB Analytical DB\n6 SQL Scripts + Views"]
    ML["4 ML Pipelines\nDemand / Delay / LT / Cost"]
    OPT["Optimization Engine\nABC-XYZ, EOQ, SS, Risk 0-100"]
  end

  subgraph PBI["Native Power BI Project (.pbip)"]
    TMDL["TMDL Semantic Model\n144 DAX + 6 What-If"]
    PBIR["PBIR 2.x Report\n12 Dashboards + Nav"]
  end

  DC & OL --> BR --> SI --> GL
  SY --> GL
  GL --> DB
  SI --> ML --> GL
  SY --> OPT --> GL
  GL --> TMDL --> PBIR
```

---

## 12 Interactive Dashboards

1. **Executive Command Centre** — Revenue, orders, profit, margin, OTD, perfect order rate, supplier risk index, monthly trends, regional performance, source mix & executive scorecard.
2. **Supplier Performance** — Configurable weighted risk score (0–100), quality vs OTD scatter, country spend, risk tier donut, scorecard & drill-through to supplier profile.
3. **Inventory Optimization** — ABC/XYZ segmentation, EOQ, parametric safety stock (95% CSL), reorder points, DIO, dead stock & advisory reorder recommendations.
4. **Warehouse Analytics** — 12 global hubs, capacity utilization, picking accuracy, processing cycle time, inbound/outbound flows & cost per order.
5. **Logistics & Transportation** — Mode comparison, carrier OTD ranking, freight trends, transit durations & modeled carbon emissions (`estimated_co2_kg`).
6. **Procurement Intelligence** — PO spend, purchase price variance (PPV), contract compliance, maverick spend & ML-estimated lead times.
7. **Demand Forecasting** — Chronological 30/60/90-day forecasts comparing Seasonal Naive, MA4, Holt-Winters ETS, SARIMA & XGBoost.
8. **Shipment Delay Prediction (ML)** — Zero-leakage pre-delivery ML scoring (`58,143` holdout items), feature importance, risk band donut & high-risk watchlist.
9. **Supply Chain Risk Assessment** — Composite risk index across 7 risk domains, disruption event register, severity breakdown & simulated financial exposure.
10. **Operational Cost Analysis** — Non-duplicated cost categories (Warehouse, Procurement, Logistics, Carrying), budget vs actual waterfall & hub variance.
11. **Geographic Distribution** — Region → Country → State → City drill-down across `8,072` geographic locations.
12. **Predictive Analytics & Scenario Simulation** — 6 interactive What-If parameters (`Demand Growth`, `Fuel Shock`, `Transport Cost`, `Warehouse Cost`, `Lead-Time Shock`, `Delay Reduction`) + Reset Scenario bookmark.

> Plus 2 hidden utility pages: **`Tooltip KPI`** (hover card) and **`Supplier Profile`** (drill-through).

---

## Actual Machine Learning Evaluation Results

All metrics are produced by `scripts/run_pipeline.py` (see [`docs/model_evaluation.md`](docs/model_evaluation.md) and [`reports/model_metrics.json`](reports/model_metrics.json)).

### Demand Forecasting (Chronological Last 12 Weeks)
- **Olist Brazil (`103` weeks):** Champion = **`Moving_Average_4W`** — **WAPE 18.77%**, MAE 320.83, RMSE 399.39, Bias -3.40% (SARIMA: 19.16% WAPE; XGBoost: 20.38% WAPE; ETS: 24.82% WAPE; Seasonal Naive: 42.55% WAPE).
- **DataCo Global (`160` weeks):** Champion = **`Moving_Average_4W`** — WAPE 0.10%, MAE 0.50 *(reflects flat low-volume tail regime in published DataCo CSV; documented transparently in model card).*

### Shipment Delay Prediction (Zero-Leakage Chronological Holdout: 58,143 rows)
| Model | Precision | Recall | F1 | ROC-AUC | PR-AUC |
|---|---:|---:|---:|---:|---:|
| Logistic Regression | 0.8705 | 0.0658 | 0.1223 | 0.6349 | 0.2406 |
| Random Forest | 0.8497 | 0.0670 | 0.1242 | 0.6404 | 0.2586 |
| **XGBoost (Champion)** | **0.6133** | **0.0981** | **0.1691** | **0.6423** | **0.2598** |

> All post-order fields (`actual_delivery_date`, `actual_shipping_days`, `delay_days`, `delivery_status`, `late_delivery_risk_source`, `review_score`, `ship_date`) are asserted out of the feature set at runtime.

### Lead-Time Estimation (Synthetic POs) & Cost Forecasting
- **Lead-Time Regression:** Champion = **`Ridge`** — **MAE 2.39 days**, RMSE 3.35 days, **R² 0.674**.
- **Operational Cost Forecast (Holt Linear ETS):** WAPE **0.52%**, MAE **$15,953**.

---

## Quickstart & Reproduction

```powershell
# 1. Install dependencies
pip install -r requirements.txt

# 2. Download official open-source DataCo & Olist datasets (no credentials needed)
python scripts/download_data.py

# 3. Run full Bronze -> Silver -> Gold ETL + Synthetic Ops + ML + DuckDB + DQ
python scripts/run_pipeline.py

# 4. Execute all 6 DuckDB SQL scripts & validation checks
python scripts/apply_sql_layer.py

# 5. Build native Power BI Semantic Model (TMDL) & Report (PBIR)
python scripts/generate_tmdl.py
python scripts/generate_pbir.py

# 6. Validate project structure & run pytest
python scripts/validate_project.py
pytest -v

# 7. Open powerbi/SupplySphere.pbip in Power BI Desktop (Windows, free)
```

---

## Repository Structure

```
SupplySphere/
├── .github/workflows/ci.yml       # Automated GitHub Actions CI
├── powerbi/
│   ├── SupplySphere.pbip          # Native Power BI Project entry point
│   ├── SupplySphere.Report/       # PBIR 2.x (12 main + 2 hidden pages, theme, bookmarks)
│   └── SupplySphere.SemanticModel/# TMDL (28 data + _Measures + 6 What-If tables)
├── data/                          # Raw (gitignored), Gold, Synthetic & CI Sample CSVs
├── sql/                           # 01-06 DuckDB analytical & validation SQL scripts
├── src/                           # Modular ingestion, ETL, forecasting, ML, optimization, DQ
├── notebooks/                     # 5 analytical Jupyter notebooks
├── models/                        # Metrics JSONs & 4 Model Cards
├── dax/                           # measures.dax & full measure_catalog.md (144 measures)
├── themes/SupplySphere.json       # Dark Navy Enterprise Power BI theme
├── assets/                        # Logo (SVG/PNG), LinkedIn 1200x627 & portfolio banners
├── docs/                          # Architecture, provenance, model eval, dictionary, QA, GH Pages
├── tests/                         # 16 automated pytest unit/integration tests
└── scripts/                       # Downloader, pipeline runner, TMDL/PBIR builders, validators
```

---

## Data Provenance & Transparency

- **Real:** DataCo Smart Supply Chain (`CC BY 4.0`, [Mendeley Data](https://data.mendeley.com/datasets/8gx2fvg2k6)) & Olist Brazilian E-Commerce (`MIT`, [GitHub](https://github.com/olist/work-at-olist-data)).
- **Synthetic (`SYN_OPS`, `is_synthetic=True`):** Suppliers, contracts, POs, warehouses, inventory snapshots/movements, quality inspections, routes, disruption events & carbon emission proxies.
- Full methodology, currency conversion proxy notes & known limitations: [`docs/data_provenance.md`](docs/data_provenance.md).

---

## Author

**Ayush Bhushan**
- GitHub: [https://github.com/Codewizard1312](https://github.com/Codewizard1312)
- LinkedIn: [https://www.linkedin.com/in/ayush-bhushan-408174320/](https://www.linkedin.com/in/ayush-bhushan-408174320/)

## License

Code and documentation are licensed under the [MIT License](LICENSE). Third-party datasets retain their respective upstream licenses (DataCo: CC BY 4.0; Olist GitHub repo: MIT).
