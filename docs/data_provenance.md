# SupplySphere Data Provenance & Lineage

## 1. Original Open-Source Datasets (Real Records)

### DataCo Smart Supply Chain Dataset
- **Source:** Mendeley Data — *DataCo Smart Supply Chain for Big Data Analysis*
- **Official URL:** https://data.mendeley.com/datasets/8gx2fvg2k6
- **DOI:** `10.17632/8gx2fvg2k6`
- **License:** Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Source System ID in SupplySphere:** `DATACO` (keys prefixed `DC-`)
- **Native Currency:** USD
- **Grain & Volume:** 180,519 order line items across 53 raw columns
- **Fields Used:** Orders, customers, segments, products, categories, departments, sales, discounts, profit, shipping modes, scheduled vs actual shipping duration, delivery status, order geography (market/country/state/city/lat/lon).
- **Proxy/Derived Fields:** DataCo does not publish shipment-level freight cost; `freight_usd` for `DATACO` rows is derived from a documented shipping-mode percentage proxy (`is_freight_estimated = true`).

### Olist Brazilian E-Commerce Dataset
- **Source:** Official Olist GitHub repository (`olist/work-at-olist-data`)
- **Official URL:** https://github.com/olist/work-at-olist-data
- **License:** MIT License (GitHub repository)
- **Source System ID in SupplySphere:** `OLIST` (keys prefixed `OL-`)
- **Native Currency:** BRL (Brazilian Real)
- **Grain & Volume:** 112,650 order items across 98,666 unique orders; 1,000,163 geolocation rows; 104,719 reviews; 32,951 products; 3,095 sellers.
- **Currency Handling:** Original BRL preserved (`unit_price_orig`, `freight_orig`). Display-only USD conversion uses an approximate historical 2017–2018 rate (`0.2857 USD/BRL`, ~3.50 BRL/USD) documented in `DimCurrency`.
- **Profit Proxy:** Olist does not publish product COGS; `profit_usd` for `OLIST` rows is a modeled gross-margin proxy (`24% of price - 15% of freight`).

## 2. Source Identity Separation Guarantee
DataCo and Olist records are **NEVER** artificially matched across customers, orders, products, or sellers. Surrogate keys retain source prefixes (`DC-`, `OL-`) and every fact carries `source_system_id`.

## 3. Supplementary Synthetic Datasets (`SYN_OPS`)
Because neither DataCo nor Olist contains enterprise supplier contracts, purchase orders, warehouse expenses, inventory snapshots, quality inspections, or disruption logs, SupplySphere generates reproducible synthetic datasets (`seed = 42`) via `src/ingestion/synthetic_generator.py`:
- `warehouses.csv` (12 representative global distribution hubs)
- `carriers.csv` (8 multimodal freight carriers with literature-based CO2e factors)
- `suppliers.csv` & `supplier_contracts.csv` (120 suppliers + SLAs/terms)
- `routes.csv` (85 origin-destination routes with Haversine * 1.18 estimated distances)
- `purchase_orders.csv` (4,500 POs across 24 months with PPV, maverick & compliance flags)
- `quality_inspections.csv` (3,200 lot inspections)
- `inventory_snapshots.csv` & `inventory_movements.csv` (80 SKUs x 2 hubs x 24 months)
- `warehouse_operations.csv` (12 hubs x 24 months operating expenses & accuracy)
- `disruption_events.csv` (180 simulated events with severity & financial exposure)

Every synthetic row carries `is_synthetic = True` and `source_system_id = 'SYN_OPS'`. Synthetic records are **NOT** real corporate data and are clearly labeled inside dashboards and documentation.

## 4. Known Limitations
- Historical date ranges differ between DataCo (2015–2018) and Olist (2016–2018); synthetic enterprise ops span 2024–2025 for modern planning demonstration.
- Carbon emissions (`estimated_co2_kg`) and route distances (`estimated_distance_km`) are modeled estimates, not carrier-telematics measurements.
- Supplier risk scores (0–100) and overall risk index are configurable heuristic composites, not externally audited credit/default probabilities.
