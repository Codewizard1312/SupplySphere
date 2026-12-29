"""Lead-time estimation and operational cost forecasting pipelines."""

from __future__ import annotations

import json
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from xgboost import XGBRegressor

from src.utils.config import get_logger, load_config, resolve_path

logger = get_logger(__name__)


def run_lead_time_model(po_df: pd.DataFrame, suppliers: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    cfg = load_config()
    completed = po_df[po_df["po_status"] == "Completed"].copy()
    completed = completed.merge(
        suppliers[["supplier_id", "region", "country", "supplier_tier", "base_otd_rate"]],
        on="supplier_id", how="left",
    )
    completed["order_date_dt"] = pd.to_datetime(completed["order_date"])
    completed["order_month"] = completed["order_date_dt"].dt.month
    completed["order_dow"] = completed["order_date_dt"].dt.dayofweek
    completed = completed.sort_values("order_date_dt").reset_index(drop=True)

    num_cols = ["planned_lead_time_days", "ordered_qty", "total_po_value_usd", "base_otd_rate", "order_month", "order_dow"]
    cat_cols = ["region", "supplier_tier", "carrier_id", "category_name"]
    target = "actual_lead_time_days"

    split = int(len(completed) * 0.80)
    tr, te = completed.iloc[:split], completed.iloc[split:]

    prep = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("scl", StandardScaler())]), num_cols),
        ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), cat_cols),
    ])

    models = {
        "Ridge": Ridge(alpha=1.0),
        "RandomForest": RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
        "XGBoost": XGBRegressor(n_estimators=120, max_depth=5, learning_rate=0.07, random_state=42, n_jobs=-1),
    }

    metrics: dict[str, Any] = {"models": {}, "train_rows": int(len(tr)), "test_rows": int(len(te))}
    best_pipe = None
    best_mae = float("inf")
    best_name = ""

    for name, reg in models.items():
        pipe = Pipeline([("prep", prep), ("reg", reg)])
        pipe.fit(tr[num_cols + cat_cols], tr[target].values)
        pred = np.maximum(1.0, pipe.predict(te[num_cols + cat_cols]))
        mae = float(mean_absolute_error(te[target].values, pred))
        rmse = float(np.sqrt(mean_squared_error(te[target].values, pred)))
        r2 = float(r2_score(te[target].values, pred))
        metrics["models"][name] = {"mae_days": round(mae, 3), "rmse_days": round(rmse, 3), "r2": round(r2, 4)}
        logger.info("Lead-Time [%s] MAE=%.2f days RMSE=%.2f R2=%.3f", name, mae, rmse, r2)
        if mae < best_mae:
            best_mae = mae
            best_name = name
            best_pipe = pipe

    metrics["champion_model"] = best_name
    assert best_pipe is not None

    art_dir = resolve_path(cfg["paths"]["models_artifacts"])
    art_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump(best_pipe, art_dir / "lead_time_champion.joblib")

    all_preds = np.maximum(1.0, best_pipe.predict(completed[num_cols + cat_cols]))
    out = pd.DataFrame({
        "po_id": completed["po_id"].values,
        "predicted_lead_time_days": np.round(all_preds, 2),
        "lead_time_residual_days": np.round(completed[target].values - all_preds, 2),
    })

    m_path = resolve_path(cfg["paths"]["models_metrics"]) / "lead_time_metrics.json"
    m_path.parent.mkdir(parents=True, exist_ok=True)
    with m_path.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    return out, metrics


def run_cost_forecasting(wh_ops: pd.DataFrame, po_df: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    cfg = load_config()
    wh_m = wh_ops.groupby("ops_month", as_index=False)["total_warehouse_cost_usd"].sum().rename(columns={"ops_month": "month_date"})
    po_df2 = po_df.copy()
    po_df2["month_date"] = pd.to_datetime(po_df2["order_date"]).dt.to_period("M").dt.to_timestamp().dt.date
    po_m = po_df2.groupby("month_date", as_index=False).agg(
        procurement_cost_usd=("total_po_value_usd", "sum"),
        freight_cost_usd=("freight_cost_usd", "sum"),
    )
    monthly = wh_m.merge(po_m, on="month_date", how="outer").sort_values("month_date").fillna(0.0)
    monthly["total_ops_cost"] = monthly["total_warehouse_cost_usd"] + monthly["freight_cost_usd"]
    monthly["month_dt"] = pd.to_datetime(monthly["month_date"])
    series = monthly.set_index("month_dt")["total_ops_cost"].asfreq("MS").ffill()

    val_m = 4
    train, val = series.iloc[:-val_m], series.iloc[-val_m:]
    try:
        fit = ExponentialSmoothing(train, trend="add", initialization_method="estimated").fit(optimized=True)
        val_pred = np.maximum(0.0, fit.forecast(val_m).values)
        full_fit = ExponentialSmoothing(series, trend="add", initialization_method="estimated").fit(optimized=True)
        future_pred = np.maximum(0.0, full_fit.forecast(3).values)
    except Exception:
        val_pred = np.full(val_m, float(train.iloc[-3:].mean()))
        future_pred = np.full(3, float(series.iloc[-3:].mean()))

    mae = float(mean_absolute_error(val.values, val_pred))
    rmse = float(np.sqrt(mean_squared_error(val.values, val_pred)))
    wape = float(np.sum(np.abs(val.values - val_pred)) / max(1.0, float(np.sum(np.abs(val.values)))))
    metrics = {
        "model": "Holt_Linear_ETS",
        "history_months": int(len(series)),
        "validation_months": val_m,
        "mae_usd": round(mae, 2),
        "rmse_usd": round(rmse, 2),
        "wape": round(wape, 4),
        "note": "Forecasts synthetic warehouse + freight operating costs (3 months ahead).",
    }
    logger.info("Cost Forecast [Holt_Linear_ETS] WAPE=%.2f%% MAE=$%.0f", wape * 100, mae)

    rows = []
    for dt, v in series.items():
        rows.append({"month_date": dt.date(), "record_type": "Actual", "ops_cost_usd": round(float(v), 2), "lower_95": np.nan, "upper_95": np.nan})
    last_dt = series.index[-1]
    for i, p in enumerate(future_pred, start=1):
        rows.append({
            "month_date": (last_dt + pd.DateOffset(months=i)).date(),
            "record_type": "Forecast",
            "ops_cost_usd": round(float(p), 2),
            "lower_95": round(max(0.0, float(p - 1.96 * rmse)), 2),
            "upper_95": round(float(p + 1.96 * rmse), 2),
        })

    m_path = resolve_path(cfg["paths"]["models_metrics"]) / "cost_forecast_metrics.json"
    with m_path.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    return pd.DataFrame(rows), metrics
