"""Generate the report diagrams with the exact figure filenames."""
from __future__ import annotations

import textwrap
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import (Circle, Ellipse, FancyArrowPatch, FancyBboxPatch,
                                Polygon, Rectangle)

BASE = Path(__file__).resolve().parent.parent
OUT = BASE / "Diagrams"
OUT.mkdir(parents=True, exist_ok=True)

NAVY = "#17324d"; BLUE = "#175cd3"; TEAL = "#0f766e"; GRAY = "#475467"
LIGHT = "#eef4ff"; LIGHT2 = "#f2f4f7"; AMBER = "#b54708"; RED = "#b42318"; GREEN = "#067647"


def canvas(w, h, title=None):
    fig, ax = plt.subplots(figsize=(w, h), dpi=200)
    ax.set_xlim(0, 100); ax.set_ylim(0, 100); ax.axis("off")
    if title:
        ax.text(50, 98.5, title, ha="center", va="top", fontsize=11, fontweight="bold", color=NAVY)
    return fig, ax


def save(fig, name):
    fig.savefig(OUT / name, dpi=300, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def wrap_lines(text, width):
    lines = []
    for line in str(text).split("\n"):
        lines.append(textwrap.fill(line, width) if line.strip() else "")
    return "\n".join(lines)


def box(ax, x, y, w, h, text, fc=LIGHT, ec=BLUE, fs=8.8, bold=False, wrap=28):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.3,rounding_size=1.0",
                                linewidth=1.0, edgecolor=ec, facecolor=fc, zorder=3))
    ax.text(x + w / 2, y + h / 2, wrap_lines(text, wrap), ha="center", va="center",
            fontsize=fs, color=NAVY, fontweight="bold" if bold else "normal", zorder=4)


def arrow(ax, x1, y1, x2, y2, label=None, color=GRAY, dash=False, fs=7.4):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=9,
                                 linewidth=0.9, color=color, linestyle="--" if dash else "-",
                                 shrinkA=1, shrinkB=1, zorder=2))
    if label:
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 0.8, label, ha="center", va="bottom",
                fontsize=fs, color=GRAY, bbox=dict(facecolor="white", edgecolor="none", pad=0.4), zorder=5)


def diamond(ax, cx, cy, w, h, text, fs=8.0):
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    ax.add_patch(Polygon(pts, closed=True, facecolor="#fff8e5", edgecolor=AMBER, linewidth=1.0, zorder=3))
    ax.text(cx, cy, textwrap.fill(text, 18), ha="center", va="center", fontsize=fs, color=NAVY, zorder=4)


def store(ax, x, y, w, h, text, fs=8.2):
    ax.add_patch(Rectangle((x, y), w, h, facecolor="#f8fafc", edgecolor=TEAL, linewidth=1.0, zorder=3))
    ax.text(x + w / 2, y + h / 2, wrap_lines(text, 24), ha="center", va="center",
            fontsize=fs, color=NAVY, zorder=4)


def actor(ax, cx, cy, label):
    ax.add_patch(Circle((cx, cy + 3), 1.4, facecolor="white", edgecolor=NAVY, linewidth=1.0, zorder=4))
    ax.plot([cx, cx], [cy + 1.6, cy - 1.4], color=NAVY, linewidth=1.0, zorder=4)
    ax.plot([cx - 2.1, cx + 2.1], [cy + 0.6, cy + 0.6], color=NAVY, linewidth=1.0, zorder=4)
    ax.plot([cx, cx - 1.7], [cy - 1.4, cy - 3.8], color=NAVY, linewidth=1.0, zorder=4)
    ax.plot([cx, cx + 1.7], [cy - 1.4, cy - 3.8], color=NAVY, linewidth=1.0, zorder=4)
    ax.text(cx, cy - 5.2, label, ha="center", va="top", fontsize=8.5, fontweight="bold", color=NAVY)


def architecture():
    fig, ax = canvas(11, 7.2, "Proposed Layered System Architecture")
    layers = [
        (77, "PRESENTATION LAYER", ["Manager dashboard", "ML analyst dashboard", "Admin / data console"]),
        (57, "API & SECURITY LAYER", ["Authentication and\naccess control", "Flask REST API\n(/api/owner, /api/analyst)", "Validation and\nerror handling"]),
        (37, "CORE ML & INVENTORY LAYER", ["Data validation and\nfeature engineering", "Forecasting engine and\nmodel selection", "Inventory optimization\n(LTD, SS, ROP)"]),
        (17, "DATA & MONITORING LAYER", ["Data sources and\ningestion", "SQLite prototype /\nPostgreSQL proposed", "Logging and\nmonitoring"]),
    ]
    centers = [21.0, 50.0, 79.0]
    for y, label, items in layers:
        ax.add_patch(Rectangle((4, y), 92, 16.5, facecolor="#f8fafc", edgecolor="#d0d5dd", linewidth=0.9, zorder=1))
        ax.text(5.2, y + 15.6, label, fontsize=8.0, color=GRAY, fontweight="bold", va="top", zorder=5)
        w = 26.5
        gap = (92 - 3 * w) / 4
        for i, item in enumerate(items):
            box(ax, 4 + gap + i * (w + gap), y + 2.0, w, 9.6, item, fs=9.6, wrap=24)
    # Route vertical arrows between layers cleanly without crossing layer titles
    for x in centers:
        arrow(ax, x, 79.0, x, 68.8)
        arrow(ax, x, 59.0, x, 48.8)
        arrow(ax, x, 39.0, x, 28.8)
    ax.text(95, 7, "Solid boxes: implemented prototype. PostgreSQL is a proposed production store.",
            ha="right", fontsize=8.4, color=GRAY)
    save(fig, "fig_02_system_architecture.png")


def dfd0():
    fig, ax = canvas(10.5, 5.8, "DFD Level 0 - Context Diagram")
    box(ax, 2, 42, 27, 22, "Data sources\nsales, product,\nprice, promotion,\ncalendar, stock", fc=LIGHT2, ec=GRAY, fs=9.8, wrap=22)
    box(ax, 38, 40, 24, 26, "0.0\nAI-based supply chain\nforecasting and\ninventory system", fs=10.2, bold=True, wrap=22)
    box(ax, 76, 44, 21, 18, "Manager /\nML analyst", fc="#eef9f6", ec=TEAL, fs=10.0, wrap=18)
    store(ax, 33, 8, 34, 16, "D1 Operational data store\nruns, forecasts,\nrecommendations", fs=9.4)
    arrow(ax, 29.4, 53, 37.6, 53, "raw records", fs=8.8)
    arrow(ax, 62.4, 53, 75.6, 53, "forecasts, risks,\nrecommendations", fs=8.6)
    ax.plot([86.5, 86.5], [43.6, 33], color=GRAY, linewidth=1.0, zorder=2)
    ax.plot([86.5, 62.4], [33, 33], color=GRAY, linewidth=1.0, zorder=2)
    ax.add_patch(FancyArrowPatch((62.4, 33), (62.4, 46), arrowstyle="-|>", mutation_scale=10,
                                 linewidth=1.0, color=GRAY, zorder=2))
    ax.text(74.5, 34.5, "policy / review", ha="center", va="bottom", fontsize=8.6, color=GRAY,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.4), zorder=5)
    arrow(ax, 45, 39.6, 45, 24.4, "save", dash=True, fs=8.8)
    arrow(ax, 55, 24.4, 55, 39.6, "load", dash=True, fs=8.8)
    save(fig, "fig_03_dfd_level0.png")


def dfd1():
    fig, ax = canvas(12.5, 6.8, "DFD Level 1 - Main Processes")
    boxes = [
        (2, 62, 13, 18, "Data\nsources", LIGHT2, GRAY, 9.8),
        (18, 60, 14, 22, "1.0 Data\npreparation\nvalidate, clean,\nfeatures", LIGHT, BLUE, 9.2),
        (35, 60, 14, 22, "2.0 Forecasting\nengine\ntrain, evaluate,\nselect", LIGHT, BLUE, 9.2),
        (52, 60, 14, 22, "3.0 Inventory\nplanning\nLTD, SS, ROP,\nrisk", "#fff7ed", AMBER, 9.2),
        (69, 60, 14, 22, "4.0 Dashboard\nand review\nmanager +\nanalyst", "#eef9f6", TEAL, 9.2),
        (86, 62, 12, 18, "Manager /\nML analyst", "#eef9f6", TEAL, 9.4),
    ]
    for x, y, w, h, text, fc, ec, fs in boxes:
        box(ax, x, y, w, h, text, fc=fc, ec=ec, fs=fs, wrap=18)
    for x1, x2 in [(15.4, 17.6), (32.4, 34.6), (49.4, 51.6), (66.4, 68.6), (83.4, 85.6)]:
        arrow(ax, x1, 71, x2, 71)
    store(ax, 18, 28, 14, 13, "D1 Sales,\nproduct, stock", fs=8.8)
    store(ax, 35, 28, 14, 13, "D2 Forecasts\nand metrics", fs=8.8)
    store(ax, 52, 28, 15, 13, "D3 Recommen-\ndations & audit", fs=8.6)
    for x in (25, 42, 59):
        arrow(ax, x, 59.6, x, 41.4, "write", dash=True, fs=8.6)
    ax.plot([67.4, 76], [34.5, 34.5], color=GRAY, linewidth=1.0, linestyle="--", zorder=2)
    ax.add_patch(FancyArrowPatch((76, 34.5), (76, 59.6), arrowstyle="-|>", mutation_scale=10,
                                 linewidth=1.0, color=GRAY, linestyle="--", zorder=2))
    ax.text(76, 48, "read", ha="center", va="center", fontsize=8.6, color=GRAY,
            bbox=dict(facecolor="white", edgecolor="none", pad=0.4), zorder=5)
    save(fig, "fig_04_dfd_level1.png")


def dfd2():
    fig, ax = canvas(11.5, 7.5, "DFD Level 2 - Inventory Planning (Process 3.0)")
    store(ax, 2, 73, 21, 12, "D2 Forecasts\n28-day demand", fs=9.2)
    store(ax, 2, 36, 21, 14, "D4 Inventory snapshot\non hand, on order,\nlead time", fs=8.8)
    box(ax, 29, 73, 18, 11, "3.1 Aggregate\nforecast", fs=9.4, wrap=18)
    box(ax, 53, 73, 18, 11, "3.2 Lead-time\ndemand", fs=9.4, wrap=18)
    box(ax, 78, 73, 18, 11, "3.3 Safety\nstock", fs=9.4, wrap=18)
    box(ax, 78, 55, 18, 11, "3.4 Reorder\npoint", fs=9.4, wrap=18)
    box(ax, 78, 37, 18, 11, "3.5 Inventory\nposition", fs=9.4, wrap=18)
    box(ax, 53, 37, 18, 11, "3.6 Threshold\ncomparison", fc="#fff8e5", ec=AMBER, fs=9.4, wrap=18)
    box(ax, 29, 37, 18, 11, "3.7 Risk /\nrecommendation", fs=9.2, wrap=18)
    box(ax, 29, 13, 18, 11, "3.8 Human\nreview", fs=9.4, wrap=18)
    store(ax, 53, 12, 20, 12, "D3 Recommendations\nand audit log", fs=8.8)
    box(ax, 79, 13, 18, 11, "Manager\naccept / override", fc="#eef9f6", ec=TEAL, fs=9.2, wrap=18)
    arrow(ax, 23.3, 78.5, 28.6, 78.5)
    arrow(ax, 47.4, 78.5, 52.6, 78.5, "forecast", fs=8.4)
    arrow(ax, 71.4, 78.5, 77.6, 78.5)
    arrow(ax, 87, 72.6, 87, 66.4, "SS", fs=8.4)
    arrow(ax, 87, 54.6, 87, 48.4, "ROP", fs=8.4)
    arrow(ax, 77.6, 42.5, 71.4, 42.5)
    arrow(ax, 52.6, 42.5, 47.4, 42.5, "IP vs ROP", fs=8.2)
    arrow(ax, 23.3, 45, 28.6, 45, "stock", fs=8.2)
    arrow(ax, 23.3, 39, 28.6, 39, "position", fs=8.2)
    arrow(ax, 38, 36.6, 38, 24.4, "status", fs=8.4)
    arrow(ax, 47.4, 18.5, 52.6, 18.5, "save", dash=True, fs=8.4)
    arrow(ax, 73.3, 18.5, 78.6, 18.5, "review", fs=8.4)
    arrow(ax, 87, 24.4, 87, 36.6, "decision", dash=True, fs=8.4)
    save(fig, "fig_05_dfd_level2.png")


def flowchart():
    """Clean 2-column 22-step system workflow diagram for high readability."""
    fig, ax = canvas(11.5, 11.8, "Detailed System Workflow Flowchart (22 Steps)")

    # Left column (Steps 1-11): x=6..45, center=25.5
    lx, lw = 6.0, 38.0
    lcx = lx + lw / 2
    left_steps = [
        (92.5, "1. Start", "oval"),
        (84.8, "2. User authentication / authorized request", "box"),
        (77.1, "3. Collect historical sales data", "box"),
        (69.4, "4. Load product, price, promo, calendar & inventory", "box"),
        (61.7, "5. Validate data (schema, dates, duplicates, qty)", "box"),
        (53.2, "6. Data valid?", "diamond"),
        (44.2, "7. Handle missing values & duplicate SKU-date keys", "box"),
        (36.5, "8. Preprocess & build calendar, lag, rolling features", "box"),
        (28.8, "9. Chronological train / validation / test split", "box"),
        (21.1, "10. Train SARIMA, Prophet, Random Forest, XGBoost", "box"),
        (13.4, "11. Evaluate MAE, RMSE and MAPE", "box"),
    ]

    # Right column (Steps 12-22): x=56..94, center=75.0
    rx, rw = 56.0, 38.0
    rcx = rx + rw / 2
    right_steps = [
        (92.5, "12. Select model per SKU (lowest validation error)", "box"),
        (84.5, "13. Forecast demand for the requested horizon", "box"),
        (76.5, "14. Calculate lead-time demand (LTD)", "box"),
        (68.5, "15. Calculate safety stock (SS)", "box"),
        (60.5, "16. Calculate reorder point (ROP = LTD + SS)", "box"),
        (52.5, "17. Calculate inventory position (IP = OH + OO - C)", "box"),
        (43.5, "18. IP <= ROP?", "diamond"),
        (29.5, "19. Display forecast, risk & assumptions on dashboard", "box"),
        (21.5, "20. Manager reviews: accept or override", "box"),
        (13.5, "21. Save recommendation and audit information", "box"),
        (5.5,  "22. End", "oval"),
    ]

    def draw_col(steps, x, w, cx):
        ys = []
        for cy, text, kind in steps:
            ys.append((cy, kind))
            if kind == "oval":
                ax.add_patch(FancyBboxPatch((cx - 11, cy - 2.1), 22, 4.2,
                                            boxstyle="round,pad=0.3,rounding_size=2.0",
                                            facecolor="#e8f5e9", edgecolor=GREEN, linewidth=1.2, zorder=3))
                ax.text(cx, cy, text, ha="center", va="center", fontsize=9.6, fontweight="bold", color=NAVY, zorder=4)
            elif kind == "diamond":
                diamond(ax, cx, cy, 24, 5.4, text, fs=9.2)
            else:
                box(ax, x, cy - 2.3, w, 4.6, text, fs=9.0, wrap=36)
        return ys

    lys = draw_col(left_steps, lx, lw, lcx)
    rys = draw_col(right_steps, rx, rw, rcx)

    # Vertical connectors in left column
    for i in range(len(lys) - 1):
        y1 = lys[i][0] - (2.7 if lys[i][1] == "diamond" else 2.5)
        y2 = lys[i + 1][0] + (2.7 if lys[i + 1][1] == "diamond" else 2.5)
        lbl = "Yes" if i == 5 else None
        arrow(ax, lcx, y1, lcx, y2, label=lbl, color=GREEN if lbl else GRAY, fs=8.4)

    # Clean left-side branch for Step 6 No -> Quarantine & log
    ax.plot([lcx - 12.2, 2.2, 2.2], [53.2, 53.2, 49.0], color=RED, linewidth=1.1, zorder=2)
    ax.text(2.2, 55.2, "No\n(Quarantine\n& log)", ha="center", va="bottom", fontsize=7.8, color=RED, fontweight="bold",
            bbox=dict(facecolor="white", edgecolor="none", pad=0.3), zorder=5)

    # Connector from Step 11 (bottom-left) -> Step 12 (top-right)
    ax.plot([lcx + 19.3, 49.5, 49.5, rcx - 19.3], [13.4, 13.4, 92.5, 92.5], color=BLUE, linewidth=1.2, zorder=2)
    ax.add_patch(FancyArrowPatch((49.5, 92.5), (rcx - 19.3, 92.5), arrowstyle="-|>", mutation_scale=10,
                                 linewidth=1.2, color=BLUE, zorder=2))

    # Vertical connectors in right column (skipping diamond 18->19 direct, use branches)
    for i in range(len(rys) - 1):
        if i == 6:
            continue
        y1 = rys[i][0] - 2.5
        y2 = rys[i + 1][0] + (2.7 if rys[i + 1][1] == "diamond" else 2.5)
        arrow(ax, rcx, y1, rcx, y2)

    # Branch from Step 18 (IP <= ROP?)
    arrow(ax, rcx - 12.2, 43.5, 53.5, 43.5, "No", color=GRAY, fs=8.4)
    box(ax, 51.5, 34.5, 19.5, 4.4, "Monitor / check\noverstock risk", fc=LIGHT2, ec=GRAY, fs=8.2, wrap=20)
    arrow(ax, rcx + 12.2, 43.5, 96.5, 43.5, "Yes", color=AMBER, fs=8.4)
    box(ax, 78.5, 34.5, 19.5, 4.4, "Flag replenishment\nreview (shortage)", fc="#fff8e5", ec=AMBER, fs=8.2, wrap=20)
    # Merge both branches into Step 19
    arrow(ax, 61.2, 34.5, 68.0, 32.0)
    arrow(ax, 88.2, 34.5, 82.0, 32.0)

    save(fig, "fig_01_flowchart.png")


def usecase():
    fig, ax = canvas(10.0, 6.2, "Use Case Diagram")
    ax.add_patch(Rectangle((28, 14), 44, 80, fill=False, edgecolor=NAVY, linewidth=1.2))
    ax.text(50, 92, "AI-Based Supply Chain Management System", ha="center", va="top",
            fontsize=9.6, color=NAVY, fontweight="bold")
    actor(ax, 11, 56, "Manager")
    actor(ax, 89, 56, "ML Analyst")
    actor(ax, 50, 5.5, "Administrator")
    uses = [
        (83, "Sign in / authenticate"),
        (74, "View manager dashboard"),
        (65, "View SKU forecast and plan"),
        (56, "Review / override recommendation"),
        (47, "Compare forecasting models"),
        (38, "View data-quality report"),
        (29, "Upload and validate data"),
        (20, "Configure policy / users"),
    ]
    for cy, text in uses:
        ax.add_patch(Ellipse((50, cy), 36, 5.6, facecolor=LIGHT, edgecolor=BLUE, linewidth=1.0, zorder=3))
        ax.text(50, cy, text, ha="center", va="center", fontsize=8.8, color=NAVY, zorder=4)
    for cy in (83, 74, 65, 56):
        ax.plot([13.5, 32.0], [56, cy], color=GRAY, linewidth=0.8)
    for cy in (83, 65, 47, 38):
        ax.plot([86.5, 68.0], [56, cy], color=GRAY, linewidth=0.8)
    for cy in (29, 20):
        ax.plot([50, 50], [10.0, cy - 2.8], color=GRAY, linewidth=0.8)
    save(fig, "fig_06_use_case.png")


def classes():
    fig, ax = canvas(10.5, 7.2, "Class Diagram")
    # (x, y_top, w, attrs) - height computed dynamically so text never overflows
    specs = {
        "Product": (3, 90, 25, ["- product_id", "- name", "- category", "- unit_cost"]),
        "SalesRecord": (3, 55, 25, ["- sales_id", "- product_id", "- date", "- sales_units", "- price", "- is_promo"]),
        "Forecast": (37.5, 90, 25, ["- forecast_id", "- product_id", "- forecast_date", "- forecast_origin", "- forecast_units", "- model_name"]),
        "InventorySnapshot": (37.5, 55, 25, ["- snapshot_id", "- product_id", "- on_hand", "- on_order", "- committed", "- lead_time_days"]),
        "Recommendation": (72, 90, 25, ["- recommendation_id", "- product_id", "- lead_time_demand", "- safety_stock", "- reorder_point", "- risk_status"]),
        "Override": (72, 55, 25, ["- override_id", "- recommendation_id", "- revised_decision", "- reason", "- user_role", "- timestamp"]),
        "ModelRun": (37.5, 21, 25, ["- run_id", "- model_name", "- metrics", "- created_at"]),
    }
    for name, (x, y_top, w, attrs) in specs.items():
        header_h = 5.0
        body_h = len(attrs) * 3.2 + 2.5
        tot_h = header_h + body_h
        y = y_top - tot_h
        ax.add_patch(Rectangle((x, y), w, tot_h, facecolor="white", edgecolor=NAVY, linewidth=1.0, zorder=3))
        ax.add_patch(Rectangle((x, y_top - header_h), w, header_h, facecolor=LIGHT, edgecolor=NAVY, linewidth=1.0, zorder=4))
        ax.text(x + w / 2, y_top - header_h / 2, name, ha="center", va="center", fontsize=9.6, fontweight="bold", color=NAVY, zorder=5)
        ax.text(x + 1.2, y_top - header_h - 1.5, "\n".join(attrs), ha="left", va="top", fontsize=8.0, color=GRAY, linespacing=1.35, zorder=5)

    for (x1, y1, x2, y2, label) in [
        (28, 82, 37.5, 82, "1:N"), (28, 46, 37.5, 46, "1:N"),
        (62.5, 82, 72, 82, "1:N"), (62.5, 46, 72, 46, "1:N"),
        (50, 30.8, 50, 21, "produces"),
    ]:
        ax.plot([x1, x2], [y1, y2], color=GRAY, linewidth=0.9)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.0, label, ha="center", fontsize=8.2, color=GRAY,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.3))
    save(fig, "fig_07_class_diagram.png")


def sequence():
    fig, ax = canvas(11.0, 6.2, "Sequence Diagram - Manager Dashboard Request")
    names = ["User", "React UI", "Flask API", "Forecast\nService", "Inventory\nService", "SQLite /\nPostgreSQL"]
    xs = [8, 24, 41, 58, 75, 92]
    for x, name in zip(xs, names):
        ax.add_patch(Rectangle((x - 6.8, 84), 13.6, 7.5, facecolor=LIGHT, edgecolor=BLUE, linewidth=0.9, zorder=3))
        ax.text(x, 87.75, name, ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY, zorder=4)
        ax.plot([x, x], [84, 6], color=GRAY, linestyle="--", linewidth=0.8, zorder=1)
    messages = [
        (8, 24, 78, "sign in / open dashboard"),
        (24, 41, 72, "GET /api/owner"),
        (41, 58, 66, "load latest run"),
        (58, 92, 60, "read forecasts + metrics"),
        (92, 41, 54, "owner payload"),
        (41, 24, 48, "200 JSON"),
        (24, 41, 42, "GET /api/products/{id}"),
        (41, 58, 36, "forecast / inventory request"),
        (58, 75, 30, "compute LTD, SS, ROP"),
        (75, 92, 24, "read stock snapshot"),
        (92, 75, 18, "stock + lead time"),
        (75, 41, 12, "plan + risk"),
        (41, 24, 7, "render chart + recommendation"),
    ]
    for x1, x2, y, label in messages:
        ret = x1 > x2
        arrow(ax, x1, y, x2, y, label, color=TEAL if ret else GRAY, dash=ret, fs=8.0)
    save(fig, "fig_08_sequence_diagram.png")


def activity():
    fig, ax = canvas(10.0, 8.2, "UML Activity Diagram")
    steps = [
        ("Start", 42, 91, "oval"),
        ("Sign in and select SKU / horizon", 42, 83, "box"),
        ("Load and validate data", 42, 74, "box"),
        ("Build calendar, lag and rolling features", 42, 65, "box"),
        ("Chronological train / validation / test split", 42, 56, "box"),
        ("Train and evaluate four models", 42, 47, "box"),
        ("Select model per SKU", 42, 38, "box"),
        ("Generate demand forecast", 42, 29, "box"),
        ("Compute LTD, SS, ROP and position", 42, 20, "box"),
        ("IP <= ROP?", 42, 10, "diamond"),
    ]
    for text, x, y, kind in steps:
        if kind == "oval":
            ax.add_patch(FancyBboxPatch((x - 9, y - 1.7), 18, 3.4, boxstyle="round,pad=0.3,rounding_size=1.7",
                                        facecolor="#e8f5e9", edgecolor=GREEN, linewidth=1.1, zorder=3))
            ax.text(x, y, text, ha="center", va="center", fontsize=9.2, fontweight="bold", color=NAVY, zorder=4)
        elif kind == "diamond":
            diamond(ax, x, y, 22, 4.6, text, fs=9.0)
        else:
            box(ax, x - 24, y - 1.8, 48, 3.6, text, fs=9.0, wrap=46)
    for i in range(len(steps) - 1):
        y1 = steps[i][2] - 2.0
        y2 = steps[i + 1][2] + (2.3 if steps[i + 1][3] == "diamond" else 2.0)
        arrow(ax, 42, y1, 42, y2)

    # No branch (left)
    arrow(ax, 30.8, 10, 22.5, 10, "No", color=GRAY, fs=8.4)
    box(ax, 2, 7.8, 20, 4.4, "Monitor / overstock", fc=LIGHT2, ec=GRAY, fs=8.4, wrap=18)

    # Yes branch (right) -> vertical flow up -> Final bullseye node
    arrow(ax, 53.2, 10, 72.5, 10, "Yes", color=AMBER, fs=8.4)
    box(ax, 73, 7.6, 24, 4.8, "Flag review /\nshortage risk", fc="#fff8e5", ec=AMBER, fs=8.6, wrap=22)
    box(ax, 73, 21, 24, 4.8, "Dashboard\npresentation", fc="#eef9f6", ec=TEAL, fs=8.6, wrap=22)
    arrow(ax, 85, 12.7, 85, 20.6)
    box(ax, 73, 34, 24, 4.8, "Manager accept /\noverride", fc="#eef9f6", ec=TEAL, fs=8.6, wrap=22)
    arrow(ax, 85, 26.1, 85, 33.6)
    box(ax, 73, 47, 24, 4.8, "Save audit record", fc="#eef9f6", ec=TEAL, fs=8.6, wrap=22)
    arrow(ax, 85, 39.1, 85, 46.6)
    # UML Final node (bullseye)
    ax.add_patch(Circle((85, 58), 1.9, facecolor="white", edgecolor=NAVY, linewidth=1.4, zorder=4))
    ax.add_patch(Circle((85, 58), 1.1, facecolor=NAVY, edgecolor=NAVY, zorder=5))
    arrow(ax, 85, 52.1, 85, 55.8)
    save(fig, "fig_09_activity_diagram.png")


def er():
    fig, ax = canvas(10.5, 7.2, "Entity-Relationship Diagram")
    entities = {
        "PRODUCT": (3, 90, 26, ["product_id (PK)", "name", "category", "unit_cost"]),
        "SALES": (3, 55, 26, ["sales_id (PK)", "product_id (FK)", "date", "sales_units", "price", "is_promo"]),
        "FORECAST": (37, 90, 26, ["forecast_id (PK)", "product_id (FK)", "forecast_date", "forecast_origin", "forecast_units", "model_name"]),
        "INVENTORY SNAPSHOT": (37, 55, 26, ["snapshot_id (PK)", "product_id (FK)", "on_hand", "on_order", "committed", "lead_time_days"]),
        "RECOMMENDATION": (71, 88, 26, ["recommendation_id (PK)", "product_id (FK)", "lead_time_demand", "safety_stock", "reorder_point", "risk_status"]),
        "HUMAN OVERRIDE": (71, 48, 26, ["override_id (PK)", "recommendation_id (FK)", "revised_decision", "reason", "user_role", "timestamp"]),
    }
    for name, (x, y_top, w, attrs) in entities.items():
        header_h = 5.0
        body_h = len(attrs) * 3.2 + 2.5
        tot_h = header_h + body_h
        y = y_top - tot_h
        ax.add_patch(Rectangle((x, y), w, tot_h, facecolor="white", edgecolor=NAVY, linewidth=1.0, zorder=3))
        ax.add_patch(Rectangle((x, y_top - header_h), w, header_h, facecolor=LIGHT, edgecolor=NAVY, linewidth=1.0, zorder=4))
        ax.text(x + w / 2, y_top - header_h / 2, name, ha="center", va="center", fontsize=8.8, fontweight="bold", color=NAVY, zorder=5)
        ax.text(x + 1.2, y_top - header_h - 1.5, "\n".join(attrs), ha="left", va="top", fontsize=7.9, color=GRAY, linespacing=1.35, zorder=5)

    for (x1, y1, x2, y2, label) in [
        (29, 82, 37, 82, "1:N"), (29, 46, 37, 46, "1:N"),
        (63, 80, 71, 80, "1:N"), (63, 46, 71, 72, "1:N"),
        (84, 61.3, 84, 48, "1:N"),
    ]:
        ax.plot([x1, x2], [y1, y2], color=GRAY, linewidth=0.9)
        ax.text((x1 + x2) / 2, (y1 + y2) / 2 + 1.0, label, ha="center", fontsize=8.2, color=GRAY,
                bbox=dict(facecolor="white", edgecolor="none", pad=0.3))
    save(fig, "fig_10_er_diagram.png")


def component():
    fig, ax = canvas(10, 7.5, "Component-Level Design")
    box(ax, 18, 84, 64, 9, "Data ingestion and validation", fc=LIGHT2, ec=GRAY, fs=10, bold=True)
    box(ax, 18, 71, 64, 9, "Feature engineering", fc=LIGHT, ec=BLUE, fs=10, bold=True)
    box(ax, 6, 56, 40, 10, "Forecasting engine\nSARIMA, Prophet, Random Forest, XGBoost",
        fc="#f5f3ff", ec="#6941c6", fs=9.4, bold=True)
    box(ax, 54, 56, 40, 10, "Evaluation and model selection", fc=LIGHT, ec=BLUE, fs=9.4, bold=True)
    box(ax, 18, 41, 64, 10, "Inventory optimization\nLTD, safety stock, ROP, inventory position",
        fc="#fff7ed", ec=AMBER, fs=9.6, bold=True)
    box(ax, 18, 27, 64, 9, "REST API (Flask)\nvalidation, routing, JSON responses",
        fc="#eef9f6", ec=TEAL, fs=9.6, bold=True)
    box(ax, 2, 8, 28, 9, "React dashboard\nmanager / analyst", fc="#eef9f6", ec=TEAL, fs=9.2, bold=True)
    box(ax, 36, 8, 28, 9, "Persistence\nSQLite / PostgreSQL", fc="#f0fdf4", ec=GREEN, fs=9.2, bold=True)
    box(ax, 70, 8, 28, 9, "Logging and monitoring", fc="#f8fafc", ec=GRAY, fs=9.2, bold=True)
    # exact box-edge connectors
    arrow(ax, 50, 84, 50, 80.5)
    ax.plot([50, 50], [71, 68], color=GRAY, linewidth=0.9, zorder=2)
    ax.plot([26, 74], [68, 68], color=GRAY, linewidth=0.9, zorder=2)
    arrow(ax, 26, 68, 26, 66.5)
    arrow(ax, 74, 68, 74, 66.5)
    ax.plot([26, 26], [56, 53.5], color=GRAY, linewidth=0.9, zorder=2)
    ax.plot([26, 40], [53.5, 53.5], color=GRAY, linewidth=0.9, zorder=2)
    arrow(ax, 40, 53.5, 40, 51.5)
    ax.plot([74, 74], [56, 53.5], color=GRAY, linewidth=0.9, zorder=2)
    ax.plot([74, 60], [53.5, 53.5], color=GRAY, linewidth=0.9, zorder=2)
    arrow(ax, 60, 53.5, 60, 51.5)
    arrow(ax, 50, 41, 50, 36.5)
    ax.plot([50, 50], [27, 20], color=GRAY, linewidth=0.9, zorder=2)
    ax.plot([16, 84], [20, 20], color=GRAY, linewidth=0.9, zorder=2)
    for x in (16, 50, 84):
        arrow(ax, x, 20, x, 17.5)
    save(fig, "component_diagram.png")


def gantt():
    tasks = [("Requirement analysis", 0, 1, "S1"), ("Literature survey", 0, 2, "S1"),
             ("Dataset preparation", 1, 2, "S1"), ("Data preprocessing", 2, 1, "S1"),
             ("Feature engineering", 2, 3, "S1"), ("Forecasting models", 4, 3, "S1"),
             ("Model evaluation", 6, 2, "S1"), ("Inventory optimization", 7, 2, "S2"),
             ("Backend development", 7, 3, "S2"), ("Database integration", 8, 2, "S2"),
             ("Frontend / dashboard", 9, 3, "S2"), ("System integration", 10, 2, "S2"),
             ("Testing and debugging", 11, 2, "S2"), ("Performance evaluation", 12, 1, "S2"),
             ("Documentation", 0, 12, "Both"), ("Final presentation", 11, 2, "S2")]
    fig, ax = plt.subplots(figsize=(10, 6), dpi=200)
    ax.set_xlim(0, 13); ax.set_ylim(-0.5, len(tasks) + 0.5)
    colors_map = {"S1": BLUE, "S2": TEAL, "Both": "#98a2b3"}
    for i, (label, start, dur, stage) in enumerate(tasks):
        ax.barh(i, dur, left=start, height=0.55, color=colors_map[stage], edgecolor="white", linewidth=0.6)
        ax.text(start + 0.05, i, f" {dur}m", va="center", ha="left", fontsize=7.0, color="white", fontweight="bold")
    ax.set_yticks(range(len(tasks))); ax.set_yticklabels([t[0] for t in tasks], fontsize=8.3)
    ax.set_xticks(range(0, 13)); ax.set_xticklabels(["M1","M2","M3","M4","M5","M6","M7","M8","M9","M10","M11","M12",""], fontsize=8.3)
    ax.set_xlabel("Project month", fontsize=9)
    ax.set_title("12-Month Project Gantt Chart", fontsize=12, fontweight="bold", color=NAVY, loc="left")
    ax.grid(axis="x", color="#e5e7eb", linewidth=0.6); ax.set_axisbelow(True)
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)
    from matplotlib.patches import Patch
    ax.legend(handles=[Patch(color=BLUE, label="Stage I completed"), Patch(color=TEAL, label="Stage II planned"),
                       Patch(color="#98a2b3", label="Continuous")], loc="lower right", fontsize=7.6, frameon=False)
    fig.tight_layout()
    save(fig, "fig_12_gantt_chart.png")


def mape_chart():
    models = ["SARIMA", "Prophet", "Random Forest", "XGBoost"]
    mape = [25.48, 19.32, 15.61, 15.89]
    mae = [22.25, 17.41, 12.89, 13.18]
    fig, axes = plt.subplots(1, 2, figsize=(9, 4), dpi=200)
    for ax, values, title, ylabel in [(axes[0], mape, "Mean per-SKU MAPE (%)", "MAPE (%)"),
                                       (axes[1], mae, "Mean Absolute Error (MAE)", "MAE (units)")]:
        bars = ax.bar(models, values, color=["#98a2b3", "#7dd3c7", BLUE, TEAL], width=0.55)
        for bar, value in zip(bars, values):
            label = f"{value:.2f}%" if "MAPE" in title else f"{value:.2f}"
            ax.text(bar.get_x() + bar.get_width() / 2, value + 0.4, label, ha="center", va="bottom", fontsize=9, color=NAVY)
        ax.set_ylabel(ylabel, fontsize=9); ax.set_title(title, fontsize=10.5, fontweight="bold", color=NAVY)
        ax.grid(axis="y", color="#e5e7eb", linewidth=0.6); ax.set_axisbelow(True)
        for spine in ["top", "right"]:
            ax.spines[spine].set_visible(False)
    fig.suptitle("Forecasting Model Comparison on 24-SKU Synthetic Dataset", fontsize=11, fontweight="bold", color=NAVY)
    fig.tight_layout(rect=[0, 0, 1, 0.95])
    save(fig, "fig_11_mape_comparison.png")


def risk_matrix():
    fig, ax = plt.subplots(figsize=(7, 5.5), dpi=200)
    ax.set_xlim(0, 3); ax.set_ylim(0, 3)
    ax.set_xticks([0.5, 1.5, 2.5]); ax.set_xticklabels(["Low", "Medium", "High"], fontsize=8)
    ax.set_yticks([0.5, 1.5, 2.5]); ax.set_yticklabels(["Low", "Medium", "High"], fontsize=8)
    ax.set_xlabel("Impact", fontsize=9); ax.set_ylabel("Probability", fontsize=9)
    ax.set_title("Project Risk Matrix", fontsize=12, fontweight="bold", color=NAVY, loc="left")
    colors_grid = [["#f0fdf4", "#fff8e5", "#fff7ed"], ["#fff8e5", "#fff7ed", "#fef3f2"], ["#fff7ed", "#fef3f2", "#fee4e2"]]
    labels = [["R6", "R4", "R1"], ["R5", "R3", "R2"], ["R8", "R7", "R9"]]
    for i in range(3):
        for j in range(3):
            ax.add_patch(Rectangle((i, j), 1, 1, facecolor=colors_grid[j][i], edgecolor="white", linewidth=2))
            ax.text(i + 0.5, j + 0.5, labels[j][i], ha="center", va="center", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_aspect("equal")
    fig.tight_layout()
    save(fig, "risk_matrix.png")


def gui_signin():
    fig, ax = canvas(8.5, 4.5)
    ax.add_patch(Rectangle((0, 88), 100, 12, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.text(3, 94, "AI-Based Supply Chain Management", fontsize=12, color="white", fontweight="bold", va="center")
    ax.text(97, 94, "Demo role gate", fontsize=8, color="#d0d5dd", ha="right", va="center")
    ax.add_patch(FancyBboxPatch((30, 28), 40, 48, boxstyle="round,pad=0.6,rounding_size=1.2",
                                facecolor="white", edgecolor="#d0d5dd", linewidth=1.0, zorder=2))
    ax.text(50, 69, "Sign in", fontsize=13, color=NAVY, fontweight="bold", ha="center")
    box(ax, 35, 58, 14, 5, "Manager", fc=LIGHT, fs=7)
    box(ax, 51, 58, 14, 5, "ML Analyst", fc=LIGHT2, fs=7)
    box(ax, 35, 48, 30, 5, "Email: owner@stocksense.demo", fc="white", ec=GRAY, fs=6.8)
    box(ax, 35, 40, 30, 5, "Password: ************", fc="white", ec=GRAY, fs=6.8)
    box(ax, 35, 31, 30, 5, "Sign in", fc=BLUE, ec=BLUE, fs=8, bold=True)
    ax.text(50, 22, "Role-based views: manager and ML analyst", ha="center", fontsize=7, color=GRAY)
    save(fig, "fig_13_gui_signin.png")


def gui_manager():
    fig, ax = canvas(8.5, 4.5)
    ax.add_patch(Rectangle((0, 88), 100, 12, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.text(3, 94, "Manager Dashboard (Illustrative Values)", fontsize=12, color="white", fontweight="bold", va="center")
    ax.text(97, 94, "Role: Manager", fontsize=8, color="#d0d5dd", ha="right", va="center")
    cards = [("Active SKUs", "24"), ("Review Required", "5"), ("High-Risk Positions", "3"), ("LT Demand (units)", "1,420")]
    for i, (label, value) in enumerate(cards):
        x = 4 + i * 23
        ax.add_patch(FancyBboxPatch((x, 70), 20, 13, boxstyle="round,pad=0.4,rounding_size=1.0",
                                    facecolor="white", edgecolor="#d0d5dd", linewidth=1.0, zorder=2))
        ax.text(x + 10, 79, label, ha="center", fontsize=7, color=GRAY)
        ax.text(x + 10, 74.5, value, ha="center", fontsize=12, color=NAVY, fontweight="bold")
    ax.text(4, 65, "Filters:  Category [All]    Risk [All]    SKU [Search...]", fontsize=7.5, color=GRAY)
    ax.add_patch(Rectangle((4, 52), 92, 8, facecolor="#e8eef7", edgecolor=GRAY, linewidth=0.8))
    headers = ["SKU", "Stock Pos.", "LT Demand", "Safety Stock", "ROP", "Status", "Reason"]
    xs = [6, 18, 32, 45, 58, 67, 78]
    for x, h in zip(xs, headers):
        ax.text(x, 55.5, h, fontsize=7, color=NAVY, fontweight="bold")
    ax.add_patch(Rectangle((4, 45), 92, 6.5, facecolor="#fef3f2", edgecolor="#fecdca", linewidth=0.6))
    row1 = ["SKU-001", "138", "120", "25", "145", "Review", "Position <= ROP"]
    for x, v in zip(xs, row1):
        ax.text(x, 47.7, v, fontsize=7, color=NAVY)
    ax.add_patch(Rectangle((4, 38), 92, 6.5, facecolor="#f0fdf4", edgecolor="#bbf7d0", linewidth=0.6))
    row2 = ["SKU-002", "210", "90", "20", "110", "Monitor", "Position > ROP"]
    for x, v in zip(xs, row2):
        ax.text(x, 40.7, v, fontsize=7, color=NAVY)
    ax.text(50, 30, "Risk states use text labels (Review / Monitor), not colour alone.", ha="center", fontsize=7, color=GRAY)
    save(fig, "fig_14_gui_manager.png")


def gui_sku_plan():
    fig, ax = canvas(8.5, 4.5)
    ax.add_patch(Rectangle((0, 88), 100, 12, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.text(3, 94, "SKU Forecast and Inventory Plan", fontsize=12, color="white", fontweight="bold", va="center")
    ax.text(97, 94, "SKU-001  |  Horizon 28 days", fontsize=8, color="#d0d5dd", ha="right", va="center")
    ax.add_patch(Rectangle((5, 48), 55, 34, facecolor="white", edgecolor="#d0d5dd", linewidth=1.0))
    ax.text(8, 79, "Actual vs forecast (daily demand)", fontsize=8, color=NAVY, fontweight="bold")
    ax.plot([8, 18, 28, 38, 48, 58], [57, 62, 60, 66, 64, 70], color=BLUE, linewidth=1.5)
    ax.plot([8, 18, 28, 38, 48, 58], [56, 60, 61, 64, 66, 68], color=TEAL, linewidth=1.5, linestyle="--")
    ax.text(8, 51, "Solid: actual   Dashed: forecast", fontsize=6.8, color=GRAY)
    ax.add_patch(Rectangle((65, 34), 30, 48, facecolor="#f8fafc", edgecolor="#d0d5dd", linewidth=1.0))
    fields = [("Forecast origin", "2024-12-31"), ("Lead time", "5 days"), ("Lead-time demand", "120"),
              ("Safety stock", "25"), ("Reorder point", "145"), ("Inventory position", "138"), ("Status", "Review")]
    for i, (label, value) in enumerate(fields):
        y = 76 - i * 6
        ax.text(68, y, label, fontsize=7, color=GRAY)
        ax.text(92, y, value, fontsize=7, color=NAVY, ha="right", fontweight="bold")
    ax.text(50, 24, "The layout combines the forecast chart with the inventory calculation. Values are illustrative.", ha="center", fontsize=7, color=GRAY)
    save(fig, "fig_15_gui_sku_plan.png")


def gui_analyst():
    fig, ax = canvas(8.5, 4.5)
    ax.add_patch(Rectangle((0, 88), 100, 12, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.text(3, 94, "ML Analyst - Model Comparison (Synthetic Data)", fontsize=12, color="white", fontweight="bold", va="center")
    ax.text(97, 94, "Test window: last 160 days", fontsize=8, color="#d0d5dd", ha="right", va="center")
    ax.add_patch(Rectangle((5, 60), 90, 22, facecolor="white", edgecolor="#d0d5dd", linewidth=1.0))
    headers = ["Model", "MAE", "Mean per-SKU MAPE"]
    xs = [8, 55, 72]
    for x, h in zip(xs, headers):
        ax.text(x, 78, h, fontsize=7.5, color=NAVY, fontweight="bold")
    rows = [("SARIMA", "22.25", "25.48%"), ("Prophet", "17.41", "19.32%"),
            ("Random Forest", "12.89", "15.61%"), ("XGBoost", "13.18", "15.89%")]
    for i, (a, b, c) in enumerate(rows):
        y = 73 - i * 4
        ax.text(8, y, a, fontsize=7.2, color=NAVY); ax.text(55, y, b, fontsize=7.2, color=NAVY); ax.text(72, y, c, fontsize=7.2, color=NAVY)
    ax.text(8, 50, "Tabs:  Per-SKU metrics   |   Forecast vs actual   |   Residuals   |   Data quality", fontsize=7.2, color=GRAY)
    ax.add_patch(Rectangle((5, 22), 90, 24, facecolor="#f8fafc", edgecolor="#d0d5dd", linewidth=1.0))
    ax.text(8, 42, "Per-SKU error and validation folds", fontsize=7.5, color=NAVY, fontweight="bold")
    ax.plot([10, 22, 34, 46, 58, 70, 82], [28, 33, 30, 36, 31, 38, 34], color=BLUE, linewidth=1.4)
    ax.text(8, 24, "Validation metrics are labelled separately from final test metrics.", fontsize=6.8, color=GRAY)
    save(fig, "fig_16_gui_analyst.png")


def gui_quality():
    fig, ax = canvas(8.5, 4.5)
    ax.add_patch(Rectangle((0, 88), 100, 12, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.text(3, 94, "Data Quality and Validation Report (Proposed Screen)", fontsize=11, color="white", fontweight="bold", va="center")
    ax.text(97, 94, "Stage II design", fontsize=8, color="#d0d5dd", ha="right", va="center")
    rows = [("Rows loaded (SKU-day)", "26,304"), ("SKU coverage", "24 SKUs"), ("Duplicate SKU-date keys", "0"),
            ("Missing values", "checked"), ("Invalid dates", "checked"), ("Negative sales", "rejected"),
            ("Out-of-range values", "flagged"), ("Manual corrections logged", "yes")]
    ax.add_patch(Rectangle((8, 18), 84, 64, facecolor="white", edgecolor="#d0d5dd", linewidth=1.0))
    ax.add_patch(Rectangle((8, 75), 84, 7, facecolor="#e8eef7", edgecolor="#d0d5dd", linewidth=1.0))
    ax.text(10, 78.5, "Validation check", fontsize=7.5, color=NAVY, fontweight="bold", va="center")
    ax.text(58, 78.5, "Result", fontsize=7.5, color=NAVY, fontweight="bold", va="center")
    for i, (a, b) in enumerate(rows):
        y = 70 - i * 6.2
        ax.text(10, y, a, fontsize=7.0, color=GRAY, va="center")
        ax.text(58, y, b, fontsize=7.0, color=NAVY, va="center")
        ax.plot([8, 92], [y - 3, y - 3], color="#e5e7eb", linewidth=0.5)
    ax.text(50, 10, "The current prototype exposes validation results through the pipeline report.\nThis screen is a proposed Stage II view.", ha="center", fontsize=6.8, color=GRAY)
    save(fig, "fig_17_gui_data_quality.png")


def gui_override():
    fig, ax = canvas(8.5, 4.5)
    ax.add_patch(Rectangle((0, 88), 100, 12, facecolor=NAVY, edgecolor="none", zorder=1))
    ax.text(3, 94, "Review and Override Recommendation", fontsize=12, color="white", fontweight="bold", va="center")
    ax.text(97, 94, "Audit-Logged Human Oversight", fontsize=8, color="#d0d5dd", ha="right", va="center")
    ax.add_patch(FancyBboxPatch((12, 20), 76, 60, boxstyle="round,pad=0.6,rounding_size=1.2",
                                facecolor="white", edgecolor="#d0d5dd", linewidth=1.0, zorder=2))
    ax.text(18, 72, "Original suggestion: Replenishment review (system generated)", fontsize=8, color=RED, fontweight="bold")
    ax.text(18, 66, "LTD 120  |  SS 25  |  ROP 145  |  Position 138", fontsize=7.2, color=NAVY)
    box(ax, 18, 54, 64, 6, "Revised decision:  [ Approve order | Defer | Adjust quantity ]", fc=LIGHT2, ec=GRAY, fs=7.0)
    box(ax, 18, 46, 64, 6, "Reason: Supplier promo expected next week; deferring 2 days", fc=LIGHT2, ec=GRAY, fs=7.0)
    box(ax, 18, 38, 64, 6, "User role: Manager    |    Timestamp: 2024-12-31T10:15:00Z", fc=LIGHT2, ec=GRAY, fs=7.0)
    box(ax, 22, 26, 22, 6, "Save override", fc=GREEN, ec=GREEN, fs=7.5, bold=True)
    box(ax, 52, 26, 22, 6, "Cancel", fc=LIGHT2, ec=GRAY, fs=7.5)
    ax.text(50, 12, "The original suggestion, revised decision, reason, role and timestamp are preserved in the audit record.\nCurrent prototype supports planning-assumption edits; full audit panel is a Stage II design.", ha="center", fontsize=6.7, color=GRAY)
    save(fig, "fig_18_gui_override.png")


def main():
    architecture(); dfd0(); dfd1(); dfd2(); flowchart(); usecase(); classes(); sequence(); activity(); er()
    component(); gantt(); mape_chart(); risk_matrix(); gui_signin(); gui_manager(); gui_sku_plan();
    gui_analyst(); gui_quality(); gui_override()
    print("diagrams written to", OUT)


if __name__ == "__main__":
    main()
