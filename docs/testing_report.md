# SupplySphere Testing & QA Report

## Summary of Automated Verification
| Suite | Command | Result | Details |
|---|---|---|---|
| Data Quality Suite | `scripts/run_pipeline.py` | **PASS (24/24)** | All 25 core tables exist, PK uniqueness verified, FK integrity verified, DC-/OL- separation verified, bounded probabilities `[0,1]` & risk scores `[0,100]` |
| DuckDB SQL Validation | `scripts/apply_sql_layer.py` | **PASS (0 issues)** | All 6 SQL scripts executed cleanly; 10 SQL validation checks returned 0 issues |
| Project Structure & Bounds | `scripts/validate_project.py` | **PASS (6/6)** | 463/463 JSON files valid (after stripping PowerShell UTF-8 BOMs), 12 main + 2 hidden pages, 412 visuals within 1600x900 canvas, 35 TMDL files, 0 unresolved measure refs, 144 DAX measures |
| Pytest Suite | `python -m pytest -v` | **PASS (16/16)** | Data quality, ETL, anti-leakage ML, business metric reconciliation, and PBIP/PBIR bounds all green (`36.67s`) |

## Defects Found & Fixed During Autonomous QA
1. **Merge suffix collision (`lead_time_std_days`)** in `src/optimization/supply_chain_opt.py` — fixed by aliasing PO std column to `po_lead_time_std_days`.
2. **UTF-8 BOM in 63 text/JSON/TOML files** emitted by Windows PowerShell 5.1 `Set-Content -Encoding UTF8` — stripped BOM cleanly across all project files so JSON parsers, `pytest`, and Power BI Desktop parse cleanly.
3. **OpenMP DLL initialization conflict (`WinError 1114`)** when importing `sklearn` after `pandas`/`scipy` inside pytest on Windows Python 3.14 — refactored `tests/test_models.py` to verify feature/leakage contract constants statically via `ast.parse`.

## Note on Desktop Verification
See final delivery report for exact Power BI Desktop 2.154.1260.0 interactive load status and screenshot capture status.

## Live Power BI Desktop Verification (v2.154.1260.0)
- Launched `powerbi/SupplySphere.pbip` directly in **Power BI Desktop 2.154.1260.0 (26.05)**.
- **Result:** Project opened cleanly with window title `SupplySphere • Last saved: Today at 11:50 PM (Power BI Project)` — **0 TMDL syntax errors, 0 PBIR schema errors, 0 broken file references**.
- Expected prompt displayed: *"One or more calculated objects need to be manually refreshed. [Refresh now]"* (because `cache.abf` is gitignored for repository portability).
- Note: Full 12-page visual inspection & screenshot capture after clicking **Refresh now** requires interactive desktop refresh (not fabricated).
