"""Generate realistic, reproducible supplementary synthetic operational datasets.

These cover enterprise supply-chain functions NOT present in DataCo or Olist:
- Supplier Master & Contracts
- Warehouse Master (global distribution network)
- Purchase Orders & Procurement Spend
- Inventory Snapshots & Movements
- Supplier Quality Inspections
- Transportation Routes, Operating Costs & Carbon Emission Estimates
- Warehouse Operating Expenses
- Supply Disruption Events
- Replenishment Orders

All rows carry `is_synthetic = True` and `source_system_id = 'SYN_OPS'` so they
are unmistakably distinguished from real DataCo and Olist source records.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from src.utils.config import get_logger, load_config, resolve_path

logger = get_logger(__name__)

# Representative global hubs for the synthetic enterprise operations layer
WAREHOUSES = [
    ("WH-001", "North America East Hub", "Newark", "New Jersey", "USA", "North America", 40.7357, -74.1724, 180000),
    ("WH-002", "North America West Hub", "Ontario", "California", "USA", "North America", 34.0633, -117.6509, 165000),
    ("WH-003", "US Midwest Fulfillment", "Chicago", "Illinois", "USA", "North America", 41.8781, -87.6298, 140000),
    ("WH-004", "LATAM Brazil South Hub", "Sao Paulo", "SP", "Brazil", "Latin America", -23.5505, -46.6333, 130000),
    ("WH-005", "LATAM Mexico Hub", "Monterrey", "Nuevo Leon", "Mexico", "Latin America", 25.6866, -100.3161, 95000),
    ("WH-006", "EU West Logistics Center", "Rotterdam", "South Holland", "Netherlands", "Europe", 51.9244, 4.4777, 175000),
    ("WH-007", "EU Central Hub", "Frankfurt", "Hesse", "Germany", "Europe", 50.1109, 8.6821, 150000),
    ("WH-008", "UK Distribution Center", "Birmingham", "West Midlands", "United Kingdom", "Europe", 52.4862, -1.8904, 110000),
    ("WH-009", "APAC Singapore Hub", "Singapore", "Central", "Singapore", "Asia Pacific", 1.3521, 103.8198, 155000),
    ("WH-010", "APAC India West Hub", "Mumbai", "Maharashtra", "India", "Asia Pacific", 19.0760, 72.8777, 125000),
    ("WH-011", "APAC East China Hub", "Shanghai", "Shanghai", "China", "Asia Pacific", 31.2304, 121.4737, 190000),
    ("WH-012", "APAC Japan Hub", "Tokyo", "Tokyo", "Japan", "Asia Pacific", 35.6762, 139.6503, 105000),
]

SUPPLIER_COUNTRIES = [
    ("China", "Asia Pacific", "Shanghai", 31.2304, 121.4737, 0.22),
    ("India", "Asia Pacific", "Pune", 18.5204, 73.8567, 0.14),
    ("USA", "North America", "Dallas", 32.7767, -96.7970, 0.15),
    ("Germany", "Europe", "Stuttgart", 48.7758, 9.1829, 0.10),
    ("Vietnam", "Asia Pacific", "Ho Chi Minh City", 10.8231, 106.6297, 0.08),
    ("Mexico", "Latin America", "Guadalajara", 20.6597, -103.3496, 0.08),
    ("Brazil", "Latin America", "Curitiba", -25.4284, -49.2733, 0.07),
    ("Taiwan", "Asia Pacific", "Taichung", 24.1477, 120.6736, 0.06),
    ("Netherlands", "Europe", "Eindhoven", 51.4416, 5.4697, 0.05),
    ("Japan", "Asia Pacific", "Osaka", 34.6937, 135.5023, 0.05),
]

PRODUCT_CATEGORIES = [
    "Electronics & Tech", "Apparel & Footwear", "Sporting Goods",
    "Home & Furniture", "Health & Beauty", "Industrial Equipment",
    "Accessories & Gear", "Consumer Appliances",
]

CARRIERS = [
    ("CAR-001", "Atlas Global Freight", "Air", 0.91, 1.35, 0.62),
    ("CAR-002", "Meridian Ocean Lines", "Ocean", 0.82, 0.42, 0.016),
    ("CAR-003", "SwiftRail Express", "Rail", 0.88, 0.68, 0.032),
    ("CAR-004", "Apex Road Logistics", "Road", 0.85, 0.95, 0.105),
    ("CAR-005", "Horizon Air Cargo", "Air", 0.93, 1.52, 0.68),
    ("CAR-006", "TransBrasil Express", "Road", 0.79, 0.88, 0.112),
    ("CAR-007", "Pacific Maritime Co", "Ocean", 0.84, 0.39, 0.015),
    ("CAR-008", "EuroLink Intermodal", "Rail", 0.90, 0.72, 0.028),
]

DISRUPTION_TYPES = [
    ("Port Congestion", "Transportation", 3.5, 18),
    ("Severe Weather", "Geographic", 4.0, 12),
    ("Supplier Factory Outage", "Supplier", 4.5, 25),
    ("Customs Clearance Delay", "Transportation", 2.5, 9),
    ("Raw Material Shortage", "Inventory", 4.2, 30),
    ("Carrier Strike / Capacity Crunch", "Operational", 3.8, 14),
    ("Cyber / ERP Disruption", "Operational", 4.6, 7),
    ("Geopolitical Tariff Shift", "Financial", 3.9, 45),
]


def _haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371.0
    p1, p2 = np.radians(lat1), np.radians(lat2)
    dp = np.radians(lat2 - lat1)
    dl = np.radians(lon2 - lon1)
    a = np.sin(dp / 2) ** 2 + np.cos(p1) * np.cos(p2) * np.sin(dl / 2) ** 2
    return float(2 * r * np.arcsin(np.sqrt(np.clip(a, 0.0, 1.0))))


def generate_synthetic_datasets(product_catalog: pd.DataFrame | None = None) -> dict[str, pd.DataFrame]:
    cfg = load_config()
    sc = cfg["synthetic_generation"]
    rng = np.random.default_rng(sc["seed"])
    out_dir = resolve_path(cfg["paths"]["synthetic_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Warehouses
    wh_df = pd.DataFrame(
        WAREHOUSES,
        columns=[
            "warehouse_id", "warehouse_name", "city", "state", "country",
            "region", "latitude", "longitude", "storage_capacity_units",
        ],
    )
    wh_df["max_daily_throughput"] = (wh_df["storage_capacity_units"] * 0.045).astype(int)
    wh_df["fixed_monthly_cost_usd"] = np.round(wh_df["storage_capacity_units"] * rng.uniform(0.95, 1.45, len(wh_df)), 2)
    wh_df["automation_tier"] = rng.choice(["Standard", "Semi-Automated", "Automated"], size=len(wh_df), p=[0.35, 0.40, 0.25])
    wh_df["source_system_id"] = "SYN_OPS"
    wh_df["is_synthetic"] = True

    # 2. Carriers
    car_df = pd.DataFrame(
        CARRIERS,
        columns=[
            "carrier_id", "carrier_name", "transport_mode",
            "base_otd_reliability", "cost_per_ton_km_factor", "co2_kg_per_ton_km",
        ],
    )
    car_df["source_system_id"] = "SYN_OPS"
    car_df["is_synthetic"] = True

    # 3. Suppliers
    n_sup = sc["n_suppliers"]
    probs = np.array([c[5] for c in SUPPLIER_COUNTRIES])
    probs = probs / probs.sum()
    c_idx = rng.choice(len(SUPPLIER_COUNTRIES), size=n_sup, p=probs)
    sup_rows = []
    tiers = rng.choice(["Tier 1 - Strategic", "Tier 2 - Core", "Tier 3 - Transactional"], size=n_sup, p=[0.20, 0.45, 0.35])
    prefixes = ["Vertex", "Apex", "Nexus", "Orion", "Pinnacle", "Sterling", "Vanguard", "Summit", "Global", "Pacific", "Atlas", "Nova"]
    suffixes = ["Components", "Manufacturing", "Industries", "Supply Co.", "Precision Ltd", "Systems", "Textiles", "Logistics", "Materials", "Works"]
    for i in range(n_sup):
        country, region, city, lat, lon, _ = SUPPLIER_COUNTRIES[c_idx[i]]
        base_otd = float(np.clip(rng.normal(0.88 if tiers[i].startswith("Tier 1") else 0.83, 0.065), 0.58, 0.99))
        base_defect = float(np.clip(rng.normal(0.018 if tiers[i].startswith("Tier 1") else 0.032, 0.016), 0.002, 0.12))
        lead_mean = float(np.clip(rng.normal(14 if region == "Asia Pacific" else 9, 5.0), 3, 42))
        sup_rows.append({
            "supplier_id": f"SUP-{i + 1:03d}",
            "supplier_name": f"{prefixes[i % len(prefixes)]} {suffixes[(i * 3) % len(suffixes)]} {i + 1:02d}",
            "supplier_tier": tiers[i],
            "primary_category": PRODUCT_CATEGORIES[i % len(PRODUCT_CATEGORIES)],
            "country": country,
            "region": region,
            "city": city,
            "latitude": round(lat + float(rng.normal(0, 0.4)), 4),
            "longitude": round(lon + float(rng.normal(0, 0.4)), 4),
            "contract_compliance_target": round(float(rng.uniform(0.88, 0.98)), 3),
            "payment_terms_days": int(rng.choice([30, 45, 60, 90], p=[0.30, 0.35, 0.25, 0.10])),
            "contract_status": rng.choice(["Active", "Under Review", "Preferred"], p=[0.55, 0.15, 0.30]),
            "base_otd_rate": round(base_otd, 4),
            "base_defect_rate": round(base_defect, 4),
            "base_lead_time_days": round(lead_mean, 1),
            "lead_time_std_days": round(max(0.8, lead_mean * float(rng.uniform(0.12, 0.38))), 2),
            "single_source_flag": bool(rng.random() < 0.18),
            "annual_capacity_usd": round(float(rng.lognormal(14.2, 0.7)), 2),
            "source_system_id": "SYN_OPS",
            "is_synthetic": True,
        })
    sup_df = pd.DataFrame(sup_rows)

    # 4. Supplier Contracts
    contracts_df = pd.DataFrame({
        "contract_id": [f"CTR-{i + 1:04d}" for i in range(n_sup)],
        "supplier_id": sup_df["supplier_id"],
        "contract_start_date": pd.to_datetime("2024-01-01") + pd.to_timedelta(rng.integers(0, 240, n_sup), unit="D"),
        "contract_term_months": rng.choice([12, 24, 36], size=n_sup, p=[0.35, 0.45, 0.20]),
        "contracted_unit_discount_pct": np.round(rng.uniform(0.02, 0.14, n_sup), 4),
        "sla_otd_pct": np.round(rng.uniform(0.88, 0.97, n_sup), 3),
        "sla_max_defect_pct": np.round(rng.uniform(0.01, 0.04, n_sup), 3),
        "annual_committed_spend_usd": np.round(rng.lognormal(12.8, 0.85, n_sup), 2),
        "price_lock_flag": rng.choice([True, False], size=n_sup, p=[0.68, 0.32]),
        "source_system_id": "SYN_OPS",
        "is_synthetic": True,
    })
    contracts_df["contract_end_date"] = contracts_df["contract_start_date"] + pd.to_timedelta(
        contracts_df["contract_term_months"] * 30, unit="D"
    )

    # 5. Transportation Routes (Supplier -> Warehouse)
    route_rows = []
    n_routes = sc["n_routes"]
    for i in range(n_routes):
        sup = sup_df.iloc[int(rng.integers(0, len(sup_df)))]
        wh = wh_df.iloc[int(rng.integers(0, len(wh_df)))]
        dist_km = _haversine_km(sup["latitude"], sup["longitude"], wh["latitude"], wh["longitude"])
        dist_km = max(180.0, dist_km * 1.18)  # road/sea routing factor
        if dist_km > 4500:
            car = car_df[car_df["transport_mode"].isin(["Ocean", "Air"])].sample(1, random_state=int(rng.integers(1e6))).iloc[0]
        elif dist_km > 1200:
            car = car_df[car_df["transport_mode"].isin(["Rail", "Road", "Air"])].sample(1, random_state=int(rng.integers(1e6))).iloc[0]
        else:
            car = car_df[car_df["transport_mode"].isin(["Road", "Rail"])].sample(1, random_state=int(rng.integers(1e6))).iloc[0]
        speed_km_day = {"Air": 6500, "Ocean": 620, "Rail": 900, "Road": 720}[car["transport_mode"]]
        est_transit = max(1.0, dist_km / speed_km_day + float(rng.uniform(0.5, 3.0)))
        route_rows.append({
            "route_id": f"RT-{i + 1:03d}",
            "origin_country": sup["country"],
            "origin_region": sup["region"],
            "origin_city": sup["city"],
            "origin_lat": sup["latitude"],
            "origin_lon": sup["longitude"],
            "destination_warehouse_id": wh["warehouse_id"],
            "destination_country": wh["country"],
            "destination_region": wh["region"],
            "destination_city": wh["city"],
            "destination_lat": wh["latitude"],
            "destination_lon": wh["longitude"],
            "carrier_id": car["carrier_id"],
            "transport_mode": car["transport_mode"],
            "estimated_distance_km": round(dist_km, 1),
            "is_distance_estimated": True,
            "est_transit_days": round(est_transit, 1),
            "base_cost_per_shipment_usd": round(dist_km * car["cost_per_ton_km_factor"] * rng.uniform(0.55, 1.15) + 140, 2),
            "co2_kg_per_shipment_est": round(dist_km * car["co2_kg_per_ton_km"] * rng.uniform(0.8, 2.2), 2),
            "route_risk_factor": round(float(np.clip(rng.normal(0.32, 0.16), 0.05, 0.90)), 3),
            "source_system_id": "SYN_OPS",
            "is_synthetic": True,
        })
    routes_df = pd.DataFrame(route_rows)

    # 6. Purchase Orders (24 months: 2024-01-01 to 2025-12-31)
    n_po = sc["n_purchase_orders"]
    start_dt = pd.Timestamp("2024-01-01")
    po_dates = start_dt + pd.to_timedelta(rng.integers(0, 730, n_po), unit="D")
    sup_pick = rng.integers(0, len(sup_df), n_po)
    wh_pick = rng.integers(0, len(wh_df), n_po)
    car_pick = rng.integers(0, len(car_df), n_po)

    po_rows = []
    for i in range(n_po):
        sup = sup_df.iloc[sup_pick[i]]
        wh = wh_df.iloc[wh_pick[i]]
        car = car_df.iloc[car_pick[i]]
        order_date = po_dates[i]
        qty = int(rng.integers(25, 1200))
        std_unit_cost = round(float(rng.lognormal(3.6, 0.72)), 2)
        ppv_pct = float(rng.normal(0.015, 0.055))
        actual_unit_cost = round(max(1.5, std_unit_cost * (1 + ppv_pct)), 2)
        maverick = bool(rng.random() < 0.11)
        contract_compliant = not maverick and (rng.random() < 0.91)
        planned_lead = max(3, int(round(sup["base_lead_time_days"])))
        actual_lead = max(1, int(round(rng.normal(planned_lead * (1.06 if rng.random() > sup["base_otd_rate"] else 0.96), sup["lead_time_std_days"]))))
        expected_date = order_date + pd.Timedelta(days=planned_lead)
        received_date = order_date + pd.Timedelta(days=actual_lead)
        status = rng.choice(["Completed", "Completed", "Completed", "In Transit", "Open", "Cancelled"], p=[0.65, 0.15, 0.08, 0.06, 0.04, 0.02])
        defect_rate = max(0.0, float(rng.normal(sup["base_defect_rate"], 0.012)))
        defective_units = min(qty, int(round(qty * defect_rate)))
        freight_cost = round(float(qty * 0.45 * car["cost_per_ton_km_factor"] + rng.uniform(110, 880)), 2)
        po_rows.append({
            "po_id": f"PO-{i + 1:06d}",
            "order_date": order_date.date(),
            "expected_delivery_date": expected_date.date(),
            "actual_delivery_date": received_date.date() if status == "Completed" else pd.NaT,
            "supplier_id": sup["supplier_id"],
            "warehouse_id": wh["warehouse_id"],
            "carrier_id": car["carrier_id"],
            "category_name": sup["primary_category"],
            "po_status": status,
            "ordered_qty": qty,
            "received_qty": max(0, qty - defective_units) if status == "Completed" else 0,
            "defective_units": defective_units if status == "Completed" else 0,
            "standard_unit_cost_usd": std_unit_cost,
            "actual_unit_cost_usd": actual_unit_cost,
            "total_po_value_usd": round(qty * actual_unit_cost, 2),
            "standard_po_value_usd": round(qty * std_unit_cost, 2),
            "ppv_usd": round(qty * (actual_unit_cost - std_unit_cost), 2),
            "freight_cost_usd": freight_cost,
            "planned_lead_time_days": planned_lead,
            "actual_lead_time_days": actual_lead if status == "Completed" else np.nan,
            "on_time_flag": int(actual_lead <= planned_lead) if status == "Completed" else np.nan,
            "in_full_flag": int(defective_units <= qty * 0.01) if status == "Completed" else np.nan,
            "is_maverick_spend": maverick,
            "is_contract_compliant": contract_compliant,
            "currency_code": "USD",
            "source_system_id": "SYN_OPS",
            "is_synthetic": True,
        })
    po_df = pd.DataFrame(po_rows)

    # 7. Supplier Quality Inspections
    n_insp = sc["n_quality_inspections"]
    completed_pos = po_df[po_df["po_status"] == "Completed"]
    insp_sample = completed_pos.sample(min(n_insp, len(completed_pos)), random_state=sc["seed"]).reset_index(drop=True)
    insp_rows = []
    for i, row in insp_sample.iterrows():
        inspected = max(1, int(round(row["ordered_qty"] * rng.uniform(0.10, 0.30))))
        lot_defect_rate = row["defective_units"] / max(1, row["ordered_qty"])
        failed_qty = min(inspected, int(rng.binomial(inspected, min(0.5, max(0.001, lot_defect_rate)))))
        result = "Pass" if failed_qty / inspected <= 0.025 else ("Conditional" if failed_qty / inspected <= 0.06 else "Fail")
        insp_rows.append({
            "inspection_id": f"INS-{i + 1:05d}",
            "po_id": row["po_id"],
            "supplier_id": row["supplier_id"],
            "warehouse_id": row["warehouse_id"],
            "inspection_date": row["actual_delivery_date"],
            "units_inspected": inspected,
            "units_failed": failed_qty,
            "inspection_result": result,
            "defect_type": rng.choice(["None", "Packaging Damage", "Spec Variance", "Cosmetic", "Missing Parts"], p=[0.62, 0.14, 0.10, 0.08, 0.06]) if result != "Pass" else "None",
            "source_system_id": "SYN_OPS",
            "is_synthetic": True,
        })
    insp_df = pd.DataFrame(insp_rows)

    # 8. Inventory Catalog + Monthly Snapshots (24 months x 80 SKUs across warehouses)
    if product_catalog is not None and len(product_catalog) >= 40:
        skus = product_catalog.head(80).copy()
        sku_ids = skus["product_key"].astype(str).tolist()
        sku_cats = skus["category_name"].astype(str).tolist()
        sku_costs = np.clip(skus["unit_price_usd"].fillna(65.0).values * 0.58, 8.0, 650.0)
    else:
        sku_ids = [f"SYN-SKU-{i + 1:04d}" for i in range(80)]
        sku_cats = [PRODUCT_CATEGORIES[i % len(PRODUCT_CATEGORIES)] for i in range(80)]
        sku_costs = np.round(rng.lognormal(3.9, 0.75, 80), 2)

    months = pd.date_range("2024-01-01", periods=sc["n_inventory_months"], freq="MS")
    inv_snap_rows = []
    inv_mov_rows = []
    mov_id = 1
    sku_sup_map = {sku_ids[i]: sup_df.iloc[i % len(sup_df)]["supplier_id"] for i in range(len(sku_ids))}
    sku_wh_map = {sku_ids[i]: [wh_df.iloc[(i + j) % len(wh_df)]["warehouse_id"] for j in range(2)] for i in range(len(sku_ids))}

    for i, sku in enumerate(sku_ids):
        unit_cost = float(sku_costs[i])
        base_monthly_demand = float(rng.lognormal(5.3, 0.85))  # realistic skewed demand for ABC/XYZ
        cv_profile = float(rng.choice([0.15, 0.35, 0.65], p=[0.42, 0.36, 0.22]))
        sup_row = sup_df[sup_df["supplier_id"] == sku_sup_map[sku]].iloc[0]
        lt_days = float(sup_row["base_lead_time_days"])
        lt_std = float(sup_row["lead_time_std_days"])
        is_dead_stock = rng.random() < 0.08
        for wh_id in sku_wh_map[sku]:
            on_hand = max(10, int(round(base_monthly_demand * rng.uniform(0.9, 2.2))))
            for m_idx, m_dt in enumerate(months):
                seasonal = 1.0 + 0.18 * np.sin(2 * np.pi * (m_idx - 2) / 12.0)
                if is_dead_stock and m_idx > 4:
                    demand = max(0, int(rng.poisson(0.5)))
                else:
                    demand = max(1, int(round(rng.normal(base_monthly_demand * seasonal * 0.55, base_monthly_demand * cv_profile * 0.45))))
                receipts = int(round(demand * rng.uniform(0.75, 1.30))) if not is_dead_stock else 0
                damaged = int(rng.binomial(max(1, receipts), 0.008)) if receipts > 0 else 0
                opening = on_hand
                available = max(0, opening + receipts - damaged)
                shipped = min(available, demand)
                stockout_units = max(0, demand - available)
                closing = max(0, available - shipped)
                on_hand = closing
                # Aging bucket proxy
                avg_age_days = int(round(np.clip(closing / max(1.0, demand / 30.0), 3, 420))) if not is_dead_stock else int(220 + m_idx * 18)
                inv_snap_rows.append({
                    "snapshot_date": m_dt.date(),
                    "product_key": sku,
                    "category_name": sku_cats[i],
                    "warehouse_id": wh_id,
                    "supplier_id": sup_row["supplier_id"],
                    "opening_qty": opening,
                    "receipts_qty": receipts,
                    "demand_qty": demand,
                    "shipped_qty": shipped,
                    "stockout_units": stockout_units,
                    "damaged_qty": damaged,
                    "closing_qty": closing,
                    "unit_cost_usd": round(unit_cost, 2),
                    "inventory_value_usd": round(closing * unit_cost, 2),
                    "carrying_cost_usd": round(closing * unit_cost * (cfg["inventory_defaults"]["carrying_cost_rate"] / 12.0), 2),
                    "avg_lead_time_days": round(lt_days, 1),
                    "lead_time_std_days": round(lt_std, 2),
                    "avg_inventory_age_days": avg_age_days,
                    "stockout_flag": int(stockout_units > 0),
                    "is_dead_stock_candidate": bool(avg_age_days > 180 and demand <= 3),
                    "source_system_id": "SYN_OPS",
                    "is_synthetic": True,
                })
                # Compact movement log (inbound + outbound per month)
                if receipts > 0:
                    inv_mov_rows.append({
                        "movement_id": f"MOV-{mov_id:06d}",
                        "movement_date": (m_dt + pd.Timedelta(days=int(rng.integers(1, 12)))).date(),
                        "product_key": sku,
                        "warehouse_id": wh_id,
                        "movement_type": "Inbound Receipt",
                        "quantity": receipts,
                        "value_usd": round(receipts * unit_cost, 2),
                        "source_system_id": "SYN_OPS",
                        "is_synthetic": True,
                    })
                    mov_id += 1
                if shipped > 0:
                    inv_mov_rows.append({
                        "movement_id": f"MOV-{mov_id:06d}",
                        "movement_date": (m_dt + pd.Timedelta(days=int(rng.integers(13, 27)))).date(),
                        "product_key": sku,
                        "warehouse_id": wh_id,
                        "movement_type": "Outbound Fulfillment",
                        "quantity": -shipped,
                        "value_usd": round(shipped * unit_cost, 2),
                        "source_system_id": "SYN_OPS",
                        "is_synthetic": True,
                    })
                    mov_id += 1

    inv_snap_df = pd.DataFrame(inv_snap_rows)
    inv_mov_df = pd.DataFrame(inv_mov_rows)

    # 9. Warehouse Monthly Operations & Operating Expenses
    wh_ops_rows = []
    for _, wh in wh_df.iterrows():
        cap = wh["storage_capacity_units"]
        base_fixed = wh["fixed_monthly_cost_usd"]
        for m_idx, m_dt in enumerate(months):
            util = float(np.clip(rng.normal(0.76 + 0.08 * np.sin(2 * np.pi * m_idx / 12.0), 0.075), 0.42, 0.98))
            stored_units = int(round(cap * util))
            inbound = int(round(stored_units * rng.uniform(0.18, 0.28)))
            outbound = int(round(stored_units * rng.uniform(0.20, 0.30)))
            orders_proc = max(120, int(round(outbound / rng.uniform(3.2, 5.5))))
            picking_acc = float(np.clip(rng.normal(0.982 - (0.015 if util > 0.90 else 0.0), 0.008), 0.92, 0.999))
            proc_hrs = float(np.clip(rng.normal(4.8 + (2.1 if util > 0.90 else 0.0), 1.1), 1.6, 14.0))
            labor_cost = round(orders_proc * rng.uniform(3.8, 5.4), 2)
            utility_cost = round(cap * rng.uniform(0.14, 0.22) * (1 + 0.1 * util), 2)
            maint_cost = round(cap * rng.uniform(0.06, 0.11), 2)
            total_cost = round(base_fixed + labor_cost + utility_cost + maint_cost, 2)
            budget_cost = round(total_cost * rng.uniform(0.92, 1.07), 2)
            wh_ops_rows.append({
                "ops_month": m_dt.date(),
                "warehouse_id": wh["warehouse_id"],
                "storage_capacity_units": cap,
                "stored_units": stored_units,
                "utilization_rate": round(util, 4),
                "inbound_units": inbound,
                "outbound_units": outbound,
                "orders_processed": orders_proc,
                "orders_fulfilled_on_time": int(round(orders_proc * np.clip(rng.normal(0.955, 0.025), 0.82, 0.998))),
                "picking_accuracy_rate": round(picking_acc, 4),
                "avg_processing_hours": round(proc_hrs, 2),
                "fixed_cost_usd": base_fixed,
                "labor_cost_usd": labor_cost,
                "utility_cost_usd": utility_cost,
                "maintenance_cost_usd": maint_cost,
                "total_warehouse_cost_usd": total_cost,
                "budget_cost_usd": budget_cost,
                "source_system_id": "SYN_OPS",
                "is_synthetic": True,
            })
    wh_ops_df = pd.DataFrame(wh_ops_rows)

    # 10. Supply Disruption Events
    dis_rows = []
    n_dis = sc["n_disruption_events"]
    for i in range(n_dis):
        dtype, cat, base_sev, base_dur = DISRUPTION_TYPES[int(rng.integers(0, len(DISRUPTION_TYPES)))]
        sup = sup_df.iloc[int(rng.integers(0, len(sup_df)))]
        wh = wh_df.iloc[int(rng.integers(0, len(wh_df)))]
        ev_date = (start_dt + pd.Timedelta(days=int(rng.integers(0, 725)))).date()
        dur = max(1, int(round(rng.normal(base_dur, max(2.0, base_dur * 0.35)))))
        prob = round(float(np.clip(rng.uniform(0.15, 0.92), 0.05, 0.98)), 3)
        impact = round(float(np.clip(rng.normal(base_sev, 0.6), 1.0, 5.0)), 2)
        fin_exp = round(float(rng.lognormal(10.6 + 0.35 * impact, 0.7)), 2)
        dis_rows.append({
            "event_id": f"EVT-{i + 1:04d}",
            "event_date": ev_date,
            "event_type": dtype,
            "risk_category": cat,
            "supplier_id": sup["supplier_id"],
            "warehouse_id": wh["warehouse_id"],
            "country": sup["country"],
            "region": sup["region"],
            "duration_days": dur,
            "probability_score": prob,
            "impact_score": impact,
            "severity_level": "Critical" if impact >= 4.2 else ("High" if impact >= 3.3 else ("Moderate" if impact >= 2.2 else "Low")),
            "estimated_financial_exposure_usd": fin_exp,
            "mitigation_status": rng.choice(["Mitigated", "Monitoring", "Active", "Escalated"], p=[0.48, 0.25, 0.17, 0.10]),
            "source_system_id": "SYN_OPS",
            "is_synthetic": True,
        })
    dis_df = pd.DataFrame(dis_rows)

    # Save all synthetic CSVs
    outputs = {
        "warehouses": wh_df,
        "carriers": car_df,
        "suppliers": sup_df,
        "supplier_contracts": contracts_df,
        "routes": routes_df,
        "purchase_orders": po_df,
        "quality_inspections": insp_df,
        "inventory_snapshots": inv_snap_df,
        "inventory_movements": inv_mov_df,
        "warehouse_operations": wh_ops_df,
        "disruption_events": dis_df,
    }
    for name, df in outputs.items():
        path = out_dir / f"{name}.csv"
        df.to_csv(path, index=False)
        logger.info("Synthetic saved: %s (%d rows)", path.name, len(df))

    return outputs


if __name__ == "__main__":
    generate_synthetic_datasets()
