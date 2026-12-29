-- ============================================================================
-- SupplySphere SQL Analytical Layer - 06: Data Quality Validation Queries
-- ============================================================================

-- 1. Check PK duplicates across orders and items
SELECT 'FactOrders_dup_pk' AS check_name, COUNT(*) - COUNT(DISTINCT order_key) AS issue_count FROM FactOrders
UNION ALL
SELECT 'FactOrderItems_dup_pk', COUNT(*) - COUNT(DISTINCT order_item_key) FROM FactOrderItems
UNION ALL
SELECT 'FactShipments_dup_pk', COUNT(*) - COUNT(DISTINCT shipment_id) FROM FactShipments
UNION ALL
SELECT 'FactProcurement_dup_pk', COUNT(*) - COUNT(DISTINCT po_id) FROM FactProcurement
UNION ALL
SELECT 'Negative_Revenue_Orders', COUNT(*) FROM FactOrders WHERE net_revenue_usd < 0
UNION ALL
SELECT 'Negative_Op_Costs', COUNT(*) FROM FactOperationalCosts WHERE actual_cost_usd < 0
UNION ALL
SELECT 'Invalid_Delay_Probs', COUNT(*) FROM FactDelayPredictions WHERE predicted_delay_prob < 0 OR predicted_delay_prob > 1
UNION ALL
SELECT 'Invalid_Risk_Scores', COUNT(*) FROM FactSupplierRisk WHERE supplier_risk_score < 0 OR supplier_risk_score > 100
UNION ALL
SELECT 'Source_ID_Leak_DataCo', COUNT(*) FROM FactOrders WHERE source_system_id = 'DATACO' AND order_key NOT LIKE 'DC-%'
UNION ALL
SELECT 'Source_ID_Leak_Olist', COUNT(*) FROM FactOrders WHERE source_system_id = 'OLIST' AND order_key NOT LIKE 'OL-%';
