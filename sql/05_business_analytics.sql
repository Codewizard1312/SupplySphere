-- ============================================================================
-- SupplySphere SQL Analytical Layer - 05: Deep Business Analytics Views
-- Covers Supplier Pareto, Inventory Coverage, Delays, Procurement, Warehouse
-- ============================================================================

-- 1. Supplier Spend Pareto & Risk Ranking
CREATE OR REPLACE VIEW analytics.v_supplier_pareto AS
WITH s AS (
    SELECT
        r.supplier_id,
        d.supplier_name,
        r.region,
        r.country,
        r.supplier_tier,
        r.total_spend_usd,
        r.otd_rate,
        r.defect_rate,
        r.supplier_risk_score,
        r.risk_tier
    FROM FactSupplierRisk r
    JOIN DimSupplier d ON r.supplier_id = d.supplier_id
)
SELECT
    *,
    DENSE_RANK() OVER (ORDER BY total_spend_usd DESC) AS spend_rank,
    ROUND(SUM(total_spend_usd) OVER (ORDER BY total_spend_usd DESC ROWS UNBOUNDED PRECEDING)
          / NULLIF(SUM(total_spend_usd) OVER (), 0) * 100.0, 2) AS cumulative_spend_pct
FROM s;

-- 2. Shipment Delay Breakdown by Shipping Mode & Region
CREATE OR REPLACE VIEW analytics.v_shipment_delay_analytics AS
SELECT
    s.source_system_id,
    m.shipping_mode,
    g.region,
    COUNT(*) AS shipments,
    SUM(s.is_late_delivery) AS late_shipments,
    ROUND(AVG(CASE WHEN s.actual_shipping_days IS NOT NULL THEN s.is_late_delivery END) * 100.0, 2) AS late_rate_pct,
    ROUND(AVG(s.actual_shipping_days), 2) AS avg_transit_days,
    ROUND(AVG(CASE WHEN s.is_late_delivery = 1 THEN s.delay_days END), 2) AS avg_delay_days_when_late,
    ROUND(SUM(s.freight_usd), 2) AS total_freight_usd,
    ROUND(SUM(s.estimated_co2_kg), 2) AS total_est_co2_kg
FROM FactShipments s
JOIN DimShippingMode m ON s.shipping_mode_key = m.shipping_mode_key
JOIN DimGeography g ON s.geo_key = g.geo_key
GROUP BY 1, 2, 3;

-- 3. Warehouse Utilization & Cost Efficiency
CREATE OR REPLACE VIEW analytics.v_warehouse_efficiency AS
SELECT
    w.warehouse_id,
    d.warehouse_name,
    d.region,
    d.country,
    ROUND(AVG(w.utilization_rate) * 100.0, 2) AS avg_utilization_pct,
    ROUND(AVG(w.picking_accuracy_rate) * 100.0, 2) AS avg_picking_accuracy_pct,
    ROUND(AVG(w.avg_processing_hours), 2) AS avg_processing_hours,
    SUM(w.orders_processed) AS total_orders_processed,
    ROUND(SUM(w.total_warehouse_cost_usd), 2) AS total_cost_usd,
    ROUND(SUM(w.budget_cost_usd), 2) AS total_budget_usd,
    ROUND(SUM(w.total_warehouse_cost_usd) / NULLIF(SUM(w.orders_processed), 0), 2) AS cost_per_order_usd,
    RANK() OVER (ORDER BY AVG(w.picking_accuracy_rate) DESC) AS accuracy_rank
FROM FactWarehouseOperations w
JOIN DimWarehouse d ON w.warehouse_id = d.warehouse_id
GROUP BY 1, 2, 3, 4;

-- 4. Inventory Latest Snapshot Summary by ABC-XYZ Segment
CREATE OR REPLACE VIEW analytics.v_inventory_abc_xyz AS
WITH latest AS (
    SELECT MAX(snapshot_date) AS max_dt FROM FactInventorySnapshots
)
SELECT
    i.abc_class,
    i.xyz_class,
    i.abc_xyz_segment,
    COUNT(*) AS sku_warehouse_pairs,
    SUM(i.closing_qty) AS total_on_hand_units,
    ROUND(SUM(i.inventory_value_usd), 2) AS inventory_value_usd,
    SUM(i.reorder_alert_flag) AS reorder_alerts,
    ROUND(AVG(i.stockout_probability) * 100.0, 2) AS avg_stockout_prob_pct
FROM FactInventorySnapshots i
JOIN latest l ON i.snapshot_date = l.max_dt
GROUP BY 1, 2, 3
ORDER BY i.abc_class, i.xyz_class;

-- 5. Procurement Spend & Contract Compliance
CREATE OR REPLACE VIEW analytics.v_procurement_analytics AS
SELECT
    STRFTIME(CAST(order_date AS DATE), '%Y-%m') AS po_month,
    category_name,
    COUNT(*) AS po_count,
    ROUND(SUM(total_po_value_usd), 2) AS total_spend_usd,
    ROUND(SUM(ppv_usd), 2) AS total_ppv_usd,
    ROUND(SUM(CASE WHEN is_maverick_spend THEN total_po_value_usd ELSE 0 END), 2) AS maverick_spend_usd,
    ROUND(AVG(CASE WHEN is_contract_compliant THEN 1.0 ELSE 0.0 END) * 100.0, 2) AS compliance_pct
FROM FactProcurement
GROUP BY 1, 2
ORDER BY 1, 4 DESC;

-- 6. Operational Cost Breakdown (Zero Double Counting)
CREATE OR REPLACE VIEW analytics.v_operational_cost_summary AS
SELECT
    cost_category,
    ROUND(SUM(actual_cost_usd), 2) AS actual_cost_usd,
    ROUND(SUM(budget_cost_usd), 2) AS budget_cost_usd,
    ROUND(SUM(actual_cost_usd - budget_cost_usd), 2) AS variance_usd,
    ROUND(SUM(actual_cost_usd) / NULLIF(SUM(SUM(actual_cost_usd)) OVER (), 0) * 100.0, 2) AS share_of_total_pct
FROM FactOperationalCosts
GROUP BY 1
ORDER BY actual_cost_usd DESC;
