"""ETL & synthetic generator sanity tests."""

from src.ingestion.synthetic_generator import generate_synthetic_datasets
from src.optimization.supply_chain_opt import compute_inventory_optimization, compute_supplier_risk_scores


def test_synthetic_generator_flags_all_synthetic():
    syn = generate_synthetic_datasets()
    assert len(syn["suppliers"]) >= 50
    assert len(syn["warehouses"]) >= 8
    assert syn["suppliers"]["is_synthetic"].all()
    assert syn["purchase_orders"]["is_synthetic"].all()
    assert syn["disruption_events"]["is_synthetic"].all()


def test_inventory_optimization_outputs():
    syn = generate_synthetic_datasets()
    opt = compute_inventory_optimization(syn["inventory_snapshots"])
    assert {"eoq_qty", "safety_stock_qty", "reorder_point_qty", "abc_class", "xyz_class"}.issubset(opt.columns)
    assert (opt["eoq_qty"] >= 0).all()
    assert (opt["safety_stock_qty"] >= 0).all()
    assert opt["stockout_probability"].between(0, 1).all()


def test_supplier_risk_bounds():
    syn = generate_synthetic_datasets()
    sr = compute_supplier_risk_scores(syn["suppliers"], syn["purchase_orders"], syn["quality_inspections"], syn["disruption_events"])
    assert sr["supplier_risk_score"].between(0, 100).all()
    assert set(sr["risk_tier"].unique()).issubset({"Low", "Moderate", "High", "Critical"})
