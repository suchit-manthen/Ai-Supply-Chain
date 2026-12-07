"""Generate charts and the architecture diagram for the StockSense deck.

Reads the latest persisted run (presentation/_run_dump.json) so every number on
the slides is real output from the training pipeline.
"""
import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
ASSETS.mkdir(exist_ok=True)

d = json.loads((HERE / "_run_dump.json").read_text(encoding="utf-8"))
analyst = d["analyst"]
owner = d["owner"]
skus = analyst["skus"]

COLORS = {
    "ARIMA": "#3B5BDB",
    "Prophet": "#E8590C",
    "XGBoost": "#2F9E44",
    "Random Forest": "#AE3EC9",
    "Naive lag-7": "#94A3B8",
}
NAVY = "#0B1F3A"
ACCENT = "#2F80ED"
GOOD = "#12B886"
MUTED = "#64748B"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "axes.edgecolor": "#CBD5E1",
    "axes.labelcolor": "#1B2733",
    "text.color": "#1B2733",
    "xtick.color": "#475569",
    "ytick.color": "#475569",
    "axes.titleweight": "bold",
    "figure.dpi": 200,
})

MODELS = ["ARIMA", "Prophet", "XGBoost", "Random Forest"]
BASE = "Naive lag-7"


def avg_for(model):
    vals = [next(c for c in s["comparison"] if c["model"] == model) for s in skus]
    mape = sum(v["mape"] for v in vals) / len(vals)
    rmse = sum(v["rmse"] for v in vals) / len(vals)
    r2 = sum(v["r2"] for v in vals) / len(vals)
    return mape, rmse, r2


# --------------------------------------------------------------------------- #
# 1. Model performance: average MAPE and RMSE vs the naive baseline
# --------------------------------------------------------------------------- #
def chart_model_perf():
    labels = MODELS + [BASE]
    mape = [avg_for(m)[0] for m in MODELS] + [avg_for(BASE)[0]]
    rmse = [avg_for(m)[1] for m in MODELS] + [avg_for(BASE)[1]]
    colors = [COLORS[m] for m in labels]

    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3))
    for ax, values, title, unit in (
        (axes[0], mape, "Mean validation MAPE by algorithm", "%"),
        (axes[1], rmse, "Mean validation RMSE by algorithm", ""),
    ):
        bars = ax.bar(labels, values, color=colors, width=0.62, zorder=3)
        naive = values[-1]
        ax.axhline(naive, color=MUTED, linestyle="--", linewidth=1.4, zorder=2)
        ax.text(len(labels) - 0.6, naive, " naive", va="center", ha="left", color=MUTED, fontsize=9)
        for b, v in zip(bars, values):
            ax.text(b.get_x() + b.get_width() / 2, v + max(values) * 0.015,
                    f"{v:.1f}{unit}", ha="center", va="bottom", fontsize=9, fontweight="bold")
        ax.set_title(title, fontsize=12)
        ax.set_ylim(0, max(values) * 1.22)
        ax.grid(axis="y", color="#E2E8F0", zorder=0)
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
        ax.tick_params(axis="x", rotation=18)
    fig.tight_layout()
    fig.savefig(ASSETS / "chart_model_perf.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("chart_model_perf.png", [round(v, 2) for v in mape], [round(v, 2) for v in rmse])


# --------------------------------------------------------------------------- #
# 2. Per-SKU x model MAPE heatmap (every algorithm's output)
# --------------------------------------------------------------------------- #
def chart_heatmap():
    import numpy as np
    labels = MODELS + [BASE]
    ids = [s["id"] for s in skus]
    data = np.array([[next(c for c in s["comparison"] if c["model"] == m)["mape"] for m in labels]
                     for s in skus])

    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    im = ax.imshow(data, cmap="RdYlGn_r", aspect="auto", vmin=data.min() * 0.9, vmax=data.max() * 1.05)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([m.replace(" ", "\n") for m in labels], fontsize=10)
    ax.set_yticks(range(len(ids)))
    ax.set_yticklabels(ids, fontsize=10)
    for i in range(len(ids)):
        for j in range(len(labels)):
            v = data[i, j]
            best = v == data[i].min()
            ax.text(j, i, f"{v:.1f}", ha="center", va="center", fontsize=10,
                    fontweight="bold" if best else "normal",
                    color="white" if v > data.mean() * 1.05 else "#1B2733")
            if best:
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fill=False,
                                           edgecolor=NAVY, linewidth=2.5))
    ax.set_title("Per-SKU MAPE for every algorithm (darker = worse, outlined = selected)", fontsize=12)
    fig.colorbar(im, ax=ax, shrink=0.8, label="MAPE (%)")
    fig.tight_layout()
    fig.savefig(ASSETS / "chart_heatmap.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("chart_heatmap.png")


# --------------------------------------------------------------------------- #
# 3. Forecast with prediction interval for one SKU
# --------------------------------------------------------------------------- #
def feature_sku():
    """Highest-demand SKU of the run - the most representative series to chart."""
    return max(skus, key=lambda x: x.get("mean_demand", 0))


def chart_forecast():
    s = feature_sku()
    res = s["result"]
    fc = res["forecast"]

    hist_dates = [datetime.fromisoformat(p["date"]) for p in res["history"]]
    hist_vals = [p["actual"] for p in res["history"]]
    fc_dates = [datetime.fromisoformat(p["date"]) for p in fc]
    pred = [p["pred"] for p in fc]
    lo = [p["lo"] for p in fc]
    hi = [p["hi"] for p in fc]

    keep = 55
    hist_dates, hist_vals = hist_dates[-keep:], hist_vals[-keep:]

    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    ax.plot(hist_dates, hist_vals, color=MUTED, linewidth=1.6, label="Observed demand")
    ax.fill_between(fc_dates, lo, hi, color=ACCENT, alpha=0.20, label="80% prediction interval")
    ax.plot(fc_dates, pred, color=ACCENT, linewidth=2.4, marker="o", markersize=3.5,
            label=f"Forecast ({s['selected_model']})")
    ax.axvline(hist_dates[-1], color=NAVY, linestyle="--", linewidth=1.3)
    ax.text(hist_dates[-1], ax.get_ylim()[1] * 0.52, " forecast start", color=NAVY, fontsize=9, va="top")
    ax.set_title(f"28-day forecast with uncertainty - {s.get('name', s['id'])} "
                 f"(selected: {s['selected_model']})", fontsize=12)
    ax.set_ylabel("Units / day")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.grid(color="#EEF2F6")
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    ax.legend(loc="upper left", frameon=False, fontsize=9, ncol=3)
    fig.tight_layout()
    fig.savefig(ASSETS / "chart_forecast.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("chart_forecast.png")


# --------------------------------------------------------------------------- #
# 4. Demand volatility / seasonality (problem slide)
# --------------------------------------------------------------------------- #
def chart_demand():
    s = feature_sku()
    hist = s["result"]["history"][-120:]
    dates = [datetime.fromisoformat(p["date"]) for p in hist]
    vals = [p["actual"] for p in hist]

    fig, ax = plt.subplots(figsize=(10.5, 3.9))
    ax.plot(dates, vals, color=ACCENT, linewidth=1.5)
    ax.fill_between(dates, vals, color=ACCENT, alpha=0.10)
    mean = sum(vals) / len(vals)
    ax.axhline(mean, color=NAVY, linestyle="--", linewidth=1.2)
    ax.text(dates[-1], mean, "average demand ", color=NAVY, fontsize=9, va="bottom", ha="right")
    ax.set_title(f"Daily demand is volatile and weekly-seasonal - {s.get('name', s['id'])}", fontsize=12)
    ax.set_ylabel("Units / day")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %d"))
    ax.grid(color="#EEF2F6")
    ax.set_axisbelow(True)
    for spine in ("top", "right"):
        ax.spines[spine].set_visible(False)
    fig.tight_layout()
    fig.savefig(ASSETS / "chart_demand.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("chart_demand.png")


# --------------------------------------------------------------------------- #
# 5. Win-count donut
# --------------------------------------------------------------------------- #
def chart_wins():
    wins = analyst["win_counts"]
    labels = [k for k in MODELS]
    vals = [wins.get(k, 0) for k in labels]
    colors = [COLORS[k] for k in labels]
    fig, ax = plt.subplots(figsize=(4.6, 4.3))
    wedges, _, autotexts = ax.pie(
        vals, labels=None, colors=colors, autopct=lambda p: f"{int(round(p*sum(vals)/100))}",
        startangle=90, wedgeprops=dict(width=0.42, edgecolor="white", linewidth=2),
        pctdistance=0.79, textprops=dict(color="white", fontweight="bold", fontsize=11))
    ax.text(0, 0.08, str(sum(vals)), ha="center", va="center", fontsize=26, fontweight="bold", color=NAVY)
    ax.text(0, -0.20, "SKU wins", ha="center", va="center", fontsize=11, color=MUTED)
    ax.legend(wedges, [f"{l} ({v})" for l, v in zip(labels, vals)], loc="center left",
              bbox_to_anchor=(1.0, 0.5), frameon=False, fontsize=10)
    ax.set_title("Selected model per SKU", fontsize=12)
    fig.tight_layout()
    fig.savefig(ASSETS / "chart_wins.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("chart_wins.png")


# --------------------------------------------------------------------------- #
# 6. System architecture diagram
# --------------------------------------------------------------------------- #
def _box(ax, x, y, w, h, text, face, edge, fontsize=10, textcolor="white", bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                linewidth=1.4, edgecolor=edge, facecolor=face, zorder=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fontsize,
            color=textcolor, zorder=3, fontweight="bold" if bold else "normal", wrap=True)


def chart_architecture():
    fig, ax = plt.subplots(figsize=(13, 7.4))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.4)
    ax.axis("off")

    L = 1.5          # content left
    R = 12.55        # content right
    W = R - L        # content width

    def label(y, t):
        ax.text(0.12, y, t, fontsize=9, color=MUTED, fontweight="bold",
                ha="left", va="center", rotation=90)

    def rail(y0, y1):
        ax.annotate("", xy=(12.82, y1), xytext=(12.82, y0),
                    arrowprops=dict(arrowstyle="-|>", color="#94A3B8", lw=1.6))

    # --- Presentation layer ---
    label(6.8, "PRESENTATION")
    for x, w, t in ((L, 3.45, "Owner Dashboard\n(store manager KPIs)"),
                    (5.25, 3.45, "Analyst Dashboard\n(models & monitoring)"),
                    (9.0, 3.55, "Upload Wizard\n(CSV -> map -> forecast)")):
        _box(ax, x, 6.45, w, 0.7, t, "#1D4ED8", "#1D4ED8", 9.5)
    ax.text(7.0, 6.08, "React 18 + Vite 5      REST / JSON over HTTP      (proxy /api -> :5000)",
            ha="center", fontsize=9.3, color=NAVY, style="italic")

    # --- API layer ---
    label(5.3, "API")
    _box(ax, L, 4.85, W, 0.7,
         "Flask REST API (port 5000):  /api/status . /api/owner . /api/analyst . "
         "/api/upload . /api/train . /api/runs . /api/monitoring",
         NAVY, NAVY, 9.4)

    # --- ML pipeline band ---
    label(4.05, "ML PIPELINE")
    steps = [
        ("Data\nvalidation", "#0EA5E9"),
        ("Walk-forward\nvalidation\n(4 models x 2)", "#38BDF8"),
        ("Auto model\nselection\n(lowest MAPE)", "#0EA5E9"),
        ("Refit +\n28-day forecast\n+ intervals", "#38BDF8"),
        ("Inventory\nplanning\n(ROP / EOQ)", "#0EA5E9"),
        ("Monitoring\n& drift", "#38BDF8"),
    ]
    w, gap = 1.665, 0.16
    x0 = L + 0.1
    for i, (t, c) in enumerate(steps):
        x = x0 + i * (w + gap)
        _box(ax, x, 3.55, w, 1.0, t, c, c, 8.8)
        if i < len(steps) - 1:
            ax.annotate("", xy=(x + w + gap - 0.01, 4.05), xytext=(x + w + 0.01, 4.05),
                        arrowprops=dict(arrowstyle="-|>", color=MUTED, lw=1.3))
    ax.text(7.0, 3.32, "Every algorithm is back-tested on identical folds and the lowest-MAPE "
            "model is selected per SKU:   ARIMA (SARIMAX)  .  Prophet  .  XGBoost  .  "
            "Random Forest   vs   naive lag-7 baseline",
            ha="center", fontsize=8.0, color=NAVY, style="italic")

    # --- Data layer ---
    label(2.48, "DATA")
    dw, dg = 2.62, 0.19
    for i, (t, c) in enumerate((
        ("Synthetic demand\ngenerator (8 products)", "#0F766E"),
        ("CSV adapters\nFavorita / store+family\n/ generic", "#0D9488"),
        ("Quality report\nmissing / gaps /\nduplicates / negatives", "#14B8A6"),
        ("SQLite store\nstocksense.db\n(runs, SKUs, metrics)", "#0F766E"),
    )):
        _box(ax, L + i * (dw + dg), 2.0, dw, 0.95, t, c, c, 9.2)

    # --- Sources ---
    label(0.86, "SOURCES")
    sw, sg = 3.45, 0.35
    for i, t in enumerate(("Kaggle Favorita store sales", "Custom retail CSV exports",
                           "Built-in synthetic catalog")):
        _box(ax, L + i * (sw + sg), 0.55, sw, 0.62, t, "#475569", "#475569", 9)

    # --- Vertical flow rail (right margin, clear of all text) ---
    rail(6.43, 5.67)
    rail(4.83, 4.57)
    rail(3.53, 2.97)
    rail(2.0, 1.19)

    fig.savefig(ASSETS / "chart_architecture.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("chart_architecture.png")


if __name__ == "__main__":
    chart_model_perf()
    chart_heatmap()
    chart_forecast()
    chart_demand()
    chart_wins()
    chart_architecture()
    print("done ->", ASSETS)
