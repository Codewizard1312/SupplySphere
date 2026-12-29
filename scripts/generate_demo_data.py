"""Standalone script to regenerate synthetic demo data (without real datasets)."""
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.ingestion.synthetic_generator import generate_synthetic_datasets
if __name__ == "__main__":
    generate_synthetic_datasets()
