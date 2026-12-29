"""Download official open-source datasets for SupplySphere.

Sources:
1. Olist Brazilian E-Commerce Dataset (MIT License)
   https://github.com/olist/work-at-olist-data
2. DataCo Smart Supply Chain Dataset (CC BY 4.0)
   Official Mendeley Data DOI: https://doi.org/10.17632/8gx2fvg2k6
   (Public Mendeley Data API endpoint: https://data.mendeley.com/public-api/datasets/8gx2fvg2k6)

No credentials or paid APIs are required.
"""

from __future__ import annotations

import hashlib
import json
import logging
import sys
from pathlib import Path
from typing import Any

import requests
import yaml

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "settings.yaml"

OLIST_RAW_BASE = "https://raw.githubusercontent.com/olist/work-at-olist-data/master/datasets"
MENDELEY_API_URL = "https://data.mendeley.com/public-api/datasets/8gx2fvg2k6"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download_file(url: str, dest: Path, timeout: int = 180) -> bool:
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size > 100:
        logger.info("Already present: %s (%.2f MB)", dest.name, dest.stat().st_size / 1e6)
        return True
    try:
        with requests.get(url, stream=True, timeout=timeout, headers={"User-Agent": "SupplySphere/1.0"}) as r:
            r.raise_for_status()
            tmp = dest.with_suffix(dest.suffix + ".part")
            with tmp.open("wb") as f:
                for chunk in r.iter_content(chunk_size=1 << 18):
                    if chunk:
                        f.write(chunk)
            tmp.replace(dest)
        logger.info("Downloaded: %s (%.2f MB)", dest.name, dest.stat().st_size / 1e6)
        return True
    except Exception as exc:
        logger.warning("Failed to download %s from %s: %s", dest.name, url, exc)
        return False


def download_olist(cfg: dict[str, Any]) -> dict[str, Any]:
    out_dir = ROOT / cfg["paths"]["raw_olist"]
    results = {}
    for fname in cfg["datasets"]["olist"]["files"]:
        url = f"{OLIST_RAW_BASE}/{fname}"
        dest = out_dir / fname
        ok = download_file(url, dest)
        results[fname] = {
            "downloaded": ok,
            "source_url": url,
            "size_bytes": dest.stat().st_size if dest.exists() else 0,
            "sha256": sha256_file(dest) if dest.exists() and ok else None,
        }
    return results


def download_dataco(cfg: dict[str, Any]) -> dict[str, Any]:
    out_dir = ROOT / cfg["paths"]["raw_dataco"]
    out_dir.mkdir(parents=True, exist_ok=True)
    target_csv = out_dir / cfg["datasets"]["dataco"]["filename"]
    target_desc = out_dir / cfg["datasets"]["dataco"]["description_filename"]
    results: dict[str, Any] = {}

    if target_csv.exists() and target_csv.stat().st_size > 1_000_000:
        logger.info("DataCo already present: %.2f MB", target_csv.stat().st_size / 1e6)
        results[target_csv.name] = {
            "downloaded": True,
            "source_url": "local_cached",
            "size_bytes": target_csv.stat().st_size,
            "sha256": sha256_file(target_csv),
        }
        return results

    # Attempt 1: Official Mendeley Data public API (CC BY 4.0)
    try:
        resp = requests.get(MENDELEY_API_URL, timeout=30, headers={"User-Agent": "SupplySphere/1.0"})
        if resp.status_code == 200:
            meta = resp.json()
            for file_info in meta.get("files", []):
                fname = file_info.get("filename", "")
                dl_url = file_info.get("content_details", {}).get("download_url")
                if dl_url and fname in (target_csv.name, target_desc.name):
                    dest = out_dir / fname
                    ok = download_file(dl_url, dest, timeout=300)
                    results[fname] = {
                        "downloaded": ok,
                        "source_url": "https://data.mendeley.com/datasets/8gx2fvg2k6",
                        "size_bytes": dest.stat().st_size if dest.exists() else 0,
                        "sha256": sha256_file(dest) if dest.exists() and ok else None,
                    }
        else:
            logger.warning("Mendeley API returned HTTP %s", resp.status_code)
    except Exception as exc:
        logger.warning("Mendeley API error: %s", exc)

    # Attempt 2: Public GitHub mirror if Mendeley API did not deliver CSV
    if not (target_csv.exists() and target_csv.stat().st_size > 1_000_000):
        fallback_urls = [
            "https://raw.githubusercontent.com/ashishpatel26/DataCo-SMART-SUPPLY-CHAIN-FOR-BIG-DATA-ANALYSIS/main/DataCoSupplyChainDataset.csv",
        ]
        for url in fallback_urls:
            if download_file(url, target_csv, timeout=300) and target_csv.stat().st_size > 1_000_000:
                results[target_csv.name] = {
                    "downloaded": True,
                    "source_url": url,
                    "size_bytes": target_csv.stat().st_size,
                    "sha256": sha256_file(target_csv),
                }
                break

    if not target_csv.exists():
        results[target_csv.name] = {
            "downloaded": False,
            "source_url": "https://data.mendeley.com/datasets/8gx2fvg2k6",
            "note": "Manual download available from Mendeley Data (CC BY 4.0) DOI 10.17632/8gx2fvg2k6",
        }
    return results


def main() -> int:
    with CONFIG_PATH.open(encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    manifest = {
        "olist": download_olist(cfg),
        "dataco": download_dataco(cfg),
    }
    manifest_path = ROOT / "data" / "raw" / "download_manifest.json"
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    olist_ok = all(v["downloaded"] for v in manifest["olist"].values())
    dataco_ok = manifest["dataco"].get(cfg["datasets"]["dataco"]["filename"], {}).get("downloaded", False)
    logger.info("Download summary -> Olist complete: %s | DataCo complete: %s", olist_ok, dataco_ok)
    return 0 if (olist_ok and dataco_ok) else 1


if __name__ == "__main__":
    sys.exit(main())
