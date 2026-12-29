# SupplySphere Dashboard Guide (12 Interactive Dashboards)

Every page uses a standardized **1600 × 900 (16:9)** Dark Navy Enterprise layout (`#0B1220` canvas, `#101A2D` sidebar, `#142238` cards, `#22D3EE` cyan & `#3B82F6` blue accents) with persistent left navigation, active-page indicator, and Reset Filters bookmark.

| # | Dashboard | Primary Audience | Key KPIs & Visuals | Data Origin |
|---:|---|---|---|---|
| 1 | **Executive Command Centre** | C-Suite / VP Ops | Revenue, Orders, Profit, Margin, OTD, Perfect Order, Risk Index; monthly trend, regional bar, source donut, delivery status, scorecard | Real + Synthetic Risk |
| 2 | **Supplier Performance** | Procurement / SRM | Active Suppliers, OTD, Defect Rate, Lead Time, Compliance, Weighted Risk; quality-vs-OTD scatter, country spend, scorecard, risk tier donut, drill-through | Synthetic |
| 3 | **Inventory Optimization** | Demand & Inv. Planners | Inventory Value, On-Hand, Stockout Rate, Turnover, DIO, Dead Stock, Reorder Alerts; ABC-XYZ matrix, closing trend, advisory reorder table | Synthetic |
| 4 | **Warehouse Analytics** | Distribution Ops | Active Hubs, Utilization, Picking Accuracy, Proc. Hours, Throughput, Cost/Order, Fulfillment; capacity bars, in/out flow, cost trend | Synthetic |
| 5 | **Logistics & Transportation** | Logistics Managers | Shipments, Freight Cost, Cost/Shipment, Transit Time, OTD, Delayed, Est. CO2; mode comparison, carrier ranking, freight trend, regional CO2 | Real + Est. Freight/CO2 |
| 6 | **Procurement Intelligence** | Strategic Sourcing | PO Spend, POs, Avg PO Value, PPV, Compliance, Maverick Spend, ML Lead Time; category bars, spend vs std trend, status donut, supplier table | Synthetic + ML |
| 7 | **Demand Forecasting** | S&OP / Planning | Hist. Demand, 30/60/90D Forecast, Accuracy (1-WAPE), Bias, Growth; actual vs predicted line, horizon bar, chronological model comparison | Real + ML |
| 8 | **Shipment Delay Prediction** | Control Tower | Holdout Scored, Late %, Avg Pred. Prob, High-Risk Count, Est. Delay Cost, Precision, ROC-AUC; feature importance, risk band donut, watchlist | Real + Zero-Leakage ML |
| 9 | **Supply Chain Risk Assessment** | Risk Officers | Risk Index, High-Risk Suppliers, Disruptions, Active/Critical, Fin. Exposure, Avg Duration; exposure by domain, timeline, severity donut, register | Synthetic / Heuristic |
| 10 | **Operational Cost Analysis** | Finance / FP&A | Total Ops Cost, Budget, Variance, Variance %, Cost/Order, Proc./Log. Shares; variance waterfall, actual vs budget line, mix donut, hub table | Synthetic |
| 11 | **Geographic Distribution** | Regional Directors | Countries, Cities, Hubs, Revenue, Shipments, OTD, Exposure; country revenue bar, regional volume, Region->Country->State matrix | Real + Synthetic Hubs |
| 12 | **Predictive & Scenario Simulation** | Exec Strategy | Proj. Revenue/Ops Cost/Profit/Margin, Req. Safety Stock, Delay Savings, Scenario Risk; 6 What-If sliders, baseline vs scenario charts, Reset button | Hypothetical Simulation |

### Hidden Utility Pages
- **`Tooltip KPI` (`tt_kpi`):** Hover summary card (Revenue, OTD %, Margin %, Risk Index).
- **`Supplier Profile` (`dt_supplier`):** Drill-through page showing individual supplier metrics & PO history.
