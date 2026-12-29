"""Automated data quality validation suite for SupplySphere Gold layer."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from typing import Any

import pandas as pd

from src.utils.config import get_logger, load_config, resolve_path

logger = get_logger(__name__)


def run_data_quality_checks() -> dict[str, Any]:
    cfg = load_config()
    gold_dir = resolve_path(cfg["paths"]["gold_dir"])
    checks: list[dict[str, Any]] = []

    def add_check(name: str, passed: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(passed), "detail": detail})
        logger.log(20 if passed else 40, "[%s] %s: %s", "PASS" if passed else "FAIL", name, detail)

    required_tables = [
        "DimDate", "DimProduct", "DimProductCategory", "DimCustomer",
        "DimSupplier", "DimWarehouse", "DimGeography", "DimShippingMode",
        "DimCarrier", "DimSourceSystem", "DimRiskCategory", "DimCurrency",
        "FactOrders", "FactOrderItems", "FactShipments", "FactInventorySnapshots",
        "FactInventoryMovements", "FactProcurement", "FactWarehouseOperations",
        "FactSupplierPerformance", "FactOperationalCosts", "FactDemandForecast",
        "FactDelayPredictions", "FactSupplierRisk", "FactDisruptionEvents",
    ]
    missing = [t for t in required_tables if not (gold_dir / f"{t}.csv").exists()]
    add_check("All 25 core star-schema tables exist", len(missing) == 0, f"Missing: {missing}" if missing else "25/25 present")
    if missing:
        return {"passed": False, "overall_passed": False, "checks": checks}

    pk_map = {
        "DimDate": "date_key", "DimProduct": "product_key", "DimProductCategory": "category_key",
        "DimCustomer": "customer_key", "DimSupplier": "supplier_id", "DimWarehouse": "warehouse_id",
        "DimGeography": "geo_key", "DimShippingMode": "shipping_mode_key", "DimCarrier": "carrier_id",
        "DimSourceSystem": "source_system_id", "DimRiskCategory": "risk_category_id", "DimCurrency": "currency_code",
        "FactOrders": "order_key", "FactOrderItems": "order_item_key", "FactShipments": "shipment_id",
        "FactProcurement": "po_id", "FactDisruptionEvents": "event_id",
    }
    for tbl, pk in pk_map.items():
        df = pd.read_csv(gold_dir / f"{tbl}.csv", usecols=[pk])
        dups = int(df[pk].duplicated().sum())
        nulls = int(df[pk].isna().sum())
        add_check(f"PK unique & non-null: {tbl}.{pk}", dups == 0 and nulls == 0, f"rows={len(df)}, dups={dups}, nulls={nulls}")

    orders = pd.read_csv(gold_dir / "FactOrders.csv")
    dc_ok = orders[orders["source_system_id"] == "DATACO"]["order_key"].str.startswith("DC-").all()
    ol_ok = orders[orders["source_system_id"] == "OLIST"]["order_key"].str.startswith("OL-").all()
    add_check("Source identity separation (DC- vs OL-)", bool(dc_ok and ol_ok), f"DATACO={(orders['source_system_id']=='DATACO').sum()}, OLIST={(orders['source_system_id']=='OLIST').sum()}")

    neg_rev = int((orders["net_revenue_usd"] < 0).sum())
    add_check("Non-negative order revenue", neg_rev == 0, f"negative_rows={neg_rev}")

    costs = pd.read_csv(gold_dir / "FactOperationalCosts.csv")
    neg_cost = int((costs["actual_cost_usd"] < 0).sum())
    add_check("Non-negative operational costs", neg_cost == 0, f"negative_rows={neg_cost}")

    preds = pd.read_csv(gold_dir / "FactDelayPredictions.csv")
    bad_prob = int(((preds["predicted_delay_prob"] < 0) | (preds["predicted_delay_prob"] > 1) | preds["predicted_delay_prob"].isna()).sum())
    add_check("Delay probabilities bounded in [0,1]", bad_prob == 0, f"invalid={bad_prob}, total={len(preds)}")

    sr = pd.read_csv(gold_dir / "FactSupplierRisk.csv")
    bad_sr = int(((sr["supplier_risk_score"] < 0) | (sr["supplier_risk_score"] > 100) | sr["supplier_risk_score"].isna()).sum())
    add_check("Supplier risk scores bounded in [0,100]", bad_sr == 0, f"invalid={bad_sr}, suppliers={len(sr)}")

    sup_ids = set(pd.read_csv(gold_dir / "DimSupplier.csv")["supplier_id"])
    wh_ids = set(pd.read_csv(gold_dir / "DimWarehouse.csv")["warehouse_id"])
    po = pd.read_csv(gold_dir / "FactProcurement.csv")
    add_check("FK integrity: FactProcurement -> DimSupplier & DimWarehouse", bool(po["supplier_id"].isin(sup_ids).all() and po["warehouse_id"].isin(wh_ids).all()), f"rows={len(po)}")

    all_pass = all(c["passed"] for c in checks)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_checks": len(checks),
        "passed_checks": sum(1 for c in checks if c["passed"]),
        "failed_checks": sum(1 for c in checks if not c["passed"]),
        "overall_passed": all_pass,
        "checks": checks,
    }
    out = resolve_path(cfg["paths"]["reports_dir"]) / "data_quality_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report


if __name__ == "__main__":
    run_data_quality_checks()
