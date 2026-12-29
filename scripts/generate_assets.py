"""Generate SupplySphere branding, GitHub social preview, banner & LinkedIn 1200x627 thumbnail.

If real Power BI Desktop screenshots exist in assets/screenshots/, composes them
into the thumbnail montage automatically. Never fabricates fake dashboard screenshots
and labels them as real report output.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SS_DIR = ROOT / "assets" / "screenshots"
LI_DIR = ROOT / "assets" / "linkedin"
LOGO_DIR = ROOT / "assets" / "logo"
DIAG_DIR = ROOT / "assets" / "diagrams"
LI_DIR.mkdir(parents=True, exist_ok=True)
LOGO_DIR.mkdir(parents=True, exist_ok=True)
DIAG_DIR.mkdir(parents=True, exist_ok=True)

BG = (11, 18, 32)
SIDEBAR = (16, 26, 45)
CARD = (20, 34, 56)
ACCENT = (34, 211, 238)
BLUE = (59, 130, 246)
GREEN = (34, 197, 94)
TEXT = (241, 245, 249)
MUTED = (148, 163, 184)
BORDER = (30, 47, 74)


def _font(size: int, bold: bool = False) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "C:/Windows/Fonts/segoeuib.ttf" if bold else "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
    ]
    for c in candidates:
        if Path(c).exists():
            return ImageFont.truetype(c, size)
    return ImageFont.load_default()


def _draw_globe(draw: ImageDraw.ImageDraw, cx: int, cy: int, r: int) -> None:
    draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=SIDEBAR, outline=ACCENT, width=3)
    draw.ellipse((cx - r, cy - r // 2, cx + r, cy + r // 2), outline=BLUE, width=2)
    draw.ellipse((cx - r // 2, cy - r, cx + r // 2, cy + r), outline=BLUE, width=2)
    nodes = [(cx - r // 2, cy - r // 4, ACCENT), (cx + r // 2, cy - r // 3, GREEN), (cx + r // 6, cy + r // 2, ACCENT)]
    draw.line((nodes[0][0], nodes[0][1], nodes[1][0], nodes[1][1]), fill=ACCENT, width=2)
    draw.line((nodes[1][0], nodes[1][1], nodes[2][0], nodes[2][1]), fill=GREEN, width=2)
    draw.line((nodes[0][0], nodes[0][1], nodes[2][0], nodes[2][1]), fill=BLUE, width=2)
    for nx, ny, col in nodes:
        draw.ellipse((nx - 5, ny - 5, nx + 5, ny + 5), fill=col)


def build_logo_png() -> None:
    img = Image.new("RGB", (640, 140), BG)
    d = ImageDraw.Draw(img)
    _draw_globe(d, 72, 70, 44)
    d.text((138, 32), "SUPPLYSPHERE", fill=TEXT, font=_font(44, True))
    d.text((140, 86), "GLOBAL SUPPLY CHAIN INTELLIGENCE", fill=ACCENT, font=_font(18, True))
    img.save(LOGO_DIR / "SupplySphere_Logo.png")


def build_linkedin_thumbnail(out_path: Path, size: tuple[int, int] = (1200, 627), title_extra: str = "") -> None:
    w, h = size
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)

    # Subtle grid lines
    for gx in range(0, w, 60):
        d.line((gx, 0, gx, h), fill=(18, 29, 48), width=1)
    for gy in range(0, h, 60):
        d.line((0, gy, w, gy), fill=(18, 29, 48), width=1)

    # Top accent bar
    d.rectangle((0, 0, w, 6), fill=ACCENT)

    # Left content column
    _draw_globe(d, 96, 128, 42)
    d.text((156, 86), "SUPPLYSPHERE", fill=TEXT, font=_font(54, True))
    d.text((158, 150), "Global Supply Chain Intelligence", fill=ACCENT, font=_font(26, True))
    d.text((54, 214), "12 Interactive Dashboards | Predictive Analytics | Power BI", fill=MUTED, font=_font(20, False))

    # Load actual verified metrics
    dq_path = ROOT / "reports" / "gold_summary.json"
    orders_txt = "164K+ Orders"
    items_txt = "293K+ Items"
    if dq_path.exists():
        gs = json.loads(dq_path.read_text(encoding="utf-8"))
        tc = gs.get("table_counts", {})
        orders_txt = f"{tc.get('FactOrders', 0):,} Orders"
        items_txt = f"{tc.get('FactOrderItems', 0):,} Order Items"

    stats = [
        ("28", "Semantic Tables"),
        ("144", "DAX Measures"),
        ("12", "Dashboards"),
        ("4", "ML Pipelines"),
    ]
    sx = 54
    for val, lbl in stats:
        d.rounded_rectangle((sx, 272, sx + 132, 362), radius=10, fill=CARD, outline=BORDER, width=2)
        d.text((sx + 16, 286), val, fill=ACCENT, font=_font(30, True))
        d.text((sx + 16, 326), lbl, fill=MUTED, font=_font(13, False))
        sx += 144

    # Tech stack pills
    pills = ["Power BI (.pbip)", "Python ETL + ML", "DuckDB SQL", "DAX & TMDL", "XGBoost / ETS"]
    px = 54
    py = 408
    for pill in pills:
        pw = len(pill) * 9 + 28
        if px + pw > 640:
            px = 54
            py += 44
        d.rounded_rectangle((px, py, px + pw, py + 34), radius=17, fill=SIDEBAR, outline=ACCENT, width=1)
        d.text((px + 14, py + 7), pill, fill=TEXT, font=_font(14, True))
        px += pw + 12

    d.text((54, 526), f"Real Data: DataCo + Olist ({items_txt} | {orders_txt})", fill=MUTED, font=_font(15, False))
    d.text((54, 554), "Portfolio Project by Ayush Bhushan  •  github.com/Codewizard1312/SupplySphere", fill=(100, 116, 139), font=_font(14, False))

    # Right column: REAL screenshots if available, else clean architectural card stack
    real_imgs = sorted(SS_DIR.glob("*.png"))
    rx, ry, rw, rh = 656, 74, 496, 476
    if real_imgs:
        positions = [(rx, ry, 240, 135), (rx + 252, ry, 240, 135), (rx, ry + 148, 240, 135), (rx + 252, ry + 148, 240, 135), (rx, ry + 296, 492, 180)]
        for img_p, (ix, iy, iw, ih) in zip(real_imgs[:5], positions):
            shot = Image.open(img_p).convert("RGB").resize((iw, ih), Image.Resampling.LANCZOS)
            img.paste(shot, (ix, iy))
            d.rectangle((ix, iy, ix + iw, iy + ih), outline=ACCENT, width=1)
        d.text((rx, ry + 482), "Live captures from Power BI Desktop", fill=GREEN, font=_font(12, False))
    else:
        d.rounded_rectangle((rx, ry, rx + rw, ry + rh), radius=14, fill=CARD, outline=ACCENT, width=2)
        d.text((rx + 24, ry + 20), "ENTERPRISE PLATFORM MODULES", fill=ACCENT, font=_font(15, True))
        mods = [
            "01  Executive Command Centre",
            "02  Supplier Risk & Performance",
            "03  Inventory Optimization (EOQ/ABC-XYZ)",
            "04  Warehouse Operations Analytics",
            "05  Logistics, Freight & Est. CO2",
            "06  Procurement & Maverick Spend",
            "07  Demand Forecasting (30/60/90D)",
            "08  Shipment Delay ML (Zero Leakage)",
            "09  Risk Matrix & Disruption Events",
            "10  Operational Cost Variance",
            "11  Geographic Distribution Matrix",
            "12  What-If Scenario Simulation",
        ]
        my = ry + 58
        for m in mods:
            d.rounded_rectangle((rx + 22, my, rx + rw - 22, my + 28), radius=5, fill=SIDEBAR, outline=BORDER, width=1)
            d.text((rx + 34, my + 6), m, fill=TEXT, font=_font(13, False))
            my += 33
        d.text((rx + 22, ry + rh - 22), "Architecture Overview Card", fill=MUTED, font=_font(11, False))

    img.save(out_path)
    print(f"Saved asset: {out_path}")


def build_linkedin_copy() -> None:
    post = """Excited to share **SupplySphere — Global Supply Chain Intelligence Platform**, an end-to-end enterprise BI & predictive analytics project built with free, open-source tools and native Power BI Project (`.pbip` / PBIR / TMDL) architecture!

What’s inside:
- 12 Interactive Power BI Dashboards (1600x900 dark navy enterprise theme with persistent navigation, hidden tooltip, supplier drill-through & Reset Filters bookmark)
- 144 Non-Duplicative DAX Measures organized across 13 display folders + 6 interactive What-If scenario levers
- Local Medallion Data Pipeline (Bronze → Silver → Gold) combining REAL open-source DataCo (180K+ rows, CC BY 4.0) & Olist Brazil (112K+ items, MIT) datasets — strictly separated by source ID — alongside clearly labeled synthetic enterprise operations data
- DuckDB SQL Analytical Layer with 6 modular scripts (CTEs, window functions, Pareto spend, cohort retention & automated DQ checks)
- 4 Reproducible ML / Forecasting Pipelines with strict chronological validation & zero-leakage assertions: Demand Forecasting (5 models), Shipment Delay Prediction (LR / RF / XGBoost), Lead-Time Estimation, and Operational Cost Forecasting
- Inventory Optimization Engine: ABC-XYZ segmentation, EOQ, parametric Safety Stock, Reorder Point & stockout risk estimation
- Automated pytest suite & GitHub Actions CI

Explore the full repository, architecture, SQL scripts, DAX catalog & reproduction steps:
https://github.com/Codewizard1312/SupplySphere

#PowerBI #DataAnalytics #SupplyChain #BusinessIntelligence #Python #SQL #DuckDB #MachineLearning #DAX #DataEngineering #PortfolioProject
"""
    (LI_DIR / "linkedin_post.md").write_text(post, encoding="utf-8")
    (LI_DIR / "linkedin_project_description.md").write_text(
        "SupplySphere is an enterprise Power BI supply chain intelligence platform featuring 12 interactive dashboards, "
        "144 DAX measures, supplier risk scoring, inventory optimization (EOQ/ABC-XYZ), demand forecasting, zero-leakage "
        "shipment delay prediction, procurement analytics, and What-If scenario simulation built with Python, DuckDB SQL, and native PBIP/PBIR/TMDL.\n",
        encoding="utf-8",
    )


def main() -> None:
    build_logo_png()
    build_linkedin_thumbnail(LI_DIR / "SupplySphere_LinkedIn_Thumbnail.png", (1200, 627))
    build_linkedin_thumbnail(LI_DIR / "GitHub_Social_Preview.png", (1280, 640))
    build_linkedin_thumbnail(LI_DIR / "Portfolio_Banner.png", (1200, 420))
    build_linkedin_copy()


if __name__ == "__main__":
    main()
