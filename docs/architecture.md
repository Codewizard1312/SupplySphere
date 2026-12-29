# SupplySphere Architecture

```mermaid
flowchart LR
  subgraph Sources["Data Sources"]
    DC["DataCo CSV (CC BY 4.0)\n180,519 rows"]
    OL["Olist 9 CSVs (MIT)\n112,650 items"]
    SY["Synthetic Ops Engine\nseed=42 (SYN_OPS)"]
  end

  subgraph Lake["Local Medallion Pipeline (Zero Cloud Cost)"]
    BR["Bronze Layer\nRaw Validation + SHA256"]
    SI["Silver Layer\nClean, Dedup, Standardize\nSource-Separated"]
    GL["Gold Layer\n12 Dims + 13 Facts\nParquet + CSV"]
  end

  subgraph Analytics["Analytics & ML"]
    DB["DuckDB Analytical DB\n6 SQL Scripts + Views"]
    ML["ML Pipelines\nDemand ETS/SARIMA/XGB\nDelay LR/RF/XGB\nLead-Time & Cost"]
    OPT["Optimization Engine\nABC/XYZ, EOQ, SS, ROP\nSupplier Risk 0-100"]
  end

  subgraph BI["Power BI Project (.pbip)"]
    TMDL["TMDL Semantic Model\n28 Tables + 6 What-If\n144 DAX Measures"]
    PBIR["PBIR Report (1600x900)\n12 Dashboards + Tooltip\n+ Drill-Through + Bookmarks"]
  end

  DC & OL --> BR --> SI --> GL
  SY --> GL
  GL --> DB
  SI --> ML --> GL
  SY --> OPT --> GL
  GL --> TMDL --> PBIR
```

## Key Architectural Decisions
- **100% Free & Local:** DuckDB + Parquet/CSV + Python + native `.pbip` (no paid Fabric capacity, no cloud DB, no paid APIs).
- **Zero Drift Single Source of Truth:** `src/validation/dax_spec.py` generates `_Measures.tmdl`, `dax/measures.dax`, and `dax/measure_catalog.md` simultaneously.
- **Portability:** Power Query M uses a single `DataRoot` expression parameter pointing to `data/processed/gold`.
- **Zero Target Leakage:** Delay prediction asserts runtime exclusion of all post-order fields (`actual_delivery_date`, `actual_shipping_days`, `delay_days`, `delivery_status`, `late_delivery_risk_source`, `review_score`, `ship_date`).
