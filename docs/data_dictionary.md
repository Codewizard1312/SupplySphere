# SupplySphere Data Dictionary (Key Gold Tables)

## FactOrders (164,418 rows — 1 row per unique order)
- `order_key` (PK): Source-prefixed order identifier (`DC-` or `OL-`).
- `source_system_id`: `DATACO` or `OLIST`.
- `order_date`, `ship_date`, `promised_delivery_date`, `actual_delivery_date`: Lifecycle dates linked to `DimDate` (active on `order_date`, inactive on others).
- `net_revenue_usd`, `gross_sales_usd`, `profit_usd`, `freight_usd`, `discount_usd`: Financial fields on USD display basis (original BRL preserved in `FactOrderItems`).
- `scheduled_shipping_days`, `actual_shipping_days`, `delay_days`: Fulfillment timing metrics (`actual_shipping_days` is NULL for undelivered Olist orders).
- `is_late_delivery`, `is_on_time`, `is_perfect_order`: Binary KPI indicators.

## FactOrderItems (293,169 rows — 1 row per line item)
- `order_item_key` (PK), `order_key`, `product_key`, `category_key`, `unit_price_orig`, `unit_price_usd`, `is_freight_estimated`, `review_score`.

## FactInventorySnapshots (3,840 rows — SKU x Warehouse x Month, Synthetic)
- `opening_qty`, `receipts_qty`, `demand_qty`, `shipped_qty`, `stockout_units`, `closing_qty`, `inventory_value_usd`, `carrying_cost_usd`.
- Optimization outputs: `eoq_qty`, `safety_stock_qty`, `reorder_point_qty`, `stockout_probability`, `reorder_alert_flag`, `recommended_order_qty`, `abc_class`, `xyz_class`, `abc_xyz_segment`.

## FactProcurement (4,500 rows — 1 row per PO, Synthetic + ML)
- `po_id` (PK), `supplier_id`, `warehouse_id`, `total_po_value_usd`, `standard_po_value_usd`, `ppv_usd`, `is_maverick_spend`, `is_contract_compliant`, `planned_lead_time_days`, `actual_lead_time_days`, `predicted_lead_time_days`.

## FactDelayPredictions (58,143 rows — chronological holdout scored items)
- `order_item_key`, `predicted_delay_prob` (`[0, 1]`), `predicted_late_flag` (`>= 0.55`), `risk_band` (`Low/Moderate/High/Critical`), `estimated_delay_cost_usd`, `model_name`, `model_roc_auc`, `model_precision`, `model_recall`.

## FactSupplierRisk (120 rows — 1 row per supplier, Heuristic 0-100)
- Component risks: `risk_delivery`, `risk_quality`, `risk_lead_time_var`, `risk_concentration`, `risk_cost_var`, `risk_disruption`.
- Composite: `supplier_risk_score`, `risk_tier`, `is_heuristic_score`.
