# SupplySphere Deployment & Sharing Guide

## Free-Tier Delivery Model
SupplySphere is intentionally engineered for **zero recurring cost**:

1. **Native Power BI Project (`.pbip`):** Open `powerbi/SupplySphere.pbip` directly in **Power BI Desktop** (Windows, free download).
   - If moving the repository, update the single `DataRoot` Power Query parameter to `<repo>\data\processed\gold` and click **Refresh**.
2. **Optional PBIX Export:** From Power BI Desktop, use `File -> Save As -> Power BI file (.pbix)` if a single-file binary is needed.
3. **GitHub Pages Portfolio Showcase:** Enable GitHub Pages on `docs/` (or root showcase) to share dashboard gallery, architecture, and ML results publicly. *Note: GitHub Pages is a static portfolio showcase, not an interactive live Power BI service report.*
4. **Power BI Service Considerations:** Publishing interactive `.pbix` reports requires a Power BI organizational account; sharing privately requires Pro/PPU licenses. Do **not** activate paid capacity or use Publish to Web for confidential data.
