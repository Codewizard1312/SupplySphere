"""Native Power BI PBIP / PBIR / TMDL structure and bounds validation."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PBI = ROOT / "powerbi"
REPORT = PBI / "SupplySphere.Report" / "definition"
MODEL = PBI / "SupplySphere.SemanticModel" / "definition"


def test_pbip_and_core_files_exist():
    assert (PBI / "SupplySphere.pbip").exists()
    assert (PBI / "SupplySphere.Report" / "definition.pbir").exists()
    assert (PBI / "SupplySphere.SemanticModel" / "definition.pbism").exists()
    assert (MODEL / "model.tmdl").exists()
    assert (MODEL / "relationships.tmdl").exists()
    assert (MODEL / "tables" / "_Measures.tmdl").exists()


def test_12_main_pages_exist_and_fit_canvas():
    pages_meta = json.loads((REPORT / "pages" / "pages.json").read_text(encoding="utf-8"))
    main_pages = [p for p in pages_meta["pageOrder"] if p.startswith("p")]
    assert len(main_pages) == 12, f"Expected 12 main pages, got {len(main_pages)}"
    for pid in main_pages:
        pj = json.loads((REPORT / "pages" / pid / "page.json").read_text(encoding="utf-8"))
        assert pj["width"] == 1600 and pj["height"] == 900
        vdir = REPORT / "pages" / pid / "visuals"
        vfiles = list(vdir.glob("*/visual.json"))
        assert len(vfiles) >= 15
        for vf in vfiles:
            vj = json.loads(vf.read_text(encoding="utf-8"))
            pos = vj["position"]
            assert pos["x"] >= 0 and pos["y"] >= 0
            assert pos["x"] + pos["width"] <= 1600.5, f"Overflow X in {pid}/{vf.parent.name}"
            assert pos["y"] + pos["height"] <= 900.5, f"Overflow Y in {pid}/{vf.parent.name}"


def test_theme_json_valid():
    theme = json.loads((ROOT / "themes" / "SupplySphere.json").read_text(encoding="utf-8"))
    assert theme["background"] == "#0B1220"
    assert "#22D3EE" in theme["dataColors"]
