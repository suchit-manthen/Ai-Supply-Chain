"""Persistent product catalog for the demo store.

The project ships with 16 built-in synthetic supermarket SKUs (data.PRODUCTS).
A store owner can add more products from the Store Overview page. Added
products are saved to backend/data/catalog.json and are included the next time
the forecasting pipeline runs (the synthetic generator builds a plausible daily
demand history from the values the owner entered).

Only owner-added products can be removed; the built-in demo catalog is fixed so
the project always has a complete, presentable dataset.
"""
from __future__ import annotations

import json
import os
import re
import unicodedata

from config import DATA_DIR
from data import PRODUCTS as BUILTIN_PRODUCTS

CATALOG_PATH = os.path.join(DATA_DIR, "catalog.json")

# A gentle weekly pattern for newly added products (Mon..Sun).
DEFAULT_WEEKLY = [0.96, 0.96, 0.98, 1.0, 1.05, 1.10, 1.05]

PUBLIC_FIELDS = ("id", "name", "category", "price", "cost", "lead", "shelf",
                 "stock", "on_order", "max_cover")


def _load():
    try:
        with open(CATALOG_PATH, "r", encoding="utf-8") as handle:
            rows = json.load(handle)
        return rows if isinstance(rows, list) else []
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def _save(rows):
    os.makedirs(DATA_DIR, exist_ok=True)
    tmp = CATALOG_PATH + ".tmp"
    with open(tmp, "w", encoding="utf-8") as handle:
        json.dump(rows, handle, indent=2)
    os.replace(tmp, CATALOG_PATH)


def _slug(text):
    text = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode()
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text or "product"


def builtin_ids():
    return {str(product["id"]) for product in BUILTIN_PRODUCTS}


def custom_products():
    return [product for product in _load() if str(product.get("id")) not in builtin_ids()]


def all_products():
    """Built-in demo catalog followed by owner-added products."""
    used = builtin_ids()
    products = list(BUILTIN_PRODUCTS)
    for product in custom_products():
        pid = str(product.get("id"))
        if pid and pid not in used:
            products.append(product)
            used.add(pid)
    return products


def is_custom(product_id):
    return str(product_id) not in builtin_ids()


def public(product):
    payload = {field: product.get(field) for field in PUBLIC_FIELDS}
    payload["custom"] = is_custom(product.get("id"))
    payload["daily_demand"] = product.get("base")
    return payload


def _number(body, key, default, minimum, maximum, label):
    raw = body.get(key, default)
    try:
        value = float(raw)
    except (TypeError, ValueError):
        raise ValueError(f"Enter a valid {label}.")
    if value < minimum or value > maximum:
        raise ValueError(f"{label} must be between {minimum:g} and {maximum:g}.")
    return value


def add_product(body):
    """Validate an owner-supplied product and persist it. Returns the product spec."""
    body = body or {}
    name = str(body.get("name", "")).strip()
    if not name:
        raise ValueError("Enter a product name.")
    if len(name) > 80:
        raise ValueError("Product name must be 80 characters or fewer.")

    category = str(body.get("category", "General")).strip() or "General"
    price = _number(body, "price", 3.0, 0.01, 100000, "unit price")
    cost = _number(body, "cost", round(price * 0.7, 2), 0.0, 100000, "unit cost")
    lead = int(_number(body, "lead", 3, 1, 60, "supplier lead time"))
    stock = _number(body, "stock", 0, 0, 10_000_000, "current stock")
    demand = _number(body, "daily_demand", 40, 1, 1_000_000, "average daily demand")
    shelf = int(_number(body, "shelf", 30, 1, 3650, "shelf life"))
    on_order = int(_number(body, "on_order", 0, 0, 10_000_000, "stock on order"))

    rows = custom_products()
    used = builtin_ids() | {str(row.get("id")) for row in rows}
    base_id = _slug(name)
    product_id = base_id
    suffix = 2
    while product_id in used:
        product_id = f"{base_id}-{suffix}"
        suffix += 1

    product = dict(
        id=product_id, name=name, category=category, legacy_model=None,
        base=round(demand, 2), price=round(price, 2), cost=round(cost, 2),
        lead=lead, shelf=shelf, stock=round(stock, 2), stock_days=None,
        on_order=on_order, max_cover=max(7, lead * 2),
        weekly=DEFAULT_WEEKLY, season=0.06, temp=0.0, promo=0.4,
        holiday=0.10, noise=0.10,
    )
    rows.append(product)
    _save(rows)
    return product


def remove_product(product_id):
    """Remove an owner-added product. Built-in demo products cannot be removed."""
    pid = str(product_id)
    if pid in builtin_ids():
        raise ValueError("Built-in demo products cannot be removed.")
    rows = custom_products()
    kept = [row for row in rows if str(row.get("id")) != pid]
    if len(kept) == len(rows):
        raise ValueError("That product was not found in the added catalog.")
    _save(kept)
    return True
