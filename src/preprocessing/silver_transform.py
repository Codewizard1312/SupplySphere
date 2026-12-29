"""Silver layer transformation: clean, validate, and standardize DataCo and Olist independently.

CRITICAL DESIGN PRINCIPLE:
DataCo Global and Olist Brazil identities are kept strictly separate.
We NEVER artificially match customers, orders, sellers, or products across systems.
Every row carries `source_system_id` (`DATACO` or `OLIST`) and preserves original currency codes.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.utils.config import get_logger, load_config, resolve_path

logger = get_logger(__name__)


def _standardize_country(val: Any) -> str:
    if pd.isna(val):
        return "Unknown"
    s = str(val).strip()
    mapping = {
        "EE. UU.": "USA",
        "United States": "USA",
        "US": "USA",
        "Estados Unidos": "USA",
        "BR": "Brazil",
        "Brasil": "Brazil",
        "Reino Unido": "United Kingdom",
        "Alemania": "Germany",
        "Francia": "France",
        "Espana": "Spain",
        "España": "Spain",
        "Italia": "Italy",
        "Mexico": "Mexico",
        "México": "Mexico",
        "Puerto Rico": "Puerto Rico",
        "Brasil": "Brazil",
    }
    return mapping.get(s, s)


def _standardize_region(market: Any, country: str) -> str:
    if country == "Brazil":
        return "LATAM"
    if pd.isna(market):
        return "Global"
    s = str(market).strip()
    return {
        "USCA": "North America",
        "LATAM": "LATAM",
        "Europe": "Europe",
        "Pacific Asia": "Asia Pacific",
        "Africa": "Africa",
    }.get(s, s)


def process_dataco(cfg: dict[str, Any]) -> dict[str, pd.DataFrame]:
    raw_path = resolve_path(cfg["paths"]["raw_dataco"]) / cfg["datasets"]["dataco"]["filename"]
    if not raw_path.exists():
        raise FileNotFoundError(f"DataCo raw CSV not found at {raw_path}. Run scripts/download_data.py first.")

    logger.info("Loading DataCo raw CSV from %s", raw_path.name)
    df = pd.read_csv(raw_path, encoding="latin-1", low_memory=False)
    raw_rows = len(df)

    # Deduplicate by Order Item Id (natural grain)
    df = df.drop_duplicates(subset=["Order Item Id"]).copy()
    dedup_rows = len(df)

    # Parse dates safely
    df["order_date"] = pd.to_datetime(df["order date (DateOrders)"], errors="coerce")
    df["shipping_date"] = pd.to_datetime(df["shipping date (DateOrders)"], errors="coerce")
    df = df[df["order_date"].notna()].copy()

    # Standardize geography & shipping
    df["customer_country_std"] = df["Order Country"].apply(_standardize_country)
    df["region_std"] = df.apply(lambda r: _standardize_region(r.get("Market"), r["customer_country_std"]), axis=1)
    df["order_state_std"] = df["Order State"].fillna("Unknown").astype(str).str.strip()
    df["order_city_std"] = df["Order City"].fillna("Unknown").astype(str).str.strip()

    # Shipping mode clean
    df["shipping_mode_std"] = df["Shipping Mode"].fillna("Standard Class").astype(str).str.strip()
    df["delivery_status_std"] = df["Delivery Status"].fillna("Unknown").astype(str).str.strip()
    df["order_status_std"] = df["Order Status"].fillna("Unknown").astype(str).str.strip()

    # Numeric hygiene
    num_cols = [
        "Sales", "Order Item Total", "Order Item Discount", "Order Item Profit Ratio",
        "Order Profit Per Order", "Order Item Quantity", "Order Item Product Price",
        "Days for shipping (real)", "Days for shipment (scheduled)", "Late_delivery_risk",
        "Latitude", "Longitude",
    ]
    for c in num_cols:
        if c in df.columns:
            df[c] = pd.to_numeric(df[c], errors="coerce")

    df["Order Item Quantity"] = df["Order Item Quantity"].fillna(1).clip(lower=1).astype(int)
    df["Sales"] = df["Sales"].fillna(0.0).clip(lower=0.0)
    df["Order Item Total"] = df["Order Item Total"].fillna(df["Sales"]).clip(lower=0.0)
    df["Order Profit Per Order"] = df["Order Profit Per Order"].fillna(0.0)
    df["Late_delivery_risk"] = df["Late_delivery_risk"].fillna(0).astype(int).clip(0, 1)
    df["actual_shipping_days"] = df["Days for shipping (real)"].fillna(0).clip(lower=0)
    df["scheduled_shipping_days"] = df["Days for shipment (scheduled)"].fillna(0).clip(lower=0)
    df["delay_days"] = (df["actual_shipping_days"] - df["scheduled_shipping_days"]).clip(lower=-10, upper=60)
    df["is_late_delivery"] = (df["actual_shipping_days"] > df["scheduled_shipping_days"]).astype(int)
    df["is_on_time"] = (df["is_late_delivery"] == 0).astype(int)
    df["promised_delivery_date"] = df["order_date"] + pd.to_timedelta(df["scheduled_shipping_days"], unit="D")
    df["estimated_actual_delivery_date"] = df["order_date"] + pd.to_timedelta(df["actual_shipping_days"], unit="D")

    # Estimate freight cost proxy cleanly when not provided in DataCo (flagged as estimated!)
    mode_freight_pct = {
        "Same Day": 0.145,
        "First Class": 0.115,
        "Second Class": 0.088,
        "Standard Class": 0.062,
    }
    df["estimated_freight_usd"] = np.round(
        df["Order Item Total"] * df["shipping_mode_std"].map(mode_freight_pct).fillna(0.075), 2
    )
    df["is_freight_estimated"] = True
    df["currency_code"] = "USD"
    df["source_system_id"] = "DATACO"
    df["is_synthetic"] = False

    # Check invalid transactions
    invalid_sales = int((df["Order Item Total"] < 0).sum())
    missing_geo = int((df["order_city_std"] == "Unknown").sum())

    # Build clean DataCo silver DataFrame
    silver = pd.DataFrame({
        "order_item_key": "DC-" + df["Order Item Id"].astype(str),
        "order_key": "DC-" + df["Order Id"].astype(str),
        "order_id_raw": df["Order Id"].astype(str),
        "customer_key": "DC-C-" + df["Order Customer Id"].astype(str),
        "customer_segment": df["Customer Segment"].fillna("Consumer").astype(str).str.strip(),
        "product_key": "DC-P-" + df["Product Card Id"].astype(str),
        "product_name": df["Product Name"].fillna("Unknown Product").astype(str).str.strip(),
        "category_name": df["Category Name"].fillna("Other").astype(str).str.strip(),
        "department_name": df["Department Name"].fillna("General").astype(str).str.strip(),
        "order_date": df["order_date"].dt.date,
        "ship_date": df["shipping_date"].dt.date,
        "promised_delivery_date": df["promised_delivery_date"].dt.date,
        "actual_delivery_date": df["estimated_actual_delivery_date"].dt.date,
        "order_status": df["order_status_std"],
        "delivery_status": df["delivery_status_std"],
        "shipping_mode": df["shipping_mode_std"],
        "region": df["region_std"],
        "country": df["customer_country_std"],
        "state": df["order_state_std"],
        "city": df["order_city_std"],
        "latitude": df["Latitude"].fillna(0.0),
        "longitude": df["Longitude"].fillna(0.0),
        "quantity": df["Order Item Quantity"],
        "unit_price_orig": np.round(df["Order Item Product Price"].fillna(0.0), 2),
        "unit_price_usd": np.round(df["Order Item Product Price"].fillna(0.0), 2),
        "discount_orig": np.round(df["Order Item Discount"].fillna(0.0), 2),
        "discount_usd": np.round(df["Order Item Discount"].fillna(0.0), 2),
        "gross_sales_orig": np.round(df["Sales"], 2),
        "gross_sales_usd": np.round(df["Sales"], 2),
        "net_revenue_orig": np.round(df["Order Item Total"], 2),
        "net_revenue_usd": np.round(df["Order Item Total"], 2),
        "profit_orig": np.round(df["Order Profit Per Order"], 2),
        "profit_usd": np.round(df["Order Profit Per Order"], 2),
        "freight_orig": df["estimated_freight_usd"],
        "freight_usd": df["estimated_freight_usd"],
        "is_freight_estimated": True,
        "scheduled_shipping_days": df["scheduled_shipping_days"],
        "actual_shipping_days": df["actual_shipping_days"],
        "delay_days": df["delay_days"],
        "is_late_delivery": df["is_late_delivery"],
        "is_on_time": df["is_on_time"],
        "late_delivery_risk_source": df["Late_delivery_risk"],
        "order_hour": df["order_date"].dt.hour,
        "order_dow": df["order_date"].dt.dayofweek,
        "order_month": df["order_date"].dt.month,
        "currency_code": "USD",
        "source_system_id": "DATACO",
        "is_synthetic": False,
        "review_score": np.nan,
    })

    logger.info(
        "Silver DataCo complete: %d rows (raw=%d, dedup=%d, invalid_sales=%d, missing_geo=%d)",
        len(silver), raw_rows, dedup_rows, invalid_sales, missing_geo,
    )
    return {"dataco_order_items": silver}


def process_olist(cfg: dict[str, Any]) -> dict[str, pd.DataFrame]:
    raw_dir = resolve_path(cfg["paths"]["raw_olist"])
    brl_to_usd = float(cfg["datasets"]["olist"]["usd_conversion_rate"])

    orders = pd.read_csv(raw_dir / "olist_orders_dataset.csv")
    items = pd.read_csv(raw_dir / "olist_order_items_dataset.csv")
    customers = pd.read_csv(raw_dir / "olist_customers_dataset.csv")
    products = pd.read_csv(raw_dir / "olist_products_dataset.csv")
    sellers = pd.read_csv(raw_dir / "olist_sellers_dataset.csv")
    reviews = pd.read_csv(raw_dir / "olist_order_reviews_dataset.csv")
    cat_trans = pd.read_csv(raw_dir / "product_category_name_translation.csv")
    geo = pd.read_csv(raw_dir / "olist_geolocation_dataset.csv")

    # Deduplicate geolocation by zip prefix using median lat/lon
    geo_zip = (
        geo.groupby("geolocation_zip_code_prefix", as_index=False)[["geolocation_lat", "geolocation_lng"]]
        .median()
        .rename(columns={"geolocation_lat": "latitude", "geolocation_lng": "longitude"})
    )

    # Deduplicate reviews: one latest review score per order
    rev_agg = (
        reviews.sort_values("review_creation_date")
        .drop_duplicates(subset=["order_id"], keep="last")[["order_id", "review_score"]]
    )

    # Translate product categories to English
    products = products.merge(cat_trans, on="product_category_name", how="left")
    products["category_name"] = (
        products["product_category_name_english"]
        .fillna(products["product_category_name"])
        .fillna("Other")
        .astype(str)
        .str.replace("_", " ")
        .str.title()
    )

    # Merge customers + zip coordinates
    customers = customers.merge(
        geo_zip,
        left_on="customer_zip_code_prefix",
        right_on="geolocation_zip_code_prefix",
        how="left",
    )

    # Parse timestamps
    ts_cols = [
        "order_purchase_timestamp",
        "order_approved_at",
        "order_delivered_carrier_date",
        "order_delivered_customer_date",
        "order_estimated_delivery_date",
    ]
    for c in ts_cols:
        orders[c] = pd.to_datetime(orders[c], errors="coerce")

    orders = orders.drop_duplicates(subset=["order_id"])
    orders = orders[orders["order_purchase_timestamp"].notna()].copy()

    items = items.drop_duplicates(subset=["order_id", "order_item_id"]).copy()
    merged = (
        items.merge(orders, on="order_id", how="inner")
        .merge(
            customers[["customer_id", "customer_unique_id", "customer_city", "customer_state", "latitude", "longitude"]],
            on="customer_id",
            how="left",
        )
        .merge(
            products[["product_id", "category_name", "product_weight_g"]],
            on="product_id",
            how="left",
        )
        .merge(
            sellers[["seller_id", "seller_city", "seller_state"]],
            on="seller_id",
            how="left",
        )
        .merge(rev_agg, on="order_id", how="left")
    )

    merged["price"] = pd.to_numeric(merged["price"], errors="coerce").fillna(0.0).clip(lower=0.0)
    merged["freight_value"] = pd.to_numeric(merged["freight_value"], errors="coerce").fillna(0.0).clip(lower=0.0)
    merged["scheduled_days"] = (
        (merged["order_estimated_delivery_date"] - merged["order_purchase_timestamp"]).dt.total_seconds() / 86400.0
    ).clip(lower=1.0, upper=120.0).round(0)
    merged["actual_days"] = (
        (merged["order_delivered_customer_date"] - merged["order_purchase_timestamp"]).dt.total_seconds() / 86400.0
    )
    # Keep actual_days NaN for undelivered orders so we never leak/fabricate deliveries
    delivered_mask = merged["order_delivered_customer_date"].notna() & (merged["actual_days"] >= 0)
    merged.loc[~delivered_mask, "actual_days"] = np.nan
    merged["actual_days"] = merged["actual_days"].clip(upper=180.0).round(0)

    merged["delay_days"] = np.where(
        delivered_mask,
        (merged["actual_days"] - merged["scheduled_days"]).clip(-60, 120),
        np.nan,
    )
    merged["is_late_delivery"] = np.where(
        delivered_mask,
        (merged["actual_days"] > merged["scheduled_days"]).astype(int),
        0,
    )
    merged["is_on_time"] = np.where(delivered_mask, (merged["is_late_delivery"] == 0).astype(int), 0)

    # Approximate margin proxy (Olist does not publish COGS); explicitly documented
    gross_brl = merged["price"]
    freight_brl = merged["freight_value"]
    est_profit_brl = np.round(gross_brl * 0.24 - freight_brl * 0.15, 2)

    delivery_status = np.where(
        ~delivered_mask,
        merged["order_status"].str.title(),
        np.where(merged["is_late_delivery"] == 1, "Late delivery", "Shipping on time"),
    )

    silver = pd.DataFrame({
        "order_item_key": "OL-" + merged["order_id"].astype(str) + "-" + merged["order_item_id"].astype(str),
        "order_key": "OL-" + merged["order_id"].astype(str),
        "order_id_raw": merged["order_id"].astype(str),
        "customer_key": "OL-C-" + merged["customer_unique_id"].fillna(merged["customer_id"]).astype(str),
        "customer_segment": "Consumer",
        "product_key": "OL-P-" + merged["product_id"].astype(str),
        "product_name": merged["category_name"].fillna("Other") + " " + merged["product_id"].str[:6],
        "category_name": merged["category_name"].fillna("Other"),
        "department_name": "E-Commerce Marketplace",
        "order_date": merged["order_purchase_timestamp"].dt.date,
        "ship_date": merged["order_delivered_carrier_date"].dt.date,
        "promised_delivery_date": merged["order_estimated_delivery_date"].dt.date,
        "actual_delivery_date": merged["order_delivered_customer_date"].dt.date,
        "order_status": merged["order_status"].fillna("unknown").str.upper(),
        "delivery_status": delivery_status,
        "shipping_mode": np.where(merged["freight_value"] >= 28, "Express Parcel", np.where(merged["freight_value"] >= 16, "Standard Parcel", "Economy Parcel")),
        "region": "LATAM",
        "country": "Brazil",
        "state": merged["customer_state"].fillna("Unknown").astype(str).str.upper(),
        "city": merged["customer_city"].fillna("Unknown").astype(str).str.title(),
        "latitude": merged["latitude"].fillna(-14.2350),
        "longitude": merged["longitude"].fillna(-51.9253),
        "quantity": 1,
        "unit_price_orig": np.round(gross_brl, 2),
        "unit_price_usd": np.round(gross_brl * brl_to_usd, 2),
        "discount_orig": 0.0,
        "discount_usd": 0.0,
        "gross_sales_orig": np.round(gross_brl, 2),
        "gross_sales_usd": np.round(gross_brl * brl_to_usd, 2),
        "net_revenue_orig": np.round(gross_brl, 2),
        "net_revenue_usd": np.round(gross_brl * brl_to_usd, 2),
        "profit_orig": est_profit_brl,
        "profit_usd": np.round(est_profit_brl * brl_to_usd, 2),
        "freight_orig": np.round(freight_brl, 2),
        "freight_usd": np.round(freight_brl * brl_to_usd, 2),
        "is_freight_estimated": False,
        "scheduled_shipping_days": merged["scheduled_days"],
        "actual_shipping_days": merged["actual_days"],
        "delay_days": merged["delay_days"],
        "is_late_delivery": merged["is_late_delivery"].astype(int),
        "is_on_time": merged["is_on_time"].astype(int),
        "late_delivery_risk_source": np.where(delivered_mask, merged["is_late_delivery"].astype(int), 0),
        "order_hour": merged["order_purchase_timestamp"].dt.hour,
        "order_dow": merged["order_purchase_timestamp"].dt.dayofweek,
        "order_month": merged["order_purchase_timestamp"].dt.month,
        "currency_code": "BRL",
        "source_system_id": "OLIST",
        "is_synthetic": False,
        "review_score": merged["review_score"],
    })

    logger.info("Silver Olist complete: %d order items across %d unique orders", len(silver), silver["order_key"].nunique())
    return {"olist_order_items": silver}


def run_silver_layer() -> dict[str, Any]:
    cfg = load_config()
    silver_dir = resolve_path(cfg["paths"]["silver_dir"])
    silver_dir.mkdir(parents=True, exist_ok=True)

    outputs: dict[str, pd.DataFrame] = {}
    outputs.update(process_dataco(cfg))
    outputs.update(process_olist(cfg))

    summary: dict[str, Any] = {}
    for name, df in outputs.items():
        pq_path = silver_dir / f"{name}.parquet"
        df.to_parquet(pq_path, index=False)
        summary[name] = {
            "rows": int(len(df)),
            "unique_orders": int(df["order_key"].nunique()),
            "null_pct": {k: round(float(v) * 100, 2) for k, v in df.isna().mean().items() if v > 0},
            "date_min": str(df["order_date"].min()),
            "date_max": str(df["order_date"].max()),
            "revenue_usd_sum": round(float(df["net_revenue_usd"].sum()), 2),
        }
        logger.info("Saved silver parquet: %s (%d rows)", pq_path.name, len(df))

    meta_path = resolve_path(cfg["paths"]["reports_dir"]) / "silver_summary.json"
    meta_path.parent.mkdir(parents=True, exist_ok=True)
    with meta_path.open("w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary


if __name__ == "__main__":
    run_silver_layer()
