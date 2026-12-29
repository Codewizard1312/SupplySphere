-- ============================================================================
-- SupplySphere SQL Analytical Layer - 02: Data Transformation Views
-- ============================================================================

CREATE OR REPLACE VIEW analytics.v_clean_orders AS
SELECT
    o.order_key,
    o.source_system_id,
    o.order_date,
    EXTRACT(YEAR FROM CAST(o.order_date AS DATE)) AS order_year,
    STRFTIME(CAST(o.order_date AS DATE), '%Y-%m') AS order_month,
    o.customer_key,
    o.geo_key,
    o.shipping_mode_key,
    o.carrier_id,
    o.warehouse_id,
    o.currency_code,
    o.total_quantity,
    o.net_revenue_usd,
    o.profit_usd,
    o.freight_usd,
    o.scheduled_shipping_days,
    o.actual_shipping_days,
    o.delay_days,
    o.is_late_delivery,
    o.is_on_time,
    o.is_perfect_order,
    CASE
        WHEN o.actual_shipping_days IS NULL THEN 'Not Delivered'
        WHEN o.is_on_time = 1 THEN 'On Time'
        WHEN o.delay_days <= 2 THEN 'Minor Delay (1-2d)'
        WHEN o.delay_days <= 5 THEN 'Moderate Delay (3-5d)'
        ELSE 'Severe Delay (>5d)'
    END AS delivery_bucket
FROM FactOrders o;
