"""Generate SupplySphere.SemanticModel in native TMDL format + DAX catalog.

Reads real schemas directly from data/processed/gold/*.csv so every column,
dataType, and relationship matches the actual data with zero drift.
"""

from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.validation.dax_spec import MEASURES

GOLD_DIR = ROOT / "data" / "processed" / "gold"
MODEL_DIR = ROOT / "powerbi" / "SupplySphere.SemanticModel"
DEF_DIR = MODEL_DIR / "definition"
TABLES_DIR = DEF_DIR / "tables"
CULTURES_DIR = DEF_DIR / "cultures"

CORE_TABLES = [
    "DimDate", "DimProduct", "DimProductCategory", "DimCustomer",
    "DimSupplier", "DimWarehouse", "DimGeography", "DimShippingMode",
    "DimCarrier", "DimSourceSystem", "DimRiskCategory", "DimCurrency",
    "FactOrders", "FactOrderItems", "FactShipments", "FactInventorySnapshots",
    "FactInventoryMovements", "FactProcurement", "FactWarehouseOperations",
    "FactSupplierPerformance", "FactOperationalCosts", "FactDemandForecast",
    "FactDelayPredictions", "FactSupplierRisk", "FactDisruptionEvents",
    "DimModelComparison", "DimDelayFeatureImportance", "DimCostForecast",
]

DATE_COLS = {
    "date", "order_date", "ship_date", "promised_delivery_date", "actual_delivery_date",
    "snapshot_date", "movement_date", "expected_delivery_date", "ops_month", "perf_month",
    "cost_date", "forecast_date", "event_date", "month_date",
}

INT_COLS = {
    "date_key", "year", "quarter", "month_num", "year_month_sort", "week_num",
    "day_of_month", "day_of_week", "is_weekend", "fiscal_year", "target_sla_days",
    "quantity", "total_quantity", "item_count", "is_late_delivery", "is_on_time",
    "is_perfect_order", "opening_qty", "receipts_qty", "demand_qty", "shipped_qty",
    "stockout_units", "damaged_qty", "closing_qty", "avg_inventory_age_days",
    "stockout_flag", "reorder_alert_flag", "ordered_qty", "received_qty",
    "defective_units", "planned_lead_time_days", "storage_capacity_units",
    "stored_units", "inbound_units", "outbound_units", "orders_processed",
    "orders_fulfilled_on_time", "max_daily_throughput", "payment_terms_days",
    "po_count", "compliant_pos", "total_pos", "disruption_count", "duration_days",
    "horizon_days", "predicted_late_flag", "actual_delay_label", "rank",
}

BOOL_COLS = {
    "is_synthetic", "is_freight_estimated", "is_distance_estimated", "is_synthetic_co2",
    "is_dead_stock_candidate", "is_maverick_spend", "is_contract_compliant",
    "price_lock_flag", "single_source_flag", "is_heuristic_score",
    "is_holdout_prediction", "is_champion",
}

# Relationships: (fromTable, fromCol, toTable, toCol, isActive)
RELATIONSHIPS = [
    # FactOrders
    ("FactOrders", "order_date", "DimDate", "date", True),
    ("FactOrders", "ship_date", "DimDate", "date", False),
    ("FactOrders", "promised_delivery_date", "DimDate", "date", False),
    ("FactOrders", "actual_delivery_date", "DimDate", "date", False),
    ("FactOrders", "customer_key", "DimCustomer", "customer_key", True),
    ("FactOrders", "geo_key", "DimGeography", "geo_key", True),
    ("FactOrders", "shipping_mode_key", "DimShippingMode", "shipping_mode_key", True),
    ("FactOrders", "carrier_id", "DimCarrier", "carrier_id", True),
    ("FactOrders", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    ("FactOrders", "source_system_id", "DimSourceSystem", "source_system_id", True),
    ("FactOrders", "currency_code", "DimCurrency", "currency_code", True),
    # FactOrderItems
    ("FactOrderItems", "order_date", "DimDate", "date", True),
    ("FactOrderItems", "product_key", "DimProduct", "product_key", True),
    ("FactOrderItems", "category_key", "DimProductCategory", "category_key", True),
    ("FactOrderItems", "geo_key", "DimGeography", "geo_key", True),
    ("FactOrderItems", "source_system_id", "DimSourceSystem", "source_system_id", True),
    # FactShipments
    ("FactShipments", "order_date", "DimDate", "date", True),
    ("FactShipments", "geo_key", "DimGeography", "geo_key", True),
    ("FactShipments", "shipping_mode_key", "DimShippingMode", "shipping_mode_key", True),
    ("FactShipments", "carrier_id", "DimCarrier", "carrier_id", True),
    ("FactShipments", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    ("FactShipments", "source_system_id", "DimSourceSystem", "source_system_id", True),
    # FactInventorySnapshots & Movements
    ("FactInventorySnapshots", "snapshot_date", "DimDate", "date", True),
    ("FactInventorySnapshots", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    ("FactInventorySnapshots", "supplier_id", "DimSupplier", "supplier_id", True),
    ("FactInventorySnapshots", "category_key", "DimProductCategory", "category_key", True),
    ("FactInventoryMovements", "movement_date", "DimDate", "date", True),
    ("FactInventoryMovements", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    # FactProcurement
    ("FactProcurement", "order_date", "DimDate", "date", True),
    ("FactProcurement", "supplier_id", "DimSupplier", "supplier_id", True),
    ("FactProcurement", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    ("FactProcurement", "carrier_id", "DimCarrier", "carrier_id", True),
    ("FactProcurement", "category_key", "DimProductCategory", "category_key", True),
    # FactWarehouseOperations
    ("FactWarehouseOperations", "ops_month", "DimDate", "date", True),
    ("FactWarehouseOperations", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    # FactSupplierPerformance & Risk
    ("FactSupplierPerformance", "perf_month", "DimDate", "date", True),
    ("FactSupplierPerformance", "supplier_id", "DimSupplier", "supplier_id", True),
    ("FactSupplierPerformance", "category_key", "DimProductCategory", "category_key", True),
    ("FactSupplierRisk", "supplier_id", "DimSupplier", "supplier_id", True),
    # FactOperationalCosts
    ("FactOperationalCosts", "cost_date", "DimDate", "date", True),
    ("FactOperationalCosts", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    # FactDemandForecast & DelayPredictions
    ("FactDemandForecast", "forecast_date", "DimDate", "date", True),
    ("FactDemandForecast", "source_system_id", "DimSourceSystem", "source_system_id", True),
    ("FactDelayPredictions", "order_date", "DimDate", "date", True),
    ("FactDelayPredictions", "source_system_id", "DimSourceSystem", "source_system_id", True),
    # FactDisruptionEvents
    ("FactDisruptionEvents", "event_date", "DimDate", "date", True),
    ("FactDisruptionEvents", "supplier_id", "DimSupplier", "supplier_id", True),
    ("FactDisruptionEvents", "warehouse_id", "DimWarehouse", "warehouse_id", True),
    ("FactDisruptionEvents", "risk_category_id", "DimRiskCategory", "risk_category_id", True),
]

WHAT_IF_PARAMS = [
    ("Param_DemandGrowth", -0.20, 0.40, 0.05, "0.0%"),
    ("Param_FuelIncrease", -0.10, 0.50, 0.05, "0.0%"),
    ("Param_TransportIncrease", -0.10, 0.40, 0.05, "0.0%"),
    ("Param_WarehouseIncrease", -0.10, 0.30, 0.05, "0.0%"),
    ("Param_LeadTimeIncrease", -0.10, 0.60, 0.05, "0.0%"),
    ("Param_DelayReduction", 0.00, 0.60, 0.05, "0.0%"),
]


def _tag() -> str:
    return str(uuid.uuid4())


def _infer_tmdl_type(col: str, dtype_str: str) -> tuple[str, str, str]:
    """Return (tmdl_dataType, m_type, summarizeBy)."""
    if col in DATE_COLS:
        return ("dateTime", "type date", "none")
    if col in BOOL_COLS:
        return ("boolean", "type logical", "none")
    if col in INT_COLS:
        return ("int64", "Int64.Type", "none" if col.endswith("_key") or col in ("year", "quarter", "month_num", "year_month_sort", "week_num") else "sum")
    if "float" in dtype_str:
        return ("double", "type number", "none" if col in ("latitude", "longitude", "origin_lat", "origin_lon", "destination_lat", "destination_lon") else "sum")
    if "int" in dtype_str:
        return ("int64", "Int64.Type", "none")
    return ("string", "type text", "none")


def _write_table_tmdl(table_name: str, csv_path: Path) -> None:
    df = pd.read_csv(csv_path, nrows=200, low_memory=False)
    lines: list[str] = [f"table {table_name}"]
    if table_name == "DimDate":
        lines.append("\tdataCategory: Time")
    lines.append(f"\tlineageTag: {_tag()}")
    lines.append("")

    m_types: list[str] = []
    for col in df.columns:
        tmdl_type, m_type, summ = _infer_tmdl_type(col, str(df[col].dtype))
        m_types.append(f'{{"{col}", {m_type}}}')
        safe_col = f"'{col}'" if any(ch in col for ch in (" ", "-", "%", "(", ")")) else col
        lines.append(f"\tcolumn {safe_col}")
        lines.append(f"\t\tdataType: {tmdl_type}")
        if table_name == "DimDate" and col == "date":
            lines.append("\t\tisKey")
            lines.append("\t\tformatString: yyyy-mm-dd")
        elif tmdl_type == "dateTime":
            lines.append("\t\tformatString: yyyy-mm-dd")
        elif tmdl_type == "int64":
            lines.append("\t\tformatString: 0")
        elif tmdl_type == "double":
            lines.append("\t\tformatString: #,0.00")
        lines.append(f"\t\tlineageTag: {_tag()}")
        lines.append(f"\t\tsummarizeBy: {summ}")
        lines.append(f"\t\tsourceColumn: {col}")
        if col == "month_name" and table_name == "DimDate":
            lines.append("\t\tsortByColumn: month_num")
        if col == "month_short" and table_name == "DimDate":
            lines.append("\t\tsortByColumn: month_num")
        if col == "year_month" and table_name == "DimDate":
            lines.append("\t\tsortByColumn: year_month_sort")
        if table_name == "DimGeography" and col in ("country", "state", "city"):
            lines.append(f"\t\tdataCategory: {col.title()}")
        elif table_name == "DimGeography" and col == "latitude":
            lines.append("\t\tdataCategory: Latitude")
        elif table_name == "DimGeography" and col == "longitude":
            lines.append("\t\tdataCategory: Longitude")
        lines.append("")

    # Portable Power Query M partition using DataRoot expression parameter
    m_type_str = ", ".join(m_types)
    lines.append(f"\tpartition {table_name} = m")
    lines.append("\t\tmode: import")
    lines.append("\t\tsource =")
    lines.append("\t\t\t\tlet")
    lines.append(f'\t\t\t\t    Source = Csv.Document(File.Contents(DataRoot & "\\{table_name}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),')
    lines.append('\t\t\t\t    Promoted = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),')
    lines.append(f'\t\t\t\t    Typed = Table.TransformColumnTypes(Promoted, {{{m_type_str}}})')
    lines.append("\t\t\t\tin")
    lines.append("\t\t\t\t    Typed")
    lines.append("")
    (TABLES_DIR / f"{table_name}.tmdl").write_text("\n".join(lines), encoding="utf-8")


def _write_measures_tmdl() -> None:
    lines: list[str] = [
        "table _Measures",
        f"\tlineageTag: {_tag()}",
        "",
    ]
    for m in MEASURES:
        lines.append(f"\t/// {m.description}")
        safe_name = f"'{m.name}'"
        lines.append(f"\tmeasure {safe_name} = {m.expression}")
        lines.append(f"\t\tformatString: {m.fmt}")
        lines.append(f"\t\tdisplayFolder: {m.folder}")
        lines.append(f"\t\tlineageTag: {_tag()}")
        lines.append("")

    lines.extend([
        "\tcolumn _Placeholder",
        "\t\tdataType: int64",
        "\t\tisHidden",
        "\t\tformatString: 0",
        f"\t\tlineageTag: {_tag()}",
        "\t\tsummarizeBy: none",
        "\t\tsourceColumn: _Placeholder",
        "",
        "\tpartition _Measures = calculated",
        "\t\tmode: import",
        "\t\tsource = DATATABLE(\"_Placeholder\", INTEGER, {{1}})",
        "",
    ])
    (TABLES_DIR / "_Measures.tmdl").write_text("\n".join(lines), encoding="utf-8")


def _write_whatif_tmdl() -> None:
    for pname, lo, hi, step, fmt in WHAT_IF_PARAMS:
        lines = [
            f"table {pname}",
            f"\tlineageTag: {_tag()}",
            "",
            "\tcolumn Value",
            "\t\tdataType: double",
            f"\t\tformatString: {fmt}",
            f"\t\tlineageTag: {_tag()}",
            "\t\tsummarizeBy: none",
            "\t\tsourceColumn: [Value]",
            "",
            f"\tpartition {pname} = calculated",
            "\t\tmode: import",
            f"\t\tsource = GENERATESERIES({lo}, {hi}, {step})",
            "",
        ]
        (TABLES_DIR / f"{pname}.tmdl").write_text("\n".join(lines), encoding="utf-8")


def _write_dax_docs() -> None:
    dax_dir = ROOT / "dax"
    dax_dir.mkdir(parents=True, exist_ok=True)
    # 1. measures.dax
    dax_lines = ["// SupplySphere Enterprise DAX Measure Library", f"// Total Measures: {len(MEASURES)}", ""]
    cur_folder = ""
    for m in MEASURES:
        if m.folder != cur_folder:
            cur_folder = m.folder
            dax_lines.append(f"// ==================== {cur_folder} ====================")
        dax_lines.append(f"// {m.description} | Format: {m.fmt}")
        dax_lines.append(f"[{m.name}] = {m.expression};")
        dax_lines.append("")
    (dax_dir / "measures.dax").write_text("\n".join(dax_lines), encoding="utf-8")

    # 2. measure_catalog.md
    md_lines = [
        "# SupplySphere DAX Measure Catalog",
        "",
        f"Total non-duplicative DAX measures: **{len(MEASURES)}**",
        "",
        "| # | Folder | Measure | Format | Description | Dependencies |",
        "|---:|---|---|---|---|---|",
    ]
    for i, m in enumerate(MEASURES, start=1):
        md_lines.append(f"| {i} | {m.folder} | `{m.name}` | `{m.fmt}` | {m.description} | `{m.deps}` |")
    (dax_dir / "measure_catalog.md").write_text("\n".join(md_lines), encoding="utf-8")


def generate_semantic_model() -> None:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    CULTURES_DIR.mkdir(parents=True, exist_ok=True)

    # 1. definition.pbism
    pbism = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/item/semanticModel/definitionProperties/1.0.0/schema.json",
        "version": "4.2",
        "settings": {},
    }
    (MODEL_DIR / "definition.pbism").write_text(json.dumps(pbism, indent=2), encoding="utf-8")

    # 2. .platform
    platform = {
        "$schema": "https://developer.microsoft.com/json-schemas/fabric/gitIntegration/platformProperties/2.0.0/schema.json",
        "metadata": {"type": "SemanticModel", "displayName": "SupplySphere"},
        "config": {"version": "2.0", "logicalId": str(uuid.uuid4())},
    }
    (MODEL_DIR / ".platform").write_text(json.dumps(platform, indent=2), encoding="utf-8")

    # 3. database.tmdl
    (DEF_DIR / "database.tmdl").write_text("database\n\tcompatibilityLevel: 1600\n", encoding="utf-8")

    # 4. expressions.tmdl (portable DataRoot parameter)
    win_gold = str(GOLD_DIR.resolve()).replace('"', '""')
    expr_tmdl = (
        f'expression DataRoot = "{win_gold}" meta [IsParameterQuery=true, Type="Text", IsParameterQueryRequired=true]\n'
        f"\tlineageTag: {_tag()}\n"
    )
    (DEF_DIR / "expressions.tmdl").write_text(expr_tmdl, encoding="utf-8")

    # 5. Table TMDLs
    written_tables: list[str] = []
    for tbl in CORE_TABLES:
        csv_p = GOLD_DIR / f"{tbl}.csv"
        if csv_p.exists():
            _write_table_tmdl(tbl, csv_p)
            written_tables.append(tbl)
    _write_measures_tmdl()
    _write_whatif_tmdl()

    # 6. relationships.tmdl
    rel_lines: list[str] = []
    for ft, fc, tt, tc, active in RELATIONSHIPS:
        if ft in written_tables and tt in written_tables:
            rel_lines.append(f"relationship {_tag()}")
            if not active:
                rel_lines.append("\tisActive: false")
            rel_lines.append(f"\tfromColumn: {ft}.{fc}")
            rel_lines.append(f"\ttoColumn: {tt}.{tc}")
            rel_lines.append("")
    (DEF_DIR / "relationships.tmdl").write_text("\n".join(rel_lines), encoding="utf-8")

    # 7. model.tmdl
    all_refs = written_tables + ["_Measures"] + [p[0] for p in WHAT_IF_PARAMS]
    model_lines = [
        "model Model",
        "\tculture: en-US",
        "\tdefaultPowerBIDataSourceVersion: powerBI_V3",
        "\tsourceQueryCulture: en-US",
        "\tdataAccessOptions",
        "\t\tlegacyRedirects",
        "\t\treturnErrorValuesAsNull",
        "",
        "annotation __PBI_TimeIntelligenceEnabled = 0",
        'annotation PBIDesktopVersion = "2.154.1260.0 (26.05)"',
        "",
    ]
    for r in all_refs:
        model_lines.append(f"ref table {r}")
    model_lines.append("")
    model_lines.append("ref cultureInfo en-US")
    (DEF_DIR / "model.tmdl").write_text("\n".join(model_lines), encoding="utf-8")

    # 8. cultures/en-US.tmdl
    (CULTURES_DIR / "en-US.tmdl").write_text("cultureInfo en-US\n\n\tlinguisticMetadata =\n\t\t\t{\"Version\":\"1.0.0\",\"Language\":\"en-US\"}\n\t\tcontentType: json\n", encoding="utf-8")

    # 9. DAX docs
    _write_dax_docs()
    print(f"Generated TMDL Semantic Model: {len(written_tables)} data tables, 1 _Measures ({len(MEASURES)} measures), {len(WHAT_IF_PARAMS)} What-If tables, {len(RELATIONSHIPS)} relationships.")


if __name__ == "__main__":
    generate_semantic_model()
