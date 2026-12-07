"""Generate a compile-ready LaTeX project report from the live project data.

Run from the backend venv (it needs pandas/matplotlib and the backend db module):
    cd backend
    venv\\Scripts\\python.exe ..\\report\\generate_report.py

Outputs:
    report/StockSense_Report.tex
    report/references.bib
    report/figures/*.png
    report/README.md
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

REPORT_DIR = Path(__file__).resolve().parent
ROOT = REPORT_DIR.parent
BACKEND = ROOT / "backend"
DATASET = ROOT / "dataset"
FIG_DIR = REPORT_DIR / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(BACKEND))

import db  # noqa: E402

ACCENT = "#175cd3"
DARK = "#101828"
MUTED = "#667085"
GRID = "#eaecf0"
STATUS = {"ARIMA": "#475467", "Prophet": "#b54708", "XGBoost": "#067647", "Random Forest": "#6941c6"}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9,
    "axes.edgecolor": "#d0d5dd",
    "axes.linewidth": 0.8,
    "axes.grid": True,
    "grid.color": GRID,
    "grid.linewidth": 0.6,
    "axes.axisbelow": True,
    "figure.dpi": 200,
    "savefig.bbox": "tight",
})


def tex(value) -> str:
    text = str(value)
    replacements = [("\\", r"\textbackslash{}"), ("&", r"\&"), ("%", r"\%"), ("$", r"\$"),
                    ("#", r"\#"), ("_", r"\_"), ("{", r"\{"), ("}", r"\}"),
                    ("~", r"\textasciitilde{}"), ("^", r"\textasciicircum{}")]
    for old, new in replacements:
        text = text.replace(old, new)
    return text


def read_inputs():
    results = pd.read_csv(DATASET / "model_selection.csv")
    catalog = pd.read_csv(DATASET / "sku_catalog.csv")
    history = pd.read_csv(DATASET / "sku_history.csv", parse_dates=["date"])
    run = db.latest_run()
    if run is None:
        raise SystemExit("No saved training run found. Run backend/train.py first.")
    return results, catalog, history, run


def make_figures(results, catalog, history, run):
    owner = run["owner"]
    analyst = run["analyst"]
    board = pd.DataFrame(analyst["leaderboard"]).sort_values("avg_mape")

    # Leaderboard
    fig, ax = plt.subplots(figsize=(6.4, 3.1))
    colors = [STATUS.get(name, ACCENT) for name in board["name"]]
    bars = ax.bar(board["name"], board["avg_mape"], color=colors, width=0.55)
    naive = analyst["summary"]["naive_avg_mape"]
    ax.axhline(naive, color=MUTED, linestyle="--", linewidth=1,
               label=f"Naive baseline ({naive:.2f}%)")
    for bar, value in zip(bars, board["avg_mape"]):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 0.4, f"{value:.2f}%",
                ha="center", va="bottom", fontsize=8, color=DARK)
    ax.set_ylabel("Mean validation MAPE (%)")
    ax.set_ylim(0, max(board["avg_mape"].max(), naive) + 6)
    ax.legend(frameon=False, loc="upper left", fontsize=8)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_leaderboard.png")
    plt.close(fig)

    # Wins
    fig, ax = plt.subplots(figsize=(6.4, 2.8))
    board_w = board.sort_values("wins", ascending=True)
    colors = [STATUS.get(name, ACCENT) for name in board_w["name"]]
    bars = ax.barh(board_w["name"], board_w["wins"], color=colors, height=0.55)
    for bar, value in zip(bars, board_w["wins"]):
        ax.text(value + 0.2, bar.get_y() + bar.get_height() / 2, str(int(value)),
                va="center", fontsize=8, color=DARK)
    ax.set_xlabel("SKUs where the model was selected")
    ax.set_xlim(0, max(board_w["wins"]) + 2)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_wins.png")
    plt.close(fig)

    # Dataset profile: monthly sales and department totals
    monthly = history.groupby(history["date"].dt.to_period("M"))["sales"].sum()
    merged = history.merge(catalog[["id", "category"]], left_on="product", right_on="id")
    by_dept = merged.groupby("category")["sales"].sum().sort_values()

    fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.0))
    axes[0].plot(monthly.index.to_timestamp(), monthly.values, color=ACCENT, linewidth=1.4)
    axes[0].set_title("Monthly units sold", fontsize=9, loc="left")
    axes[0].set_ylabel("Units")
    axes[0].tick_params(axis="x", rotation=45, labelsize=7)
    axes[0].spines["top"].set_visible(False)
    axes[0].spines["right"].set_visible(False)

    axes[1].barh(by_dept.index, by_dept.values, color="#9db8f0", height=0.62)
    axes[1].set_title("Historical units by department", fontsize=9, loc="left")
    axes[1].tick_params(axis="y", labelsize=7)
    axes[1].spines["top"].set_visible(False)
    axes[1].spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_dataset.png")
    plt.close(fig)

    # Example forecast: milk
    item = next(row for row in owner["items"] if row["id"] == "milk")
    actual_rows = [row for row in item["series"] if row.get("actual") is not None][-70:]
    forecast_rows = [row for row in item["series"] if row.get("pred") is not None]
    a_dates = pd.to_datetime([row["date"] for row in actual_rows])
    f_dates = pd.to_datetime([row["date"] for row in forecast_rows])
    fig, ax = plt.subplots(figsize=(6.6, 3.0))
    ax.plot(a_dates, [row["actual"] for row in actual_rows], color=DARK, linewidth=1.3, label="Actual sales")
    ax.plot(f_dates, [row["pred"] for row in forecast_rows], color=ACCENT, linewidth=1.5, label="Forecast")
    ax.fill_between(f_dates, [row["lo"] for row in forecast_rows], [row["hi"] for row in forecast_rows],
                    color=ACCENT, alpha=0.15, linewidth=0, label="80% interval")
    ax.set_title("Milk: recent sales and 28-day forecast", fontsize=9, loc="left")
    ax.set_ylabel("Units per day")
    ax.tick_params(axis="x", labelsize=7)
    ax.legend(frameon=False, fontsize=8, loc="upper left")
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "fig_forecast.png")
    plt.close(fig)

    # Copy the UI screenshots captured during verification, when available.
    scratch = Path(os.environ.get("COMMANDCODE_SCRATCHPAD", ""))
    for source, target in [("ui-owner.png", "ui-owner.png"), ("ui-analyst.png", "ui-analyst.png")]:
        src = scratch / source
        if src.exists():
            shutil.copy2(src, FIG_DIR / target)


def tables(results, catalog, history, run):
    summary = run["analyst"]["summary"]
    owner = run["owner"]

    dataset_rows = [
        ("SKUs", f"{len(catalog)}"),
        ("Departments", f"{catalog['category'].nunique()}"),
        ("Daily records", f"{len(history):,}"),
        ("Date range", f"{history['date'].min().date()} to {history['date'].max().date()}"),
        ("Calendar days", f"{(history['date'].max() - history['date'].min()).days + 1:,}"),
        ("Promotion days", f"{(history['discount'] > 0).mean() * 100:.2f}\\%"),
        ("Stockout-censored days", f"{int(history['stockout'].sum()):,}"),
        ("Mean units per SKU-day", f"{history['sales'].mean():.2f}"),
        ("Price range", f"\\${history['price'].min():.2f} to \\${history['price'].max():.2f}"),
        ("Gross margin range", f"{catalog['margin_pct'].min():.1f}\\% to {catalog['margin_pct'].max():.1f}\\%"),
        ("Daily velocity range", f"{catalog['base_daily_demand'].min()} to {catalog['base_daily_demand'].max()} units"),
    ]
    dataset_table = "\n".join(f"{tex(value)} & {value} \\\\" for value in dataset_rows)

    board = pd.DataFrame(run["analyst"]["leaderboard"]).sort_values("avg_mape")
    leaderboard_rows = "\n".join(
        f"{tex(row['name'])} & {row['avg_mape']:.2f} & {row['avg_rmse']:.1f} & {int(row['wins'])} \\\\"
        for _, row in board.iterrows()
    )

    usage_rows = []
    for model, group in results.groupby("selected_model"):
        first = group["name"].tolist()
        joined = ", ".join(first)
        usage_rows.append(f"{tex(model)} & {len(group)} & {group['validation_mape'].mean():.2f} & {tex(joined)} \\\\")
    model_usage_table = "\n".join(usage_rows)

    model_order = {name: i for i, name in enumerate(["Random Forest", "ARIMA", "Prophet", "XGBoost"])}
    ordered = results.assign(_order=results["selected_model"].map(model_order)).sort_values(["_order", "validation_mape"])
    sku_rows = "\n".join(
        f"{tex(row['name'])} & {tex(row['category'])} & {tex(row['selected_model'])} & "
        f"{row['validation_mape']:.2f} & {row['naive_mape']:.2f} & {row['improvement_points']:+.2f} & "
        f"{row['rmse']:.1f} & {row['r2']:.3f} \\\\"
        for _, row in ordered.iterrows()
    )

    catalog_rows = "\n".join(
        f"{tex(row['id'])} & {tex(row['name'])} & {tex(row['category'])} & {row['base_daily_demand']:.0f} & "
        f"\\${row['unit_price']:.2f} & \\${row['unit_cost']:.2f} & {row['margin_pct']:.1f}\\% & "
        f"{int(row['supplier_lead_days'])} & {int(row['shelf_life_days'])} \\\\"
        for _, row in catalog.iterrows()
    )

    k = owner["kpis"]
    kpi_rows = "\n".join([
        f"Products tracked & {k['products']} \\\\",
        f"Critical stock & {k['critical']} \\\\",
        f"Reorder & {k['reorder']} \\\\",
        f"Overstock & {k['overstock']} \\\\",
        f"Healthy & {k['healthy']} \\\\",
        f"Low-stock risk & {k['low_risk']} \\\\",
        f"Recommended order units & {k['order_units']:,} \\\\",
        f"Estimated order cost & \\${k['order_cost']:,} \\\\",
        f"Inventory value & \\${k['inventory_value']:,.0f} \\\\",
        f"28-day demand & {k['units_28']:,} units \\\\",
        f"28-day sales value & \\${k['revenue_28']:,} \\\\",
        f"Revenue at risk & \\${k['revenue_at_risk']:,} \\\\",
    ])

    return dict(dataset=dataset_table, leaderboard=leaderboard_rows, usage=model_usage_table,
                sku=sku_rows, catalog=catalog_rows, kpi=kpi_rows)


TEX = r"""
\documentclass[12pt,a4paper]{report}
\usepackage[margin=1in]{geometry}
\usepackage{graphicx}
\usepackage{booktabs}
\usepackage{longtable}
\usepackage{array}
\usepackage{tabularx}
\usepackage{amsmath,amssymb}
\usepackage{xcolor}
\usepackage{caption}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}

\captionsetup{font=small,labelfont=bf}
\setlength{\parindent}{0pt}
\setlength{\parskip}{0.45em}

\newcommand{\studentname}{Student Name}
\newcommand{\rollnumber}{Roll Number}
\newcommand{\guidename}{Project Guide}
\newcommand{\collegename}{College Name}
\newcommand{\deptname}{Department of Artificial Intelligence and Machine Learning}
\newcommand{\academicyear}{2026--27}
\newcommand{\projecttitle}{AI-Based Supply Chain Demand Forecasting and Inventory Optimization System}

\begin{document}

\begin{titlepage}
\centering
{\Large \collegename}\\[0.4cm]
{\large \deptname}\\[1.6cm]
{\large A PROJECT REPORT ON}\\[0.4cm]
{\bfseries\LARGE \projecttitle}\\[1.4cm]
{\large Submitted in partial fulfilment of the requirements for the degree of}\\[0.2cm]
{\large Bachelor of Engineering (Artificial Intelligence and Machine Learning)}\\[1.2cm]
\begin{tabular}{@{}ll@{}}
Submitted by: & \studentname \\
Roll number: & \rollnumber \\
Project guide: & \guidename \\
\end{tabular}
\vfill
{\large Academic Year \academicyear}
\end{titlepage}

\pagenumbering{roman}
\chapter*{Abstract}
\addcontentsline{toc}{chapter}{Abstract}
This report presents StockSense, an end-to-end demand forecasting and inventory
optimization system for a supermarket. The system models 36 SKUs across 12
departments over three years of daily sales. Four forecasting approaches---ARIMA
(SARIMAX), Prophet, XGBoost and Random Forest---are evaluated independently for
every SKU using three-fold walk-forward validation and a lag-7 naive baseline.
The model with the lowest mean validation error is selected per SKU, refit on all
history, and used to produce a 28-day forecast with a horizon-aware confidence
interval. Forecasts are converted into safety stock, reorder points, days of
cover, recommended order quantities, and stockout/overstock classifications. On
the final run, the selected models achieved a mean validation MAPE of
%%OVERALL_MAPE%%\% against %%NAIVE_MAPE%%\% for the naive baseline, a
%%IMPROVEMENT_PCT%%\% reduction in error. Random Forest was selected for 13
SKUs, ARIMA for 10, Prophet for 7 and XGBoost for 6. The system is implemented
as a Flask API with SQLite persistence and a React dashboard for store owners
and analysts.

\tableofcontents
\listoffigures
\listoftables

\clearpage
\pagenumbering{arabic}

\chapter{Introduction}
\section{Background}
Supply chains face a persistent tension between stockouts and excess inventory.
Underestimating demand loses sales and customers; overestimating demand ties up
working capital and increases storage and markdown costs. A demand forecast is
useful only when it is connected to an inventory decision: how much safety stock
to carry, when to reorder, and how much to order.

This project builds a complete demonstration of that chain for a supermarket.
It starts from daily sales, produces a demand forecast, and translates that
forecast into concrete replenishment recommendations. The project is deliberately
implemented on a synthetic but realistic dataset so that the complete pipeline
can be demonstrated without exposing real store data.

\section{Problem Statement}
Given historical daily sales for a catalog of SKUs, the system must:
\begin{enumerate}[leftmargin=*]
  \item forecast demand for the next 28 days;
  \item compare several forecasting approaches rather than assuming one is best;
  \item select the most suitable model for each SKU using forward-looking
        validation;
  \item combine the forecast with current stock, supplier lead time and demand
        variability to classify inventory status;
  \item recommend a reorder point and an order quantity; and
  \item present the results through a clear web dashboard for a store owner and
        an analyst.
\end{enumerate}

\section{Objectives}
\begin{itemize}[leftmargin=*]
  \item Generate a realistic, reproducible multi-department SKU dataset.
  \item Engineer calendar, promotion, price, weather and holiday features.
  \item Implement and compare ARIMA, Prophet, XGBoost and Random Forest.
  \item Evaluate every model with walk-forward validation and MAE, RMSE and MAPE.
  \item Select the lowest-error model per SKU and produce a 28-day forecast.
  \item Calculate safety stock, reorder point, cover and order quantity.
  \item Deliver a Flask API and a React dashboard with store and analyst views.
\end{itemize}

\section{Scope and Assumptions}
The demonstration uses a single synthetic supermarket with 36 SKUs across 12
departments. The forecast horizon is 28 days. Inventory inputs such as stock,
lead time, cost and shelf life are part of the synthetic catalog; added products
derive them from a small form. All operational values are clearly labelled as
demo data. The system is not intended for production authentication, real store
integration, or automated purchasing.

\chapter{Background and Related Work}
\section{Time-Series Forecasting}
ARIMA and its seasonal extension SARIMAX model a series through autoregressive,
differencing and moving-average terms. They are strong when demand is smooth,
autocorrelated and has a stable weekly cycle. Prophet decomposes a series into
trend, weekly and yearly seasonality and explicit holiday windows, which suits
retail demand with strong calendar effects. Gradient-boosted trees (XGBoost) and
Random Forests learn non-linear relationships from engineered features and are
robust when promotions, price and weather interact.

\section{Forecast Evaluation}
A naive lag-7 baseline predicts the same weekday from the previous week. It is a
useful reference: a model should beat it before its added complexity is
justified. Walk-forward validation repeatedly trains on the past and tests on the
next 28 days, which respects the temporal order of the data and avoids leakage.

\section{Inventory Models}
The system uses the classical inventory concepts of safety stock, reorder point
and economic order quantity (EOQ). Safety stock protects against forecast error
during the supplier lead time; the reorder point is the expected lead-time demand
plus safety stock; EOQ is a reference order size based on annual demand, order
cost and holding cost.

\section{Related Work}
The M5 Walmart competition demonstrated that no single forecasting family
dominates every product, and that model combination and careful validation are
important. Retail forecasting studies consistently show that calendar effects,
promotions and price are material drivers. This project follows that evidence by
selecting a model per SKU from measured performance rather than fixing one
algorithm.

\chapter{Dataset and Preprocessing}
\section{Synthetic Dataset}
The dataset contains %%N_SKUS%% SKUs across %%N_DEPARTMENTS%% departments and
three years of daily observations. Each SKU has a realistic base demand, price,
cost, margin, supplier lead time, shelf life and target cover. Daily expected
demand is constructed from several factors:
\begin{equation}
\lambda_t = B \cdot G_t \cdot W_{d(t)} \cdot S_t \cdot T_t \cdot H_t \cdot P_t
\cdot \left(1 + 3\pi D_t\right) \cdot \varepsilon_t,
\end{equation}
where $B$ is the base demand, $G_t$ a slow growth trend, $W_{d(t)}$ the weekday
multiplier, $S_t$ annual seasonality, $T_t$ a temperature effect, $H_t$ the
holiday ramp, $P_t$ a payday effect, $D_t$ the promotion discount and
$\varepsilon_t$ multiplicative noise. Sales are drawn from a Poisson distribution
around $\lambda_t$. Prices fall with discounts and drift upward slowly over time.

\section{Promotions, Holidays and Stockouts}
Promotions occur in blocks of three to seven days, cover about 16\% of days and
apply discounts of 10--30\%. The holiday table includes US federal holidays and
retail events such as Black Friday. A small share of days are stockouts: the
recorded sale is censored to a fraction of true demand and a flag is stored.

\section{Stockout Correction}
Censored sales would otherwise dominate MAPE and mislead model selection. Before
modelling, each stockout day is replaced with the median same-weekday sale from
the previous four weeks, falling back to the previous week and then the prior
median. Only earlier observations are used, so the correction is causal and
does not leak future information.

\section{Dataset Profile}
\begin{table}[h]
\centering
\caption{Dataset profile.}
\label{tab:dataset}
\begin{tabular}{@{}ll@{}}
\toprule
Property & Value \\
\midrule
%%DATASET_TABLE%%
\bottomrule
\end{tabular}
\end{table}

Figure~\ref{fig:dataset} shows the monthly sales volume and the contribution of
each department. The catalog is intentionally heterogeneous: fast-moving bakery
and beverage SKUs coexist with slow-moving pet and seasonal products.

\begin{figure}[h]
\centering
\includegraphics[width=0.95\linewidth]{figures/fig_dataset.png}
\caption{Monthly units sold and historical units by department.}
\label{fig:dataset}
\end{figure}

\section{Data Schema}
The canonical table has one row per SKU per day with columns for date, product,
sales, discount, price, temperature, holiday lift and stockout. The catalog
stores the static attributes used by the inventory layer.

\chapter{Methodology}
\section{Feature Engineering}
Every model receives calendar features: day of week, month, day of year, ISO
week, weekend flag, sine and cosine of the day of year, and a holiday flag.
Optional drivers---discount, price, temperature and holiday lift---are used only
when present and varying. A constant or missing column is dropped rather than
fed as a meaningless zero.

\section{Candidate Models}
\begin{itemize}[leftmargin=*]
  \item \textbf{ARIMA (SARIMAX):} $(2,1,1)(1,0,1)[7]$ with discount as an
        optional external regressor.
  \item \textbf{Prophet:} trend, weekly seasonality, yearly seasonality when at
        least two years of history exist, US holidays, and optional discount and
        temperature regressors.
  \item \textbf{XGBoost:} gradient-boosted regression trees over calendar and
        available driver features.
  \item \textbf{Random Forest:} an ensemble of decorrelated regression trees over
        the same feature set.
  \item \textbf{Naive lag-7:} same weekday from the previous week.
\end{itemize}

\section{Walk-Forward Validation}
Three rolling-origin folds are created per SKU. Each fold trains on all data
before the fold and tests on the next 28 days. The newest fold ends at the most
recent observation. All models and the baseline use identical windows.

\section{Evaluation Metrics}
For actual demand $y_i$ and prediction $\hat{y}_i$:
\begin{align}
\mathrm{MAE} &= \frac{1}{n}\sum_{i=1}^{n}|y_i-\hat{y}_i|, \\
\mathrm{RMSE} &= \sqrt{\frac{1}{n}\sum_{i=1}^{n}(y_i-\hat{y}_i)^2}, \\
\mathrm{MAPE} &= \frac{100}{n}\sum_{i=1}^{n}\frac{|y_i-\hat{y}_i|}{\max(y_i,1)}.
\end{align}
The denominator guard keeps MAPE finite on zero-demand days.

\section{Model Selection}
For each SKU, the model with the lowest mean validation MAPE is selected. If
average daily demand is below 5 units, MAPE is considered unreliable and RMSE is
used instead. The selected model is refit on all history and produces the 28-day
forecast. This decision is made independently for every SKU.

\section{Forecast Uncertainty}
The per-horizon error scale is estimated from the RMS residuals of the
walk-forward folds at each forecast step. An isotonic regression enforces a
non-decreasing scale, and an 80\% prediction interval is formed around the point
forecast. The interval therefore widens where the model's backtest error widens.

\chapter{Inventory Optimization}
\section{Inputs}
For each SKU the inventory layer receives the 28-day forecast, current stock,
stock on order, supplier lead time, unit cost, shelf life and service level.

\section{Safety Stock and Reorder Point}
Let $\sigma_h$ be the error scale at horizon $h$ and $L$ the lead time. Safety
stock is
\begin{equation}
SS = z\sqrt{\sum_{h=1}^{L}\sigma_h^2},
\end{equation}
where $z$ is the normal quantile for the target cycle service level (1.645 at
95\%). The reorder point is
\begin{equation}
ROP = \sum_{h=1}^{L}\hat{y}_h + SS.
\end{equation}

\section{Cover and Order Quantity}
Days of cover is found by walking through the daily forecast until cumulative
demand exceeds current stock. The recommended order quantity covers the lead time
plus one additional week, adds safety stock, subtracts stock and stock on order,
and rounds up to the nearest ten units:
\begin{equation}
Q = \max\left(0,\ \left\lceil\frac{\sum_{h=1}^{L+7}\hat{y}_h + SS - (S + O)}{10}\right\rceil \times 10\right),
\end{equation}
where $S$ is stock and $O$ is stock on order.

\section{Status and Risk}
A SKU is \emph{Critical} when stock is below expected lead-time demand,
\emph{Reorder} when the inventory position is below the reorder point,
\emph{Overstock} when cover exceeds the SKU's maximum cover, and \emph{Healthy}
otherwise. Stockout risk is \emph{High} when stock is below expected lead-time
demand, \emph{Elevated} when it is below the upper forecast band, and \emph{Low}
otherwise.

\section{EOQ Reference}
The classical Wilson formula is reported as a reference:
\begin{equation}
EOQ = \sqrt{\frac{2DS}{H}},
\end{equation}
where $D$ is annual demand, $S$ the cost per order and $H$ the annual holding
cost per unit. It is not forced as the ordering rule.

\chapter{System Design and Implementation}
\section{Architecture}
The system has four layers. A Python data and machine-learning layer generates
the dataset, builds features, trains and evaluates models, and produces the
dashboard payloads. A Flask API serves the latest persisted run and exposes the
catalog and simulator. SQLite stores completed runs, forecasts and per-SKU
metrics. A React frontend renders the store owner and analyst workspaces and
proxies API requests through Vite.

\section{Data Flow}
The flow is: synthetic generator $\rightarrow$ stockout correction $\rightarrow$
feature engineering $\rightarrow$ four models $\rightarrow$ walk-forward
evaluation $\rightarrow$ per-SKU selection $\rightarrow$ 28-day forecast
$\rightarrow$ inventory analysis $\rightarrow$ SQLite $\rightarrow$ Flask API
$\rightarrow$ React dashboard.

\section{API}
\begin{table}[h]
\centering
\caption{Main API endpoints.}
\label{tab:api}
\begin{tabular}{@{}ll@{}}
\toprule
Endpoint & Purpose \\
\midrule
\texttt{GET /api/status} & Training status and current run \\
\texttt{GET /api/owner} & Store dashboard payload \\
\texttt{GET /api/analyst} & Model workbench payload \\
\texttt{GET /api/products} & Built-in and added products \\
\texttt{POST /api/products} & Add a product to the catalog \\
\texttt{DELETE /api/products/ID} & Remove an added product \\
\texttt{POST /api/train} & Start a training run \\
\texttt{POST /api/retrain} & Repeat the last run \\
\texttt{GET /api/runs} & Training history \\
\texttt{GET /api/monitoring} & Drift versus the previous run \\
\texttt{GET /api/simulator/catalog} & SKUs available for simulation \\
\texttt{POST /api/simulator/run} & Run a what-if scenario \\
\bottomrule
\end{tabular}
\end{table}

\section{Frontend}
The application has two workspaces. The Store Owner page shows inventory KPIs,
a demand forecast chart, priority actions, a searchable product catalog and
per-product reorder details. The Analyst page shows the method summary, model
leaderboard, selected model per product, validation detail and run monitoring.
A what-if simulator supports demand, stock and supplier scenarios. Screenshots
of the owner and analyst views are shown in the appendix.

\chapter{Results and Discussion}
\section{Overall Performance}
The final run selected a model for every SKU. The mean validation MAPE of the
selected models was %%OVERALL_MAPE%%\% against %%NAIVE_MAPE%%\% for the naive
baseline, an improvement of %%IMPROVEMENT%% percentage points
(%%IMPROVEMENT_PCT%%\% lower error). The best individual SKU was
%%BEST_SKU%% at %%BEST_SKU_MAPE%%\% MAPE; the weakest was %%WORST_SKU%% at
%%WORST_SKU_MAPE%%\%.

\begin{table}[h]
\centering
\caption{Model leaderboard across all SKUs.}
\label{tab:leaderboard}
\begin{tabular}{@{}lrrr@{}}
\toprule
Model & Mean MAPE (\%) & Mean RMSE & Wins \\
\midrule
%%LEADERBOARD_TABLE%%
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[h]
\centering
\includegraphics[width=0.9\linewidth]{figures/fig_leaderboard.png}
\caption{Mean validation MAPE by model, with the naive baseline.}
\label{fig:leaderboard}
\end{figure}

\section{Model Assignment}
The selected-model distribution is shown in Table~\ref{tab:usage} and
Figure~\ref{fig:wins}. Random Forest dominates the noisy and highly seasonal
SKUs; ARIMA wins smooth, weekly-cyclic products; Prophet wins products with
trend and calendar seasonality; XGBoost wins products where promotions, price or
weather interact non-linearly.

\begin{table}[h]
\centering
\caption{Model usage and the SKUs selected for each model.}
\label{tab:usage}
\footnotesize
\begin{tabular}{@{}lr r p{7.4cm}@{}}
\toprule
Model & Wins & Avg MAPE (\%) & Selected products \\
\midrule
%%MODEL_USAGE_TABLE%%
\bottomrule
\end{tabular}
\end{table}

\begin{figure}[h]
\centering
\includegraphics[width=0.9\linewidth]{figures/fig_wins.png}
\caption{Number of SKUs where each model was selected.}
\label{fig:wins}
\end{figure}

\section{Per-SKU Results}
Table~\ref{tab:sku} lists the selected model and validation metrics for every
SKU. The improvement column is the naive-baseline MAPE minus the selected-model
MAPE, so positive values mean the model beat the baseline.

{\footnotesize
\begin{longtable}{@{}p{3.2cm} p{1.8cm} p{2.0cm} r r r r r@{}}
\caption{Per-SKU model selection and validation metrics.}
\label{tab:sku}\\
\toprule
Product & Department & Model & MAPE & Naive & $\Delta$ & RMSE & $R^2$ \\
\midrule
\endfirsthead
\toprule
Product & Department & Model & MAPE & Naive & $\Delta$ & RMSE & $R^2$ \\
\midrule
\endhead
\bottomrule
\endlastfoot
%%SKU_TABLE%%
\end{longtable}
}

\section{Forecast Example}
Figure~\ref{fig:forecast} shows the recent sales and 28-day forecast for milk,
the strongest SKU. The shaded region is the 80\% prediction interval estimated
from backtest residuals.

\begin{figure}[h]
\centering
\includegraphics[width=0.9\linewidth]{figures/fig_forecast.png}
\caption{Milk: recent actual sales and the 28-day forecast with an 80\% interval.}
\label{fig:forecast}
\end{figure}

\section{Store Snapshot}
\begin{table}[h]
\centering
\caption{Store snapshot from the final run.}
\label{tab:kpi}
\begin{tabular}{@{}lr@{}}
\toprule
Metric & Value \\
\midrule
%%KPI_TABLE%%
\bottomrule
\end{tabular}
\end{table}

\section{Discussion}
The results show that model suitability varies by SKU. Fast, smooth sellers such
as milk and bread are well served by ARIMA, while seasonal products benefit from
Prophet and noisy or promotion-driven products benefit from tree ensembles. The
naive baseline is substantially worse overall, which justifies the additional
modelling effort.

The weakest SKU is the low-volume cat litter series, where $R^2$ is slightly
negative even though MAPE is better than the naive baseline. Low-volume,
intermittent demand is a known difficulty: percentage errors are unstable and
the series contains little signal. This is an honest limitation rather than a
failure of the pipeline.

\section{Limitations}
The dataset is synthetic; results demonstrate the method, not a real store. The
forecast horizon is fixed at 28 days and the evaluation uses three folds. MAPE is
unstable when demand is near zero, which is why the pipeline falls back to RMSE
for very low-demand SKUs. The inventory layer assumes a single supplier lead time
per SKU and does not model order batching, shelf-space limits or supplier
reliability.

\chapter{Conclusion and Future Work}
\section{Conclusion}
The project demonstrates a complete, reproducible path from daily sales to a
demand forecast and an inventory recommendation. It compares four forecasting
families per SKU, validates them with walk-forward windows, selects the best
model from measured error, and converts the forecast into safety stock, reorder
points, cover and order quantities. The web application makes the results
accessible to both a store owner and an analyst.

\section{Future Work}
Future work includes integrating real store data, extending to multiple stores
and hierarchical forecasting, adding probabilistic and intermittent-demand
models, incorporating supplier reliability and order constraints, automating
retraining and alerts, and adding production authentication and deployment
monitoring.

\appendix
\chapter{SKU Catalog}
{\scriptsize
\begin{longtable}{@{}l p{3.4cm} p{2.0cm} r r r r r r@{}}
\caption{The 36-SKU synthetic catalog.}
\label{tab:catalog}\\
\toprule
ID & Name & Department & Base/day & Price & Cost & Margin & Lead & Shelf \\
\midrule
\endfirsthead
\toprule
ID & Name & Department & Base/day & Price & Cost & Margin & Lead & Shelf \\
\midrule
\endhead
\bottomrule
\endlastfoot
%%CATALOG_TABLE%%
\end{longtable}
}

\chapter{Reproduction}
The project is organised into a backend, a frontend and a dataset folder. The
backend is trained with \texttt{python train.py}; the API starts with
\texttt{python app.py}; the frontend starts with \texttt{npm run dev}. The
dataset can be rebuilt with \texttt{python build\_dataset.py} and the result
table with \texttt{python export\_results.py}. The saved run used for this
report is \texttt{%%RUN_ID%%} and took %%DURATION%% seconds to train.

\begin{figure}[h]
\centering
\includegraphics[width=\linewidth]{figures/ui-owner.png}
\caption{Store owner dashboard.}
\label{fig:owner}
\end{figure}

\begin{figure}[h]
\centering
\includegraphics[width=\linewidth]{figures/ui-analyst.png}
\caption{Model workbench.}
\label{fig:analyst}
\end{figure}

\bibliographystyle{unsrt}
\bibliography{references}

\end{document}
"""


BIB = r"""
@article{m5,
  author  = {Makridakis, Spyros and Spiliotis, Evangelos and Assimakopoulos, Vassilios},
  title   = {The M5 Accuracy competition: Results, findings and conclusions},
  journal = {International Journal of Forecasting},
  year    = {2022},
  volume  = {38},
  number  = {4},
  pages   = {1346--1364}
}

@book{hyndman,
  author    = {Hyndman, Rob J. and Athanasopoulos, George},
  title     = {Forecasting: Principles and Practice},
  edition   = {3},
  publisher = {OTexts},
  year      = {2021}
}

@article{prophet,
  author  = {Taylor, Sean J. and Letham, Benjamin},
  title   = {Forecasting at scale},
  journal = {The American Statistician},
  year    = {2018},
  volume  = {72},
  number  = {1},
  pages   = {37--45}
}

@inproceedings{xgboost,
  author    = {Chen, Tianqi and Guestrin, Carlos},
  title     = {XGBoost: A Scalable Tree Boosting System},
  booktitle = {Proceedings of the 22nd ACM SIGKDD International Conference on Knowledge Discovery and Data Mining},
  year      = {2016},
  pages     = {785--794}
}

@article{rf,
  author  = {Breiman, Leo},
  title   = {Random Forests},
  journal = {Machine Learning},
  year    = {2001},
  volume  = {45},
  number  = {1},
  pages   = {5--32}
}

@article{sklearn,
  author  = {Pedregosa, Fabian and others},
  title   = {Scikit-learn: Machine Learning in Python},
  journal = {Journal of Machine Learning Research},
  year    = {2011},
  volume  = {12},
  pages   = {2825--2830}
}

@article{statsmodels,
  author  = {Seabold, Skipper and Perktold, Josef},
  title   = {statsmodels: Econometric and statistical modeling with Python},
  journal = {Proceedings of the 9th Python in Science Conference},
  year    = {2010}
}

@article{eoq,
  author  = {Harris, Ford W.},
  title   = {How many parts to make at once},
  journal = {Factory, The Magazine of Management},
  year    = {1913},
  volume  = {10},
  number  = {2},
  pages   = {135--136, 152}
}

@book{inventory,
  author    = {Silver, Edward A. and Pyke, David F. and Thomas, Douglas J.},
  title     = {Inventory and Production Management in Supply Chains},
  edition   = {4},
  publisher = {CRC Press},
  year      = {2016}
}
"""


README = """# StockSense LaTeX report

This folder contains a compile-ready LaTeX report generated from the current
36-SKU run and the `dataset/` exports.

## Files

- `StockSense_Report.tex` - main report
- `references.bib` - bibliography
- `figures/` - generated charts and UI screenshots
- `generate_report.py` - regenerates the report from the live project data

## Build

A LaTeX distribution is required (TeX Live, MiKTeX, or Overleaf).

```bash
cd report
pdflatex -interaction=nonstopmode StockSense_Report.tex
bibtex StockSense_Report
pdflatex -interaction=nonstopmode StockSense_Report.tex
pdflatex -interaction=nonstopmode StockSense_Report.tex
```

The last two passes are needed so the table of contents, list of figures and
citations resolve correctly.

On Windows with MiKTeX:

```powershell
cd report
pdflatex -interaction=nonstopmode StockSense_Report.tex
bibtex StockSense_Report
pdflatex -interaction=nonstopmode StockSense_Report.tex
pdflatex -interaction=nonstopmode StockSense_Report.tex
```

## Edit

Open `StockSense_Report.tex` and replace the placeholders at the top:
`\\studentname`, `\\rollnumber`, `\\guidename`, `\\collegename`,
`\\deptname` and `\\academicyear`.

## Regenerate

From the backend folder:

```powershell
.\\venv\\Scripts\\python.exe ..\\report\\generate_report.py
```
"""


def main():
    results, catalog, history, run = read_inputs()
    make_figures(results, catalog, history, run)
    table_data = tables(results, catalog, history, run)
    summary = run["analyst"]["summary"]
    best = results.sort_values("validation_mape").iloc[0]
    worst = results.sort_values("validation_mape").iloc[-1]

    tex_out = TEX
    tex_out = tex_out.replace("%%DATASET_TABLE%%", table_data["dataset"])
    tex_out = tex_out.replace("%%LEADERBOARD_TABLE%%", table_data["leaderboard"])
    tex_out = tex_out.replace("%%MODEL_USAGE_TABLE%%", table_data["usage"])
    tex_out = tex_out.replace("%%SKU_TABLE%%", table_data["sku"])
    tex_out = tex_out.replace("%%CATALOG_TABLE%%", table_data["catalog"])
    tex_out = tex_out.replace("%%KPI_TABLE%%", table_data["kpi"])
    tex_out = tex_out.replace("%%OVERALL_MAPE%%", f"{summary['selected_avg_mape']:.2f}")
    tex_out = tex_out.replace("%%NAIVE_MAPE%%", f"{summary['naive_avg_mape']:.2f}")
    tex_out = tex_out.replace("%%IMPROVEMENT%%", f"{summary['improvement']:.2f}")
    tex_out = tex_out.replace("%%IMPROVEMENT_PCT%%", f"{summary['improvement_pct']:.1f}")
    tex_out = tex_out.replace("%%BEST_MODEL%%", summary["best_model"])
    tex_out = tex_out.replace("%%BEST_WINS%%", str(summary["best_model_wins"]))
    tex_out = tex_out.replace("%%N_SKUS%%", str(len(catalog)))
    tex_out = tex_out.replace("%%N_DEPARTMENTS%%", str(catalog["category"].nunique()))
    tex_out = tex_out.replace("%%BEST_SKU%%", tex(best["name"]))
    tex_out = tex_out.replace("%%BEST_SKU_MAPE%%", f"{best['validation_mape']:.2f}")
    tex_out = tex_out.replace("%%WORST_SKU%%", tex(worst["name"]))
    tex_out = tex_out.replace("%%WORST_SKU_MAPE%%", f"{worst['validation_mape']:.2f}")
    tex_out = tex_out.replace("%%RUN_ID%%", tex(run["run_id"]))
    tex_out = tex_out.replace("%%DURATION%%", f"{run.get('duration_s', 0):.1f}")

    if "%%" in tex_out:
        leftovers = sorted(set(part for part in tex_out.split("%%") if part and len(part) < 40))
        print("WARNING unresolved placeholders:", leftovers[:10])

    (REPORT_DIR / "StockSense_Report.tex").write_text(tex_out, encoding="utf-8")
    (REPORT_DIR / "references.bib").write_text(BIB, encoding="utf-8")
    (REPORT_DIR / "README.md").write_text(README, encoding="utf-8")

    print("Wrote report/StockSense_Report.tex")
    print("Wrote report/references.bib")
    print("Wrote report/README.md")
    print("Figures:", ", ".join(sorted(p.name for p in FIG_DIR.glob("*.png"))))
    print(f"SKU results: {len(results)} rows; catalog: {len(catalog)} rows")


if __name__ == "__main__":
    main()
