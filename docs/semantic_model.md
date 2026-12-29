# SupplySphere Semantic Model Documentation

## Schema Overview
Star-schema / fact-constellation model (`compatibilityLevel: 1600`, auto date/time disabled).

### Dimensions (12 Core)
| Table | Primary Key | Notes |
|---|---|---|
| `DimDate` | `date` (`isKey`) | Official date table (`dataCategory: Time`), Fiscal Year Apr-Mar |
| `DimProduct` | `product_key` | Source-prefixed SKUs (`DC-P-*`, `OL-P-*`) |
| `DimProductCategory` | `category_key` | Conformed category labels |
| `DimCustomer` | `customer_key` | Source-prefixed (`DC-C-*`, `OL-C-*`), never merged |
| `DimSupplier` | `supplier_id` | Synthetic supplier master + contract terms |
| `DimWarehouse` | `warehouse_id` | 12 synthetic global distribution hubs |
| `DimGeography` | `geo_key` | Region -> Country -> State -> City hierarchy with lat/lon |
| `DimShippingMode` | `shipping_mode_key` | Conformed shipping tiers + target SLA days |
| `DimCarrier` | `carrier_id` | Multimodal carriers with cost & CO2e factors |
| `DimSourceSystem` | `source_system_id` | `DATACO`, `OLIST`, `SYN_OPS` lineage filter |
| `DimRiskCategory` | `risk_category_id` | 7 enterprise risk domains |
| `DimCurrency` | `currency_code` | USD base + BRL display conversion proxy |

### Fact Tables (13 Core) & Grain
| Table | Grain | Origin |
|---|---|---|
| `FactOrders` | 1 row per unique order | Real (DataCo + Olist) |
| `FactOrderItems` | 1 row per order line item | Real (DataCo + Olist) |
| `FactShipments` | 1 row per order shipment | Real + Est. Distance/CO2 |
| `FactInventorySnapshots` | 1 row per SKU x Warehouse x Month | Synthetic + EOQ/SS/ROP |
| `FactInventoryMovements` | 1 row per inbound/outbound movement | Synthetic |
| `FactProcurement` | 1 row per purchase order | Synthetic + ML Lead Time |
| `FactWarehouseOperations` | 1 row per Warehouse x Month | Synthetic |
| `FactSupplierPerformance` | 1 row per Supplier x Category x Month | Synthetic |
| `FactOperationalCosts` | 1 row per Cost Category x Warehouse x Month | Synthetic (non-duplicated) |
| `FactDemandForecast` | 1 row per Date x Source x Category x Type | ML Forecast (Real Data) |
| `FactDelayPredictions` | 1 row per holdout order item scored | ML Prediction (Real Data) |
| `FactSupplierRisk` | 1 row per supplier composite risk profile | Heuristic Score (0-100) |
| `FactDisruptionEvents` | 1 row per disruption event | Synthetic |

### Active vs Inactive Date Relationships
- **Active:** `FactOrders[order_date] -> DimDate[date]`
- **Inactive (via `USERELATIONSHIP`):** `ship_date`, `promised_delivery_date`, `actual_delivery_date`

### What-If Parameter Tables (6)
`Param_DemandGrowth`, `Param_FuelIncrease`, `Param_TransportIncrease`, `Param_WarehouseIncrease`, `Param_LeadTimeIncrease`, `Param_DelayReduction`.
