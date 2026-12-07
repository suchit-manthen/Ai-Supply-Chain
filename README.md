# StockSense — AI Supply Chain Demand Forecasting & Inventory Optimization

StockSense is a full-stack machine learning application (BE AIML) that turns daily supermarket sales into a **28-day demand forecast** and translates that forecast into actionable inventory recommendations (**safety stock**, **reorder point**, and **order quantity / EOQ**). For every product, it evaluates four forecasting models using rolling-origin (walk-forward) validation and automatically selects the best-performing model.

> **Demo data notice:** Every number in this project comes from an **ultra-realistic synthetic supermarket dataset** — 36 SKUs across 12 departments with three years of daily sales, prices, margins, promotions, holidays, weather, payday effects, growth, and occasional stockouts. It is not real store data, and the UI labels it as a demo dataset throughout.

---

## Table of Contents

- [What It Does](#what-it-does)
- [Prerequisites](#prerequisites)
- [Quick Start (Run Locally)](#quick-start-run-locally)
  - [1. Clone the Repository](#1-clone-the-repository)
  - [2. Set Up & Run the Backend](#2-set-up--run-the-backend)
  - [3. Train the Models (First-Time Setup)](#3-train-the-models-first-time-setup)
  - [4. Set Up & Run the Frontend](#4-set-up--run-the-frontend)
- [Demo Sign-In Credentials](#demo-sign-in-credentials)
- [Workspaces & Features](#workspaces--features)
- [Dataset & Exporting Results](#dataset--exporting-results)
- [API Endpoints](#api-endpoints)
- [Running Tests](#running-tests)
- [Project Structure](#project-structure)
- [Tech Stack](#tech-stack)
- [Troubleshooting](#troubleshooting)
- [Notes & Assumptions](#notes--assumptions)

---

## What It Does

1. **Synthetic Retail Data Generation:** Generates 3 years of daily sales (39,420 rows) across 36 SKUs in 12 departments, complete with weekday cycles, annual seasonality, temperature sensitivity, promotions, US holiday ramp-ups, payday bumps, and ~400 stockout days.
2. **Causal Stockout Repair:** Repairs empty-shelf (stockout) days using the previous four weeks of same-weekday sales (causal, no look-ahead) so censored demand does not distort training or error metrics.
3. **Feature Engineering:** Builds calendar, promotion, price, weather, and holiday features.
4. **Walk-Forward Model Evaluation:** Evaluates **ARIMA (SARIMAX), Prophet, XGBoost, and Random Forest** per product against a seasonal naive baseline using 3-fold rolling-origin validation.
5. **Automatic Model Selection:** Picks the lowest-error model per SKU (MAPE primary, RMSE fallback for near-zero demand) — never hard-coded.
6. **28-Day Forecast & Confidence Bands:** Generates a 28-day forecast with an 80% prediction interval derived from walk-forward backtest residuals.
7. **Inventory Optimization:** Computes safety stock (95% service level), reorder points, EOQ reference, days of cover, and stock status (`Reorder`, `Low Stock`, `Overstock`, `Healthy`).
8. **Role-Based Dashboards & Scenario Lab:** Presents insights through a **Store Owner** dashboard, an **ML Analyst** workbench, and an interactive **Scenario Lab**.

---

## Prerequisites

Make sure the following tools are installed on your machine before running the project:

| Tool | Minimum Version | Purpose |
|---|---|---|
| **Git** | Any recent version | Cloning the repository |
| **Python** | `3.9+` (tested on `3.14`) | Flask backend, ML pipeline, and tests |
| **pip** | Bundled with Python | Installing Python dependencies |
| **Node.js** | `18+` (tested on `22`) | Running the React + Vite frontend |
| **npm** | Bundled with Node.js | Installing frontend dependencies |

**Optional (only if compiling the academic report):**
- A LaTeX distribution (**TeX Live** or **MiKTeX**) to compile `report/StockSense_Report.tex` into a PDF.

---

## Quick Start (Run Locally)

You will need **two terminals** — one for the Python/Flask backend and one for the React/Vite frontend.

### 1. Clone the Repository

```bash
git clone https://github.com/suchit-manthen/Ai-Supply-Chain.git
cd Ai-Supply-Chain
```

### 2. Set Up & Run the Backend

Navigate to the `backend` folder, create a virtual environment, and install the Python dependencies:

**Windows (PowerShell):**
```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

**Windows (Command Prompt / CMD):**
```cmd
cd backend
python -m venv venv
venv\Scripts\activate.bat
pip install -r requirements.txt
```

**macOS / Linux:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 3. Train the Models (First-Time Setup)

> **Important:** The local SQLite database (`backend/data/stocksense.db`) is gitignored, so a fresh clone starts with no saved training run.

You can run the initial training in **either** of two ways (takes ~1–2 minutes as 4 models are evaluated across 36 SKUs):

- **Option A — Train from the CLI (recommended for first run):**
  ```bash
  # Inside backend/ with your virtual environment activated
  python train.py
  ```
  Optional CLI flags:
  ```bash
  python train.py --seed 42 --service-level 0.95
  python train.py --source path/to/observed_sales.csv
  ```

- **Option B — Train from the UI:**
  Start the backend and frontend first (below), open the app in your browser, and click **Train models**.

Once trained, start the Flask API server:

```bash
python app.py
```

The backend API will be running at **`http://localhost:5000`**.

### 4. Set Up & Run the Frontend

Open a **second terminal** at the repository root:

```bash
cd frontend
npm install
npm run dev
```

The frontend dev server will start at **`http://localhost:5173`** and automatically proxy `/api` requests to `http://localhost:5000`.

To build a production bundle instead:

```bash
cd frontend
npm run build
npm run preview
```

---

## Demo Sign-In Credentials

Opening `http://localhost:5173` presents a demo sign-in gate. Selecting a role prefills the credentials automatically:

| Workspace | Email | Password |
|---|---|---|
| **Store Owner** | `owner@stocksense.demo` | `owner123` |
| **ML Analyst** | `analyst@stocksense.demo` | `analyst123` |

> This is a client-side demo gate for role switching, not production authentication.

---

## Workspaces & Features

### Store Owner (`Maya Chen — Greenway Market`)
- **Catalog Management:** Add custom products (history is synthetically generated from the values you enter) or remove added products.
- **6 Executive KPIs:** Total products, reorders needed, low-stock risk, overstock items, inventory value, and next 28 days of forecasted demand.
- **Demand Outlook Chart:** Historical sales, 28-day forecast, and 80% confidence band.
- **Searchable Product Catalog:** Stock on hand, days of cover left, stock status, and recommended order quantity.
- **Product Deep Dive:** Reorder recommendation, supply metrics, typical weekly pattern, editable planning assumptions, and plain-language forecast explanation.

### ML Analyst (`Alex Rivera — Forecasting`)
- **6-Step Method Strip:** Explains how data preparation, validation, selection, and intervals work.
- **Model Leaderboard:** Compares ARIMA, Prophet, XGBoost, and Random Forest by MAPE, RMSE, win count, and strengths.
- **Per-SKU Model Selection:** Shows the winning model per product and improvement over the seasonal naive baseline.
- **Per-SKU Deep Dive:** Reason the model won, metric cards, all-model comparison, validation fold scores, backtest chart, forecast band, and diagnostics.
- **Runs & Monitoring:** Training run history and validation-drift checks across runs.

### Scenario Lab
- Stress-test any SKU from the saved 28-day forecast against **demand multipliers**, **one-day demand spikes**, **supplier lead-time delays**, and **initial stock changes**, comparing baseline vs. scenario costs and stockouts.

---

## Dataset & Exporting Results

`dataset/` contains pre-exported CSV snapshots of the 36-SKU synthetic dataset and the latest model-selection leaderboard:

| File | Contents |
|---|---|
| `dataset/sku_history.csv` | 39,420 raw daily rows (`date, product, sales, discount, price, temp, holiday_lift, stockout`) |
| `dataset/sku_history_corrected.csv` | Same rows after causal stockout correction (what the models train on) |
| `dataset/sku_catalog.csv` | 36 SKUs with category, price, cost, margin, lead time, shelf life, and cover targets |
| `dataset/model_selection.csv` | Latest Analyst results: selected model, validation MAPE, naive MAPE, improvement, RMSE/MAE/R², and selection reason |

To regenerate these CSVs after training:

```bash
cd backend
python build_dataset.py      # regenerates sku_history.csv, sku_history_corrected.csv, sku_catalog.csv
python export_results.py     # regenerates dataset/model_selection.csv from the latest SQLite run
```

The 36 SKUs span 12 departments (3 SKUs each): **Dairy, Bakery, Produce, Meat & Seafood, Frozen, Beverages, Snacks, Staples, Household, Personal Care, Pet, and Seasonal**.

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/status` | Training state (`untrained`, `training`, `ready`, `error`), progress, and latest run metadata |
| `GET` | `/api/owner` | Store Owner dashboard payload |
| `GET` | `/api/analyst` | ML Analyst workbench payload |
| `GET` | `/api/products` | List built-in + owner-added catalog products |
| `POST` | `/api/products` | Add a custom product to `backend/data/catalog.json` |
| `DELETE` | `/api/products/<product_id>` | Remove an owner-added product |
| `POST` | `/api/train` | Trigger a background training run on the synthetic dataset |
| `POST` | `/api/retrain` | Re-run training with the previous run's configuration |
| `GET` | `/api/simulator/catalog` | List SKUs available in the saved forecast for simulation |
| `POST` | `/api/simulator/run` | Run a what-if inventory simulation for a selected SKU |
| `GET` | `/api/runs` | List historical training runs from SQLite |
| `GET` | `/api/runs/<run_id>` | Get detailed per-SKU results for a specific run |
| `GET` | `/api/monitoring` | Validation error vs. naive baseline and drift vs. previous run |

---

## Running Tests

Install dev dependencies (`pytest>=8`) and run the test suite from `backend/`:

```bash
cd backend
pip install -r requirements-dev.txt
```

**Windows:**
```powershell
.\venv\Scripts\python.exe -m pytest -q
```

**macOS / Linux:**
```bash
python -m pytest -q
```

The test suite covers the synthetic data generator, CSV/synthetic loaders, feature engineering, model selection, inventory math, simulator, Flask API endpoints, monitoring, catalog management, and the end-to-end training pipeline.

---

## Project Structure

```text
ai-supply-chain-forecasting/
├── backend/
│   ├── app.py                # Flask API (dashboards, catalog, simulator, runs)
│   ├── config.py             # Central configuration (horizon, folds, service level, drift thresholds)
│   ├── pipeline.py           # Training pipeline: data -> models -> selection -> views -> SQLite
│   ├── train.py              # CLI entrypoint for running the training pipeline
│   ├── data.py               # 36-SKU synthetic supermarket data generator
│   ├── datasource.py         # Data loaders & causal stockout correction
│   ├── build_dataset.py      # Exports raw/corrected history and catalog CSVs to dataset/
│   ├── export_results.py     # Exports latest model-selection results to dataset/model_selection.csv
│   ├── catalog.py            # Built-in + owner-added product catalog (backend/data/catalog.json)
│   ├── models.py             # ARIMA / Prophet / XGBoost / Random Forest + metrics
│   ├── selection.py          # Walk-forward evaluation and per-product model selection
│   ├── validation.py         # Rolling-origin fold splits
│   ├── inventory.py          # Safety stock, reorder point, EOQ, status classification
│   ├── views.py              # Store Owner and ML Analyst payload builders
│   ├── simulator.py          # What-if inventory simulation engine
│   ├── db.py                 # SQLite run persistence (backend/data/stocksense.db)
│   ├── monitoring.py         # Validation drift checks between runs
│   ├── requirements.txt      # Core Python dependencies
│   ├── requirements-dev.txt  # Test dependencies (pytest)
│   └── tests/                # Pytest suite
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js        # Dev server (port 5173) & /api proxy to port 5000
│   └── src/
│       ├── App.jsx           # App shell, role routing, status polling
│       ├── Owner.jsx         # Store Owner dashboard
│       ├── Analyst.jsx       # ML Analyst workbench
│       ├── Simulator.jsx     # Scenario Lab
│       ├── Login.jsx         # Demo sign-in screen
│       ├── ui.jsx            # Shared icons and formatting helpers
│       └── styles.css        # Custom CSS design system
├── dataset/                  # Exported CSV snapshots (history, corrected, catalog, model_selection)
├── presentation/             # Slide deck generation scripts, charts, and PPTX
├── report/                   # LaTeX project report, bibliography, and figure generators
├── Research_Paper/           # IEEE review paper assets and generation scripts
├── PROJECT_SPEC.md
├── IMPLEMENTATION_PLAN.md
└── README.md
```

---

## Tech Stack

- **Frontend:** React 18, Vite 5, Recharts, custom CSS design system
- **Backend:** Python, Flask, Flask-CORS, SQLite
- **Machine Learning:** pandas, NumPy, scikit-learn, XGBoost, statsmodels (SARIMAX), Prophet
- **Testing:** pytest

---

## Troubleshooting

- **PowerShell blocks `Activate.ps1` on Windows:**
  If you see an execution policy error when activating the venv, either run:
  ```powershell
  Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
  ```
  or invoke Python directly without activating:
  ```powershell
  .\venv\Scripts\python.exe train.py
  .\venv\Scripts\python.exe app.py
  ```
- **Frontend loads but shows connection/API errors:**
  Ensure the Flask backend is running on port `5000` (`python app.py`) before using the Vite dev server on port `5173`.
- **Dashboard says "untrained" or Simulator returns `409`:**
  Run `python train.py` in `backend/` or click **Train models** in the UI to populate `backend/data/stocksense.db`.
- **`prophet` installation fails on Windows/macOS:**
  Upgrade `pip` first (`python -m pip install --upgrade pip`) so prebuilt wheels are resolved cleanly.

---

## Notes & Assumptions

- All operational values for the demo (stock, lead time, cost, shelf life) are part of the synthetic catalog; owner-added products derive their initial series and attributes from the form inputs.
- **MAPE** is used for model selection, with **RMSE** as a fallback when mean daily demand is below `5.0` units/day.
- Prediction intervals (80% coverage) are derived from walk-forward backtest residuals so uncertainty widens with the forecast horizon.
- Safety stock targets a **95% cycle service level** (`Z = 1.645`), and EOQ defaults to `$50` ordering cost and `20%` annual holding rate (configurable in `backend/config.py` and adjustable per simulation in the Scenario Lab).
- The Scenario Lab uses the saved 28-day forecast and clearly labels every output as a simulation.
