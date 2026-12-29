"""Supply chain optimization & risk analytics engine.

Implements:
- ABC / XYZ inventory classification
- Economic Order Quantity (EOQ)
- Safety Stock (parametric z-score with demand & lead-time variability)
- Reorder Point (ROP) & coverage days
- Stockout risk probability (normal CDF estimate; documented heuristic)
- Configurable weighted Supplier Risk Index (0-100 scale)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.stats import norm

from src.utils.config import get_logger, load_config

logger = get_logger(__name__)


def compute_inventory_optimization(
    inv_snap: pd.DataFrame,
    service_level: float | None = None,
    carrying_rate: float | None = None,
    ordering_cost: float | None = None,
) -> pd.DataFrame:
    cfg = load_config()["inventory_defaults"]
    svc = service_level if service_level is not None else float(cfg["target_service_level"])
    hold_rate = carrying_rate if carrying_rate is not None else float(cfg["carrying_cost_rate"])
    ord_cost = ordering_cost if ordering_cost is not None else float(cfg["ordering_cost_usd"])
    z = float(norm.ppf(np.clip(svc, 0.50, 0.999)))

    # Aggregate SKU-warehouse demand statistics across snapshot history
    grp = (
        inv_snap.groupby(["product_key", "category_name", "warehouse_id", "supplier_id"], as_index=False)
        .agg(
            months_obs=("snapshot_date", "count"),
            avg_monthly_demand=("demand_qty", "mean"),
            std_monthly_demand=("demand_qty", "std"),
            total_demand=("demand_qty", "sum"),
            total_shipped=("shipped_qty", "sum"),
            total_stockout_units=("stockout_units", "sum"),
            stockout_months=("stockout_flag", "sum"),
            avg_unit_cost=("unit_cost_usd", "mean"),
            avg_lead_time_days=("avg_lead_time_days", "mean"),
            lead_time_std_days=("lead_time_std_days", "mean"),
        )
    )
    # Latest closing stock per SKU-warehouse
    latest_dt = inv_snap["snapshot_date"].max()
    latest = (
        inv_snap[inv_snap["snapshot_date"] == latest_dt][
            ["product_key", "warehouse_id", "closing_qty", "inventory_value_usd", "avg_inventory_age_days", "is_dead_stock_candidate"]
        ]
        .rename(columns={"closing_qty": "current_on_hand_qty", "inventory_value_usd": "current_inv_value_usd"})
    )
    opt = grp.merge(latest, on=["product_key", "warehouse_id"], how="left")
    opt["current_on_hand_qty"] = opt["current_on_hand_qty"].fillna(0.0)
    opt["current_inv_value_usd"] = opt["current_inv_value_usd"].fillna(0.0)
    opt["std_monthly_demand"] = opt["std_monthly_demand"].fillna(0.0)

    # Annual demand & daily equivalents
    opt["annual_demand"] = np.maximum(0.0, opt["avg_monthly_demand"] * 12.0)
    opt["annual_demand_value"] = opt["annual_demand"] * opt["avg_unit_cost"]
    daily_d = opt["avg_monthly_demand"] / 30.0
    daily_std = opt["std_monthly_demand"] / np.sqrt(30.0)

    # EOQ = sqrt(2 * D * S / H)
    holding_cost_per_unit = np.maximum(0.01, opt["avg_unit_cost"] * hold_rate)
    opt["eoq_qty"] = np.round(np.sqrt(np.maximum(0.0, 2.0 * opt["annual_demand"] * ord_cost / holding_cost_per_unit)), 0)

    # Safety stock with combined demand + lead time uncertainty
    lt_d = np.maximum(1.0, opt["avg_lead_time_days"])
    lt_std = np.maximum(0.0, opt["lead_time_std_days"])
    demand_lt_std = np.sqrt(lt_d * (daily_std ** 2) + (daily_d ** 2) * (lt_std ** 2))
    opt["safety_stock_qty"] = np.round(z * demand_lt_std, 0)
    opt["lead_time_demand_qty"] = np.round(daily_d * lt_d, 0)
    opt["reorder_point_qty"] = np.round(opt["lead_time_demand_qty"] + opt["safety_stock_qty"], 0)
    opt["inventory_coverage_days"] = np.round(opt["current_on_hand_qty"] / np.maximum(0.01, daily_d), 1).clip(upper=999.0)

    # Stockout probability P(D_LT > OnHand)
    opt["stockout_probability"] = np.round(
        np.where(
            demand_lt_std > 0.01,
            1.0 - norm.cdf((opt["current_on_hand_qty"] - opt["lead_time_demand_qty"]) / demand_lt_std),
            np.where(opt["current_on_hand_qty"] < opt["lead_time_demand_qty"], 1.0, 0.0),
        ),
        4,
    )
    opt["reorder_alert_flag"] = (opt["current_on_hand_qty"] <= opt["reorder_point_qty"]).astype(int)
    opt["recommended_order_qty"] = np.where(
        opt["reorder_alert_flag"] == 1,
        np.maximum(opt["eoq_qty"], opt["reorder_point_qty"] - opt["current_on_hand_qty"]),
        0.0,
    ).round(0)
    opt["is_recommendation_only"] = True

    # ABC classification on annual demand value
    opt = opt.sort_values("annual_demand_value", ascending=False).reset_index(drop=True)
    cum_share = opt["annual_demand_value"].cumsum() / max(1.0, opt["annual_demand_value"].sum())
    a_cut, b_cut = cfg["abc_thresholds"]
    opt["abc_class"] = np.where(cum_share <= a_cut, "A", np.where(cum_share <= b_cut, "B", "C"))

    # XYZ classification on demand CV
    opt["demand_cv"] = np.round(opt["std_monthly_demand"] / np.maximum(0.01, opt["avg_monthly_demand"]), 3)
    x_cut, y_cut = cfg["xyz_cv_thresholds"]
    opt["xyz_class"] = np.where(opt["demand_cv"] <= x_cut, "X", np.where(opt["demand_cv"] <= y_cut, "Y", "Z"))
    opt["abc_xyz_segment"] = opt["abc_class"] + opt["xyz_class"]
    opt["target_service_level"] = svc
    opt["source_system_id"] = "SYN_OPS"
    opt["is_synthetic"] = True
    return opt


def compute_supplier_risk_scores(
    suppliers: pd.DataFrame,
    po_df: pd.DataFrame,
    insp_df: pd.DataFrame,
    dis_df: pd.DataFrame,
) -> pd.DataFrame:
    cfg = load_config()
    w = cfg["risk_weights"]
    th = cfg["risk_thresholds"]

    completed = po_df[po_df["po_status"] == "Completed"].copy()
    po_agg = completed.groupby("supplier_id", as_index=False).agg(
        total_pos=("po_id", "count"),
        total_spend_usd=("total_po_value_usd", "sum"),
        total_ppv_usd=("ppv_usd", "sum"),
        otd_rate=("on_time_flag", "mean"),
        in_full_rate=("in_full_flag", "mean"),
        avg_lead_time_days=("actual_lead_time_days", "mean"),
        po_lead_time_std_days=("actual_lead_time_days", "std"),
        total_ordered=("ordered_qty", "sum"),
        total_defective=("defective_units", "sum"),
        contract_compliance_rate=("is_contract_compliant", "mean"),
        maverick_spend_usd=("total_po_value_usd", lambda s: float(s[completed.loc[s.index, "is_maverick_spend"]].sum())),
        unit_cost_std=("actual_unit_cost_usd", "std"),
        unit_cost_mean=("actual_unit_cost_usd", "mean"),
    )
    insp_agg = insp_df.groupby("supplier_id", as_index=False).agg(
        inspections=("inspection_id", "count"),
        pass_rate=("inspection_result", lambda s: float((s == "Pass").mean())),
        units_inspected=("units_inspected", "sum"),
        units_failed=("units_failed", "sum"),
    )
    dis_agg = dis_df.groupby("supplier_id", as_index=False).agg(
        disruption_count=("event_id", "count"),
        avg_disruption_impact=("impact_score", "mean"),
        financial_exposure_usd=("estimated_financial_exposure_usd", "sum"),
    )

    df = (
        suppliers.merge(po_agg, on="supplier_id", how="left")
        .merge(insp_agg, on="supplier_id", how="left")
        .merge(dis_agg, on="supplier_id", how="left")
    )

    total_spend_all = max(1.0, float(df["total_spend_usd"].fillna(0).sum()))
    df["total_spend_usd"] = df["total_spend_usd"].fillna(0.0)
    df["spend_share_pct"] = df["total_spend_usd"] / total_spend_all
    df["otd_rate"] = df["otd_rate"].fillna(df["base_otd_rate"])
    df["in_full_rate"] = df["in_full_rate"].fillna(0.95)
    df["defect_rate"] = np.where(df["total_ordered"].fillna(0) > 0, df["total_defective"].fillna(0) / df["total_ordered"], df["base_defect_rate"])
    df["avg_lead_time_days"] = df["avg_lead_time_days"].fillna(df["base_lead_time_days"])
    df["lead_time_std_days"] = df["po_lead_time_std_days"].fillna(df["lead_time_std_days"])
    df["lead_time_cv"] = df["lead_time_std_days"] / np.maximum(1.0, df["avg_lead_time_days"])
    df["cost_cv"] = (df["unit_cost_std"].fillna(0.0) / np.maximum(1.0, df["unit_cost_mean"].fillna(1.0))).clip(0, 1.0)
    df["disruption_count"] = df["disruption_count"].fillna(0).astype(int)
    df["financial_exposure_usd"] = df["financial_exposure_usd"].fillna(0.0)
    df["contract_compliance_rate"] = df["contract_compliance_rate"].fillna(0.90)
    df["maverick_spend_usd"] = df["maverick_spend_usd"].fillna(0.0)
    df["pass_rate"] = df["pass_rate"].fillna(0.92)

    # Normalize each risk component to 0-100 (higher = riskier)
    r_delivery = np.clip((1.0 - df["otd_rate"]) * 220.0, 0, 100)
    r_quality = np.clip(df["defect_rate"] * 1200.0, 0, 100)
    r_lt_var = np.clip(df["lead_time_cv"] * 165.0, 0, 100)
    conc_norm = df["spend_share_pct"] / max(0.001, float(df["spend_share_pct"].max()))
    r_conc = np.clip(conc_norm * 70.0 + df["single_source_flag"].astype(float) * 30.0, 0, 100)
    r_cost_var = np.clip(df["cost_cv"] * 140.0, 0, 100)
    r_disrupt = np.clip(df["disruption_count"] * 22.0 + df["avg_disruption_impact"].fillna(0.0) * 6.0, 0, 100)

    df["risk_delivery"] = np.round(r_delivery, 2)
    df["risk_quality"] = np.round(r_quality, 2)
    df["risk_lead_time_var"] = np.round(r_lt_var, 2)
    df["risk_concentration"] = np.round(r_conc, 2)
    df["risk_cost_var"] = np.round(r_cost_var, 2)
    df["risk_disruption"] = np.round(r_disrupt, 2)

    score = (
        w["delivery_reliability"] * r_delivery
        + w["product_quality"] * r_quality
        + w["lead_time_variability"] * r_lt_var
        + w["supplier_concentration"] * r_conc
        + w["cost_variability"] * r_cost_var
        + w["disruption_exposure"] * r_disrupt
    )
    df["supplier_risk_score"] = np.round(np.clip(score, 0, 100), 2)
    df["risk_tier"] = np.where(
        df["supplier_risk_score"] >= th["critical_min"], "Critical",
        np.where(df["supplier_risk_score"] >= th["moderate_max"], "High",
                 np.where(df["supplier_risk_score"] >= th["low_max"], "Moderate", "Low")),
    )
    df["is_heuristic_score"] = True
    df["source_system_id"] = "SYN_OPS"
    df["is_synthetic"] = True
    logger.info(
        "Computed supplier risk scores for %d suppliers (mean=%.1f, critical=%d)",
        len(df), df["supplier_risk_score"].mean(), int((df["risk_tier"] == "Critical").sum()),
    )
    return df
