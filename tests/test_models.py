"""ML prediction schema, probability bounds, and anti-leakage tests."""

import ast
import json
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data" / "processed" / "gold"
if not (DATA_DIR / "FactDelayPredictions.csv").exists():
    DATA_DIR = ROOT / "data" / "sample"


def _extract_feature_sets() -> tuple[set[str], set[str], set[str]]:
    src = (ROOT / "src" / "models" / "delay_prediction.py").read_text(encoding="utf-8")
    tree = ast.parse(src)
    vals = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("LEAKAGE_FORBIDDEN", "NUMERIC_FEATURES", "CATEGORICAL_FEATURES"):
                vals[name] = set(ast.literal_eval(node.value))
    return vals["LEAKAGE_FORBIDDEN"], vals["NUMERIC_FEATURES"], vals["CATEGORICAL_FEATURES"]


def test_delay_prediction_no_leakage_features():
    forbidden, num_f, cat_f = _extract_feature_sets()
    used = num_f | cat_f
    assert not used.intersection(forbidden), f"Leakage detected: {used & forbidden}"


def test_delay_probabilities_bounded():
    df = pd.read_csv(DATA_DIR / "FactDelayPredictions.csv")
    assert df["predicted_delay_prob"].between(0, 1).all()
    assert df["predicted_delay_prob"].notna().all()


def test_model_metrics_json_valid():
    p = ROOT / "reports" / "model_metrics.json"
    if not p.exists():
        return
    data = json.loads(p.read_text(encoding="utf-8"))
    assert "demand_forecasting" in data
    assert "delay_prediction" in data
    auc = data["delay_prediction"]["models"][data["delay_prediction"]["champion_model"]]["roc_auc"]
    assert 0.50 <= auc <= 1.0
