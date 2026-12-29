-- ============================================================================
-- SupplySphere SQL Analytical Layer - 03: Fact Enrichments & Rolling KPIs
-- ============================================================================

CREATE OR REPLACE VIEW analytics.v_monthly_executive_kpis AS
WITH monthly AS (
    SELECT
        STRFTIME(CAST(order_date AS DATE), '%Y-%m') AS year_month,
        source_system_id,
        COUNT(DISTINCT order_key) AS total_orders,
        SUM(total_quantity) AS total_units,
        ROUND(SUM(net_revenue_usd), 2) AS revenue_usd,
        ROUND(SUM(profit_usd), 2) AS profit_usd,
        ROUND(SUM(freight_usd), 2) AS freight_usd,
        ROUND(AVG(CASE WHEN actual_shipping_days IS NOT NULL THEN is_on_time END) * 100.0, 2) AS otd_rate_pct,
        ROUND(AVG(CASE WHEN actual_shipping_days IS NOT NULL THEN is_perfect_order END) * 100.0, 2) AS perfect_order_pct
    FROM FactOrders
    GROUP BY 1, 2
)
SELECT
    year_month,
    source_system_id,
    total_orders,
    total_units,
    revenue_usd,
    profit_usd,
    ROUND(profit_usd / NULLIF(revenue_usd, 0) * 100.0, 2) AS profit_margin_pct,
    freight_usd,
    otd_rate_pct,
    perfect_order_pct,
    ROUND(AVG(revenue_usd) OVER (
        PARTITION BY source_system_id ORDER BY year_month ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ), 2) AS revenue_3m_rolling_avg,
    ROUND(SUM(revenue_usd) OVER (
        PARTITION BY source_system_id ORDER BY year_month ROWS UNBOUNDED PRECEDING
    ), 2) AS cumulative_revenue_usd,
    ROUND((revenue_usd - LAG(revenue_usd) OVER (PARTITION BY source_system_id ORDER BY year_month))
          / NULLIF(LAG(revenue_usd) OVER (PARTITION BY source_system_id ORDER BY year_month), 0) * 100.0, 2) AS mom_revenue_growth_pct
FROM monthly
ORDER BY source_system_id, year_month;
