"""Bronze layer ingestion: validate raw DataCo & Olist CSVs and record metadata."""

from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import pandas as pd

from src.utils.config import get_logger, load_config, resolve_path

logger = get_logger(__name__)


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def inspect_csv(path: Path, encoding: str = "utf-8") -> dict[str, Any]:
    if not path.exists():
        return {"exists": False, "path": str(path)}
    try:
        df_head = pd.read_csv(path, nrows=5, encoding=encoding, low_memory=False)
    except UnicodeDecodeError:
        encoding = "latin-1"
        df_head = pd.read_csv(path, nrows=5, encoding=encoding, low_memory=False)

    # Fast line count
    with path.open("rb") as f:
        n_lines = sum(1 for _ in f)
    row_count = max(0, n_lines - 1)
    return {
        "exists": True,
        "filename": path.name,
        "encoding": encoding,
        "size_bytes": path.stat().st_size,
        "approx_rows": row_count,
        "columns": list(df_head.columns),
        "n_columns": len(df_head.columns),
        "dtypes_sample": {k: str(v) for k, v in df_head.dtypes.items()},
        "sha256": _sha256(path),
    }


def run_bronze_validation() -> dict[str, Any]:
    cfg = load_config()
    dataco_dir = resolve_path(cfg["paths"]["raw_dataco"])
    olist_dir = resolve_path(cfg["paths"]["raw_olist"])

    report: dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "dataco": {},
        "olist": {},
    }

    dc_file = dataco_dir / cfg["datasets"]["dataco"]["filename"]
    dc_meta = inspect_csv(dc_file, encoding="latin-1")
    report["dataco"][dc_file.name] = dc_meta
    if dc_meta.get("exists"):
        logger.info("Bronze DataCo OK: %s (~%s rows, %s cols)", dc_file.name, dc_meta["approx_rows"], dc_meta["n_columns"])
    else:
        logger.warning("Bronze DataCo MISSING: %s", dc_file)

    for fname in cfg["datasets"]["olist"]["files"]:
        fp = olist_dir / fname
        meta = inspect_csv(fp, encoding="utf-8")
        report["olist"][fname] = meta
        if meta.get("exists"):
            logger.info("Bronze Olist OK: %s (~%s rows, %s cols)", fname, meta["approx_rows"], meta["n_columns"])
        else:
            logger.warning("Bronze Olist MISSING: %s", fp)

    out_path = resolve_path(cfg["paths"]["reports_dir"]) / "bronze_manifest.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    return report


if __name__ == "__main__":
    run_bronze_validation()
