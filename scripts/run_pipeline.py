"""End-to-end SupplySphere ETL + ML + SQL + Validation pipeline runner."""

from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.ingestion.bronze_ingest import run_bronze_validation
from src.preprocessing.gold_builder import build_gold_layer
from src.preprocessing.silver_transform import run_silver_layer
from src.utils.config import get_logger
from src.validation.data_quality import run_data_quality_checks

logger = get_logger("supplysphere.pipeline")


def main() -> int:
    t0 = time.time()
    logger.info("=== STEP 1: Bronze Layer Validation ===")
    run_bronze_validation()

    logger.info("=== STEP 2: Silver Layer ETL (DataCo + Olist) ===")
    run_silver_layer()

    logger.info("=== STEP 3: Gold Layer + Synthetic Ops + ML + DuckDB ===")
    gold_summary = build_gold_layer()
    logger.info("Gold layer built %d tables.", len(gold_summary["table_counts"]))

    logger.info("=== STEP 4: Automated Data Quality Suite ===")
    dq = run_data_quality_checks()
    logger.info("DQ checks: %d/%d passed (elapsed=%.1fs)", dq["passed_checks"], dq["total_checks"], time.time() - t0)
    return 0 if dq["overall_passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
