"""Flask API for the StockSense demo.

Serves the latest persisted training run from SQLite and exposes the store
catalog. Training is a separate job (pipeline.py / train.py), started by
POST /api/train or POST /api/retrain; the API never trains on startup.

The demo uses the built-in synthetic supermarket dataset only. Store owners can
add products, which are persisted in backend/data/catalog.json and included the
next time the pipeline runs.
"""
import threading

from flask import Flask, jsonify, request
from flask_cors import CORS

import catalog
import db
import monitoring
import simulator
from config import HOLDING_RATE, ORDERING_COST
from pipeline import train
from views import owner_view, analyst_view  # noqa: F401  re-exported for backwards compatibility

app = Flask(__name__)
CORS(app)

STATE = dict(status="untrained", progress=0, data=None, error=None,
             run_id=None, trained_at=None, duration_s=None, data_source=None,
             last_train=dict(source=None, products=None, data_source="synthetic", policy=None))
LOCK = threading.Lock()
_LOADED = False


def _set_state(**kw):
    with LOCK:
        STATE.update(**kw)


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
    _set_state(status="ready", data=dict(owner=run["owner"], analyst=run["analyst"]), progress=100,
               run_id=run["run_id"], trained_at=run["created_at"], duration_s=run["duration_s"],
               data_source=source, error=None)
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
                       data_source=run["config"].get("source"))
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


@app.post("/api/retrain")
def retrain():
    load_latest()
    with LOCK:
        if STATE["status"] == "training":
            return jsonify(ok=False, status="training")
        last = dict(STATE.get("last_train") or {})
    if not last:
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
