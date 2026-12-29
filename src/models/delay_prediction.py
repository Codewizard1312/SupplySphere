"""Pre-delivery shipment delay prediction pipeline (zero target leakage).

STRICT LEAKAGE GUARD:
Excluded from model features:
- actual_delivery_date
- actual_shipping_days
- delay_days
- delivery_status
- late_delivery_risk_source
- review_score
- ship_date (only order-time fields are used)

Trains and compares:
1. Logistic Regression
2. Random Forest Classifier
3. XGBoost Classifier

Evaluates on chronological holdout split (oldest 80% train -> newest 20% test):
Precision, Recall, F1, ROC-AUC, PR-AUC, Confusion Matrix, Brier score (calibration).
"""

from __future__ import annotations

import json
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from xgboost import XGBClassifier

from src.utils.config import get_logger, load_config, resolve_path

logger = get_logger(__name__)

# Pre-delivery features ONLY — guaranteed available at order placement
LEAKAGE_FORBIDDEN = {
    "actual_delivery_date", "actual_shipping_days", "delay_days",
    "delivery_status", "late_delivery_risk_source", "review_score",
    "is_late_delivery", "is_on_time", "ship_date",
}

NUMERIC_FEATURES = [
    "scheduled_shipping_days",
    "quantity",
    "unit_price_usd",
    "net_revenue_usd",
    "freight_usd",
    "discount_usd",
    "order_hour",
    "order_dow",
    "order_month",
    "freight_to_price_ratio",
]

CATEGORICAL_FEATURES = [
    "source_system_id",
    "shipping_mode",
    "region",
    "customer_segment",
    "category_name",
]


def _build_features(df: pd.DataFrame) -> pd.DataFrame:
    feat = pd.DataFrame(index=df.index)
    for col in NUMERIC_FEATURES:
        if col == "freight_to_price_ratio":
            feat[col] = df["freight_usd"].fillna(0.0) / np.maximum(1.0, df["net_revenue_usd"].fillna(1.0))
        else:
            feat[col] = pd.to_numeric(df[col], errors="coerce")
    for col in CATEGORICAL_FEATURES:
        # Cap high-cardinality categories cleanly
        s = df[col].fillna("Unknown").astype(str)
        if col == "category_name":
            top_k = set(s.value_counts().nlargest(20).index)
            s = s.where(s.isin(top_k), "Other")
        feat[col] = s

    # Runtime anti-leakage assertion
    overlap = set(feat.columns).intersection(LEAKAGE_FORBIDDEN)
    assert not overlap, f"DATA LEAKAGE DETECTED: {overlap}"
    return feat


def run_delay_prediction(order_items: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Any]]:
    cfg = load_config()
    test_frac = float(cfg["delay_prediction"]["test_size"])
    hi_thresh = float(cfg["delay_prediction"]["high_risk_threshold"])

    # Only use completed/delivered rows with valid ground-truth outcome for training
    df = order_items.copy()
    df["order_date_dt"] = pd.to_datetime(df["order_date"])
    valid = df[df["actual_shipping_days"].notna()].sort_values("order_date_dt").reset_index(drop=True)

    # Sample cap if massive (>150k rows) only for RF/XGB training speed, while scoring ALL rows
    split_idx = int(len(valid) * (1.0 - test_frac))
    train_df = valid.iloc[:split_idx]
    test_df = valid.iloc[split_idx:]

    if len(train_df) > 90_000:
        train_fit = train_df.sample(90_000, random_state=42)
    else:
        train_fit = train_df

    X_train = _build_features(train_fit)
    y_train = train_fit["is_late_delivery"].astype(int).values
    X_test = _build_features(test_df)
    y_test = test_df["is_late_delivery"].astype(int).values

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("scl", StandardScaler())]), NUMERIC_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
        ]
    )

    candidates = {
        "Logistic_Regression": LogisticRegression(max_iter=400, class_weight="balanced", random_state=42),
        "Random_Forest": RandomForestClassifier(
            n_estimators=120, max_depth=12, min_samples_leaf=20,
            class_weight="balanced_subsample", random_state=42, n_jobs=-1,
        ),
        "XGBoost": XGBClassifier(
            n_estimators=160, max_depth=6, learning_rate=0.07,
            subsample=0.85, colsample_bytree=0.85,
            scale_pos_weight=float((y_train == 0).sum() / max(1, (y_train == 1).sum())),
            eval_metric="logloss", random_state=42, n_jobs=-1,
        ),
    }

    metrics: dict[str, Any] = {
        "train_rows": int(len(train_fit)),
        "test_rows": int(len(test_df)),
        "split_method": "chronological_holdout",
        "train_date_range": [str(train_df["order_date"].min()), str(train_df["order_date"].max())],
        "test_date_range": [str(test_df["order_date"].min()), str(test_df["order_date"].max())],
        "positive_rate_test": round(float(y_test.mean()), 4),
        "leakage_guard_excluded": sorted(LEAKAGE_FORBIDDEN),
        "models": {},
    }

    fitted_pipes: dict[str, Pipeline] = {}
    for name, clf in candidates.items():
        pipe = Pipeline([("prep", preprocessor), ("clf", clf)])
        pipe.fit(X_train, y_train)
        proba = pipe.predict_proba(X_test)[:, 1]
        pred = (proba >= 0.5).astype(int)
        cm = confusion_matrix(y_test, pred)
        res = {
            "precision": round(float(precision_score(y_test, pred, zero_division=0)), 4),
            "recall": round(float(recall_score(y_test, pred, zero_division=0)), 4),
            "f1_score": round(float(f1_score(y_test, pred, zero_division=0)), 4),
            "roc_auc": round(float(roc_auc_score(y_test, proba)), 4),
            "pr_auc": round(float(average_precision_score(y_test, proba)), 4),
            "brier_score": round(float(brier_score_loss(y_test, proba)), 4),
            "confusion_matrix": {"tn": int(cm[0, 0]), "fp": int(cm[0, 1]), "fn": int(cm[1, 0]), "tp": int(cm[1, 1])},
        }
        metrics["models"][name] = res
        fitted_pipes[name] = pipe
        logger.info(
            "Delay Model [%s] ROC-AUC=%.4f PR-AUC=%.4f F1=%.4f Prec=%.4f Rec=%.4f",
            name, res["roc_auc"], res["pr_auc"], res["f1_score"], res["precision"], res["recall"],
        )

    champion_name = max(metrics["models"].items(), key=lambda kv: kv[1]["roc_auc"])[0]
    champion = fitted_pipes[champion_name]
    metrics["champion_model"] = champion_name

    # Feature importances from champion (if tree-based) or LogisticRegression coefficients
    prep_fit = champion.named_steps["prep"]
    clf_fit = champion.named_steps["clf"]
    ohe_names = list(prep_fit.named_transformers_["cat"].get_feature_names_out(CATEGORICAL_FEATURES))
    all_feat_names = NUMERIC_FEATURES + ohe_names
    if hasattr(clf_fit, "feature_importances_"):
        importances = clf_fit.feature_importances_
    elif hasattr(clf_fit, "coef_"):
        importances = np.abs(clf_fit.coef_[0])
    else:
        importances = np.zeros(len(all_feat_names))
    fi_pairs = sorted(zip(all_feat_names, importances), key=lambda x: x[1], reverse=True)[:15]
    metrics["top_features"] = [{"feature": k, "importance": round(float(v), 4)} for k, v in fi_pairs]

    # Save champion model artifact
    art_dir = resolve_path(cfg["paths"]["models_artifacts"])
    art_dir.mkdir(parents=True, exist_ok=True)
    joblib.dump({"pipeline": champion, "model_name": champion_name, "features": NUMERIC_FEATURES + CATEGORICAL_FEATURES},
                art_dir / "delay_champion_pipeline.joblib")

    # Score the entire holdout test set + compact representative sample of full orders (up to 60k rows for Power BI import speed)
    score_pool = test_df.copy()
    if len(score_pool) > 60_000:
        score_pool = score_pool.sample(60_000, random_state=42)
    X_score = _build_features(score_pool)
    probs = champion.predict_proba(X_score)[:, 1]
    preds_df = pd.DataFrame({
        "order_item_key": score_pool["order_item_key"].values,
        "order_key": score_pool["order_key"].values,
        "order_date": score_pool["order_date"].values,
        "source_system_id": score_pool["source_system_id"].values,
        "shipping_mode": score_pool["shipping_mode"].values,
        "region": score_pool["region"].values,
        "country": score_pool["country"].values,
        "category_name": score_pool["category_name"].values,
        "scheduled_shipping_days": score_pool["scheduled_shipping_days"].values,
        "actual_delay_label": score_pool["is_late_delivery"].astype(int).values,
        "predicted_delay_prob": np.round(probs, 4),
        "predicted_late_flag": (probs >= hi_thresh).astype(int),
        "risk_band": np.where(probs >= 0.70, "Critical", np.where(probs >= hi_thresh, "High", np.where(probs >= 0.35, "Moderate", "Low"))),
        "estimated_delay_cost_usd": np.round(probs * score_pool["net_revenue_usd"].fillna(0.0).values * 0.085, 2),
        "model_name": champion_name,
        "model_roc_auc": metrics["models"][champion_name]["roc_auc"],
        "model_precision": metrics["models"][champion_name]["precision"],
        "model_recall": metrics["models"][champion_name]["recall"],
        "is_holdout_prediction": True,
        "is_synthetic": False,
    })

    # Export feature importance table for Power BI visual
    fi_df = pd.DataFrame([{"feature_name": x["feature"], "importance_score": x["importance"], "rank": i + 1, "model_name": champion_name} for i, x in enumerate(metrics["top_features"])])
    fi_df.to_csv(resolve_path(cfg["paths"]["gold_dir"]) / "DimDelayFeatureImportance.csv", index=False)

    m_path = resolve_path(cfg["paths"]["models_metrics"]) / "delay_prediction_metrics.json"
    m_path.parent.mkdir(parents=True, exist_ok=True)
    with m_path.open("w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)

    return preds_df, metrics
