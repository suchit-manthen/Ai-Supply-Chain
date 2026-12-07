"""Build the 10-slide StockSense presentation.

All metrics are read from the latest persisted training run so the deck shows
real pipeline output. Charts/diagrams come from presentation/assets.
"""
import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

HERE = Path(__file__).resolve().parent
ASSETS = HERE / "assets"
OUT = HERE / "StockSense_SupplyChain_Forecasting.pptx"

d = json.loads((HERE / "_run_dump.json").read_text(encoding="utf-8"))
analyst, owner, config, dataset = d["analyst"], d["owner"], d["config"], d["dataset"]
skus = analyst["skus"]
run_id = d["run_id"]

# --------------------------------------------------------------------------- #
# Theme
# --------------------------------------------------------------------------- #
NAVY = RGBColor(0x0B, 0x1F, 0x3A)
NAVY2 = RGBColor(0x14, 0x2A, 0x4A)
BLUE = RGBColor(0x2F, 0x80, 0xED)
BLUE_D = RGBColor(0x1D, 0x4E, 0xD8)
TEAL = RGBColor(0x12, 0xB8, 0x86)
ORANGE = RGBColor(0xE8, 0x59, 0x0C)
PURPLE = RGBColor(0xAE, 0x3E, 0xC9)
GREEN = RGBColor(0x2F, 0x9E, 0x44)
RED = RGBColor(0xE0, 0x3B, 0x3B)
SLATE = RGBColor(0x64, 0x74, 0x8B)
DARK = RGBColor(0x1B, 0x27, 0x33)
CARD = RGBColor(0xF7, 0xF9, 0xFC)
CARD2 = RGBColor(0xEE, 0xF2, 0xF7)
LINE = RGBColor(0xE2, 0xE8, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
FONT = "Calibri"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def rect(slide, x, y, w, h, fill, line=None, shape=MSO_SHAPE.RECTANGLE, radius=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
        s.line.width = Pt(1)
    s.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    return s


def tb(slide, x, y, w, h, anchor=MSO_ANCHOR.TOP):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    return tf


def para(tf, text, size=12, color=DARK, bold=False, italic=False, align=PP_ALIGN.LEFT,
         first=False, after=4, before=0, font=FONT, spacing=1.0):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.alignment = align
    p.space_after = Pt(after)
    p.space_before = Pt(before)
    p.line_spacing = spacing
    run = p.add_run()
    run.text = text
    f = run.font
    f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    f.color.rgb = color
    f.name = font
    return p


def pic_fit(slide, name, x, y, max_w, max_h):
    path = ASSETS / name
    iw, ih = Image.open(path).size
    ar = iw / ih
    w, h = max_w, max_w / ar
    if h > max_h:
        h, w = max_h, max_h * ar
    left = x + (max_w - w) / 2
    top = y + (max_h - h) / 2
    slide.shapes.add_picture(str(path), Inches(left), Inches(top), Inches(w), Inches(h))


def content_slide(title, kicker=None):
    slide = prs.slides.add_slide(BLANK)
    rect(slide, 0, 0, 13.333, 0.12, NAVY)
    tf = tb(slide, 0.6, 0.34, 11.5, 0.75)
    para(tf, title, size=27, color=NAVY, bold=True, first=True, after=0)
    if kicker:
        tf2 = tb(slide, 0.62, 1.02, 11.9, 0.32)
        para(tf2, kicker, size=11.5, color=SLATE, first=True, after=0)
        rect(slide, 0.62, 0.98, 1.4, 0.05, TEAL)
        rect(slide, 0.6, 1.38, 12.13, 0.012, LINE)
    else:
        rect(slide, 0.62, 1.05, 1.4, 0.055, TEAL)
        rect(slide, 0.6, 1.3, 12.13, 0.012, LINE)
    return slide


def footer(slide, num):
    rect(slide, 0.6, 7.06, 12.13, 0.012, LINE)
    tf = tb(slide, 0.6, 7.12, 9.0, 0.3)
    para(tf, "StockSense  |  AI Supply Chain Demand Forecasting", size=8.5, color=SLATE, first=True, after=0)
    tf2 = tb(slide, 11.6, 7.12, 1.13, 0.3)
    para(tf2, str(num), size=9, color=SLATE, bold=True, align=PP_ALIGN.RIGHT, first=True, after=0)


def card(slide, x, y, w, h, accent, title, body, number=None, title_size=12.5, body_size=10):
    rect(slide, x, y, w, h, CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(slide, x, y, 0.085, h, accent)
    tx = x + 0.22
    if number is not None:
        badge = rect(slide, tx, y + 0.16, 0.42, 0.42, accent, shape=MSO_SHAPE.OVAL)
        btf = badge.text_frame
        btf.margin_left = btf.margin_right = btf.margin_top = btf.margin_bottom = 0
        btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        para(btf, str(number), size=13, color=WHITE, bold=True, align=PP_ALIGN.CENTER, first=True, after=0)
        tx += 0.56
    tf = tb(slide, tx, y + 0.14, w - (tx - x) - 0.2, h - 0.22)
    para(tf, title, size=title_size, color=NAVY, bold=True, first=True, after=3)
    para(tf, body, size=body_size, color=SLATE, after=0, spacing=1.05)


def make_table(slide, x, y, w, headers, rows, col_w, row_h=0.34, head_h=0.42,
               head_fill=NAVY, highlight=None, fs=11, head_fs=11):
    nrows, ncols = len(rows) + 1, len(headers)
    shape = slide.shapes.add_table(nrows, ncols, Inches(x), Inches(y), Inches(w),
                                   Inches(head_h + row_h * len(rows)))
    table = shape.table
    table.first_row = False
    table.horz_banding = False
    for j, cw in enumerate(col_w):
        table.columns[j].width = Inches(cw)
    table.rows[0].height = Inches(head_h)
    for i in range(1, nrows):
        table.rows[i].height = Inches(row_h)

    def style(cell, text, size, color, bold, fill, align):
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
        cell.margin_left = Inches(0.10)
        cell.margin_right = Inches(0.08)
        cell.margin_top = Inches(0.02)
        cell.margin_bottom = Inches(0.02)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf = cell.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.alignment = align
        r = p.add_run()
        r.text = text
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
        r.font.name = FONT

    for j, htext in enumerate(headers):
        style(table.cell(0, j), htext, head_fs, WHITE, True, head_fill,
              PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    for i, row in enumerate(rows, start=1):
        base = WHITE if i % 2 else CARD
        hi = highlight is not None and i - 1 == highlight
        for j, val in enumerate(row):
            fill = RGBColor(0xFF, 0xF4, 0xE6) if hi else base
            color = ORANGE if hi else DARK
            style(table.cell(i, j), str(val), fs, color, hi or j == 0, fill,
                  PP_ALIGN.LEFT if j == 0 else PP_ALIGN.CENTER)
    return table


def kpi_strip(slide, y, items):
    n = len(items)
    gap = 0.2
    w = (12.13 - gap * (n - 1)) / n
    for i, (value, label, color) in enumerate(items):
        x = 0.6 + i * (w + gap)
        rect(slide, x, y, w, 1.0, CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.08)
        rect(slide, x, y, w, 0.07, color)
        tf = tb(slide, x + 0.18, y + 0.17, w - 0.36, 0.75)
        para(tf, value, size=20, color=color, bold=True, first=True, after=0)
        para(tf, label, size=9.5, color=SLATE, after=0)


# --------------------------------------------------------------------------- #
# Aggregates from the real run
# --------------------------------------------------------------------------- #
MODELS = ["ARIMA", "Prophet", "XGBoost", "Random Forest", "Naive lag-7"]


def agg(model):
    v = [next(c for c in s["comparison"] if c["model"] == model) for s in skus]
    return (round(sum(x["mape"] for x in v) / len(v), 2),
            round(sum(x["rmse"] for x in v) / len(v), 2),
            round(sum(x["r2"] for x in v) / len(v), 3))


wins = analyst["win_counts"]
best_model = max(wins, key=wins.get)
best_mape = agg(best_model)[0]
naive_mape = agg("Naive lag-7")[0]
improve = round(naive_mape - best_mape, 1)
n_algos_won = sum(1 for m in MODELS if wins.get(m, 0) > 0)
feature = max(skus, key=lambda s: s.get("mean_demand", 0))
feature_name = feature.get("name", feature["id"])
non_naive = [m for m in MODELS if m != "Naive lag-7"]
best_idx = min(range(len(non_naive)), key=lambda i: agg(non_naive[i])[0])


# =========================================================================== #
# SLIDE 1 - Title
# =========================================================================== #
def slide_title():
    slide = prs.slides.add_slide(BLANK)
    rect(slide, 0, 0, 13.333, 7.5, NAVY)
    rect(slide, 0, 0, 0.28, 7.5, TEAL)
    rect(slide, 0.28, 0, 0.10, 7.5, BLUE)
    # decorative node grid (top right)
    for i in range(5):
        rect(slide, 11.1 + i * 0.42, 0.5, 0.16, 0.16, BLUE)
        rect(slide, 11.1 + i * 0.42, 0.98, 0.16, 0.16, TEAL)
    tf = tb(slide, 1.0, 1.85, 11.2, 1.1)
    para(tf, "StockSense", size=54, color=WHITE, bold=True, first=True, after=0)
    tf2 = tb(slide, 1.0, 3.05, 11.2, 0.7)
    para(tf2, "AI-Powered Supply Chain Demand Forecasting", size=23, color=RGBColor(0xBF, 0xD6, 0xF5),
         first=True, after=0)
    rect(slide, 1.02, 3.9, 2.2, 0.055, TEAL)
    tf3 = tb(slide, 1.0, 4.15, 10.8, 0.9)
    para(tf3, "Data-driven model selection  .  28-day forecasts with uncertainty  .  Inventory planning",
         size=13.5, color=RGBColor(0x9F, 0xB4, 0xCE), first=True, after=0)
    tf4 = tb(slide, 1.0, 6.35, 11.3, 0.4)
    para(tf4, "React 18  .  Vite 5  .  Flask REST API  .  scikit-learn  .  XGBoost  .  Prophet  .  statsmodels (ARIMA)  .  SQLite",
         size=11, color=RGBColor(0x7F, 0x96, 0xB2), first=True, after=0)
    tf5 = tb(slide, 1.0, 6.75, 11.3, 0.35)
    para(tf5, "Project Presentation", size=10, color=RGBColor(0x5B, 0x71, 0x8E), first=True, after=0)


# =========================================================================== #
# SLIDE 2 - Introduction
# =========================================================================== #
def slide_intro():
    slide = content_slide("1. Introduction",
                          "An end-to-end system that turns raw retail sales data into SKU-level demand forecasts and inventory decisions.")
    tf = tb(slide, 0.6, 1.62, 6.15, 3.7)
    para(tf, "What StockSense does", size=13, color=NAVY, bold=True, first=True, after=6)
    for t in [
        "Ingests sales data from the built-in synthetic demo or real CSV exports (Favorita, store+family, any header set).",
        "Validates and normalizes every file to one canonical schema (date, product, sales + drivers).",
        "Trains and back-tests four forecasting algorithms per SKU, then auto-selects the best one.",
        "Produces 28-day forecasts with 80% prediction intervals and converts them into reorder / safety-stock actions.",
        "Persists every run so the API serves results instantly and monitors accuracy drift between runs.",
    ]:
        para(tf, "\u2022   " + t, size=11.5, color=DARK, after=7, spacing=1.03)
    pic_fit(slide, "chart_model_perf.png", 6.95, 1.55, 5.8, 2.9)
    tfc = tb(slide, 6.95, 4.5, 5.8, 0.6)
    para(tfc, f"Mean validation error per algorithm across the {dataset['skus']} synthetic demo "
              f"products \u2014 Prophet leads on average ({best_mape:.1f}% vs {naive_mape:.1f}% naive), "
              "but the best model is chosen per SKU.",
         size=9.5, color=SLATE, italic=True, first=True, after=0)
    kpi_strip(slide, 5.35, [
        (str(dataset["skus"]), "products in the demo run", BLUE),
        ("4", "algorithms compared per SKU", TEAL),
        (str(n_algos_won), "algorithms that win an SKU", ORANGE),
        (f"{improve:+.1f} pts", "MAPE vs naive baseline", GREEN),
    ])
    footer(slide, 2)


# =========================================================================== #
# SLIDE 3 - Problem Statement
# =========================================================================== #
def slide_problem():
    slide = content_slide("2. Problem Statement",
                          "Retail demand is volatile, seasonal and promotion-driven \u2014 and getting it wrong is expensive in both directions.")
    tf = tb(slide, 0.6, 1.6, 6.15, 4.2)
    para(tf, "Why forecasting is hard", size=13, color=NAVY, bold=True, first=True, after=7)
    for t in [
        "Demand swings sharply with day-of-week, holidays and promotions, so a single average hides the real pattern.",
        "Manual spreadsheet forecasting does not scale to hundreds of SKUs and is not reproducible.",
        "Overstock ties up working capital and causes spoilage / markdowns (perishables especially).",
        "Understock causes lost sales and poor customer experience.",
        "Classic methods (moving average, naive) ignore drivers and give no measure of uncertainty.",
        "One fixed model is assumed to fit every product, but no single algorithm wins for all SKUs.",
    ]:
        para(tf, "\u2022   " + t, size=11.5, color=DARK, after=7, spacing=1.03)
    pic_fit(slide, "chart_demand.png", 6.9, 1.65, 5.85, 3.5)
    tfc = tb(slide, 6.9, 5.25, 5.85, 0.7)
    para(tfc, f"Daily demand for {feature_name} swings sharply with day-of-week and holidays "
              "around a relatively flat average, so a single average or one fixed model misleads.",
         size=9.5, color=SLATE, italic=True, first=True, after=0)
    footer(slide, 3)


# =========================================================================== #
# SLIDE 4 - Existing Systems
# =========================================================================== #
def slide_existing():
    slide = content_slide("3. Existing Systems",
                          "How demand is forecast today, and where each approach falls short.")
    headers = ["Approach", "How it forecasts", "Key limitations"]
    rows = [
        ["Spreadsheets / manual",
         "Planner judgement, averages, simple growth",
         "Not scalable, error-prone, not reproducible"],
        ["ERP / MRP modules",
         "Rule-based reorder points on fixed lead times",
         "Reactive, ignores seasonality & promotions"],
        ["Classical time series",
         "ARIMA / exponential smoothing, one model",
         "One model for all SKUs, no drivers, no intervals"],
        ["Single black-box ML",
         "One global model for every product",
         "No per-SKU selection, weak on small/stable series"],
        ["Commercial suites",
         "Proprietary, often cloud-locked",
         "Costly, opaque, heavy integration effort"],
    ]
    make_table(slide, 0.6, 1.65, 7.4, headers, rows, [1.75, 2.75, 2.9],
               row_h=0.52, head_h=0.42, fs=10, head_fs=10.5)
    # right: the gap StockSense fills
    rect(slide, 8.3, 1.65, 4.43, 4.7, CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(slide, 8.3, 1.65, 4.43, 0.55, BLUE_D, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.05)
    rect(slide, 8.3, 1.9, 4.43, 0.3, BLUE_D)
    tfg = tb(slide, 8.55, 1.77, 4.0, 0.4)
    para(tfg, "The gap StockSense closes", size=13, color=WHITE, bold=True, first=True, after=0)
    tfg2 = tb(slide, 8.55, 2.4, 3.95, 3.8)
    for t in [
        "Per-SKU model selection instead of one fixed algorithm.",
        "Objective, walk-forward back-test on identical folds for every candidate.",
        "Uses promotion, price, weather and calendar drivers when they carry signal.",
        "Forecasts with uncertainty bands, not just a single number.",
        "Open, self-contained stack that runs locally on real CSV data.",
    ]:
        para(tfg2, "\u2713   " + t, size=11.5, color=DARK, after=10, spacing=1.03)
    footer(slide, 4)


# =========================================================================== #
# SLIDE 5 - Objectives
# =========================================================================== #
def slide_objectives():
    slide = content_slide("4. Objectives",
                          "Concrete goals the system was designed and evaluated against.")
    items = [
        ("Ingest heterogeneous data", "Accept synthetic demo data and arbitrary retail CSVs with automatic format detection and column mapping.", BLUE_D),
        ("Validate & normalize", "Produce a full-file quality report (missing dates, duplicates, negatives) and map everything to one schema.", TEAL),
        ("Compare algorithms fairly", "Back-test ARIMA, Prophet, XGBoost and Random Forest on identical rolling-origin folds plus a naive baseline.", ORANGE),
        ("Select the best per SKU", "Pick the lowest-MAPE model for each product automatically \u2014 no hard-coded algorithm.", PURPLE),
        ("Quantify uncertainty", "Emit horizon-aware 80% prediction intervals from back-test residuals.", GREEN),
        ("Drive inventory & monitoring", "Turn forecasts into reorder points, safety stock and EOQ; track drift run over run.", RED),
    ]
    w, h, gx, gy = 3.91, 2.18, 0.2, 0.25
    for i, (t, b, c) in enumerate(items):
        x = 0.6 + (i % 3) * (w + gx)
        y = 1.6 + (i // 3) * (h + gy)
        card(slide, x, y, w, h, c, t, b, number=i + 1, title_size=13, body_size=10.5)
    footer(slide, 5)


# =========================================================================== #
# SLIDE 6 - System Architecture
# =========================================================================== #
def slide_architecture():
    slide = content_slide("5. System Architecture",
                          "Layered design: presentation \u2192 REST API \u2192 ML pipeline \u2192 data layer, fed by real data sources.")
    pic_fit(slide, "chart_architecture.png", 0.6, 1.6, 12.13, 5.1)
    footer(slide, 6)


# =========================================================================== #
# SLIDE 7 - Technology Stack
# =========================================================================== #
def slide_tech():
    slide = content_slide("6. Technology Stack",
                          "A lightweight, fully local stack \u2014 no external services required.")
    headers = ["Layer", "Technology", "Role in the system"]
    rows = [
        ["Frontend", "React 18 + Vite 5", "Owner & analyst dashboards, 7-step upload wizard"],
        ["Visualisation", "Recharts", "Forecast, series and KPI charts in the browser"],
        ["API", "Flask 3 + Flask-CORS", "REST endpoints serving runs, uploads, training"],
        ["Forecasting", "statsmodels SARIMAX (ARIMA)", "Seasonal autocorrelated demand model"],
        ["Forecasting", "Prophet", "Trend + weekly/yearly seasonality + holidays"],
        ["Forecasting", "XGBoost", "Gradient-boosted trees on engineered features"],
        ["Forecasting", "scikit-learn Random Forest", "Bagged trees, robust to noise/outliers"],
        ["Data", "pandas + NumPy", "Chunked ingestion, aggregation, quality checks"],
        ["Persistence", "SQLite (sqlite3)", "Runs, per-SKU metrics and payloads"],
        ["Tooling", "pytest", "Backend test suite for pipeline modules"],
    ]
    make_table(slide, 0.6, 1.6, 7.55, headers, rows, [1.5, 2.85, 3.2],
               row_h=0.45, head_h=0.42, fs=10.5, head_fs=10.5)
    # right column cards
    card(slide, 8.45, 1.6, 4.28, 2.15, BLUE, "Why this stack",
         "Python covers the whole ML pipeline (statsmodels, Prophet, XGBoost, scikit-learn) while React/Vite gives a "
         "fast, modern UI. Flask keeps the API thin and SQLite removes any database setup, so the whole project "
         "runs locally with a pytest suite backing the pipeline.", title_size=13, body_size=10.5)
    card(slide, 8.45, 3.95, 4.28, 2.35, TEAL, "Engineering choices",
         "\u2022  Training is decoupled from serving (app.py never retrains).\n"
         "\u2022  Runs persisted with run IDs for reproducibility.\n"
         "\u2022  Uploads streamed in chunks to handle large files.\n"
         "\u2022  Graceful degradation: missing features are dropped, not faked.",
         title_size=13, body_size=10.5)
    footer(slide, 7)


# =========================================================================== #
# SLIDE 8 - ML Output
# =========================================================================== #
def slide_ml():
    slide = content_slide("7. ML Output \u2014 All Algorithms",
                          f"Synthetic demo run {run_id}  |  {dataset['skus']} products  |  "
                          f"{config['n_folds']} walk-forward folds  |  selection metric: MAPE  |  "
                          f"all {n_algos_won} algorithms win at least one SKU")
    headers = ["Algorithm", "Mean MAPE %", "Mean RMSE", "Mean R\u00b2", "SKU wins"]
    rows = []
    for m in MODELS:
        mp, rm, r2 = agg(m)
        w = wins.get(m, 0)
        rows.append([m + ("  (baseline)" if m == "Naive lag-7" else ""),
                     f"{mp:.2f}", f"{rm:.1f}", f"{r2:.3f}", str(w)])
    t = make_table(slide, 0.6, 1.62, 12.13, headers, rows, [3.33, 2.2, 2.2, 2.2, 2.2],
                   row_h=0.30, head_h=0.38, fs=10.5, head_fs=10.5, highlight=best_idx)
    tfc = tb(slide, 0.6, 3.58, 12.13, 0.3)
    para(tfc, "Model selection is data-driven, not fixed: each SKU is scored on identical folds and the "
              "lowest-MAPE model wins (outlined cells below) \u2014 here all four algorithms win at least one product.",
         size=9.5, color=SLATE, italic=True, first=True, after=0)
    pic_fit(slide, "chart_heatmap.png", 0.6, 3.92, 6.0, 3.0)
    pic_fit(slide, "chart_forecast.png", 6.75, 3.92, 5.98, 3.0)
    footer(slide, 8)


# =========================================================================== #
# SLIDE 9 - Use Cases & Applications
# =========================================================================== #
def slide_usecases():
    slide = content_slide("8. Use Cases & Applications",
                          "The same pipeline adapts to any SKU-level demand series by swapping the input file.")
    items = [
        ("Grocery & supermarkets", "Forecast store-family demand from Favorita-style sales data; reduce spoilage on perishables.", GREEN),
        ("CPG / FMCG", "Plan production and distribution across SKUs and promotions using per-SKU models.", BLUE_D),
        ("E-commerce", "Predict daily SKU demand to time replenishment and set safe stock levels.", PURPLE),
        ("Pharma & health", "Forecast medical-supply demand where stockouts carry high risk.", RED),
        ("Manufacturing / spare parts", "Anticipate part demand to schedule orders against supplier lead times.", ORANGE),
        ("Cold chain & perishables", "Shorter shelf-life SKUs where overstock is lost revenue \u2014 the EOQ/cover view helps.", TEAL),
    ]
    w, h, gx, gy = 3.91, 1.95, 0.2, 0.22
    for i, (t, b, c) in enumerate(items):
        x = 0.6 + (i % 3) * (w + gx)
        y = 1.6 + (i // 3) * (h + gy)
        card(slide, x, y, w, h, c, t, b, title_size=12.5, body_size=10)
    # result banner
    rect(slide, 0.6, 5.75, 12.13, 0.9, NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.12)
    tf = tb(slide, 0.95, 5.88, 11.5, 0.65, anchor=MSO_ANCHOR.MIDDLE)
    para(tf, f"Synthetic demo: model selection split across all four algorithms "
             f"(Prophet {wins['Prophet']}, XGBoost {wins['XGBoost']}, Random Forest {wins['Random Forest']}, "
             f"ARIMA {wins['ARIMA']}) with mean MAPE {best_mape:.1f}% vs {naive_mape:.1f}% naive.",
         size=12.5, color=WHITE, bold=True, first=True, after=0)
    footer(slide, 9)


# =========================================================================== #
# SLIDE 10 - Conclusion
# =========================================================================== #
def slide_conclusion():
    slide = content_slide("9. Conclusion",
                          "A complete, working forecasting system \u2014 with clear next steps.")
    tf = tb(slide, 0.6, 1.6, 6.0, 4.4)
    para(tf, "What was achieved", size=14, color=NAVY, bold=True, first=True, after=8)
    for t in [
        "End-to-end pipeline from raw data to dashboard, running locally on the synthetic demo or real CSVs.",
        "Four algorithms back-tested on identical folds with an honest naive baseline.",
        f"Automatic, per-SKU model selection: all four algorithms won at least one of the {dataset['skus']} products.",
        f"Mean validation MAPE {best_mape:.1f}% \u2014 a {improve:.1f}-point improvement over the naive baseline.",
        "Uncertainty-aware forecasts feeding reorder points, safety stock and EOQ.",
        "Reproducible runs persisted in SQLite with drift monitoring.",
    ]:
        para(tf, "\u2022   " + t, size=11.5, color=DARK, after=8, spacing=1.03)
    rect(slide, 6.85, 1.6, 5.88, 4.55, CARD, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.04)
    rect(slide, 6.85, 1.6, 5.88, 0.5, TEAL, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.06)
    rect(slide, 6.85, 1.85, 5.88, 0.25, TEAL)
    tfh = tb(slide, 7.1, 1.7, 5.4, 0.35)
    para(tfh, "Future scope", size=13.5, color=WHITE, bold=True, first=True, after=0)
    tfn = tb(slide, 7.1, 2.3, 5.4, 3.7)
    for t in [
        "Deeper uncertainty: quantile / conformal intervals per horizon.",
        "Hierarchical reconciliation from SKU up to store and region.",
        "Automated retraining schedules and alerting on drift.",
        "More drivers: live promotions, weather feeds, supplier lead-time data.",
        "Scale-out datastore (PostgreSQL) and async training workers.",
        "Explainability: SHAP attributions on the tree models.",
    ]:
        para(tfn, "\u2192   " + t, size=11.5, color=DARK, after=10, spacing=1.03)
    rect(slide, 0.6, 6.15, 12.13, 0.72, NAVY, shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.14)
    tfc = tb(slide, 0.95, 6.25, 11.5, 0.55, anchor=MSO_ANCHOR.MIDDLE)
    para(tfc, "StockSense shows that data-driven, per-SKU model selection with uncertainty-aware forecasts "
              "turns raw sales history into confident inventory decisions.",
         size=12.5, color=WHITE, italic=True, first=True, after=0)
    footer(slide, 10)


if __name__ == "__main__":
    slide_title()
    slide_intro()
    slide_problem()
    slide_existing()
    slide_objectives()
    slide_architecture()
    slide_tech()
    slide_ml()
    slide_usecases()
    slide_conclusion()
    prs.save(OUT)
    print("=" * 60)
    print("Saved:", OUT)
    print("Slides:", len(prs.slides))
    print("=" * 60)
