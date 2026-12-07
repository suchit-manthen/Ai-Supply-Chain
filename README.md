# StockSense — AI Supply Chain Demand Forecasting & Inventory Optimization

A college-level (BE AIML) demo that turns daily supermarket sales into a 28-day
demand forecast, then uses that forecast to recommend reorder points and order
quantities. It compares four forecasting models per product and shows which one
actually performs best.

> **Demo data:** every number in this project comes from an **ultra-realistic
> synthetic supermarket dataset** — 36 SKUs across 12 departments with three
> years of daily sales, prices, margins, promotions, holidays, weather, payday
> effects, growth and occasional stockouts. It is not real store data. The UI
> labels it as a demo dataset throughout.

## Dataset

`backend/build_dataset.py` exports a portable snapshot of the dataset:

| File | Contents |
|---|---|
| `dataset/sku_history.csv` | 39,420 raw daily rows: `date, product, sales, discount, price, temp, holiday_lift, stockout` |
| `dataset/sku_history_corrected.csv` | Same rows after causal stockout correction (what the models train on) |
| `dataset/sku_catalog.csv` | 36 SKUs with category, price, cost, margin, lead time, shelf life and cover targets |
| `dataset/model_selection.csv` | Latest Analyst results: selected model, validation MAPE, naive MAPE, improvement, RMSE/MAE/R², reason |

Export both after training with:

```bash
cd backend
python build_dataset.py      # dataset files
python export_results.py     # dataset/model_selection.csv from the latest run
```

The 36 SKUs span 12 departments (3 each): Dairy, Bakery, Produce, Meat & Seafood,
Frozen, Beverages, Snacks, Staples, Household, Personal Care, Pet and Seasonal.
Daily demand includes category-specific weekday cycles, annual seasonality,
temperature sensitivity, 10–30% promotions (~16% of days), US holiday ramp-ups,
payday bumps, gradual growth and Poisson noise. Roughly 400 stockout days censor
recorded sales so the series behave like real retail data. Before modelling,
censored days are repaired from the previous four weeks of same-weekday sales
(causal, no look-ahead), so a few empty-shelf days cannot distort training or
MAPE.

Regenerate the files with:

```bash
cd backend
python build_dataset.py
```

## What it does

1. Generates three years of daily sales for the 36-SKU supermarket catalog.
2. Engineers calendar, promotion, price, weather and holiday features.
3. Evaluates **ARIMA, Prophet, XGBoost and Random Forest** per product with
   walk-forward (rolling-origin) validation.
4. Selects the lowest-error model for each product — never hard-coded.
5. Produces a 28-day forecast with a confidence range.
6. Combines the forecast with stock, lead time and demand variability to compute
   safety stock, reorder point and a recommended order quantity.
7. Presents everything through two role-based workspaces.

## Two workspaces

**Store Owner** — a familiar retail dashboard:
- Add products to the catalog (history is generated from the values you enter).
- Six KPIs: products, reorders, low-stock risk, overstock, inventory value and
  the next 28 days of demand.
- Demand outlook chart with history, forecast and confidence band.
- Searchable/filterable product catalog with stock, days left, status and order.
- Per-product detail: reorder recommendation, supply metrics, typical week,
  editable planning assumptions, and a plain-language forecast explanation.

**ML Analyst** — an explainable model workbench:
- “How the forecast is built” six-step method strip.
- Model leaderboard (MAPE, RMSE, wins, when each model tends to win).
- Selected model per product with improvement vs the naive baseline.
- Per-product deep dive: why the model won, metric cards, all-model comparison,
  validation folds, backtest chart, forecast band and model diagnostics.
- Runs & monitoring: run history and validation-drift checks.

**Scenario lab** — stress-test a saved forecast with demand spikes, supplier
delays and stock changes.

## Demo sign-in

The frontend opens on a sign-in page with two demo workspaces. Credentials are
prefilled when a role is selected:

| Workspace | Email | Password |
|---|---|---|
| Store Owner | `owner@stocksense.demo` | `owner123` |
| ML Analyst | `analyst@stocksense.demo` | `analyst123` |

This is a client-side demo gate, not production authentication.

## Tech stack

- **Frontend:** React 18 + Vite 5 + Recharts (custom CSS design system)
- **Backend:** Python + Flask, SQLite (run persistence)
- **ML:** pandas, NumPy, scikit-learn, XGBoost, statsmodels (SARIMAX), Prophet
- **Data:** synthetic generator in `backend/data.py`

## Run it (two terminals)

Backend (Python 3.9+):

```bash
cd backend
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate
pip install -r requirements.txt
python app.py                 # http://localhost:5000
```

The API loads the latest saved run from `backend/data/stocksense.db`. If no run
exists, use **Train models** in the UI (or `python train.py`). Training takes a
couple of minutes because four models are evaluated per product.

Frontend (Node 18+):

```bash
cd frontend
npm install
npm run dev                   # http://localhost:5173
```

Vite proxies `/api` to `http://localhost:5000`.

## Tests

```bash
cd backend
venv\Scripts\python.exe -m pytest -q      # Windows
# python -m pytest -q                     # macOS/Linux
```

The suite covers the data generator, synthetic/CSV loaders, feature building,
model selection, inventory math, simulator, API endpoints, monitoring, the
catalog, and the end-to-end training pipeline.

## Project structure

```
backend/
  app.py            Flask API (dashboards, catalog, simulator, runs)
  pipeline.py       training pipeline: data -> models -> selection -> views -> SQLite
  data.py           ultra-realistic 36-SKU synthetic supermarket generator
  build_dataset.py  exports the raw/corrected history and catalog CSVs
  export_results.py exports the latest model-selection results to CSV
  catalog.py        built-in + owner-added product catalog (catalog.json)
  models.py         ARIMA / Prophet / XGBoost / Random Forest + metrics
  selection.py      walk-forward evaluation and per-product model selection
  validation.py     rolling-origin folds
  inventory.py      safety stock, reorder point, EOQ, status classification
  views.py          owner and analyst payload builders
  simulator.py      what-if inventory simulation
  db.py             SQLite run persistence
  monitoring.py     drift between runs
  tests/            pytest suite
frontend/
  src/App.jsx       app shell, roles, polling
  src/Owner.jsx     store owner dashboard
  src/Analyst.jsx   ML analyst workbench
  src/Simulator.jsx scenario lab
  src/Login.jsx     demo sign-in
  src/ui.jsx        icons and formatting helpers
  src/styles.css    design system
```

## Notes and assumptions

- All operational values for the demo (stock, lead time, cost, shelf life) are
  part of the synthetic catalog; added products derive them from the form.
- MAPE is used for model selection, with RMSE as a fallback for near-zero demand.
- Prediction intervals come from walk-forward backtest residuals, so the band
  widens with the forecast horizon.
- The Scenario lab uses the saved 28-day forecast and clearly labels every result
  as a simulation.
