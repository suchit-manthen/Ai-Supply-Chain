"""Pure payload builders for the two dashboards.

Extracted from app.py so the training pipeline can produce the owner/analyst
JSON without importing the Flask app. `products` defaults to the synthetic
catalog but can be any list of SKU specs (e.g. discovered from an uploaded CSV).
These functions have no side effects and no Flask dependency.
"""
import numpy as np
import pandas as pd

from data import PRODUCTS
from config import (HORIZON, HOLDOUT, N_FOLDS, SELECTION_METRIC, SELECTION_FALLBACK_METRIC,
                    LOW_DEMAND_THRESHOLD, SERVICE_LEVEL, Z, ORDERING_COST, HOLDING_RATE)
import inventory
from models import MODEL_INFO, ALL_MODELS, available_exog

FEATURE_LABELS = {"discount": "discount %", "price": "shelf price",
                  "temp": "temperature", "holiday_lift": "holiday lift"}


def _promo_elasticity(prod_hist):
    """Estimate demand lift per unit discount from historical non-stockout sales."""
    if prod_hist.empty or "discount" not in prod_hist.columns:
        return 1.5
    df = prod_hist
    if "stockout" in df.columns:
        df = df[df["stockout"].fillna(0) == 0]
    disc = pd.to_numeric(df["discount"], errors="coerce").fillna(0.0)
    sales = pd.to_numeric(df["sales"], errors="coerce")
    promo_mask = (disc > 0) & sales.notna()
    base_mask = (disc == 0) & sales.notna() & (sales > 0)
    if not bool(promo_mask.any()) or not bool(base_mask.any()):
        return 1.5
    mean_promo = float(sales[promo_mask].mean())
    mean_base = float(sales[base_mask].mean())
    mean_disc = float(disc[promo_mask].mean())
    if mean_base <= 0 or mean_disc <= 0:
        return 1.5
    elasticity = (mean_promo / mean_base - 1.0) / mean_disc
    return round(float(np.clip(elasticity, 0.0, 6.0)), 2)


def owner_view(res, hist, end, policy=None, products=None, data_source="synthetic"):
    products = products or PRODUCTS
    policy = policy or {}
    z = float(policy.get("z", Z))
    service_level = float(policy.get("service_level", SERVICE_LEVEL))
    ordering_cost = float(policy.get("ordering_cost", ORDERING_COST))
    holding_rate = float(policy.get("holding_rate", HOLDING_RATE))
    items, tot_hist, tot_fc = [], {}, {}
    for p in products:
        r = res[p["id"]]; L = int(p.get("lead", 3))
        price = float(p.get("price", 1.0)); cost = float(p.get("cost", round(price * 0.7, 2)))
        shelf = int(p.get("shelf", 30)); max_cover = int(p.get("max_cover", 14))
        fc = np.array([x["pred"] for x in r["forecast"]])
        fc_hi = np.array([x["upper_bound"] for x in r["forecast"]])
        scale = r["uncertainty"]["error_scale"]
        prod_hist = hist[hist["product"] == p["id"]].sort_values("date")
        recent = prod_hist.sales.iloc[-14:].mean()
        # Explainability fields used by the store dashboard.
        hist_28 = prod_hist.sales.iloc[-28:].astype(float)
        avg_hist = float(hist_28.mean()) if len(hist_28) else 0.0
        fc_mean = float(fc.mean()) if len(fc) else 0.0
        trend_pct = round((fc_mean / avg_hist - 1) * 100, 1) if avg_hist > 0 else 0.0
        fc_dates = pd.to_datetime([x["date"] for x in r["forecast"]])
        weekday_forecast = [round(float(fc[fc_dates.dayofweek == d].mean()), 1)
                            if bool((fc_dates.dayofweek == d).any()) else 0 for d in range(7)]
        tail_hist = prod_hist.tail(28)
        wd_hist = pd.to_datetime(tail_hist["date"]).dt.dayofweek
        weekday_history = [round(float(tail_hist.loc[wd_hist == d, "sales"].mean()), 1)
                           if bool((wd_hist == d).any()) else 0 for d in range(7)]
        if p.get("stock") is not None:
            stock = int(round(float(p["stock"])))
        else:
            stock = int(round(float(p.get("stock_days", 0)) * recent))
        pos = stock + int(p.get("on_order", 0))
        pz = inventory.service_z(float(p["service_level"])) if p.get("service_level") else z
        dem_L = inventory.lead_time_demand(fc, L); dem_L_hi = inventory.lead_time_upper(fc_hi, L)
        ss = inventory.safety_stock(scale, L, z=pz); rop = inventory.reorder_point(dem_L, ss)
        cover = inventory.days_of_cover(stock, fc)
        qty = inventory.order_quantity(fc, L, ss, pos)
        eoq_units = inventory.eoq(float(fc.mean()) * 365.0, ordering_cost, holding_rate * cost)
        excess = inventory.excess_units(stock, fc, max_cover)
        status = inventory.classify(stock, dem_L, pos, rop, cover, max_cover)
        risk = inventory.stockout_risk(stock, dem_L, dem_L_hi)
        near = inventory.near_reorder(pos, rop, dem_L_hi, ss)
        if status == "Critical": msg = f"Will run out in ~{cover} days, before a {L}-day delivery can arrive. Order now / request express delivery."
        elif status == "Reorder": msg = f"Stock is below the reorder point ({int(rop)}). Order {qty} units today."
        elif status == "Overstock": msg = f"~{excess} units more than the next {max_cover} days of demand. Skip ordering; consider markdown{' – short shelf life!' if shelf <= 5 else '.'}"
        elif risk == "Elevated": msg = f"Expected demand is covered, but if demand runs at the top of the forecast range (~{int(round(dem_L_hi))} units before delivery arrives) you could run short. Consider ordering soon."
        elif near: msg = f"Inventory is close to the reorder point ({int(rop)}). Plan the next order in about {max(0, int(cover - L))} days."
        else: msg = f"Covered for ~{cover} days. Next order in about {max(0, int(cover - L))} days."
        if status in ("Healthy", "Overstock"): qty = 0
        items.append(dict(id=p["id"], name=p.get("name", p["id"]), category=p.get("category", "Unknown"), model=r["selected_model"],
                          price=price, lead=L, shelf=shelf,
                          promo_elasticity=_promo_elasticity(prod_hist),
                          stock=stock, on_order=int(p.get("on_order", 0)), cost=cost, service_level=float(p.get("service_level") or service_level),
                          cover_days=cover, forecast_7=int(fc[:7].sum()), forecast_28=int(fc.sum()), demand_lead=int(dem_L),
                          demand_lead_upper=int(round(dem_L_hi)), stockout_risk=risk, near_reorder=near,
                          inventory_position=pos, observed_recent=int(round(recent)), eoq=eoq_units,
                          safety=int(ss), rop=int(rop), order_qty=qty, order_cost=round(qty * cost, 2), status=status, message=msg,
                          lost_revenue=round(max(0, dem_L - stock) * price, 2), excess=excess if status == "Overstock" else 0,
                          avg_daily=round(fc_mean, 1), avg_daily_history=round(avg_hist, 1), trend_pct=trend_pct,
                          confidence=round(max(0.0, 100 - r["metrics"]["mape"]), 1),
                          baseline_mape=r["metrics"]["naive_mape"], reorder_in_days=max(0, int(round(cover - L))),
                          stock_value=round(stock * cost, 2), forecast_value_28=round(float(fc.sum()) * price, 2),
                          weekday_forecast=weekday_forecast, weekday_history=weekday_history,
                          history_days=int(len(prod_hist)),
                          mape=r["metrics"]["mape"], series=
                          [dict(date=x["date"], actual=x["actual"]) for x in r["history"][-60:]] +
                          [dict(date=x["date"], pred=x["pred"], lo=x["lo"], hi=x["hi"], horizon=x["horizon"]) for x in r["forecast"]]))
        for x in r["history"][-35:]: tot_hist[x["date"]] = tot_hist.get(x["date"], 0) + x["actual"]
        for x in r["forecast"]: tot_fc[x["date"]] = tot_fc.get(x["date"], 0) + x["pred"]
    order = {"Critical": 0, "Reorder": 1, "Overstock": 2, "Healthy": 3}
    items.sort(key=lambda i: order[i["status"]])
    rev = sum(i["forecast_7"] * i["price"] for i in items)
    cat_map = {}
    for item in items:
        bucket = cat_map.setdefault(item["category"], dict(category=item["category"], products=0, units_28=0, stock=0, value=0.0))
        bucket["products"] += 1
        bucket["units_28"] += item["forecast_28"]
        bucket["stock"] += item["stock"]
        bucket["value"] = round(bucket["value"] + item["stock_value"], 2)
    categories = sorted(cat_map.values(), key=lambda c: -c["units_28"])
    return dict(
        as_of=str(end.date()), horizon=HORIZON, data_source=data_source, skus=len(products),
        service_level=service_level, safety_stock_z=z,
        inventory_policy=dict(service_level=service_level, safety_stock_z=z, ordering_cost=ordering_cost, holding_rate=holding_rate),
        kpis=dict(critical=sum(i["status"] == "Critical" for i in items), reorder=sum(i["status"] == "Reorder" for i in items),
                  overstock=sum(i["status"] == "Overstock" for i in items), healthy=sum(i["status"] == "Healthy" for i in items),
                  low_risk=sum(i["stockout_risk"] in ("High", "Elevated") for i in items),
                  products=len(items),
                  order_units=sum(i["order_qty"] for i in items), order_cost=round(sum(i["order_cost"] for i in items)),
                  revenue_7=round(rev), revenue_at_risk=round(sum(i["lost_revenue"] for i in items)),
                  inventory_value=round(sum(i["stock_value"] for i in items), 2),
                  revenue_28=round(sum(i["forecast_value_28"] for i in items)),
                  units_28=sum(i["forecast_28"] for i in items)),
        categories=categories,
        items=items,
        total=[dict(date=d, actual=v) for d, v in sorted(tot_hist.items())] + [dict(date=d, pred=round(v)) for d, v in sorted(tot_fc.items())])


def analyst_view(res, hist, end, hol, data_quality=None, products=None, data_source="synthetic", n_folds=None):
    products = products or PRODUCTS
    folds_count = n_folds or N_FOLDS
    algorithms = [dict(name=a, color=MODEL_INFO[a]["color"], aspect=MODEL_INFO[a]["aspect"], why=MODEL_INFO[a]["why"])
                  for a in ALL_MODELS]
    win_counts = {a: 0 for a in ALL_MODELS}
    acc = {a: dict(mape=[], rmse=[], naive=[]) for a in ALL_MODELS}
    names = {p["id"]: p.get("name", p["id"]) for p in products}
    skus = []
    for p in products:
        r = res[p["id"]]; ev = r["evaluation"]; sel = r["selection"]
        win_counts[sel["model"]] += 1
        comparison = []
        for a in ALL_MODELS:
            m = ev["models"][a]["mean"]; acc[a]["mape"].append(m["mape"])
            acc[a]["rmse"].append(m["rmse"]); acc[a]["naive"].append(m["naive_mape"])
            comparison.append(dict(model=a, color=MODEL_INFO[a]["color"], mae=m["mae"], rmse=m["rmse"],
                                   mape=m["mape"], naive_mape=m["naive_mape"], r2=m["r2"], selected=(a == sel["model"])))
        b = ev["baseline"]["mean"]
        comparison.append(dict(model="Naive lag-7", color="#c9d1c6", mae=b["mae"], rmse=b["rmse"],
                               mape=b["mape"], naive_mape=b["naive_mape"], r2=b["r2"], selected=False, baseline=True))
        folds = {a: [dict(fold=f["fold"], train_end=f["train_end"], test_start=f["test_start"],
                          test_end=f["test_end"], **f["metrics"]) for f in ev["models"][a]["folds"]] for a in ALL_MODELS}
        skus.append(dict(
            id=p["id"], name=names[p["id"]], category=p.get("category", "Unknown"), legacy_model=p.get("legacy_model"),
            selected_model=sel["model"], selected_color=MODEL_INFO[sel["model"]]["color"], reason=sel["reason"],
            metric_used=sel["metric"], selection_score=sel["score"], baseline_score=sel["baseline_score"],
            improvement=sel["improvement"], fallback_used=sel["fallback_used"], mean_demand=sel["mean_demand"],
            ranking=sel["ranking"], comparison=comparison, folds=folds,
            result=dict(metrics=r["metrics"], extras=r["extras"], uncertainty=r["uncertainty"],
                        feature_usage=r.get("feature_usage"),
                        interval_coverage=r.get("interval_coverage"), backtest=r["backtest"], history=r["history"], forecast=r["forecast"], residuals=r["residuals"])))
    leaderboard = [dict(name=a, color=MODEL_INFO[a]["color"], aspect=MODEL_INFO[a]["aspect"], wins=win_counts[a],
                        avg_mape=round(float(np.mean(acc[a]["mape"])), 2), avg_rmse=round(float(np.mean(acc[a]["rmse"])), 1),
                        avg_naive=round(float(np.mean(acc[a]["naive"])), 2)) for a in ALL_MODELS]
    # Only advertise optional drivers that are actually present and varying.
    exog_used = available_exog(hist) if "date" in hist.columns else []
    features = ["day of week", "month / day-of-year", "weekend flag", "holiday flag"] + [FEATURE_LABELS[c] for c in exog_used]
    categories = []
    if "category" in hist.columns:
        totals = hist.groupby("category").sales.sum().sort_values(ascending=False)
        categories = [dict(category=str(k), units=int(v)) for k, v in totals.items()]
    selected_avg = round(float(np.mean([s["selection_score"] for s in skus])), 2) if skus else 0.0
    baseline_avg = round(float(np.mean([s["baseline_score"] for s in skus])), 2) if skus else 0.0
    best_model = max(win_counts, key=win_counts.get) if win_counts else None
    summary = dict(
        n_skus=len(products), selected_avg_mape=selected_avg, naive_avg_mape=baseline_avg,
        improvement=round(baseline_avg - selected_avg, 2),
        improvement_pct=round((baseline_avg - selected_avg) / baseline_avg * 100, 1) if baseline_avg else 0.0,
        best_model=best_model, best_model_wins=win_counts.get(best_model, 0),
        models_compared=len(ALL_MODELS), n_folds=folds_count, horizon=HORIZON,
    )
    method = dict(
        name="Walk-forward validation",
        metric=SELECTION_METRIC.upper(),
        baseline="Same day last week (lag-7)",
        text=("Every product is trained on its own past and tested on the next 28 days, repeated "
              "across rolling windows. All four models are scored on identical windows and the one "
              "with the lowest mean validation error is selected - never assumed in advance."),
    )
    span_days = int((hist.date.max() - hist.date.min()).days)
    return dict(selection=dict(metric=SELECTION_METRIC, fallback=SELECTION_FALLBACK_METRIC,
                               low_demand_threshold=LOW_DEMAND_THRESHOLD, n_folds=folds_count),
                algorithms=algorithms, leaderboard=leaderboard, win_counts=win_counts, skus=skus,
                summary=summary, method=method,
                data_quality=data_quality or {}, data_source=data_source, holdout=HOLDOUT, horizon=HORIZON,
                dataset=dict(rows=int(len(hist)), skus=len(products), start=str(hist.date.min().date()), end=str(end.date()),
                             date_span_days=span_days,
                             data_source=data_source, features=features, optional_features=exog_used,
                             categories=categories,
                             sample=hist.tail(8).assign(date=lambda d: d.date.dt.strftime("%Y-%m-%d")).round(2).to_dict("records"),
                             monthly=[dict(month=str(m), units=int(u)) for m, u in hist.groupby(hist.date.dt.to_period("M")).sales.sum().tail(24).items()]))
