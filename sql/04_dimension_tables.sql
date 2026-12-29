-- ============================================================================
-- SupplySphere SQL Analytical Layer - 04: Dimension Analytics & Cohorts
-- ============================================================================

CREATE OR REPLACE VIEW analytics.v_customer_cohort_summary AS
WITH first_order AS (
    SELECT
        customer_key,
        source_system_id,
        STRFTIME(MIN(CAST(order_date AS DATE)), '%Y-%m') AS cohort_month
    FROM FactOrders
    GROUP BY 1, 2
),
cohort_activity AS (
    SELECT
        f.cohort_month,
        o.source_system_id,
        STRFTIME(CAST(o.order_date AS DATE), '%Y-%m') AS activity_month,
        COUNT(DISTINCT o.customer_key) AS active_customers,
        ROUND(SUM(o.net_revenue_usd), 2) AS cohort_revenue_usd
    FROM FactOrders o
    JOIN first_order f ON o.customer_key = f.customer_key
    GROUP BY 1, 2, 3
)
SELECT
    cohort_month,
    source_system_id,
    activity_month,
    active_customers,
    cohort_revenue_usd,
    FIRST_VALUE(active_customers) OVER (
        PARTITION BY source_system_id, cohort_month ORDER BY activity_month
    ) AS cohort_size,
    ROUND(active_customers * 100.0 / NULLIF(FIRST_VALUE(active_customers) OVER (
        PARTITION BY source_system_id, cohort_month ORDER BY activity_month
    ), 0), 2) AS retention_pct
FROM cohort_activity;
