"""Validate SupplySphere PBIP/PBIR/TMDL structure, JSON validity, DAX counts & bounds."""

from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.validation.dax_spec import MEASURES


def main() -> int:
    checks = []

    def check(name: str, ok: bool, detail: str) -> None:
        checks.append({"check": name, "passed": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

    # 1. JSON files parse cleanly
    json_files = list((ROOT / "powerbi").rglob("*.json")) + list((ROOT / "themes").glob("*.json"))
    bad_json = []
    for jf in json_files:
        try:
            json.loads(jf.read_text(encoding="utf-8"))
        except Exception as exc:
            bad_json.append(f"{jf.name}: {exc}")
    check("All Power BI & Theme JSON valid", len(bad_json) == 0, f"{len(json_files)} files checked, errors={len(bad_json)}")

    # 2. Check PBIR pages & bounds
    pages_dir = ROOT / "powerbi" / "SupplySphere.Report" / "definition" / "pages"
    pages_meta = json.loads((pages_dir / "pages.json").read_text(encoding="utf-8"))
    main_pages = [p for p in pages_meta["pageOrder"] if p.startswith("p")]
    check("12 main dashboard pages exist", len(main_pages) == 12, f"found={len(main_pages)} main + {len(pages_meta['pageOrder']) - len(main_pages)} hidden")

    total_visuals = 0
    overflow = []
    for pid in main_pages:
        pj = json.loads((pages_dir / pid / "page.json").read_text(encoding="utf-8"))
        for vf in (pages_dir / pid / "visuals").glob("*/visual.json"):
            vj = json.loads(vf.read_text(encoding="utf-8"))
            total_visuals += 1
            pos = vj["position"]
            if pos["x"] < 0 or pos["y"] < 0 or pos["x"] + pos["width"] > pj["width"] + 0.5 or pos["y"] + pos["height"] > pj["height"] + 0.5:
                overflow.append(f"{pid}/{vf.parent.name}")
    check("All visuals within 1600x900 canvas", len(overflow) == 0, f"{total_visuals} visuals checked, overflows={len(overflow)}")

    # 3. Check TMDL tables & measures
    tmdl_dir = ROOT / "powerbi" / "SupplySphere.SemanticModel" / "definition" / "tables"
    tmdl_files = list(tmdl_dir.glob("*.tmdl"))
    check("TMDL table files present", len(tmdl_files) >= 30, f"{len(tmdl_files)} TMDL files")

    # 4. Validate every visual measure reference exists in MEASURES
    valid_measures = {m.name for m in MEASURES}
    missing_refs = []
    for vf in pages_dir.rglob("visual.json"):
        txt = vf.read_text(encoding="utf-8")
        for m in re.findall(r'"queryRef"\s*:\s*"_Measures\.([^"]+)"', txt):
            if m not in valid_measures:
                missing_refs.append(f"{vf.parent.name}: {m}")
    check("All visual measure refs resolve in _Measures", len(missing_refs) == 0, f"missing={len(missing_refs)} {missing_refs[:5]}")

    # 5. Validate DAX measure count
    check("DAX measure count >= 100", len(MEASURES) >= 100, f"count={len(MEASURES)}")

    # 6. Write validation report
    passed = all(c["passed"] for c in checks)
    report = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_checks": len(checks),
        "passed_checks": sum(1 for c in checks if c["passed"]),
        "total_main_pages": len(main_pages),
        "total_visuals_on_main_pages": total_visuals,
        "total_dax_measures": len(MEASURES),
        "total_tmdl_tables": len(tmdl_files),
        "overall_passed": passed,
        "checks": checks,
    }
    out = ROOT / "reports" / "validation_report.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
