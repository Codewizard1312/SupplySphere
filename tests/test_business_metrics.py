"""Business metrics & DAX catalog consistency tests."""

from pathlib import Path
import pandas as pd

from src.validation.dax_spec import MEASURES

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed" / "gold"
if not (DATA_DIR / "FactOrders.csv").exists():
    DATA_DIR = ROOT / "data" / "sample"


def test_at_least_100_unique_dax_measures():
    names = [m.name for m in MEASURES]
    assert len(MEASURES) >= 100, f"Expected >= 100 measures, got {len(MEASURES)}"
    assert len(names) == len(set(names)), "Duplicate DAX measure names found!"


def test_zero_division_safety():
    for m in MEASURES:
        # Ensure we use DIVIDE instead of raw division operator in formulas
        assert " / " not in m.expression, f"Raw division found in measure: {m.name}"


def test_reconcile_orders_and_items_revenue():
    if not (ROOT / "data" / "processed" / "gold" / "FactOrders.csv").exists():
        return
    orders_sum = pd.read_csv(DATA_DIR / "FactOrders.csv", usecols=["net_revenue_usd"])["net_revenue_usd"].sum()
    items_sum = pd.read_csv(DATA_DIR / "FactOrderItems.csv", usecols=["net_revenue_usd"])["net_revenue_usd"].sum()
    assert abs(orders_sum - items_sum) < 1.0
