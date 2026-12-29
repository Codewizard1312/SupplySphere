"""Data quality unit tests against Gold or sample datasets."""

from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed" / "gold"
if not (DATA_DIR / "FactOrders.csv").exists():
    DATA_DIR = ROOT / "data" / "sample"


def test_required_star_schema_tables_present():
    required = [
        "DimDate", "DimProduct", "DimProductCategory", "DimCustomer",
        "DimSupplier", "DimWarehouse", "DimGeography", "DimShippingMode",
        "DimCarrier", "DimSourceSystem", "DimRiskCategory", "DimCurrency",
        "FactOrders", "FactOrderItems", "FactShipments", "FactInventorySnapshots",
        "FactInventoryMovements", "FactProcurement", "FactWarehouseOperations",
        "FactSupplierPerformance", "FactOperationalCosts", "FactDemandForecast",
        "FactDelayPredictions", "FactSupplierRisk", "FactDisruptionEvents",
    ]
    missing = [t for t in required if not (DATA_DIR / f"{t}.csv").exists()]
    assert not missing, f"Missing tables: {missing}"


def test_primary_keys_unique_and_non_null():
    pks = {
        "DimDate": "date_key",
        "DimSupplier": "supplier_id",
        "DimWarehouse": "warehouse_id",
        "FactOrders": "order_key",
        "FactOrderItems": "order_item_key",
        "FactShipments": "shipment_id",
        "FactProcurement": "po_id",
        "FactDisruptionEvents": "event_id",
    }
    for tbl, col in pks.items():
        df = pd.read_csv(DATA_DIR / f"{tbl}.csv", usecols=[col])
        assert df[col].isna().sum() == 0, f"Null PK in {tbl}.{col}"
        assert df[col].duplicated().sum() == 0, f"Duplicate PK in {tbl}.{col}"


def test_source_system_separation():
    df = pd.read_csv(DATA_DIR / "FactOrders.csv", usecols=["order_key", "source_system_id"])
    dc = df[df["source_system_id"] == "DATACO"]
    ol = df[df["source_system_id"] == "OLIST"]
    if len(dc) > 0:
        assert dc["order_key"].str.startswith("DC-").all()
    if len(ol) > 0:
        assert ol["order_key"].str.startswith("OL-").all()


def test_non_negative_financials():
    orders = pd.read_csv(DATA_DIR / "FactOrders.csv", usecols=["net_revenue_usd"])
    assert (orders["net_revenue_usd"] >= 0).all()
    costs = pd.read_csv(DATA_DIR / "FactOperationalCosts.csv", usecols=["actual_cost_usd"])
    assert (costs["actual_cost_usd"] >= 0).all()
