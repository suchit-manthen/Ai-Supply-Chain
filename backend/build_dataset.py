"""Build and export the ultra-realistic synthetic SKU dataset.

Usage (from the backend folder):
    python build_dataset.py

Writes to ../dataset/:
    sku_history.csv   daily observed sales for all SKUs (date, product, sales,
                      discount, price, temp, holiday_lift, stockout)
    sku_catalog.csv   SKU attributes (category, price, cost, lead time, ...)
"""
import os

import pandas as pd

from config import SEED
from data import PRODUCTS, generate
from datasource import correct_stockouts

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "dataset")


def build():
    frame, end, _ = generate(SEED)
    history = frame[frame["date"] <= end].copy()
    # Raw observed sales retain the stockout flag; corrected sales replace
    # empty-shelf days with a causal same-weekday estimate (what the models see).
    corrected = correct_stockouts(history.copy())
    history["date"] = history["date"].dt.strftime("%Y-%m-%d")
    corrected["date"] = corrected["date"].dt.strftime("%Y-%m-%d")

    os.makedirs(OUT_DIR, exist_ok=True)
    history_path = os.path.join(OUT_DIR, "sku_history.csv")
    history.to_csv(history_path, index=False)
    corrected_path = os.path.join(OUT_DIR, "sku_history_corrected.csv")
    corrected.to_csv(corrected_path, index=False)

    rows = [dict(
        id=p["id"], name=p["name"], category=p["category"],
        base_daily_demand=p["base"], unit_price=p["price"], unit_cost=p["cost"],
        margin_pct=round((p["price"] - p["cost"]) / p["price"] * 100, 1),
        supplier_lead_days=p["lead"], shelf_life_days=p["shelf"],
        target_days_cover=p["stock_days"], max_cover_days=p["max_cover"],
    ) for p in PRODUCTS]
    catalog_path = os.path.join(OUT_DIR, "sku_catalog.csv")
    pd.DataFrame(rows).to_csv(catalog_path, index=False)

    print(f"Wrote {len(history):,} daily rows for {len(PRODUCTS)} SKUs")
    print(f"Date range: {history['date'].min()} -> {history['date'].max()}")
    print(f"Departments: {len({p['category'] for p in PRODUCTS})}")
    print(f"Stockout-censored days: {int(history['stockout'].sum()):,}")
    print(f"History CSV: {history_path}")
    print(f"Corrected history CSV: {corrected_path}")
    print(f"Catalog CSV: {catalog_path}")
    return history_path, catalog_path


if __name__ == "__main__":
    build()
