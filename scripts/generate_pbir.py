"""Generate SupplySphere.pbip and SupplySphere.Report in native PBIR 2.x format."""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts.pbir_helpers import (
    ACCENT,
    ACCENT_BLUE,
    SIDEBAR_BG,
    TEXT_MUTED,
    TEXT_PRIMARY,
    THEME_BG,
    make_bookmark_button,
    make_chart,
    make_kpi_card,
    make_nav_button,
    make_rect,
    make_slicer,
    make_table,
    make_textbox,
)

PBI_DIR = ROOT / "powerbi"
REPORT_DIR = PBI_DIR / "SupplySphere.Report"
DEF_DIR = REPORT_DIR / "definition"
PAGES_DIR = DEF_DIR / "pages"
BM_DIR = DEF_DIR / "bookmarks"

PAGE_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/page/2.0.0/schema.json"
PAGES_META_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/pagesMetadata/1.0.0/schema.json"
REPORT_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/report/3.0.0/schema.json"
VERSION_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/versionMetadata/1.0.0/schema.json"
BM_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmark/1.4.0/schema.json"
BMS_META_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/bookmarksMetadata/1.0.0/schema.json"

PAGES: list[tuple[str, str, str]] = [
    ("p01_exec", "Executive Command", "01 Executive"),
    ("p02_supplier", "Supplier Performance", "02 Suppliers"),
    ("p03_inventory", "Inventory Optimization", "03 Inventory"),
    ("p04_warehouse", "Warehouse Analytics", "04 Warehouses"),
    ("p05_logistics", "Logistics & Transport", "05 Logistics"),
    ("p06_procurement", "Procurement Intel", "06 Procurement"),
    ("p07_forecast", "Demand Forecasting", "07 Forecasting"),
    ("p08_delay", "Shipment Delay ML", "08 Delay ML"),
    ("p09_risk", "Risk Assessment", "09 Risk Matrix"),
    ("p10_cost", "Operational Costs", "10 Costs"),
    ("p11_geo", "Geographic Intel", "11 Geography"),
    ("p12_scenario", "Scenario Simulation", "12 Scenarios"),
]

CX = 216
CW = 1368


def _sidebar_and_header(active_id: str, title: str, subtitle: str, show_std_slicers: bool = True,
                        reset_bm_id: str = "bm_reset_filters") -> list[dict[str, Any]]:
    vs: list[dict[str, Any]] = []
    z = 1
    vs.append(make_rect(0, 0, 200, 900, z, SIDEBAR_BG, "#1E2F4A", 0)); z += 1
    vs.append(make_textbox(14, 16, 174, 30, z, "SUPPLYSPHERE", font_size=15, color=ACCENT, bold=True, bg=SIDEBAR_BG)); z += 1
    vs.append(make_textbox(14, 44, 174, 18, z, "Global Supply Chain Intel", font_size=8, color=TEXT_MUTED, bg=SIDEBAR_BG)); z += 1
    vs.append(make_rect(14, 68, 172, 1, z, "#1E2F4A", "#1E2F4A", 0)); z += 1
    ny = 80
    for pid, _full, short in PAGES:
        vs.append(make_nav_button(12, ny, 176, 36, z, short, pid, active=(pid == active_id))); z += 1
        ny += 42
    vs.append(make_bookmark_button(12, 796, 176, 32, z, "Reset Filters", reset_bm_id)); z += 1
    vs.append(make_textbox(12, 838, 176, 52, z, "Real: DataCo + Olist\nSynthetic: Ops/Inv/POs\nBRL->USD ~3.50 proxy", font_size=7, color=TEXT_MUTED, bg=SIDEBAR_BG)); z += 1
    vs.append(make_textbox(CX, 14, 720, 32, z, title, font_size=18, color=TEXT_PRIMARY, bold=True)); z += 1
    vs.append(make_textbox(CX, 44, 720, 18, z, subtitle, font_size=8, color=TEXT_MUTED)); z += 1
    if show_std_slicers:
        vs.append(make_slicer(970, 14, 195, 52, z, "DimSourceSystem", "source_system_name", "Source System")); z += 1
        vs.append(make_slicer(1178, 14, 195, 52, z, "DimGeography", "region", "Region")); z += 1
        vs.append(make_slicer(1386, 14, 198, 52, z, "DimDate", "year", "Year")); z += 1
    return vs


def _kpi_row(kpis: list[tuple[str, str]], y: float = 78, h: float = 88) -> list[dict[str, Any]]:
    n = len(kpis)
    gap = 12
    w = (CW - gap * (n - 1)) / n
    return [make_kpi_card(CX + i * (w + gap), y, w, h, 200 + i, meas, label, accent=(ACCENT if i % 2 == 0 else ACCENT_BLUE))
            for i, (meas, label) in enumerate(kpis)]


def _build_page_visuals(pid: str) -> list[dict[str, Any]]:
    if pid == "p01_exec":
        v = _sidebar_and_header(pid, "Executive Command Centre", "Global revenue, fulfillment reliability, profit & enterprise risk overview")
        v += _kpi_row([("Total Revenue", "Total Revenue"), ("Total Orders", "Total Orders"), ("Gross Profit", "Gross Profit"),
                       ("Profit Margin %", "Profit Margin %"), ("On-Time Delivery Rate", "On-Time Delivery %"),
                       ("Perfect Order Rate", "Perfect Order %"), ("Supplier Risk Index", "Supplier Risk Idx")])
        v.append(make_chart(CX, 180, 740, 330, 300, "lineChart", "Monthly Revenue & Profit Trend", ("DimDate", "year_month"), ["Total Revenue", "Gross Profit"]))
        v.append(make_chart(CX + 754, 180, 614, 330, 301, "clusteredBarChart", "Regional Revenue & Profit", ("DimGeography", "region"), ["Total Revenue", "Gross Profit"]))
        v.append(make_chart(CX, 524, 430, 356, 302, "donutChart", "Revenue by Source System", ("DimSourceSystem", "source_system_name"), ["Total Revenue"]))
        v.append(make_chart(CX + 444, 524, 450, 356, 303, "clusteredColumnChart", "Order Delivery Status Distribution", ("FactOrders", "delivery_status"), ["Total Orders"]))
        v.append(make_table(CX + 908, 524, 460, 356, 304, "Executive Region Scorecard", [
            ("DimGeography", "region", False), ("_Measures", "Total Orders", True), ("_Measures", "On-Time Delivery Rate", True), ("_Measures", "Profit Margin %", True)]))
        return v
    if pid == "p02_supplier":
        v = _sidebar_and_header(pid, "Supplier Performance & Reliability", "Synthetic supplier network — configurable weighted risk index (0-100)", show_std_slicers=False)
        v += [make_slicer(970, 14, 195, 52, 120, "DimSupplier", "region", "Supplier Region"),
              make_slicer(1178, 14, 195, 52, 121, "DimSupplier", "supplier_tier", "Supplier Tier"),
              make_slicer(1386, 14, 198, 52, 122, "FactSupplierRisk", "risk_tier", "Risk Tier")]
        v += _kpi_row([("Active Suppliers", "Active Suppliers"), ("Supplier OTD Rate", "Supplier OTD %"), ("Supplier Defect Rate", "Defect Rate %"),
                       ("Avg Supplier Lead Time", "Avg Lead Time"), ("Supplier Compliance Rate", "Compliance %"),
                       ("High-Risk Suppliers", "High-Risk Count"), ("Supplier Weighted Risk", "Weighted Risk")])
        v.append(make_chart(CX, 180, 678, 335, 300, "scatterChart", "Quality vs OTD (Size = Spend)", ("DimSupplier", "supplier_name"), ["Total Procurement Spend"], ("FactSupplierRisk", "risk_tier"), "Supplier OTD Rate", "Supplier Quality Pass Rate"))
        v.append(make_chart(CX + 692, 180, 676, 335, 301, "clusteredColumnChart", "Spend by Supplier Country", ("DimSupplier", "country"), ["Total Procurement Spend"]))
        v.append(make_table(CX, 529, 820, 351, 302, "Supplier Scorecard (Drill-through to Profile)", [
            ("DimSupplier", "supplier_name", False), ("DimSupplier", "country", False), ("FactSupplierRisk", "risk_tier", False),
            ("_Measures", "Supplier OTD Rate", True), ("_Measures", "Supplier Defect Rate", True), ("_Measures", "Supplier Risk Index", True)]))
        v.append(make_chart(CX + 834, 529, 534, 351, 303, "donutChart", "Suppliers by Risk Tier", ("FactSupplierRisk", "risk_tier"), ["Active Suppliers"]))
        return v
    if pid == "p03_inventory":
        v = _sidebar_and_header(pid, "Inventory Optimization", "Synthetic snapshots — ABC/XYZ segmentation, EOQ, safety stock & reorder alerts", show_std_slicers=False)
        v += [make_slicer(970, 14, 195, 52, 120, "FactInventorySnapshots", "abc_class", "ABC Class"),
              make_slicer(1178, 14, 195, 52, 121, "FactInventorySnapshots", "xyz_class", "XYZ Class"),
              make_slicer(1386, 14, 198, 52, 122, "DimWarehouse", "warehouse_name", "Warehouse")]
        v += _kpi_row([("Inventory Value", "Inventory Value"), ("Available Stock Units", "On-Hand Units"), ("Stockout Rate", "Stockout Rate"),
                       ("Inventory Turnover", "Turnover"), ("Days Inventory Outstanding", "DIO (Days)"),
                       ("Dead Stock Value", "Dead Stock"), ("Reorder Alerts", "Reorder Alerts")])
        v.append(make_chart(CX, 180, 700, 335, 300, "lineChart", "Monthly Closing Stock & Carrying Cost", ("DimDate", "year_month"), ["Available Stock Units", "Inventory Carrying Cost"]))
        v.append(make_chart(CX + 714, 180, 654, 335, 301, "clusteredColumnChart", "Inventory Value by ABC-XYZ Segment", ("FactInventorySnapshots", "abc_xyz_segment"), ["Inventory Value"]))
        v.append(make_table(CX, 529, 860, 351, 302, "Reorder Recommendations (Advisory Only)", [
            ("FactInventorySnapshots", "product_key", False), ("FactInventorySnapshots", "abc_xyz_segment", False),
            ("_Measures", "Available Stock Units", True), ("_Measures", "Total Safety Stock Units", True),
            ("_Measures", "Recommended Order Qty", True), ("_Measures", "Avg Stockout Probability", True)]))
        v.append(make_chart(CX + 874, 529, 494, 351, 303, "clusteredBarChart", "Reorder Alerts by Category", ("FactInventorySnapshots", "category_name"), ["Reorder Alerts"]))
        return v
    if pid == "p04_warehouse":
        v = _sidebar_and_header(pid, "Warehouse Analytics", "Synthetic global hubs — utilization, picking accuracy & unit economics", show_std_slicers=False)
        v += [make_slicer(970, 14, 195, 52, 120, "DimWarehouse", "region", "Hub Region"),
              make_slicer(1178, 14, 195, 52, 121, "DimWarehouse", "automation_tier", "Automation Tier"),
              make_slicer(1386, 14, 198, 52, 122, "DimDate", "year", "Year")]
        v += _kpi_row([("Active Warehouses", "Active Hubs"), ("Warehouse Utilization", "Utilization %"), ("Picking Accuracy", "Picking Acc. %"),
                       ("Avg Processing Hours", "Avg Proc. Hrs"), ("Warehouse Throughput", "Throughput"),
                       ("Warehouse Cost per Order", "Cost / Order"), ("Warehouse Fulfillment Rate", "Fulfillment %")])
        v.append(make_chart(CX, 180, 720, 335, 300, "clusteredBarChart", "Capacity Utilization by Hub", ("DimWarehouse", "warehouse_name"), ["Warehouse Utilization"]))
        v.append(make_chart(CX + 734, 180, 634, 335, 301, "clusteredColumnChart", "Inbound vs Outbound Units", ("DimWarehouse", "warehouse_name"), ["Warehouse Inbound Units", "Warehouse Throughput"]))
        v.append(make_chart(CX, 529, 680, 351, 302, "lineChart", "Monthly Operating Cost Trend", ("DimDate", "year_month"), ["Total Warehouse Cost"]))
        v.append(make_table(CX + 694, 529, 674, 351, 303, "Facility Efficiency Scorecard", [
            ("DimWarehouse", "warehouse_name", False), ("DimWarehouse", "country", False),
            ("_Measures", "Warehouse Utilization", True), ("_Measures", "Picking Accuracy", True),
            ("_Measures", "Warehouse Cost per Order", True), ("_Measures", "Total Warehouse Cost", True)]))
        return v
    if pid == "p05_logistics":
        v = _sidebar_and_header(pid, "Logistics & Transportation", "Shipment flows, mode performance, freight cost & estimated carbon emissions")
        v += _kpi_row([("Total Shipments", "Shipments"), ("Total Freight Cost", "Freight Cost"), ("Cost per Shipment", "Cost / Shipment"),
                       ("Avg Transit Time", "Avg Transit"), ("On-Time Shipment Rate", "On-Time Rate"),
                       ("Delayed Shipments", "Delayed Count"), ("Estimated Carbon Emissions (kg)", "Est. CO2 (kg)")])
        v.append(make_chart(CX, 180, 680, 335, 300, "clusteredColumnChart", "Freight Cost & Shipments by Mode", ("DimShippingMode", "shipping_mode"), ["Total Freight Cost", "Total Shipments"]))
        v.append(make_chart(CX + 694, 180, 674, 335, 301, "clusteredBarChart", "Carrier On-Time Performance", ("DimCarrier", "carrier_name"), ["On-Time Shipment Rate"]))
        v.append(make_chart(CX, 529, 680, 351, 302, "lineChart", "Monthly Freight Cost Trend", ("DimDate", "year_month"), ["Total Freight Cost"]))
        v.append(make_table(CX + 694, 529, 674, 351, 303, "Regional Shipment & Est. CO2 Summary", [
            ("DimGeography", "region", False), ("_Measures", "Total Shipments", True), ("_Measures", "Avg Transit Time", True),
            ("_Measures", "Late Delivery Rate", True), ("_Measures", "Estimated Carbon Emissions (kg)", True)]))
        return v
    if pid == "p06_procurement":
        v = _sidebar_and_header(pid, "Procurement Intelligence", "Synthetic POs & contracts — spend, PPV, compliance & maverick spend", show_std_slicers=False)
        v += [make_slicer(970, 14, 195, 52, 120, "DimSupplier", "region", "Supplier Region"),
              make_slicer(1178, 14, 195, 52, 121, "FactProcurement", "po_status", "PO Status"),
              make_slicer(1386, 14, 198, 52, 122, "DimDate", "year", "Year")]
        v += _kpi_row([("Total Procurement Spend", "Total PO Spend"), ("Purchase Orders", "Purchase Orders"), ("Avg PO Value", "Avg PO Value"),
                       ("Purchase Price Variance", "PPV (USD)"), ("Contract Compliance %", "Compliance %"),
                       ("Maverick Spend", "Maverick Spend"), ("Avg Predicted Lead Time", "ML Lead Time")])
        v.append(make_chart(CX, 180, 700, 335, 300, "clusteredBarChart", "Procurement Spend by Category", ("FactProcurement", "category_name"), ["Total Procurement Spend"]))
        v.append(make_chart(CX + 714, 180, 654, 335, 301, "lineChart", "Monthly Spend vs Standard PO Value", ("DimDate", "year_month"), ["Total Procurement Spend", "Standard PO Value"]))
        v.append(make_chart(CX, 529, 440, 351, 302, "donutChart", "Purchase Orders by Status", ("FactProcurement", "po_status"), ["Purchase Orders"]))
        v.append(make_table(CX + 454, 529, 914, 351, 303, "Top Suppliers: Spend, PPV & Compliance", [
            ("DimSupplier", "supplier_name", False), ("_Measures", "Purchase Orders", True), ("_Measures", "Total Procurement Spend", True),
            ("_Measures", "Purchase Price Variance", True), ("_Measures", "Contract Compliance %", True), ("_Measures", "Maverick Spend %", True)]))
        return v
    return _build_page_visuals_part2(pid)


def _build_page_visuals_part2(pid: str) -> list[dict[str, Any]]:
    if pid == "p07_forecast":
        v = _sidebar_and_header(pid, "Demand Forecasting", "Chronological 30/60/90-day forecasts — ETS, SARIMA, Seasonal Naive, MA4 & XGBoost", show_std_slicers=False)
        v += [make_slicer(970, 14, 195, 52, 120, "DimSourceSystem", "source_system_name", "Source System"),
              make_slicer(1178, 14, 195, 52, 121, "FactDemandForecast", "category_name", "Category"),
              make_slicer(1386, 14, 198, 52, 122, "FactDemandForecast", "horizon_days", "Horizon (Days)")]
        v += _kpi_row([("Historical Demand", "Hist. Demand"), ("Forecast Demand", "Forecast Total"), ("Forecast Demand 30D", "30-Day Forecast"),
                       ("Forecast Demand 90D", "90-Day Forecast"), ("Forecast Accuracy %", "Accuracy (1-WAPE)"),
                       ("Forecast Bias %", "Forecast Bias"), ("Forecast Growth %", "Growth vs Hist.")])
        v.append(make_chart(CX, 180, 900, 340, 300, "lineChart", "Actual vs Predicted Weekly Demand", ("FactDemandForecast", "forecast_date"), ["Historical Demand", "Forecast Demand"]))
        v.append(make_chart(CX + 914, 180, 454, 340, 301, "clusteredBarChart", "Horizon Demand Totals", ("FactDemandForecast", "horizon_days"), ["Forecast Demand"]))
        v.append(make_table(CX, 534, 820, 346, 302, "Validation Model Comparison (Chronological Holdout)", [
            ("DimModelComparison", "dataset_scope", False), ("DimModelComparison", "model_name", False),
            ("DimModelComparison", "is_champion", False), ("DimModelComparison", "primary_metric_value", False),
            ("DimModelComparison", "secondary_metric_value", False), ("DimModelComparison", "tertiary_metric_value", False)]))
        v.append(make_chart(CX + 834, 534, 534, 346, 303, "clusteredBarChart", "Forecast by Category", ("FactDemandForecast", "category_name"), ["Forecast Demand"]))
        return v
    if pid == "p08_delay":
        v = _sidebar_and_header(pid, "Shipment Delay Prediction (ML)", "Zero-leakage pre-delivery ML — Logistic Regression, Random Forest & XGBoost")
        v += _kpi_row([("Scored Holdout Shipments", "Holdout Scored"), ("Late Delivery Rate", "Actual Late %"), ("Avg Delay Probability", "Avg Pred. Prob"),
                       ("Predicted High-Risk Shipments", "High-Risk Flag"), ("Estimated Delay-Related Cost", "Est. Delay Cost"),
                       ("Model Precision", "Precision"), ("Model ROC-AUC", "ROC-AUC")])
        v.append(make_table(CX, 180, 680, 335, 300, "Champion Model Top Features (Zero Leakage)", [
            ("DimDelayFeatureImportance", "rank", False), ("DimDelayFeatureImportance", "feature_name", False),
            ("DimDelayFeatureImportance", "importance_score", False), ("DimDelayFeatureImportance", "model_name", False)]))
        v.append(make_chart(CX + 694, 180, 674, 335, 301, "clusteredColumnChart", "High-Risk Shipments by Mode", ("FactDelayPredictions", "shipping_mode"), ["Predicted High-Risk Shipments"]))
        v.append(make_chart(CX, 529, 460, 351, 302, "donutChart", "Holdout Shipments by Risk Band", ("FactDelayPredictions", "risk_band"), ["Scored Holdout Shipments"]))
        v.append(make_table(CX + 474, 529, 894, 351, 303, "High-Risk Holdout Shipment Watchlist", [
            ("FactDelayPredictions", "order_key", False), ("FactDelayPredictions", "region", False),
            ("FactDelayPredictions", "shipping_mode", False), ("FactDelayPredictions", "risk_band", False),
            ("FactDelayPredictions", "predicted_delay_prob", False), ("FactDelayPredictions", "estimated_delay_cost_usd", False)]))
        return v
    if pid == "p09_risk":
        v = _sidebar_and_header(pid, "Supply Chain Risk Assessment", "Composite heuristic risk scores & simulated disruption events", show_std_slicers=False)
        v += [make_slicer(970, 14, 195, 52, 120, "DimRiskCategory", "risk_category", "Risk Domain"),
              make_slicer(1178, 14, 195, 52, 121, "FactDisruptionEvents", "severity_level", "Severity"),
              make_slicer(1386, 14, 198, 52, 122, "FactDisruptionEvents", "mitigation_status", "Status")]
        v += _kpi_row([("Overall Risk Index", "Overall Risk Idx"), ("High-Risk Suppliers", "High-Risk Sup."), ("Disruption Events", "Total Events"),
                       ("Active Disruptions", "Active / Escal."), ("Critical Disruptions", "Critical Events"),
                       ("Total Financial Exposure", "Fin. Exposure"), ("Avg Disruption Duration", "Avg Duration")])
        v.append(make_chart(CX, 180, 680, 335, 300, "clusteredBarChart", "Financial Exposure by Risk Category", ("DimRiskCategory", "risk_category"), ["Total Financial Exposure"]))
        v.append(make_chart(CX + 694, 180, 674, 335, 301, "lineChart", "Monthly Disruption Events", ("DimDate", "year_month"), ["Disruption Events"]))
        v.append(make_chart(CX, 529, 440, 351, 302, "donutChart", "Disruptions by Severity", ("FactDisruptionEvents", "severity_level"), ["Disruption Events"]))
        v.append(make_table(CX + 454, 529, 914, 351, 303, "Disruption Event Register & Mitigation Tracking", [
            ("FactDisruptionEvents", "event_id", False), ("FactDisruptionEvents", "event_type", False),
            ("FactDisruptionEvents", "country", False), ("FactDisruptionEvents", "severity_level", False),
            ("FactDisruptionEvents", "mitigation_status", False), ("FactDisruptionEvents", "estimated_financial_exposure_usd", False)]))
        return v
    if pid == "p10_cost":
        v = _sidebar_and_header(pid, "Operational Cost Analysis", "Non-duplicated cost categories — Warehouse, Procurement, Freight & Carrying Cost", show_std_slicers=False)
        v += [make_slicer(970, 14, 195, 52, 120, "FactOperationalCosts", "cost_category", "Cost Category"),
              make_slicer(1178, 14, 195, 52, 121, "DimWarehouse", "region", "Region"),
              make_slicer(1386, 14, 198, 52, 122, "DimDate", "year", "Year")]
        v += _kpi_row([("Total Operational Cost", "Total Ops Cost"), ("Operational Cost Budget", "Budget Baseline"), ("Cost Variance", "Cost Variance"),
                       ("Cost Variance %", "Variance %"), ("Cost per Order (Total)", "Cost / Order"),
                       ("Procurement Cost Share", "Proc. Share %"), ("Logistics Cost Share", "Logistics %")])
        v.append(make_chart(CX, 180, 680, 335, 300, "waterfallChart", "Actual vs Budget Variance by Category", ("FactOperationalCosts", "cost_category"), ["Cost Variance"]))
        v.append(make_chart(CX + 694, 180, 674, 335, 301, "lineChart", "Monthly Operational Cost vs Budget", ("DimDate", "year_month"), ["Total Operational Cost", "Operational Cost Budget"]))
        v.append(make_chart(CX, 529, 440, 351, 302, "donutChart", "Cost Mix by Category", ("FactOperationalCosts", "cost_category"), ["Total Operational Cost"]))
        v.append(make_table(CX + 454, 529, 914, 351, 303, "Warehouse Operational Cost Breakdown", [
            ("DimWarehouse", "warehouse_name", False), ("DimWarehouse", "region", False),
            ("_Measures", "Total Operational Cost", True), ("_Measures", "Operational Cost Budget", True),
            ("_Measures", "Cost Variance", True), ("_Measures", "Cost Variance %", True)]))
        return v
    if pid == "p11_geo":
        v = _sidebar_and_header(pid, "Geographic Distribution", "Region -> Country -> State -> City drill-down (DataCo Global + Olist Brazil)")
        v += _kpi_row([("Countries Served", "Countries"), ("Cities Served", "Cities"), ("Active Warehouses", "Active Hubs"),
                       ("Total Revenue", "Total Revenue"), ("Total Shipments", "Shipments"),
                       ("On-Time Delivery Rate", "On-Time Rate"), ("Total Financial Exposure", "Risk Exposure")])
        v.append(make_chart(CX, 180, 740, 345, 300, "clusteredBarChart", "Top Countries by Revenue (USD Display)", ("DimGeography", "country"), ["Total Revenue", "Gross Profit"]))
        v.append(make_chart(CX + 754, 180, 614, 345, 301, "clusteredColumnChart", "Regional Shipment Volume", ("DimGeography", "region"), ["Total Shipments"]))
        v.append(make_table(CX, 539, 1368, 341, 302, "Geographic Performance Matrix", [
            ("DimGeography", "region", False), ("DimGeography", "country", False), ("DimGeography", "state", False),
            ("_Measures", "Total Orders", True), ("_Measures", "Total Revenue", True),
            ("_Measures", "Regional Revenue Share %", True), ("_Measures", "Profit Margin %", True), ("_Measures", "On-Time Delivery Rate", True)]))
        return v
    # p12_scenario
    v = _sidebar_and_header(pid, "Predictive Analytics & Scenario Simulation", "HYPOTHETICAL WHAT-IF ESTIMATES — Adjust levers to simulate P&L, safety stock & risk", show_std_slicers=False)
    v.append(make_bookmark_button(1386, 20, 198, 40, 150, "Reset Scenario", "bm_reset_filters"))
    v += _kpi_row([("Projected Revenue", "Proj. Revenue"), ("Projected Operational Cost", "Proj. Ops Cost"), ("Projected Profit", "Proj. Profit"),
                   ("Projected Profit Margin %", "Proj. Margin %"), ("Scenario Safety Stock", "Req. Safety Stk"),
                   ("Scenario Cost Savings", "Delay Savings"), ("Scenario Risk Score", "Scenario Risk")])
    sliders = [("Param_DemandGrowth", "Demand Growth %"), ("Param_FuelIncrease", "Fuel Price Shock %"),
               ("Param_TransportIncrease", "Transport Cost %"), ("Param_WarehouseIncrease", "Warehouse Cost %"),
               ("Param_LeadTimeIncrease", "Lead-Time Shock %"), ("Param_DelayReduction", "Delay Reduction %")]
    sw = (CW - 10 * 5) / 6
    for i, (tbl, lbl) in enumerate(sliders):
        v.append(make_slicer(CX + i * (sw + 10), 180, sw, 68, 260 + i, tbl, "Value", lbl, mode="Dropdown"))
    v.append(make_chart(CX, 264, 680, 305, 300, "clusteredColumnChart", "Baseline vs Scenario Financials", ("DimSourceSystem", "source_system_name"), ["Total Revenue", "Projected Revenue", "Gross Profit", "Projected Profit"]))
    v.append(make_chart(CX + 694, 264, 674, 305, 301, "lineChart", "Historical vs Forecast Demand Baseline", ("FactDemandForecast", "forecast_date"), ["Historical Demand", "Forecast Demand"]))
    v.append(make_chart(CX, 583, 680, 297, 302, "clusteredBarChart", "Logistics Cost Shock by Region", ("DimGeography", "region"), ["Total Freight Cost", "Projected Logistics Cost"]))
    v.append(make_table(CX + 694, 583, 674, 297, 303, "Scenario Sensitivity Summary", [
        ("DimGeography", "region", False), ("_Measures", "Total Revenue", True), ("_Measures", "Projected Revenue", True),
        ("_Measures", "Scenario Cost Savings", True), ("_Measures", "Projected Profit Margin %", True)]))
    return v


def _write_page(pid: str, display_name: str, visuals: list[dict[str, Any]], hidden: bool = False,
                width: int = 1600, height: int = 900, extra_page: dict[str, Any] | None = None) -> None:
    pdir = PAGES_DIR / pid
    vdir = pdir / "visuals"
    vdir.mkdir(parents=True, exist_ok=True)
    page_json: dict[str, Any] = {
        "$schema": PAGE_SCHEMA,
        "name": pid,
        "displayName": display_name,
        "displayOption": "FitToPage",
        "height": height,
        "width": width,
        "objects": {
            "background": [{
                "properties": {
                    "color": {"solid": {"color": {"expr": {"Literal": {"Value": f"'{THEME_BG}'"}}}}},
                    "transparency": {"expr": {"Literal": {"Value": "0D"}}},
                }
            }]
        },
    }
    if hidden:
        page_json["visibility"] = "HiddenInViewMode"
    if extra_page:
        page_json.update(extra_page)
    (pdir / "page.json").write_text(json.dumps(page_json, indent=2), encoding="utf-8")
    for vc in visuals:
        vd = vdir / vc["name"]
        vd.mkdir(parents=True, exist_ok=True)
        (vd / "visual.json").write_text(json.dumps(vc, indent=2), encoding="utf-8")


def generate_pbir_report() -> None:
    DEF_DIR.mkdir(parents=True, exist_ok=True)
    PAGES_DIR.mkdir(parents=True, exist_ok=True)
    BM_DIR.mkdir(parents=True, exist_ok=True)

    pbip = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json",
        "version": "1.0",
        "artifacts": [{"report": {"path": "SupplySphere.Report"}}],
        "settings": {"enableAutoRecovery": True},
    }
    (PBI_DIR / "SupplySphere.pbip").write_text(json.dumps(pbip, indent=2), encoding="utf-8")

    pbir = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/report/definitionProperties/2.0.0/schema.json",
        "version": "4.0",
        "datasetReference": {"byPath": {"path": "../SupplySphere.SemanticModel"}},
    }
    (REPORT_DIR / "definition.pbir").write_text(json.dumps(pbir, indent=2), encoding="utf-8")
    (REPORT_DIR / ".platform").write_text(json.dumps({
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "Report", "displayName": "SupplySphere"},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
    }, indent=2), encoding="utf-8")

    (DEF_DIR / "version.json").write_text(json.dumps({"$schema": VERSION_SCHEMA, "version": "2.0.0"}, indent=2), encoding="utf-8")

    report_json = {
        "$schema": REPORT_SCHEMA,
        "themeCollection": {
            "baseTheme": {"name": "CY24SU10", "reportVersionAtImport": "5.59", "type": "SharedResources"},
            "customTheme": {"name": "SupplySphere.json", "reportVersionAtImport": "5.59", "type": "RegisteredResources"},
        },
        "resourcePackages": [{
            "name": "RegisteredResources",
            "type": "RegisteredResources",
            "items": [{"name": "SupplySphere.json", "path": "SupplySphere.json", "type": "CustomTheme"}],
        }],
        "settings": {
            "useStylableVisualContainerHeader": True,
            "exportDataMode": "AllowSummarized",
            "defaultDrillFilterOtherVisuals": True,
        },
    }
    (DEF_DIR / "report.json").write_text(json.dumps(report_json, indent=2), encoding="utf-8")

    total_visuals = 0
    page_order = []
    for pid, disp, _short in PAGES:
        vis = _build_page_visuals(pid)
        _write_page(pid, disp, vis, hidden=False)
        total_visuals += len(vis)
        page_order.append(pid)

    tt_vis = [
        make_kpi_card(10, 10, 145, 85, 1, "Total Revenue", "Revenue"),
        make_kpi_card(165, 10, 145, 85, 2, "On-Time Delivery Rate", "OTD %"),
        make_kpi_card(10, 105, 145, 85, 3, "Profit Margin %", "Margin %"),
        make_kpi_card(165, 105, 145, 85, 4, "Supplier Risk Index", "Risk Idx"),
    ]
    _write_page("tt_kpi", "Tooltip KPI", tt_vis, hidden=True, width=320, height=200,
                extra_page={"pageBinding": {"name": "tt_kpi_bind", "type": "Tooltip", "parameters": []}})
    page_order.append("tt_kpi")

    dt_vis = _sidebar_and_header("p02_supplier", "Supplier Profile Drill-Through", "Individual supplier risk, defects & PO history", show_std_slicers=False)
    dt_vis += _kpi_row([("Supplier OTD Rate", "OTD Rate"), ("Supplier Defect Rate", "Defect Rate"),
                        ("Avg Supplier Lead Time", "Avg Lead Time"), ("Supplier Compliance Rate", "Compliance %"),
                        ("Supplier Risk Index", "Risk Score")])
    dt_vis.append(make_table(CX, 182, CW, 698, 300, "Purchase Order History", [
        ("FactProcurement", "po_id", False), ("FactProcurement", "order_date", False),
        ("FactProcurement", "po_status", False), ("FactProcurement", "total_po_value_usd", False),
        ("FactProcurement", "actual_lead_time_days", False), ("FactProcurement", "predicted_lead_time_days", False)]))
    _write_page("dt_supplier", "Supplier Profile", dt_vis, hidden=True,
                extra_page={"pageBinding": {"name": "dt_sup_bind", "type": "Drillthrough", "parameters": []}})
    page_order.append("dt_supplier")

    (PAGES_DIR / "pages.json").write_text(json.dumps({
        "$schema": PAGES_META_SCHEMA, "pageOrder": page_order, "activePageName": "p01_exec"
    }, indent=2), encoding="utf-8")

    (BM_DIR / "bookmarks.json").write_text(json.dumps({
        "$schema": BMS_META_SCHEMA, "items": [{"name": "bm_reset_filters"}]
    }, indent=2), encoding="utf-8")
    (BM_DIR / "bm_reset_filters.bookmark.json").write_text(json.dumps({
        "$schema": BM_SCHEMA, "displayName": "Reset Filters", "name": "bm_reset_filters",
        "options": {"targetVisualNames": []},
        "explorationState": {"version": "1.3", "activeSection": "p01_exec", "sections": {}},
    }, indent=2), encoding="utf-8")

    print(f"Generated PBIR Report: {len(PAGES)} main pages + 2 hidden, {total_visuals} main visuals.")


if __name__ == "__main__":
    generate_pbir_report()
