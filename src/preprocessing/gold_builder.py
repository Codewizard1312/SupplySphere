"""Gold layer Star-Schema / Fact-Constellation builder for SupplySphere."""

from __future__ import annotations

import json
from typing import Any

import duckdb
import numpy as np
import pandas as pd

from src.forecasting.demand_forecasting import run_demand_forecasting
from src.ingestion.synthetic_generator import generate_synthetic_datasets
from src.models.delay_prediction import run_delay_prediction
from src.models.lead_time_and_cost import run_cost_forecasting, run_lead_time_model
from src.optimization.supply_chain_opt import (
    compute_inventory_optimization,
    compute_supplier_risk_scores,
)
from src.utils.config import get_logger, load_config, resolve_path

logger = get_logger(__name__)


def _build_dim_date(min_dt: pd.Timestamp, max_dt: pd.Timestamp) -> pd.DataFrame:
    dates = pd.date_range(min_dt, max_dt, freq="D")
    df = pd.DataFrame({"date": dates.date})
    df["date_key"] = dates.strftime("%Y%m%d").astype(int)
    df["year"] = dates.year
    df["quarter"] = dates.quarter
    df["quarter_label"] = "Q" + dates.quarter.astype(str) + " " + dates.year.astype(str)
    df["month_num"] = dates.month
    df["month_name"] = dates.strftime("%B")
    df["month_short"] = dates.strftime("%b")
    df["year_month"] = dates.strftime("%Y-%m")
    df["year_month_sort"] = dates.year * 100 + dates.month
    df["week_num"] = dates.isocalendar().week.astype(int).values
    df["day_of_month"] = dates.day
    df["day_of_week"] = dates.dayofweek + 1
    df["day_name"] = dates.strftime("%A")
    df["is_weekend"] = (dates.dayofweek >= 5).astype(int)
    df["fiscal_year"] = np.where(dates.month >= 4, dates.year + 1, dates.year)
    return df


def build_gold_layer() -> dict[str, Any]:
    cfg = load_config()
    silver_dir = resolve_path(cfg["paths"]["silver_dir"])
    gold_dir = resolve_path(cfg["paths"]["gold_dir"])
    sample_dir = resolve_path(cfg["paths"]["sample_dir"])
    gold_dir.mkdir(parents=True, exist_ok=True)
    sample_dir.mkdir(parents=True, exist_ok=True)

    dataco = pd.read_parquet(silver_dir / "dataco_order_items.parquet")
    olist = pd.read_parquet(silver_dir / "olist_order_items.parquet")
    all_items = pd.concat([dataco, olist], ignore_index=True)
    logger.info("Loaded Silver items: DataCo=%d, Olist=%d, Combined=%d", len(dataco), len(olist), len(all_items))

    cat_unique = sorted(all_items["category_name"].fillna("Other").unique().tolist())
    dim_category = pd.DataFrame({
        "category_key": [f"CAT-{i + 1:03d}" for i in range(len(cat_unique))],
        "category_name": cat_unique,
    })
    cat_map = dict(zip(dim_category["category_name"], dim_category["category_key"]))

    dim_product = (
        all_items.groupby(["product_key", "source_system_id"], as_index=False)
        .agg(
            product_name=("product_name", "first"),
            category_name=("category_name", "first"),
            department_name=("department_name", "first"),
            unit_price_usd=("unit_price_usd", "median"),
        )
        .drop_duplicates(subset=["product_key"])
    )
    dim_product["category_key"] = dim_product["category_name"].map(cat_map).fillna("CAT-001")
    dim_product["is_synthetic"] = False

    syn = generate_synthetic_datasets(product_catalog=dim_product)

    syn_cats = sorted(set(syn["suppliers"]["primary_category"].unique()).union(set(syn["inventory_snapshots"]["category_name"].unique())))
    extra_cats = [c for c in syn_cats if c not in cat_map]
    if extra_cats:
        start_idx = len(dim_category)
        extra_df = pd.DataFrame({
            "category_key": [f"CAT-{start_idx + i + 1:03d}" for i in range(len(extra_cats))],
            "category_name": extra_cats,
        })
        dim_category = pd.concat([dim_category, extra_df], ignore_index=True)
        cat_map = dict(zip(dim_category["category_name"], dim_category["category_key"]))

    dim_source = pd.DataFrame([
        ("DATACO", "DataCo Global Supply Chain", "Real (Mendeley CC BY 4.0)", "USD", False),
        ("OLIST", "Olist Brazilian E-Commerce", "Real (GitHub MIT)", "BRL", False),
        ("SYN_OPS", "Synthetic Enterprise Ops", "Synthetic Supplementary", "USD", True),
    ], columns=["source_system_id", "source_system_name", "data_origin_type", "native_currency", "is_synthetic"])

    dim_currency = pd.DataFrame([
        ("USD", "US Dollar", "$", 1.0, "Base Reporting Currency"),
        ("BRL", "Brazilian Real", "R$", float(cfg["datasets"]["olist"]["usd_conversion_rate"]), "Historical ~3.50 BRL/USD proxy for display only"),
    ], columns=["currency_code", "currency_name", "symbol", "to_usd_rate", "conversion_note"])

    dim_risk_cat = pd.DataFrame([
        ("RC-01", "Supplier", "Supplier reliability, defects, and concentration"),
        ("RC-02", "Inventory", "Stockouts, dead stock, and safety stock exposure"),
        ("RC-03", "Transportation", "Port congestion, customs, and transit delays"),
        ("RC-04", "Demand Volatility", "Forecast error and demand spikes"),
        ("RC-05", "Geographic", "Regional weather, concentration, and geopolitics"),
        ("RC-06", "Operational", "Warehouse bottlenecks, ERP, and labor strikes"),
        ("RC-07", "Financial", "Tariff shifts, FX, and purchase price variance"),
    ], columns=["risk_category_id", "risk_category", "description"])
    rc_map = dict(zip(dim_risk_cat["risk_category"], dim_risk_cat["risk_category_id"]))

    dim_shipping_mode = pd.DataFrame([
        ("SM-01", "Same Day", "Express Air", 1),
        ("SM-02", "First Class", "Priority Air", 2),
        ("SM-03", "Second Class", "Expedited Ground", 3),
        ("SM-04", "Standard Class", "Standard Ground", 5),
        ("SM-05", "Express Parcel", "Courier Express", 4),
        ("SM-06", "Standard Parcel", "Regional Parcel", 7),
        ("SM-07", "Economy Parcel", "Economy Ground", 10),
    ], columns=["shipping_mode_key", "shipping_mode", "mode_tier", "target_sla_days"])
    sm_map = dict(zip(dim_shipping_mode["shipping_mode"], dim_shipping_mode["shipping_mode_key"]))

    dim_geography = (
        all_items.groupby(["region", "country", "state", "city"], as_index=False)
        .agg(latitude=("latitude", "median"), longitude=("longitude", "median"))
    )
    dim_geography["geo_key"] = [f"GEO-{i + 1:05d}" for i in range(len(dim_geography))]
    geo_map = {(r.region, r.country, r.state, r.city): r.geo_key for r in dim_geography.itertuples(index=False)}

    dim_customer = (
        all_items.groupby(["customer_key", "source_system_id"], as_index=False)
        .agg(
            customer_segment=("customer_segment", "first"),
            region=("region", "first"),
            country=("country", "first"),
            state=("state", "first"),
            city=("city", "first"),
        )
        .drop_duplicates(subset=["customer_key"])
    )
    dim_customer["geo_key"] = [geo_map.get((r.region, r.country, r.state, r.city), "GEO-00001") for r in dim_customer.itertuples(index=False)]

    dim_supplier = syn["suppliers"].merge(
        syn["supplier_contracts"][["supplier_id", "contract_id", "sla_otd_pct", "sla_max_defect_pct", "annual_committed_spend_usd", "price_lock_flag"]],
        on="supplier_id", how="left",
    )
    dim_warehouse = syn["warehouses"].copy()
    dim_carrier = syn["carriers"].copy()

    min_dt = pd.to_datetime(all_items["order_date"].min())
    max_dt = max(pd.to_datetime(all_items["order_date"].max()), pd.Timestamp("2026-06-30"))
    dim_date = _build_dim_date(min_dt, max_dt)

    inv_opt = compute_inventory_optimization(syn["inventory_snapshots"])
    sup_risk = compute_supplier_risk_scores(syn["suppliers"], syn["purchase_orders"], syn["quality_inspections"], syn["disruption_events"])
    forecast_df, fc_metrics = run_demand_forecasting(all_items)
    delay_preds_df, delay_metrics = run_delay_prediction(all_items)
    lt_preds_df, lt_metrics = run_lead_time_model(syn["purchase_orders"], syn["suppliers"])
    cost_fc_df, cost_fc_metrics = run_cost_forecasting(syn["warehouse_operations"], syn["purchase_orders"])

    all_items["geo_key"] = [geo_map.get((r.region, r.country, r.state, r.city), "GEO-00001") for r in all_items.itertuples(index=False)]
    all_items["shipping_mode_key"] = all_items["shipping_mode"].map(sm_map).fillna("SM-04")
    all_items["category_key"] = all_items["category_name"].map(cat_map).fillna("CAT-001")
    all_items["carrier_id"] = np.where(
        all_items["source_system_id"] == "OLIST", "CAR-006",
        np.where(all_items["shipping_mode"] == "Same Day", "CAR-005",
                 np.where(all_items["shipping_mode"] == "First Class", "CAR-001", "CAR-004")),
    )
    region_wh_map = {
        "North America": "WH-001", "LATAM": "WH-004", "Europe": "WH-006",
        "Asia Pacific": "WH-009", "Africa": "WH-008", "Global": "WH-002",
    }
    all_items["warehouse_id"] = all_items["region"].map(region_wh_map).fillna("WH-001")

    fact_order_items = all_items[[
        "order_item_key", "order_key", "customer_key", "product_key", "category_key",
        "geo_key", "shipping_mode_key", "carrier_id", "warehouse_id", "source_system_id",
        "currency_code", "order_date", "ship_date", "promised_delivery_date", "actual_delivery_date",
        "order_status", "delivery_status", "quantity", "unit_price_orig", "unit_price_usd",
        "discount_usd", "gross_sales_usd", "net_revenue_usd", "profit_usd", "freight_usd",
        "is_freight_estimated", "scheduled_shipping_days", "actual_shipping_days", "delay_days",
        "is_late_delivery", "is_on_time", "review_score", "is_synthetic",
    ]].copy()

    fact_orders = (
        fact_order_items.groupby(["order_key", "source_system_id"], as_index=False)
        .agg(
            customer_key=("customer_key", "first"),
            geo_key=("geo_key", "first"),
            shipping_mode_key=("shipping_mode_key", "first"),
            carrier_id=("carrier_id", "first"),
            warehouse_id=("warehouse_id", "first"),
            currency_code=("currency_code", "first"),
            order_date=("order_date", "first"),
            ship_date=("ship_date", "first"),
            promised_delivery_date=("promised_delivery_date", "first"),
            actual_delivery_date=("actual_delivery_date", "first"),
            order_status=("order_status", "first"),
            delivery_status=("delivery_status", "first"),
            total_quantity=("quantity", "sum"),
            item_count=("order_item_key", "count"),
            gross_sales_usd=("gross_sales_usd", "sum"),
            net_revenue_usd=("net_revenue_usd", "sum"),
            profit_usd=("profit_usd", "sum"),
            freight_usd=("freight_usd", "sum"),
            discount_usd=("discount_usd", "sum"),
            scheduled_shipping_days=("scheduled_shipping_days", "max"),
            actual_shipping_days=("actual_shipping_days", "max"),
            delay_days=("delay_days", "max"),
            is_late_delivery=("is_late_delivery", "max"),
            is_on_time=("is_on_time", "min"),
            review_score=("review_score", "mean"),
        )
    )
    fact_orders["is_perfect_order"] = (
        (fact_orders["is_on_time"] == 1)
        & (~fact_orders["order_status"].isin(["CANCELED", "CANCELLED"]))
        & (fact_orders["review_score"].isna() | (fact_orders["review_score"] >= 4))
    ).astype(int)
    fact_orders["is_synthetic"] = False

    car_co2 = dict(zip(dim_carrier["carrier_id"], dim_carrier["co2_kg_per_ton_km"]))
    fact_shipments = fact_orders[[
        "order_key", "source_system_id", "geo_key", "shipping_mode_key", "carrier_id", "warehouse_id",
        "order_date", "ship_date", "promised_delivery_date", "actual_delivery_date",
        "delivery_status", "total_quantity", "net_revenue_usd", "freight_usd",
        "scheduled_shipping_days", "actual_shipping_days", "delay_days", "is_late_delivery", "is_on_time",
    ]].copy()
    fact_shipments["shipment_id"] = "SHP-" + fact_shipments["order_key"]
    rng_s = np.random.default_rng(42)
    fact_shipments["estimated_distance_km"] = np.round(rng_s.uniform(350, 4800, len(fact_shipments)), 1)
    fact_shipments["is_distance_estimated"] = True
    fact_shipments["estimated_co2_kg"] = np.round(
        fact_shipments["estimated_distance_km"]
        * fact_shipments["carrier_id"].map(car_co2).fillna(0.10)
        * np.maximum(0.01, fact_shipments["total_quantity"] * 0.012),
        2,
    )
    fact_shipments["is_synthetic_co2"] = True

    fact_inv_snap = syn["inventory_snapshots"].merge(
        inv_opt[[
            "product_key", "warehouse_id", "eoq_qty", "safety_stock_qty",
            "reorder_point_qty", "stockout_probability", "reorder_alert_flag",
            "recommended_order_qty", "abc_class", "xyz_class", "abc_xyz_segment", "demand_cv",
        ]],
        on=["product_key", "warehouse_id"], how="left",
    )
    fact_inv_snap["category_key"] = fact_inv_snap["category_name"].map(cat_map).fillna("CAT-001")
    fact_inv_mov = syn["inventory_movements"].copy()

    fact_procurement = syn["purchase_orders"].merge(lt_preds_df, on="po_id", how="left")
    fact_procurement["category_key"] = fact_procurement["category_name"].map(cat_map).fillna("CAT-001")
    fact_wh_ops = syn["warehouse_operations"].copy()

    fact_supplier_risk = sup_risk[[
        "supplier_id", "supplier_tier", "country", "region", "total_pos", "total_spend_usd",
        "otd_rate", "in_full_rate", "defect_rate", "avg_lead_time_days", "lead_time_cv",
        "contract_compliance_rate", "maverick_spend_usd", "spend_share_pct", "pass_rate",
        "disruption_count", "financial_exposure_usd", "risk_delivery", "risk_quality",
        "risk_lead_time_var", "risk_concentration", "risk_cost_var", "risk_disruption",
        "supplier_risk_score", "risk_tier", "is_heuristic_score", "source_system_id", "is_synthetic",
    ]].copy()

    po_comp = syn["purchase_orders"][syn["purchase_orders"]["po_status"] == "Completed"].copy()
    po_comp["perf_month"] = pd.to_datetime(po_comp["order_date"]).dt.to_period("M").dt.to_timestamp().dt.date
    fact_supplier_perf = po_comp.groupby(["perf_month", "supplier_id", "category_name"], as_index=False).agg(
        po_count=("po_id", "count"),
        spend_usd=("total_po_value_usd", "sum"),
        ppv_usd=("ppv_usd", "sum"),
        ordered_qty=("ordered_qty", "sum"),
        received_qty=("received_qty", "sum"),
        defective_units=("defective_units", "sum"),
        avg_lead_time_days=("actual_lead_time_days", "mean"),
        otd_rate=("on_time_flag", "mean"),
        in_full_rate=("in_full_flag", "mean"),
        compliant_pos=("is_contract_compliant", "sum"),
    )
    fact_supplier_perf["category_key"] = fact_supplier_perf["category_name"].map(cat_map).fillna("CAT-001")
    fact_supplier_perf["source_system_id"] = "SYN_OPS"
    fact_supplier_perf["is_synthetic"] = True

    wh_cost_rows = pd.DataFrame({
        "cost_date": fact_wh_ops["ops_month"],
        "warehouse_id": fact_wh_ops["warehouse_id"],
        "source_system_id": "SYN_OPS",
        "cost_category": "Warehouse Operations",
        "actual_cost_usd": fact_wh_ops["total_warehouse_cost_usd"],
        "budget_cost_usd": fact_wh_ops["budget_cost_usd"],
        "is_synthetic": True,
    })
    po_m_cost = syn["purchase_orders"].copy()
    po_m_cost["cost_date"] = pd.to_datetime(po_m_cost["order_date"]).dt.to_period("M").dt.to_timestamp().dt.date
    proc_cost_agg = po_m_cost.groupby(["cost_date", "warehouse_id"], as_index=False).agg(
        proc_actual=("total_po_value_usd", "sum"),
        proc_std=("standard_po_value_usd", "sum"),
        freight_actual=("freight_cost_usd", "sum"),
    )
    proc_cost_rows = pd.DataFrame({
        "cost_date": proc_cost_agg["cost_date"],
        "warehouse_id": proc_cost_agg["warehouse_id"],
        "source_system_id": "SYN_OPS",
        "cost_category": "Procurement",
        "actual_cost_usd": proc_cost_agg["proc_actual"],
        "budget_cost_usd": proc_cost_agg["proc_std"],
        "is_synthetic": True,
    })
    log_cost_rows = pd.DataFrame({
        "cost_date": proc_cost_agg["cost_date"],
        "warehouse_id": proc_cost_agg["warehouse_id"],
        "source_system_id": "SYN_OPS",
        "cost_category": "Logistics & Freight",
        "actual_cost_usd": proc_cost_agg["freight_actual"],
        "budget_cost_usd": np.round(proc_cost_agg["freight_actual"] * 0.96, 2),
        "is_synthetic": True,
    })
    inv_c_agg = fact_inv_snap.groupby(["snapshot_date", "warehouse_id"], as_index=False)["carrying_cost_usd"].sum()
    inv_cost_rows = pd.DataFrame({
        "cost_date": inv_c_agg["snapshot_date"],
        "warehouse_id": inv_c_agg["warehouse_id"],
        "source_system_id": "SYN_OPS",
        "cost_category": "Inventory Carrying",
        "actual_cost_usd": inv_c_agg["carrying_cost_usd"],
        "budget_cost_usd": np.round(inv_c_agg["carrying_cost_usd"] * 0.95, 2),
        "is_synthetic": True,
    })
    fact_op_costs = pd.concat([wh_cost_rows, proc_cost_rows, log_cost_rows, inv_cost_rows], ignore_index=True)

    fact_disruptions = syn["disruption_events"].copy()
    fact_disruptions["risk_category_id"] = fact_disruptions["risk_category"].map(rc_map).fillna("RC-06")

    mc_rows = []
    for s_key, s_val in fc_metrics.get("series_results", {}).items():
        for m_name, m_res in s_val["models"].items():
            mc_rows.append({
                "pipeline": "Demand Forecasting", "dataset_scope": s_key, "model_name": m_name,
                "is_champion": m_name == s_val["champion_model"],
                "primary_metric_name": "WAPE", "primary_metric_value": m_res["wape"],
                "secondary_metric_name": "RMSE", "secondary_metric_value": m_res["rmse"],
                "tertiary_metric_name": "MAE", "tertiary_metric_value": m_res["mae"],
            })
    for m_name, m_res in delay_metrics.get("models", {}).items():
        mc_rows.append({
            "pipeline": "Shipment Delay Prediction", "dataset_scope": "Combined Holdout", "model_name": m_name,
            "is_champion": m_name == delay_metrics["champion_model"],
            "primary_metric_name": "ROC-AUC", "primary_metric_value": m_res["roc_auc"],
            "secondary_metric_name": "PR-AUC", "secondary_metric_value": m_res["pr_auc"],
            "tertiary_metric_name": "F1", "tertiary_metric_value": m_res["f1_score"],
        })
    for m_name, m_res in lt_metrics.get("models", {}).items():
        mc_rows.append({
            "pipeline": "Lead-Time Estimation", "dataset_scope": "Synthetic POs", "model_name": m_name,
            "is_champion": m_name == lt_metrics["champion_model"],
            "primary_metric_name": "MAE (days)", "primary_metric_value": m_res["mae_days"],
            "secondary_metric_name": "RMSE (days)", "secondary_metric_value": m_res["rmse_days"],
            "tertiary_metric_name": "R2", "tertiary_metric_value": m_res["r2"],
        })
    dim_model_comp = pd.DataFrame(mc_rows)

    tables: dict[str, pd.DataFrame] = {
        "DimDate": dim_date, "DimProduct": dim_product, "DimProductCategory": dim_category,
        "DimCustomer": dim_customer, "DimSupplier": dim_supplier, "DimWarehouse": dim_warehouse,
        "DimGeography": dim_geography, "DimShippingMode": dim_shipping_mode, "DimCarrier": dim_carrier,
        "DimSourceSystem": dim_source, "DimRiskCategory": dim_risk_cat, "DimCurrency": dim_currency,
        "FactOrders": fact_orders, "FactOrderItems": fact_order_items, "FactShipments": fact_shipments,
        "FactInventorySnapshots": fact_inv_snap, "FactInventoryMovements": fact_inv_mov,
        "FactProcurement": fact_procurement, "FactWarehouseOperations": fact_wh_ops,
        "FactSupplierPerformance": fact_supplier_perf, "FactOperationalCosts": fact_op_costs,
        "FactDemandForecast": forecast_df, "FactDelayPredictions": delay_preds_df,
        "FactSupplierRisk": fact_supplier_risk, "FactDisruptionEvents": fact_disruptions,
        "DimModelComparison": dim_model_comp, "DimCostForecast": cost_fc_df,
    }

    db_path = resolve_path(cfg["paths"]["duckdb_path"])
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))

    counts: dict[str, int] = {}
    for name, df in tables.items():
        df.to_parquet(gold_dir / f"{name}.parquet", index=False)
        df.to_csv(gold_dir / f"{name}.csv", index=False)
        con.register("tmp_df", df)
        con.execute(f'CREATE OR REPLACE TABLE "{name}" AS SELECT * FROM tmp_df')
        con.unregister("tmp_df")
        df.head(500).to_csv(sample_dir / f"{name}.csv", index=False)
        counts[name] = int(len(df))
        logger.info("Gold table saved: %-28s %8d rows", name, len(df))

    fi_csv = gold_dir / "DimDelayFeatureImportance.csv"
    if fi_csv.exists():
        fi_df = pd.read_csv(fi_csv)
        con.register("tmp_fi", fi_df)
        con.execute('CREATE OR REPLACE TABLE "DimDelayFeatureImportance" AS SELECT * FROM tmp_fi')
        con.unregister("tmp_fi")
        fi_df.to_csv(sample_dir / "DimDelayFeatureImportance.csv", index=False)
        counts["DimDelayFeatureImportance"] = int(len(fi_df))
    con.close()

    all_metrics = {
        "demand_forecasting": fc_metrics,
        "delay_prediction": delay_metrics,
        "lead_time_estimation": lt_metrics,
        "cost_forecasting": cost_fc_metrics,
    }
    with (resolve_path(cfg["paths"]["reports_dir"]) / "model_metrics.json").open("w", encoding="utf-8") as f:
        json.dump(all_metrics, f, indent=2)

    gold_summary = {"table_counts": counts, "duckdb_path": str(db_path)}
    with (resolve_path(cfg["paths"]["reports_dir"]) / "gold_summary.json").open("w", encoding="utf-8") as f:
        json.dump(gold_summary, f, indent=2)
    return gold_summary


if __name__ == "__main__":
    build_gold_layer()
