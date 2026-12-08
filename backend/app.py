"""Flask API for the StockSense demo.

Serves the latest persisted training run from SQLite and exposes the store
catalog. Training is a separate job (pipeline.py / train.py), started by
POST /api/train or POST /api/retrain; the API never trains on startup.

The demo uses the built-in synthetic supermarket dataset only. Store owners can
add products, which are persisted in backend/data/catalog.json and included the
next time the pipeline runs.
"""
import os
import threading

from flask import Flask, jsonify, request
from flask_cors import CORS
import numpy as np
import pandas as pd

import catalog
import datasource
import db
import models
import monitoring
import simulator
from config import DATA_DIR, HOLDING_RATE, HORIZON, INTERVAL_Z, MIN_TRAIN_DAYS, ORDERING_COST, SEED
from data import PRODUCTS, W_STAPLES, _product
from pipeline import train
from views import owner_view, analyst_view  # noqa: F401  re-exported for backwards compatibility

app = Flask(__name__)
CORS(app)

STATE = dict(status="untrained", progress=0, data=None, error=None,
             run_id=None, trained_at=None, duration_s=None, data_source=None,
             run_config=None,
             last_train=dict(source=None, products=None, data_source="synthetic", policy=None))
LOCK = threading.Lock()
_LOADED = False
_DATA_CACHE = {}


def _set_state(**kw):
    with LOCK:
        STATE.update(**kw)


def _backfill_elasticity(owner_data, run_config):
    """Ensure every owner item has promo_elasticity (backfilled from CSV if needed)."""
    items = (owner_data or {}).get("items") or []
    if not items or all("promo_elasticity" in it for it in items):
        return
    emap = {}
    src = (run_config or {}).get("input")
    if src:
        try:
            import os, pandas as pd
            if os.path.exists(src):
                from views import _promo_elasticity
                raw = pd.read_csv(src)
                for pid, grp in raw.groupby("product"):
                    emap[str(pid)] = _promo_elasticity(grp)
        except Exception:
            emap = {}
    for it in items:
        if "promo_elasticity" not in it:
            it["promo_elasticity"] = emap.get(str(it.get("id")), 1.5)


def load_latest():
    """Load the most recent completed run from SQLite into STATE (once per process)."""
    global _LOADED
    with LOCK:
        if _LOADED:
            return STATE["status"]
        _LOADED = True
    db.init_db()
    run = db.latest_run()
    if run is None:
        _set_state(status="untrained")
        return "untrained"
    source = (run.get("config") or {}).get("source", "synthetic")
    _backfill_elasticity(run["owner"], run.get("config"))
    _set_state(status="ready", data=dict(owner=run["owner"], analyst=run["analyst"]), progress=100,
               run_id=run["run_id"], trained_at=run["created_at"], duration_s=run["duration_s"],
               data_source=source, run_config=run.get("config"), error=None)
    return "ready"


def _start_training(**opts):
    """Atomically move to 'training' and launch the pipeline in a worker thread."""
    global _LOADED
    with LOCK:
        if STATE["status"] == "training":
            return False
        STATE.update(status="training", progress=0, error=None, data=None,
                     data_source=opts.get("data_source"))
        STATE["last_train"] = {k: v for k, v in opts.items()}
        _LOADED = True

    def job():
        try:
            run = train(progress_cb=lambda pct, sku=None: _set_state(progress=pct), **opts)
            _set_state(status="ready", data=dict(owner=run["owner"], analyst=run["analyst"]), progress=100,
                       run_id=run["run_id"], trained_at=run["created_at"], duration_s=run["duration_s"],
                       data_source=run["config"].get("source"), run_config=run.get("config"))
        except Exception as e:  # surfaced via /api/status
            _set_state(status="error", error=str(e))

    threading.Thread(target=job, daemon=True).start()
    return True


@app.get("/api/status")
def status():
    load_latest()
    with LOCK:
        return jsonify(status=STATE["status"], progress=STATE["progress"], error=STATE["error"],
                       run_id=STATE["run_id"], trained_at=STATE["trained_at"], duration_s=STATE["duration_s"],
                       data_source=STATE["data_source"])


# ---------------------------------------------------------------- catalog ----

@app.get("/api/products")
def products():
    """The built-in demo catalog plus any products the owner has added."""
    return jsonify(products=[catalog.public(product) for product in catalog.all_products()],
                   builtin=len(catalog.builtin_ids()))


@app.post("/api/products")
def add_product():
    body = request.get_json(silent=True) or {}
    try:
        product = catalog.add_product(body)
    except ValueError as e:
        return jsonify(ok=False, error=str(e)), 400
    return jsonify(ok=True, product=catalog.public(product))


@app.delete("/api/products/<product_id>")
def delete_product(product_id):
    try:
        catalog.remove_product(product_id)
    except ValueError as e:
        return jsonify(ok=False, error=str(e)), 400
    return jsonify(ok=True)


# ------------------------------------------------------------- dashboards ----

def _payload(key):
    load_latest()
    with LOCK:
        if STATE["status"] == "ready" and STATE["data"] is not None:
            return STATE["data"][key], None
        return None, STATE["status"]


@app.get("/api/owner")
def owner():
    data, st = _payload("owner")
    return jsonify(data) if data is not None else (jsonify(status=st), 202)


def _load_run_frames(run_id, run_config):
    """Load and cache (hist_df, fut_df, hol) for the active run."""
    if run_id in _DATA_CACHE:
        return _DATA_CACHE[run_id]
    cfg = run_config or {}
    src = cfg.get("input")
    source_arg = src if (src and os.path.exists(src)) else None
    seed = int(cfg.get("seed", SEED))
    products = None if source_arg else catalog.all_products()
    df, end, hol = datasource.load_data(source_arg, seed=seed, products=products)
    hist_df = df[df["date"] <= end].reset_index(drop=True)
    fut_df = df[df["date"] > end].reset_index(drop=True)
    _DATA_CACHE.clear()
    _DATA_CACHE[run_id] = (hist_df, fut_df, hol)
    return _DATA_CACHE[run_id]


@app.post("/api/owner/discount-preview")
def owner_discount_preview():
    """Re-run the SKU's selected ML model for the 28-day future window at a given discount rate."""
    data, st = _payload("owner")
    if data is None:
        return jsonify(ok=False, status=st), 202
    body = request.get_json(silent=True) or {}
    sku = str(body.get("sku", ""))
    try:
        discount_pct = float(body.get("discount_pct", 0.0))
    except (TypeError, ValueError):
        return jsonify(ok=False, error="discount_pct must be numeric"), 400
    discount_pct = max(0.0, min(75.0, discount_pct))
    item = next((it for it in data.get("items", []) if str(it.get("id")) == sku), None)
    if item is None:
        return jsonify(ok=False, error="Unknown SKU"), 404

    with LOCK:
        run_id = STATE.get("run_id")
        run_config = STATE.get("run_config")

    hist_df, fut_df, hol = _load_run_frames(run_id, run_config)
    hist_sku = hist_df[hist_df["product"].astype(str) == sku].sort_values("date").reset_index(drop=True)
    fut_sku = fut_df[fut_df["product"].astype(str) == sku].sort_values("date").reset_index(drop=True).copy()
    if hist_sku.empty or fut_sku.empty:
        return jsonify(ok=False, error="SKU history unavailable for model inference"), 409

    disc_frac = discount_pct / 100.0
    promo_scope = str(body.get("promo_scope", "all")).lower()
    fc_dow_series = pd.to_datetime(fut_sku["date"]).dt.dayofweek
    if promo_scope == "week1":
        mask = pd.Series([i < 7 for i in range(len(fut_sku))], index=fut_sku.index)
    elif promo_scope == "weekdays":
        mask = fc_dow_series < 5
    elif promo_scope == "weekends":
        mask = fc_dow_series >= 5
    else:
        promo_scope = "all"
        mask = pd.Series(True, index=fut_sku.index)

    fut_sku["discount"] = np.where(mask, disc_frac, 0.0)
    if "price" in hist_sku.columns and models._varies(hist_sku["price"]):
        non_promo = hist_sku.loc[hist_sku["discount"] == 0, "price"]
        base_price = float(non_promo.iloc[-1]) if len(non_promo) else float(item.get("price") or hist_sku["price"].iloc[-1])
        fut_sku["price"] = np.where(mask, round(base_price * (1.0 - disc_frac), 2), round(base_price, 2))

    algo = item.get("model") or "Random Forest"
    pred_raw, _ = models._run(algo, hist_sku, fut_sku, hol)
    preds = np.maximum(np.asarray(pred_raw, dtype=float), 0.0)

    # Preserve horizon-aware residual error scale from the saved baseline forecast
    saved_fc = [row for row in item.get("series", []) if row.get("pred") is not None]
    if len(saved_fc) == len(preds):
        scale = np.array([
            max(0.0, (float(r.get("hi", r["pred"])) - float(r["pred"])) / max(INTERVAL_Z, 1e-6))
            for r in saved_fc
        ])
    else:
        scale = float(hist_sku["sales"].std() or 1.0) * 0.25
    lo_arr, hi_arr = models.prediction_interval(preds, scale, z=INTERVAL_Z)

    hist_tail = [row for row in item.get("series", []) if row.get("actual") is not None]
    fut_rows = []
    for i, dt in enumerate(pd.to_datetime(fut_sku["date"])):
        fut_rows.append(dict(
            date=str(dt.date()),
            pred=round(float(preds[i]), 1),
            lo=round(float(lo_arr[i]), 1),
            hi=round(float(hi_arr[i]), 1),
            horizon=i + 1,
        ))

    fc_dow = pd.to_datetime(fut_sku["date"]).dt.dayofweek.to_numpy()
    weekday_forecast = [
        round(float(preds[fc_dow == d].mean()), 1) if bool((fc_dow == d).any()) else 0.0
        for d in range(7)
    ]
    avg_daily = round(float(preds.mean()), 1) if len(preds) else 0.0
    total_28 = int(round(float(preds.sum())))
    avg_hist = float(item.get("avg_daily_history") or 0.0)
    trend_pct = round((avg_daily / avg_hist - 1.0) * 100.0, 1) if avg_hist > 0 else 0.0

    return jsonify(
        ok=True,
        mode="model_inference",
        sku=sku,
        model=algo,
        discount_pct=discount_pct,
        promo_scope=promo_scope,
        avg_daily=avg_daily,
        forecast_28=total_28,
        trend_pct=trend_pct,
        weekday_forecast=weekday_forecast,
        series=hist_tail + fut_rows,
    )


@app.get("/api/overrides")
def get_overrides():
    sku_id = request.args.get("sku")
    limit = request.args.get("limit", 50, type=int)
    return jsonify(ok=True, overrides=db.list_overrides(sku_id=sku_id, limit=limit))


@app.post("/api/overrides")
def create_override():
    body = request.get_json(silent=True) or {}
    sku_id = str(body.get("sku_id", "")).strip()
    if not sku_id:
        return jsonify(ok=False, error="sku_id is required"), 400
    try:
        original_qty = float(body.get("original_qty", 0))
        revised_qty = float(body.get("revised_qty", original_qty))
    except (TypeError, ValueError):
        return jsonify(ok=False, error="Quantities must be numeric"), 400
    if revised_qty < 0 or original_qty < 0:
        return jsonify(ok=False, error="Quantities cannot be negative"), 400
    decision = str(body.get("decision", "approve")).strip() or "approve"
    reason = str(body.get("reason", "")).strip()
    user_role = str(body.get("user_role", "owner")).strip() or "owner"
    with LOCK:
        run_id = STATE.get("run_id")
    saved = db.save_override(
        sku_id=sku_id, original_qty=original_qty, revised_qty=revised_qty,
        decision=decision, reason=reason, user_role=user_role, run_id=run_id,
    )
    return jsonify(ok=True, override=saved)


@app.get("/api/analyst")
def analyst():
    data, st = _payload("analyst")
    return jsonify(data) if data is not None else (jsonify(status=st), 202)


# -------------------------------------------------------------- simulator ----

def _simulator_items():
    """Expose SKUs backed by the currently saved forecast; never fit models here."""
    load_latest()
    with LOCK:
        owner = (STATE.get("data") or {}).get("owner")
        source = STATE.get("data_source")
    if not owner:
        return None, source
    definitions = {str(product["id"]): product for product in catalog.all_products()}
    items = []
    for item in owner.get("items", []):
        forecasts = [row.get("pred") for row in item.get("series", []) if row.get("pred") is not None]
        if not forecasts:
            continue
        definition = definitions.get(str(item.get("id")), {})
        price = float(item.get("price") or definition.get("price") or 1.0)
        cost = float(item.get("cost") if item.get("cost") is not None else definition.get("cost", price * 0.7))
        items.append({
            "id": str(item["id"]), "name": item.get("name", str(item["id"])),
            "category": item.get("category", "Unknown"), "forecast": forecasts,
            "price": price, "cost": cost,
            "price_assumed": source in ("favorita", "store_family") or not bool(item.get("price") or definition.get("price")),
            "cost_assumed": source in ("generic", "uploaded", "store_family") or (item.get("cost") is None and definition.get("cost") is None),
            "stock": float(item.get("stock", definition.get("base", 0) * definition.get("stock_days", 0))),
            "on_order": float(item.get("on_order", definition.get("on_order", 0))),
            "lead": int(item.get("lead", definition.get("lead", 3))),
            "safety": float(item.get("safety", 0) or 0),
            "max_cover": int(definition.get("max_cover", 14)),
        })
    return items, source


@app.get("/api/simulator/catalog")
def simulator_catalog():
    items, source = _simulator_items()
    if items is None:
        return jsonify(ok=False, error="Train or load a saved forecast before opening the simulator."), 409
    return jsonify(ok=True, source=source, horizons=list(simulator.HORIZONS),
                   items=[{key: value for key, value in item.items() if key != "forecast"} for item in items],
                   default_costs={"annual_holding_rate": HOLDING_RATE, "order_cost": ORDERING_COST})


@app.post("/api/simulator/run")
def simulator_run():
    items, source = _simulator_items()
    if items is None:
        return jsonify(ok=False, error="Train or load a saved forecast before running a simulation."), 409
    body = request.get_json(silent=True) or {}
    selected = next((item for item in items if item["id"] == str(body.get("sku", ""))), None)
    if selected is None:
        return jsonify(ok=False, error="Choose an SKU from the saved forecast."), 400
    try:
        horizon = int(body.get("horizon", 30))
        demand_multiplier = float(body.get("demand_multiplier", 1.0))
        spike_pct = float(body.get("spike_pct", 0))
        spike_day = int(body.get("spike_day", 1))
        supplier_delay = int(body.get("supplier_delay", 0))
        initial_stock_multiplier = float(body.get("initial_stock_multiplier", 1.0))
        unit_price = float(body.get("unit_price", selected["price"]))
        unit_cost = float(body.get("unit_cost", selected["cost"]))
        annual_holding_rate = float(body.get("annual_holding_rate", HOLDING_RATE))
        order_cost = float(body.get("order_cost", ORDERING_COST))
        result = simulator.simulate(
            forecast=selected["forecast"], item=selected, horizon=horizon,
            demand_multiplier=demand_multiplier, spike_pct=spike_pct,
            spike_day=spike_day, supplier_delay=supplier_delay,
            initial_stock_multiplier=initial_stock_multiplier,
            unit_price=unit_price, unit_cost=unit_cost,
            annual_holding_rate=annual_holding_rate, order_cost=order_cost)
    except (TypeError, ValueError, OverflowError) as e:
        return jsonify(ok=False, error=str(e)), 400
    return jsonify(ok=True, sku={"id": selected["id"], "name": selected["name"]},
                   horizon=horizon, source=source, **result,
                   assumptions={
                       "baseline": {"demand_multiplier": 1.0, "spike_pct": 0,
                                    "supplier_delay": 0, "initial_stock_multiplier": 1.0},
                       "scenario": {"demand_multiplier": demand_multiplier,
                                    "spike_pct": spike_pct, "spike_day": spike_day,
                                    "supplier_delay": supplier_delay,
                                    "initial_stock_multiplier": initial_stock_multiplier},
                       "costs": {"unit_price": unit_price, "unit_cost": unit_cost,
                                 "annual_holding_rate": annual_holding_rate,
                                 "order_cost": order_cost,
                                 "unit_price_assumed": selected["price_assumed"],
                                 "unit_cost_assumed": selected["cost_assumed"]},
                       "forecast_note": "Uses the saved 28-day model forecast; days beyond it repeat the last 7-day forecast pattern."})


# ----------------------------------------------------------------- training --

@app.post("/api/train")
def train_endpoint():
    """Start a training run on the built-in synthetic dataset (including added products)."""
    body = request.get_json(silent=True) or {}
    source = str(body.get("source", "synthetic")).lower()
    if source not in ("synthetic", "demo"):
        return jsonify(ok=False, error="This demo trains from its synthetic supermarket dataset. "
                                       "Add products from the store overview to extend the catalog."), 400
    opts = dict(source=None, products=None, data_source="synthetic", policy=None)
    if body.get("seed") is not None:
        opts["seed"] = int(body["seed"])
    _start_training(**opts)
    return jsonify(ok=True, source="synthetic", products=len(catalog.all_products()))


def _products_from_csv(df):
    """Build product specs for every SKU in an uploaded CSV (reusing catalog metadata when known)."""
    known = {p["id"]: p for p in PRODUCTS}
    specs = []
    for pid, grp in df.groupby("product", sort=False):
        pid_str = str(pid).strip()
        if pid_str in known:
            specs.append(known[pid_str])
            continue
        mean_sales = max(1.0, float(grp["sales"].dropna().mean() or 10.0))
        cat = str(grp["category"].dropna().iloc[0]) if ("category" in grp.columns and grp["category"].notna().any()) else "Uploaded"
        price = float(grp["price"].dropna().mean()) if ("price" in grp.columns and grp["price"].notna().any()) else 1.0
        specs.append(_product(
            pid_str, pid_str.replace("_", " ").title(), cat,
            round(mean_sales, 1), round(max(0.01, price), 2), round(max(0.01, price * 0.7), 2),
            2, 14, 5, 14, W_STAPLES, 0.05, 0.0, 0.3, 0.1, 0.1,
        ))
    return specs


@app.post("/api/upload")
def upload_csv():
    """Upload a real observed-sales CSV (date, product, sales, ...) and train on it."""
    if "file" not in request.files:
        return jsonify(ok=False, error="Attach a CSV file under form field 'file'."), 400
    file = request.files["file"]
    if not file or not file.filename:
        return jsonify(ok=False, error="Select a CSV file to upload."), 400
    os.makedirs(DATA_DIR, exist_ok=True)
    upload_path = os.path.join(DATA_DIR, "uploaded_latest.csv")
    file.save(upload_path)
    try:
        raw = datasource._coerce_csv(pd.read_csv(upload_path))
        hist = raw[raw["sales"].notna() & raw["product"].notna()].copy()
        if hist.empty:
            raise ValueError("CSV has no valid rows with date, product, and sales.")
        products = _products_from_csv(hist)
        quality = datasource.validate_sales(hist, product_ids=[p["id"] for p in products])
        if not quality["ok"]:
            bad = ", ".join(i["detail"] for i in quality["issues"] if i["severity"] == "error")
            raise ValueError(f"Validation failed: {bad}")
        n_min = int(hist.groupby("product").size().min())
        need = MIN_TRAIN_DAYS + HORIZON
        if n_min < need:
            raise ValueError(f"Each SKU needs at least {need} daily rows (shortest has {n_min}).")
    except Exception as e:
        return jsonify(ok=False, error=str(e)), 400

    started = _start_training(source=upload_path, products=products, data_source="uploaded")
    if not started:
        return jsonify(ok=False, error="A training job is already running."), 409
    return jsonify(ok=True, source="uploaded", products=len(products))


@app.post("/api/retrain")
def retrain():
    load_latest()
    with LOCK:
        if STATE["status"] == "training":
            return jsonify(ok=False, status="training")
        last = dict(STATE.get("last_train") or {})
        cfg = dict(STATE.get("run_config") or {})
    if not last.get("source") and cfg.get("input") and os.path.exists(cfg["input"]):
        raw = datasource._coerce_csv(pd.read_csv(cfg["input"]))
        last = dict(source=cfg["input"], products=_products_from_csv(raw), data_source=cfg.get("source", "uploaded"), policy=None)
    elif not last:
        last = dict(source=None, products=None, data_source="synthetic", policy=None)
    _start_training(**last)
    return jsonify(ok=True)


# ------------------------------------------------------------------ runs ----

@app.get("/api/runs")
def runs():
    """Training history (most recent first) with per-run aggregate metrics."""
    limit = request.args.get("limit", 20, type=int)
    with LOCK:
        latest = STATE["run_id"]
    return jsonify(latest_run_id=latest, runs=db.run_summaries(limit=limit))


@app.get("/api/runs/<run_id>")
def run_detail(run_id):
    meta = db.get_run_meta(run_id)
    if meta is None:
        return jsonify(error="run not found"), 404
    meta["skus"] = db.sku_results(run_id)
    return jsonify(meta)


@app.get("/api/monitoring")
def monitoring_view():
    """Current validation error vs naive baseline and drift vs the previous run."""
    return jsonify(monitoring.compute())


if __name__ == "__main__":
    load_latest()
    app.run(port=5000, debug=False)
