"""Execute all 6 SQL scripts against DuckDB and save validation summary."""
from __future__ import annotations
import json
from pathlib import Path
import duckdb

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "data" / "processed" / "supplysphere.duckdb"
SQL_DIR = ROOT / "sql"

def main() -> int:
    con = duckdb.connect(str(DB))
    for i in ["01_create_schema.sql", "02_transform_data.sql", "03_fact_tables.sql",
              "04_dimension_tables.sql", "05_business_analytics.sql"]:
        sql_text = (SQL_DIR / i).read_text(encoding="utf-8")
        con.execute(sql_text)
        print(f"Executed SQL: {i}")
    val_df = con.execute((SQL_DIR / "06_validation.sql").read_text(encoding="utf-8")).df()
    print("\n=== SQL Validation Checks ===")
    print(val_df.to_string(index=False))
    issues = int(val_df["issue_count"].sum())
    summary = {
        "sql_scripts_executed": 6,
        "validation_total_issues": issues,
        "validation_results": val_df.to_dict(orient="records"),
    }
    (ROOT / "reports" / "sql_validation.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    con.close()
    return 0 if issues == 0 else 1

if __name__ == "__main__":
    raise SystemExit(main())
