# SupplySphere DAX Measure Catalog

Total non-duplicative DAX measures: **144**

| # | Folder | Measure | Format | Description | Dependencies |
|---:|---|---|---|---|---|
| 1 | 01 Executive KPIs | `Total Revenue` | `$#,0` | Total net order revenue (USD display basis). | `FactOrders[net_revenue_usd]` |
| 2 | 01 Executive KPIs | `Gross Sales` | `$#,0` | Gross sales before order discounts. | `FactOrders[gross_sales_usd]` |
| 3 | 01 Executive KPIs | `Total Orders` | `#,0` | Unique customer orders. | `FactOrders[order_key]` |
| 4 | 01 Executive KPIs | `Total Units Sold` | `#,0` | Total item units ordered. | `FactOrders[total_quantity]` |
| 5 | 01 Executive KPIs | `Gross Profit` | `$#,0` | Order profit (DataCo reported; Olist modeled proxy). | `FactOrders[profit_usd]` |
| 6 | 01 Executive KPIs | `Profit Margin %` | `0.0%` | Gross profit as % of net revenue. | `[Gross Profit], [Total Revenue]` |
| 7 | 01 Executive KPIs | `Total Discounts` | `$#,0` | Total order discounts in USD. | `FactOrders[discount_usd]` |
| 8 | 01 Executive KPIs | `Avg Order Value` | `$#,0.00` | Average net revenue per unique order. | `[Total Revenue], [Total Orders]` |
| 9 | 01 Executive KPIs | `Revenue YTD` | `$#,0` | Year-to-date cumulative revenue. | `[Total Revenue], DimDate[date]` |
| 10 | 01 Executive KPIs | `Revenue Previous Year` | `$#,0` | Prior-year revenue for same period. | `[Total Revenue], DimDate[date]` |
| 11 | 01 Executive KPIs | `Revenue YoY Growth %` | `+0.0%;-0.0%;0.0%` | Year-over-year revenue growth %. | `[Total Revenue], [Revenue Previous Year]` |
| 12 | 01 Executive KPIs | `Revenue MoM Growth %` | `+0.0%;-0.0%;0.0%` | Month-over-month revenue growth %. | `[Total Revenue], DimDate[date]` |
| 13 | 01 Executive KPIs | `Delivered Orders` | `#,0` | Orders with recorded delivery duration. | `FactOrders[actual_shipping_days]` |
| 14 | 01 Executive KPIs | `On-Time Delivery Rate` | `0.0%` | Share of delivered orders on time. | `FactOrders[is_on_time]` |
| 15 | 01 Executive KPIs | `Perfect Order Rate` | `0.0%` | On-time, non-cancelled, review>=4 where available. | `FactOrders[is_perfect_order]` |
| 16 | 01 Executive KPIs | `OTIF Rate (PO)` | `0.0%` | Synthetic supplier On-Time In-Full PO rate. | `FactProcurement[on_time_flag]` |
| 17 | 01 Executive KPIs | `Orders by Ship Date` | `#,0` | Orders evaluated via inactive Ship Date link. | `FactOrders[ship_date]` |
| 18 | 01 Executive KPIs | `Orders by Promised Date` | `#,0` | Orders evaluated via inactive Promised Date link. | `FactOrders[promised_delivery_date]` |
| 19 | 01 Executive KPIs | `Orders by Delivery Date` | `#,0` | Orders evaluated via inactive Delivery Date link. | `FactOrders[actual_delivery_date]` |
| 20 | 01 Executive KPIs | `Cumulative Revenue` | `$#,0` | Running total revenue over selected dates. | `[Total Revenue], DimDate[date]` |
| 21 | 02 Supplier Performance | `Active Suppliers` | `#,0` | Active suppliers in synthetic network. | `DimSupplier[supplier_id]` |
| 22 | 02 Supplier Performance | `Supplier OTD Rate` | `0.0%` | Average supplier on-time delivery rate. | `FactSupplierRisk[otd_rate]` |
| 23 | 02 Supplier Performance | `Supplier In-Full Rate` | `0.0%` | Average supplier in-full rate. | `FactSupplierRisk[in_full_rate]` |
| 24 | 02 Supplier Performance | `Supplier Defect Rate` | `0.00%` | Average supplier defect ratio. | `FactSupplierRisk[defect_rate]` |
| 25 | 02 Supplier Performance | `Avg Supplier Lead Time` | `0.0" d"` | Mean actual supplier lead time (days). | `FactSupplierRisk[avg_lead_time_days]` |
| 26 | 02 Supplier Performance | `Avg Lead Time CV` | `0.00` | Mean lead-time coefficient of variation. | `FactSupplierRisk[lead_time_cv]` |
| 27 | 02 Supplier Performance | `Supplier Compliance Rate` | `0.0%` | Average contract compliance rate. | `FactSupplierRisk[contract_compliance_rate]` |
| 28 | 02 Supplier Performance | `High-Risk Suppliers` | `#,0` | Suppliers scored High or Critical (>=50). | `FactSupplierRisk[risk_tier]` |
| 29 | 02 Supplier Performance | `Critical Suppliers` | `#,0` | Suppliers scored Critical (>=75). | `FactSupplierRisk[risk_tier]` |
| 30 | 02 Supplier Performance | `Supplier Risk Index` | `0.0` | Mean weighted heuristic risk score (0-100). | `FactSupplierRisk[supplier_risk_score]` |
| 31 | 02 Supplier Performance | `Supplier Weighted Risk` | `0.0` | Spend-weighted supplier risk index. | `FactSupplierRisk[supplier_risk_score]` |
| 32 | 02 Supplier Performance | `Supplier Spend Concentration Top 10%` | `0.0%` | Spend share in top 12 suppliers (~10%). | `FactSupplierRisk[total_spend_usd]` |
| 33 | 02 Supplier Performance | `Supplier Quality Pass Rate` | `0.0%` | Mean inbound lot inspection pass rate. | `FactSupplierRisk[pass_rate]` |
| 34 | 02 Supplier Performance | `Supplier Spend Share` | `0.0%` | Supplier share of total spend. | `FactSupplierRisk[total_spend_usd]` |
| 35 | 03 Inventory Optimization | `Inventory Value` | `$#,0` | Latest closing inventory value. | `FactInventorySnapshots[inventory_value_usd]` |
| 36 | 03 Inventory Optimization | `Available Stock Units` | `#,0` | Latest closing on-hand units. | `FactInventorySnapshots[closing_qty]` |
| 37 | 03 Inventory Optimization | `Inventory Demand Units` | `#,0` | Cumulative SKU demand units. | `FactInventorySnapshots[demand_qty]` |
| 38 | 03 Inventory Optimization | `Stockout Units` | `#,0` | Total unfulfilled units from stockouts. | `FactInventorySnapshots[stockout_units]` |
| 39 | 03 Inventory Optimization | `Stockout Rate` | `0.0%` | Stockout units / total demand units. | `[Stockout Units], [Inventory Demand Units]` |
| 40 | 03 Inventory Optimization | `Inventory Carrying Cost` | `$#,0` | Estimated holding cost (22%/yr proxy). | `FactInventorySnapshots[carrying_cost_usd]` |
| 41 | 03 Inventory Optimization | `Avg Inventory Value` | `$#,0` | Average monthly inventory valuation. | `FactInventorySnapshots[inventory_value_usd]` |
| 42 | 03 Inventory Optimization | `Inventory COGS Proxy` | `$#,0` | Cost of shipped inventory units. | `FactInventorySnapshots[shipped_qty]` |
| 43 | 03 Inventory Optimization | `Inventory Turnover` | `0.00"x"` | Annualized inventory turns. | `[Inventory COGS Proxy], [Avg Inventory Value]` |
| 44 | 03 Inventory Optimization | `Days Inventory Outstanding` | `0" d"` | Average days stock held. | `[Inventory Turnover]` |
| 45 | 03 Inventory Optimization | `Dead Stock Value` | `$#,0` | Value of dead-stock candidate SKUs. | `FactInventorySnapshots[is_dead_stock_candidate]` |
| 46 | 03 Inventory Optimization | `Excess Inventory Value` | `$#,0` | Stock exceeding ROP + EOQ. | `FactInventorySnapshots[closing_qty]` |
| 47 | 03 Inventory Optimization | `Reorder Alerts` | `#,0` | SKU-warehouse pairs at/below ROP. | `FactInventorySnapshots[reorder_alert_flag]` |
| 48 | 03 Inventory Optimization | `Total Safety Stock Units` | `#,0` | Aggregate safety stock (95% CSL). | `FactInventorySnapshots[safety_stock_qty]` |
| 49 | 03 Inventory Optimization | `Avg EOQ Units` | `#,0` | Average Economic Order Quantity. | `FactInventorySnapshots[eoq_qty]` |
| 50 | 03 Inventory Optimization | `Avg Stockout Probability` | `0.0%` | Mean lead-time stockout probability. | `FactInventorySnapshots[stockout_probability]` |
| 51 | 03 Inventory Optimization | `Recommended Order Qty` | `#,0` | Calculated replenishment suggestion. | `FactInventorySnapshots[recommended_order_qty]` |
| 52 | 03 Inventory Optimization | `Avg Inventory Age Days` | `0" d"` | Mean stock age in days. | `FactInventorySnapshots[avg_inventory_age_days]` |
| 53 | 03 Inventory Optimization | `Inbound Units (Movements)` | `#,0` | Inbound receipt units. | `FactInventoryMovements[quantity]` |
| 54 | 03 Inventory Optimization | `Outbound Units (Movements)` | `#,0` | Outbound fulfillment units. | `FactInventoryMovements[quantity]` |
| 55 | 04 Warehouse Analytics | `Active Warehouses` | `#,0` | Active synthetic hubs. | `DimWarehouse[warehouse_id]` |
| 56 | 04 Warehouse Analytics | `Storage Capacity` | `#,0` | Total storage unit capacity. | `DimWarehouse[storage_capacity_units]` |
| 57 | 04 Warehouse Analytics | `Avg Stored Units` | `#,0` | Average stored units. | `FactWarehouseOperations[stored_units]` |
| 58 | 04 Warehouse Analytics | `Warehouse Utilization` | `0.0%` | Average capacity utilization %. | `FactWarehouseOperations[utilization_rate]` |
| 59 | 04 Warehouse Analytics | `Picking Accuracy` | `0.00%` | Average order picking accuracy. | `FactWarehouseOperations[picking_accuracy_rate]` |
| 60 | 04 Warehouse Analytics | `Avg Processing Hours` | `0.0" h"` | Average order processing time (hrs). | `FactWarehouseOperations[avg_processing_hours]` |
| 61 | 04 Warehouse Analytics | `Warehouse Throughput` | `#,0` | Total outbound units shipped. | `FactWarehouseOperations[outbound_units]` |
| 62 | 04 Warehouse Analytics | `Warehouse Inbound Units` | `#,0` | Total inbound units received. | `FactWarehouseOperations[inbound_units]` |
| 63 | 04 Warehouse Analytics | `Warehouse Orders Processed` | `#,0` | Total orders processed. | `FactWarehouseOperations[orders_processed]` |
| 64 | 04 Warehouse Analytics | `Total Warehouse Cost` | `$#,0` | Total synthetic warehouse cost. | `FactWarehouseOperations[total_warehouse_cost_usd]` |
| 65 | 04 Warehouse Analytics | `Warehouse Cost per Order` | `$#,0.00` | Warehouse cost per order. | `[Total Warehouse Cost]` |
| 66 | 04 Warehouse Analytics | `Warehouse Fulfillment Rate` | `0.0%` | On-time warehouse fulfillment rate. | `FactWarehouseOperations[orders_fulfilled_on_time]` |
| 67 | 05 Logistics & Transport | `Total Shipments` | `#,0` | Total shipments. | `FactShipments[shipment_id]` |
| 68 | 05 Logistics & Transport | `Total Freight Cost` | `$#,0` | Total freight cost (Olist actual; DataCo est.). | `FactShipments[freight_usd]` |
| 69 | 05 Logistics & Transport | `Cost per Shipment` | `$#,0.00` | Freight cost per shipment. | `[Total Freight Cost], [Total Shipments]` |
| 70 | 05 Logistics & Transport | `Avg Transit Time` | `0.0" d"` | Average actual transit duration. | `FactShipments[actual_shipping_days]` |
| 71 | 05 Logistics & Transport | `On-Time Shipment Rate` | `0.0%` | On-time shipment share. | `FactShipments[is_on_time]` |
| 72 | 05 Logistics & Transport | `Delayed Shipments` | `#,0` | Count of late shipments. | `FactShipments[is_late_delivery]` |
| 73 | 05 Logistics & Transport | `Late Delivery Rate` | `0.0%` | Share of delivered shipments delayed. | `[Delayed Shipments]` |
| 74 | 05 Logistics & Transport | `Avg Delay Days` | `0.0" d"` | Mean days late for delayed shipments. | `FactShipments[delay_days]` |
| 75 | 05 Logistics & Transport | `Estimated Carbon Emissions (kg)` | `#,0` | Modeled CO2e emissions (kg). | `FactShipments[estimated_co2_kg]` |
| 76 | 05 Logistics & Transport | `Freight % of Revenue` | `0.0%` | Freight relative to revenue. | `[Total Freight Cost], [Total Revenue]` |
| 77 | 05 Logistics & Transport | `Avg Est Route Distance (km)` | `#,0" km"` | Mean estimated route distance. | `FactShipments[estimated_distance_km]` |
| 78 | 06 Procurement Intelligence | `Total Procurement Spend` | `$#,0` | Total actual PO spend (synthetic). | `FactProcurement[total_po_value_usd]` |
| 79 | 06 Procurement Intelligence | `Standard PO Value` | `$#,0` | Baseline standard PO value. | `FactProcurement[standard_po_value_usd]` |
| 80 | 06 Procurement Intelligence | `Purchase Orders` | `#,0` | Total purchase orders. | `FactProcurement[po_id]` |
| 81 | 06 Procurement Intelligence | `Avg PO Value` | `$#,0` | Average spend per PO. | `[Total Procurement Spend]` |
| 82 | 06 Procurement Intelligence | `Purchase Price Variance` | `+$#,0;-$#,0;$0` | Actual minus standard PO spend. | `FactProcurement[ppv_usd]` |
| 83 | 06 Procurement Intelligence | `PPV %` | `+0.0%;-0.0%;0.0%` | PPV as % of standard value. | `[Purchase Price Variance]` |
| 84 | 06 Procurement Intelligence | `Procurement Savings` | `$#,0` | Favorable variance savings. | `[Purchase Price Variance]` |
| 85 | 06 Procurement Intelligence | `Contract Compliance %` | `0.0%` | Share of POs under contract. | `FactProcurement[is_contract_compliant]` |
| 86 | 06 Procurement Intelligence | `Maverick Spend` | `$#,0` | Off-contract PO spend. | `FactProcurement[is_maverick_spend]` |
| 87 | 06 Procurement Intelligence | `Maverick Spend %` | `0.0%` | Off-contract share of spend. | `[Maverick Spend]` |
| 88 | 06 Procurement Intelligence | `Avg Predicted Lead Time` | `0.0" d"` | ML-predicted PO lead time. | `FactProcurement[predicted_lead_time_days]` |
| 89 | 07 Demand Forecasting | `Historical Demand` | `#,0` | Observed historical weekly demand. | `FactDemandForecast[actual_demand]` |
| 90 | 07 Demand Forecasting | `Forecast Demand` | `#,0` | Total forecasted unit demand. | `FactDemandForecast[forecast_demand]` |
| 91 | 07 Demand Forecasting | `Forecast Demand 30D` | `#,0` | 30-day demand forecast. | `FactDemandForecast[horizon_days]` |
| 92 | 07 Demand Forecasting | `Forecast Demand 60D` | `#,0` | 60-day cumulative forecast. | `FactDemandForecast[horizon_days]` |
| 93 | 07 Demand Forecasting | `Forecast Demand 90D` | `#,0` | 90-day cumulative forecast. | `FactDemandForecast[horizon_days]` |
| 94 | 07 Demand Forecasting | `Forecast Accuracy %` | `0.0%` | Validation accuracy (1 - WAPE). | `FactDemandForecast[forecast_accuracy]` |
| 95 | 07 Demand Forecasting | `Forecast WAPE %` | `0.0%` | Chronological holdout WAPE. | `FactDemandForecast[validation_wape]` |
| 96 | 07 Demand Forecasting | `Forecast Bias %` | `+0.0%;-0.0%;0.0%` | Signed validation bias. | `FactDemandForecast[validation_bias]` |
| 97 | 07 Demand Forecasting | `Forecast Growth %` | `+0.0%;-0.0%;0.0%` | Projected weekly growth vs actuals. | `[Historical Demand], [Forecast Demand]` |
| 98 | 07 Demand Forecasting | `Rolling 30-Day Demand` | `#,0` | Trailing 30-day demand. | `[Total Units Sold]` |
| 99 | 07 Demand Forecasting | `Rolling 90-Day Demand` | `#,0` | Trailing 90-day demand. | `[Total Units Sold]` |
| 100 | 08 Delay Prediction ML | `Scored Holdout Shipments` | `#,0` | Holdout order items scored by ML. | `FactDelayPredictions[order_item_key]` |
| 101 | 08 Delay Prediction ML | `Avg Delay Probability` | `0.0%` | Mean predicted delay probability. | `FactDelayPredictions[predicted_delay_prob]` |
| 102 | 08 Delay Prediction ML | `Predicted High-Risk Shipments` | `#,0` | Shipments with delay prob >= 55%. | `FactDelayPredictions[predicted_late_flag]` |
| 103 | 08 Delay Prediction ML | `Estimated Delay-Related Cost` | `$#,0` | Probability-weighted delay cost. | `FactDelayPredictions[estimated_delay_cost_usd]` |
| 104 | 08 Delay Prediction ML | `Model Precision` | `0.0%` | Champion model holdout precision. | `FactDelayPredictions[model_precision]` |
| 105 | 08 Delay Prediction ML | `Model Recall` | `0.0%` | Champion model holdout recall. | `FactDelayPredictions[model_recall]` |
| 106 | 08 Delay Prediction ML | `Model ROC-AUC` | `0.000` | Champion model holdout ROC-AUC. | `FactDelayPredictions[model_roc_auc]` |
| 107 | 09 Risk Assessment | `Overall Risk Index` | `0.0` | Composite heuristic risk index (0-100). | `[Supplier Risk Index]` |
| 108 | 09 Risk Assessment | `Disruption Events` | `#,0` | Logged disruption events. | `FactDisruptionEvents[event_id]` |
| 109 | 09 Risk Assessment | `Active Disruptions` | `#,0` | Active or escalated disruptions. | `FactDisruptionEvents[mitigation_status]` |
| 110 | 09 Risk Assessment | `Critical Disruptions` | `#,0` | Critical severity disruptions. | `FactDisruptionEvents[severity_level]` |
| 111 | 09 Risk Assessment | `Total Financial Exposure` | `$#,0` | Simulated disruption exposure. | `FactDisruptionEvents[estimated_financial_exposure_usd]` |
| 112 | 09 Risk Assessment | `Avg Disruption Duration` | `0.0" d"` | Average event duration (days). | `FactDisruptionEvents[duration_days]` |
| 113 | 09 Risk Assessment | `Avg Disruption Impact` | `0.00" / 5"` | Average disruption impact score. | `FactDisruptionEvents[impact_score]` |
| 114 | 10 Operational Costs | `Total Operational Cost` | `$#,0` | Non-duplicated sum of ops costs. | `FactOperationalCosts[actual_cost_usd]` |
| 115 | 10 Operational Costs | `Operational Cost Budget` | `$#,0` | Budgeted ops cost baseline. | `FactOperationalCosts[budget_cost_usd]` |
| 116 | 10 Operational Costs | `Cost Variance` | `+$#,0;-$#,0;$0` | Actual minus budget cost. | `[Total Operational Cost]` |
| 117 | 10 Operational Costs | `Cost Variance %` | `+0.0%;-0.0%;0.0%` | Cost variance % vs budget. | `[Cost Variance]` |
| 118 | 10 Operational Costs | `Cost per Order (Total)` | `$#,0.00` | Total ops cost per order. | `[Total Operational Cost]` |
| 119 | 10 Operational Costs | `Warehouse Ops Cost Share` | `0.0%` | Warehouse share of ops cost. | `FactOperationalCosts[cost_category]` |
| 120 | 10 Operational Costs | `Procurement Cost Share` | `0.0%` | Procurement share of ops cost. | `FactOperationalCosts[cost_category]` |
| 121 | 10 Operational Costs | `Logistics Cost Share` | `0.0%` | Freight share of ops cost. | `FactOperationalCosts[cost_category]` |
| 122 | 10 Operational Costs | `Cost MoM Growth %` | `+0.0%;-0.0%;0.0%` | MoM operational cost growth. | `[Total Operational Cost]` |
| 123 | 11 Geographic Intelligence | `Countries Served` | `#,0` | Distinct destination countries. | `DimGeography[country]` |
| 124 | 11 Geographic Intelligence | `Cities Served` | `#,0` | Distinct destination cities. | `DimGeography[city]` |
| 125 | 11 Geographic Intelligence | `Regional Revenue Share %` | `0.0%` | Region share of revenue. | `[Total Revenue]` |
| 126 | 11 Geographic Intelligence | `Regional OTD Rank` | `#,0` | Regional OTD dense rank. | `[On-Time Delivery Rate]` |
| 127 | 12 Scenario Simulation | `Demand Growth Param` | `+0.0%;-0.0%;0.0%` | Selected demand growth shock. | `Param_DemandGrowth[Value]` |
| 128 | 12 Scenario Simulation | `Fuel Increase Param` | `+0.0%;-0.0%;0.0%` | Selected fuel price shock. | `Param_FuelIncrease[Value]` |
| 129 | 12 Scenario Simulation | `Transport Cost Param` | `+0.0%;-0.0%;0.0%` | Selected transport cost shock. | `Param_TransportIncrease[Value]` |
| 130 | 12 Scenario Simulation | `Warehouse Cost Param` | `+0.0%;-0.0%;0.0%` | Selected warehouse cost shock. | `Param_WarehouseIncrease[Value]` |
| 131 | 12 Scenario Simulation | `Lead Time Increase Param` | `+0.0%;-0.0%;0.0%` | Selected lead-time shock. | `Param_LeadTimeIncrease[Value]` |
| 132 | 12 Scenario Simulation | `Delay Reduction Param` | `+0.0%;-0.0%;0.0%` | Selected delay reduction target. | `Param_DelayReduction[Value]` |
| 133 | 12 Scenario Simulation | `Projected Revenue` | `$#,0` | Simulated revenue. | `[Total Revenue]` |
| 134 | 12 Scenario Simulation | `Projected Logistics Cost` | `$#,0` | Simulated freight expense. | `[Total Freight Cost]` |
| 135 | 12 Scenario Simulation | `Projected Operational Cost` | `$#,0` | Simulated combined ops cost. | `[Total Warehouse Cost]` |
| 136 | 12 Scenario Simulation | `Projected Profit` | `$#,0` | Simulated profit impact. | `[Gross Profit]` |
| 137 | 12 Scenario Simulation | `Projected Profit Margin %` | `0.0%` | Simulated profit margin. | `[Projected Profit]` |
| 138 | 12 Scenario Simulation | `Scenario Cost Savings` | `$#,0` | Simulated delay reduction savings. | `[Estimated Delay-Related Cost]` |
| 139 | 12 Scenario Simulation | `Scenario Safety Stock` | `#,0` | Simulated required safety stock. | `[Total Safety Stock Units]` |
| 140 | 12 Scenario Simulation | `Scenario Risk Score` | `0.0` | Simulated composite risk index. | `[Overall Risk Index]` |
| 141 | 13 UI & Formatting | `OTD Status Color` | `@` | Conditional color for OTD. | `[On-Time Delivery Rate]` |
| 142 | 13 UI & Formatting | `Risk Status Color` | `@` | Conditional color for risk. | `[Supplier Risk Index]` |
| 143 | 13 UI & Formatting | `Executive Dynamic Title` | `@` | Dynamic header title. | `DimSourceSystem[source_system_name]` |
| 144 | 13 UI & Formatting | `Data Provenance Notice` | `@` | Data provenance banner text. | `None` |