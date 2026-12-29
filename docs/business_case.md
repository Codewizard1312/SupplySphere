# SupplySphere Business Case

## Problem Statement
Global supply chain organizations operate fragmented order, carrier, procurement, warehouse, and inventory systems. Without unified observability, teams react to late deliveries, stockouts, maverick spend, and supplier disruptions *after* customer SLA penalties and margin erosion occur.

## Solution
SupplySphere consolidates real historical order fulfillment records (DataCo Global + Olist Brazil) with clearly labeled supplementary enterprise operations data inside a local Medallion pipeline (Bronze → Silver → Gold), a DuckDB SQL analytical layer, four predictive ML/forecasting pipelines, an EOQ/ABC-XYZ/risk optimization engine, and a native 12-dashboard Power BI Project (`.pbip`).

## Quantified Technical Scope (Free-Tier Stack)
- Zero paid cloud databases, APIs, or Fabric capacities required.
- Reproducible end-to-end Python pipeline with SHA-256 raw verification and automated pytest validation.
- Transparent separation of real source data (`DATACO`, `OLIST`) vs synthetic enterprise operations (`SYN_OPS`).
