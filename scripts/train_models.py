"""Standalone script to retrain all SupplySphere ML models."""
import sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.forecasting.demand_forecasting import run_demand_forecasting
from src.models.delay_prediction import run_delay_prediction
from src.utils.config import load_config, resolve_path

if __name__ == "__main__":
    cfg = load_config()
    sdir = resolve_path(cfg["paths"]["silver_dir"])
    items = pd.concat([
        pd.read_parquet(sdir / "dataco_order_items.parquet"),
        pd.read_parquet(sdir / "olist_order_items.parquet"),
    ], ignore_index=True)
    run_demand_forecasting(items)
    run_delay_prediction(items)
    print("ML retraining complete.")
