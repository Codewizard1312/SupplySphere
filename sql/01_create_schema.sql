-- ============================================================================
-- SupplySphere SQL Analytical Layer - 01: Schema Creation & Documentation
-- Database: DuckDB (local analytical backend, zero cloud cost)
-- ============================================================================

CREATE SCHEMA IF NOT EXISTS analytics;

-- Note: Core star-schema tables (12 Dimensions + 13 Facts) are materialized
-- into the main schema by src/preprocessing/gold_builder.py.
-- This script creates audit/metadata registry tables and validates availability.

CREATE TABLE IF NOT EXISTS analytics.table_registry (
    table_name       VARCHAR PRIMARY KEY,
    table_role       VARCHAR NOT NULL, -- 'Dimension' | 'Fact' | 'ML Support'
    grain_desc       VARCHAR NOT NULL,
    data_origin      VARCHAR NOT NULL, -- 'Real (DataCo)' | 'Real (Olist)' | 'Mixed Real' | 'Synthetic'
    primary_key      VARCHAR NOT NULL
);

INSERT OR REPLACE INTO analytics.table_registry VALUES
('DimDate',                 'Dimension', 'One row per calendar day', 'Generated Calendar', 'date_key'),
('DimProduct',              'Dimension', 'One row per unique SKU (source-prefixed)', 'Mixed Real (DC-/OL-)', 'product_key'),
('DimProductCategory',      'Dimension', 'One row per product category', 'Conformed Label', 'category_key'),
('DimCustomer',             'Dimension', 'One row per customer (source-prefixed)', 'Mixed Real (DC-/OL-)', 'customer_key'),
('DimSupplier',             'Dimension', 'One row per supplier + active contract', 'Synthetic (SYN_OPS)', 'supplier_id'),
('DimWarehouse',            'Dimension', 'One row per distribution hub', 'Synthetic (SYN_OPS)', 'warehouse_id'),
('DimGeography',            'Dimension', 'One row per Region-Country-State-City', 'Mixed Real', 'geo_key'),
('DimShippingMode',         'Dimension', 'One row per shipping tier', 'Conformed Label', 'shipping_mode_key'),
('DimCarrier',              'Dimension', 'One row per carrier', 'Synthetic (SYN_OPS)', 'carrier_id'),
('DimSourceSystem',         'Dimension', 'One row per source system lineage', 'Metadata', 'source_system_id'),
('DimRiskCategory',         'Dimension', 'One row per enterprise risk domain', 'Metadata', 'risk_category_id'),
('DimCurrency',             'Dimension', 'One row per reporting/native currency', 'Metadata', 'currency_code'),
('FactOrders',              'Fact',      'One row per unique customer order', 'Mixed Real (DC-/OL-)', 'order_key'),
('FactOrderItems',          'Fact',      'One row per order line item', 'Mixed Real (DC-/OL-)', 'order_item_key'),
('FactShipments',           'Fact',      'One row per shipment (order-level)', 'Mixed Real + Est. CO2', 'shipment_id'),
('FactInventorySnapshots',  'Fact',      'One row per SKU x Warehouse x Month', 'Synthetic (SYN_OPS)', 'composite'),
('FactInventoryMovements',  'Fact',      'One row per inbound/outbound movement', 'Synthetic (SYN_OPS)', 'movement_id'),
('FactProcurement',         'Fact',      'One row per purchase order', 'Synthetic (SYN_OPS)', 'po_id'),
('FactWarehouseOperations', 'Fact',      'One row per Warehouse x Month', 'Synthetic (SYN_OPS)', 'composite'),
('FactSupplierPerformance', 'Fact',      'One row per Supplier x Category x Month', 'Synthetic (SYN_OPS)', 'composite'),
('FactOperationalCosts',    'Fact',      'One row per Cost Category x Warehouse x Month', 'Synthetic (SYN_OPS)', 'composite'),
('FactDemandForecast',      'Fact',      'One row per Date x Source x Category x Type', 'ML Forecast (Real Data)', 'composite'),
('FactDelayPredictions',    'Fact',      'One row per holdout order item scored', 'ML Prediction (Real Data)', 'order_item_key'),
('FactSupplierRisk',        'Fact',      'One row per supplier weighted risk profile', 'Heuristic Risk Score', 'supplier_id'),
('FactDisruptionEvents',    'Fact',      'One row per simulated disruption event', 'Synthetic (SYN_OPS)', 'event_id');
