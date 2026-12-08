"""Chapters 8 to 12, references, and appendices."""
from blocks import (bullets, chapter, code, equation, figure, graph, numbered, p,
                    pagebreak, references, section, subsection, table)


def back_chapters():
    return [
        chapter("8", "SYSTEM IMPLEMENTATION AND CODE DOCUMENTATION"),
        section("8.1", "Implementation Overview"),
        p("Stage I demonstrates approximately 30-40% of the planned coding work. Four core modules are working: data preparation, forecasting and evaluation, inventory decision logic, and the prototype API/dashboard. The implementation uses Python for data processing and modelling, Flask for the API, SQLite for run storage, and React with Vite for the dashboard."),
        p("The implementation is deliberately modular. The data module does not depend on the dashboard. The forecasting module does not contain inventory rules. The inventory module does not call the UI. This separation makes it possible to test each module independently and to replace a model or a database without rewriting the whole system."),
        p("The Stage I experiment uses the documented 24-SKU synthetic dataset. The current repository also contains an extended 36-SKU demonstration catalogue used during later development. The Stage I results in this report remain the 24-SKU experiment."),

        section("8.2", "Technologies and Tools Used"),
        p("Python 3.10+ is used for data preparation, feature engineering, model training, evaluation, and the backend. pandas and NumPy handle tabular data and numerical operations. scikit-learn provides Random Forest and the evaluation metrics. XGBoost provides gradient boosting. statsmodels provides SARIMAX. Prophet provides decomposition-based forecasting. Flask provides the REST API. SQLite stores completed runs. React, Vite, and Recharts provide the dashboard. Git tracks the source code, and pytest runs the automated tests."),
        p("The current prototype uses Flask and SQLite because they are simple to run on a laptop and need no separate database server. PostgreSQL is the proposed production database. The report does not claim that PostgreSQL is already implemented."),

        section("8.3", "Detailed Methodology"),
        p("The methodology follows a fixed sequence. First, the raw sales and product records are loaded and validated. Second, missing values, duplicates, invalid dates, and negative quantities are handled or reported. Third, the clean data is sorted by SKU and date, and calendar, promotion, price, lag, and shifted rolling features are created. Fourth, each SKU is split chronologically into training, validation, and test periods. Fifth, SARIMA, Prophet, Random Forest, and XGBoost are trained on the same training period and evaluated on the same validation period. Sixth, the model with the lowest validation error is selected for each SKU. Seventh, the selected model is refit and used to forecast the requested horizon. Eighth, the forecast is converted into lead-time demand, safety stock, reorder point, and inventory position. Finally, the results are stored and presented on the dashboard."),
        p("The split is chronological, not random. A random split can place a future observation in the training set, which inflates the measured accuracy. The chronological split keeps the past in training and the future in validation/test."),

        section("8.4", "Mathematical Formulation and Algorithm Description"),
        p("This section presents the equations used in the project. Each equation is numbered and followed by an explanation of its variables and its role in the system."),

        equation("1", "eq_1.png",
                 "Rolling mean. y-bar(t,w) is the average of the previous w observations for the same SKU, and y(t-j) is the demand j days before day t. The shift ensures that the target day is not included. The feature is used by Random Forest and XGBoost to describe recent demand level. A 7-day window captures the weekly pattern; 14- and 28-day windows capture slower changes."),
        equation("2", "eq_2.png",
                 "Mean Absolute Error (MAE). y_i is the actual demand, y-hat_i is the forecast, and n is the number of observations. MAE is the average absolute error in units. It is easy to explain to a manager because it is in the same unit as sales. A lower MAE means the forecast is closer to the actual demand on average."),
        equation("3", "eq_3.png",
                 "Root Mean Squared Error (RMSE). RMSE squares the errors before averaging and then takes the square root. It penalizes large errors more strongly than MAE. It is useful when a large miss is more costly than several small misses. RMSE is also in demand units."),
        equation("4", "eq_4.png",
                 "Mean Absolute Percentage Error (MAPE). MAPE divides the absolute error by the actual demand and averages the result. The max(y_i, 1) guard prevents division by zero when demand is zero. MAPE is useful for comparing products of different sizes, but it becomes unstable when actual demand is very low. The project documents the zero-demand policy and uses a fallback metric when needed."),
        equation("5", "eq_5.png",
                 "Lead-time demand (LTD). The forecast is summed over L days, where L is the supplier lead time. D_L is the expected demand between placing an order and receiving it. This is the first inventory quantity that connects the forecast to a replenishment decision."),
        equation("6", "eq_6.png",
                 "Safety stock (SS). z is the service-level factor, sigma_e is the standard deviation of daily forecast error, and L is the lead time. The formula assumes a stable lead time and independent daily errors. Safety stock protects against demand and forecast variability during the lead time. The assumption is documented because real supplier lead times may vary."),
        equation("7", "eq_7.png",
                 "Reorder point (ROP). The reorder point is lead-time demand plus safety stock. When the inventory position falls to or below this level, the SKU is flagged for replenishment review. The ROP is not an order quantity; it is a trigger for a decision."),
        equation("8", "eq_8.png",
                 "Inventory position (IP). OH is on-hand stock, OO is stock on order, and C is committed stock. The inventory position gives a more complete view than on-hand stock alone because it includes stock already ordered and subtracts stock already promised to customers."),
        equation("9", "eq_9.png",
                 "Economic Order Quantity (EOQ). D is annual demand, S is the cost per order, and H is the annual holding cost per unit. EOQ is a reference concept in this project. It is not used as the main ordering rule because the Stage I data does not contain reliable ordering and holding costs. It is included to show how a cost-based order quantity could be evaluated in Stage II."),

        subsection("8.4.1", "SARIMA"),
        p("SARIMA extends ARIMA with seasonal terms. The model represents a time series using autoregressive terms, differencing, moving-average terms, and a seasonal cycle. In this project, the seasonal period is 7 because retail demand often has a weekly pattern. The model is fitted separately for each SKU. It is suitable for smooth series with stable weekly seasonality. If the series is highly promotional or intermittent, the model may be less suitable, which is why it is compared with the other candidates."),
        subsection("8.4.2", "Prophet"),
        p("Prophet decomposes a series into trend, weekly seasonality, yearly seasonality, and holiday effects. It is designed to handle missing data and calendar effects. In this project, Prophet is fitted per SKU with weekly and yearly seasonality and a holiday table. The yearly component is enabled only when enough history is available. The model is useful when calendar effects are clear and the trend is stable."),
        subsection("8.4.3", "Random Forest"),
        p("Random Forest builds many decision trees. Each tree is trained on a random sample of the rows and a random subset of the features. The final prediction is the average of the trees. This reduces the variance of a single tree and makes the model robust to noise. The model uses calendar, lag, rolling, price, promotion, and holiday features. It can learn nonlinear relationships, but it is less transparent than SARIMA or Prophet."),
        subsection("8.4.4", "XGBoost"),
        p("XGBoost builds trees in sequence. Each new tree is trained to reduce the error left by the previous trees. The model uses the same feature set as Random Forest. It often performs well on structured tabular data. The learning rate, tree depth, and number of trees must be controlled to avoid overfitting."),
        subsection("8.4.5", "Walk-Forward Validation and Model Selection"),
        p("Walk-forward validation is a time-aware evaluation method. The model is trained on a past window, tested on the next window, and then the window is moved forward. This repeats the process and gives a more realistic estimate of future performance than a random split. In this project, the validation results are used to compare the four models. The model with the lowest mean validation error is selected for each SKU. If MAPE is unreliable because demand is near zero, the system uses RMSE and documents the fallback."),
        subsection("8.4.6", "Inventory Planning"),
        p("The inventory module uses the selected forecast and the documented assumptions. It calculates lead-time demand, safety stock, reorder point, and inventory position. It then compares the position with the reorder point. If the position is at or below the reorder point, it raises a replenishment review. If the position is well above the reorder point and the cover is longer than the target, it raises an overstock warning. The result includes the assumptions so that a manager can review the recommendation."),

        section("8.5", "Module-Wise Implementation"),
        table("8.1", "Module-wise implementation",
              ["Module", "Purpose", "Input", "Processing", "Output", "Libraries"],
              [
                  ["Data preparation", "Load and validate SKU sales data", "Sales, product, price, promotion, calendar, stock", "Schema checks, date normalization, duplicate and missing-value handling, sorting", "Clean data and quality summary", "pandas, NumPy"],
                  ["Feature engineering", "Create model inputs", "Clean data", "Calendar, lag 1/7/14/28, shifted rolling mean/std 7/14/28", "Feature table", "pandas, NumPy"],
                  ["Forecasting", "Train four candidates", "Feature table and history", "SARIMA, Prophet, Random Forest, XGBoost", "Daily forecasts", "statsmodels, Prophet, scikit-learn, XGBoost"],
                  ["Evaluation and selection", "Compare models", "Validation forecasts and actuals", "MAE, RMSE, MAPE; per-SKU selection", "Metrics and selected model", "scikit-learn, NumPy"],
                  ["Inventory", "Convert forecast to a plan", "Selected forecast, stock, lead time, policy", "LTD, SS, ROP, IP, status", "Reorder recommendation", "NumPy"],
                  ["API", "Serve the dashboard", "Requests and stored runs", "Validation, routing, JSON serialization", "REST responses", "Flask"],
                  ["Dashboard", "Present results", "API responses", "Charts, tables, filters, review forms", "Manager and analyst views", "React, Vite, Recharts"],
                  ["Persistence and monitoring", "Store and compare runs", "Run payloads and metrics", "SQLite writes, run history, drift check", "Saved runs and monitoring output", "SQLite, pandas"],
              ],
              widths=[1.0, 1.3, 1.4, 1.8, 1.3, 1.2], font=6.9),

        section("8.6", "Description of Important Code Segments"),
        p("The following segments are representative of the implementation. They are simplified for readability and follow the module boundaries described above."),
        code("# Feature engineering: shifted rolling statistics per SKU\n"
             "LAGS = (1, 7, 14, 28)\n"
             "WINDOWS = (7, 14, 28)\n"
             "df = df.sort_values(['sku_id', 'date'])\n"
             "g = df.groupby('sku_id')['sales_units']\n"
             "for lag in LAGS:\n"
             "    df[f'lag_{lag}'] = g.shift(lag)\n"
             "shifted = g.shift(1)          # exclude the target day\n"
             "for w in WINDOWS:\n"
             "    roll = shifted.groupby(df['sku_id']).rolling(w)\n"
             "    df[f'roll_mean_{w}'] = roll.mean().reset_index(level=0, drop=True)\n"
             "    df[f'roll_std_{w}'] = roll.std().reset_index(level=0, drop=True)\n"
             "df['weekday'] = df['date'].dt.weekday\n"
             "df['is_weekend'] = (df['weekday'] >= 5).astype(int)\n"
             "df['month'] = df['date'].dt.month\n"
             "df = df.dropna(subset=[f'lag_{l}' for l in LAGS])",
             "Feature generation with a shift to prevent leakage"),
        code("# Model evaluation with the documented zero-demand policy\n"
             "import numpy as np\n"
             "def evaluate(y_true, y_pred):\n"
             "    y_true = np.asarray(y_true, float)\n"
             "    y_pred = np.asarray(y_pred, float)\n"
             "    mae = np.mean(np.abs(y_true - y_pred))\n"
             "    rmse = np.sqrt(np.mean((y_true - y_pred) ** 2))\n"
             "    nz = y_true != 0\n"
             "    mape = 100 * np.mean(np.abs((y_true[nz] - y_pred[nz]) / y_true[nz])) if nz.any() else np.nan\n"
             "    return {'MAE': mae, 'RMSE': rmse, 'MAPE': mape}",
             "MAE, RMSE, and MAPE calculation"),
        code("# Inventory plan: lead-time demand, safety stock, ROP, position\n"
             "def safety_stock(daily_errors, lead_time, z=1.65):\n"
             "    return z * np.std(daily_errors, ddof=1) * np.sqrt(lead_time)\n"
             "\n"
             "def reorder_plan(forecast, lead_time, ss, on_hand, on_order=0.0, committed=0.0):\n"
             "    ltd = float(np.sum(forecast[:lead_time]))\n"
             "    rop = ltd + ss\n"
             "    position = on_hand + on_order - committed\n"
             "    status = 'replenishment review' if position <= rop else 'monitor'\n"
             "    return {'lead_time_demand': ltd, 'safety_stock': ss,\n"
             "            'reorder_point': rop, 'inventory_position': position, 'status': status}",
             "Inventory decision logic"),
        code("# Flask API endpoint for the manager dashboard\n"
             "@app.get('/api/owner')\n"
             "def owner():\n"
             "    data, status = _payload('owner')\n"
             "    return jsonify(data) if data is not None else (jsonify(status=status), 202)",
             "REST endpoint used by the manager dashboard"),
        code("// React dashboard: fetch the manager payload\n"
             "useEffect(() => {\n"
             "  fetch('/api/owner')\n"
             "    .then((response) => response.ok ? response.json() : Promise.reject(response.status))\n"
             "    .then(setOwnerData)\n"
             "    .catch(() => setError('Dashboard data is unavailable.'))\n"
             "}, [])",
             "Frontend data loading with an explicit error state"),

        section("8.7", "Protocols and Libraries Used"),
        p("The frontend and backend communicate over HTTP using JSON. The API follows REST-style resource paths. Flask provides routing and request handling [21]. Flask-CORS allows the Vite development server to call the API during development. pandas and NumPy handle data [18]. scikit-learn provides Random Forest and the metrics [18]. statsmodels provides SARIMAX [19]. Prophet provides decomposition-based forecasting [20]. XGBoost provides gradient boosting. React and Vite provide the user interface [22]. Recharts renders the charts. SQLite stores the prototype runs."),

        section("8.8", "Implementation Challenges and Solutions"),
        table("8.2", "Implementation challenges and solutions",
              ["Challenge", "Impact", "Solution used"],
              [
                  ["Missing and duplicate records", "Training can fail or produce a misleading result", "Validation checks and a readable data-quality summary"],
                  ["Data leakage", "Validation looks better than it really is", "Chronological splits and shifted lag/rolling features"],
                  ["Different behaviour across SKUs", "One model may be weak for many products", "Per-SKU model comparison and selection"],
                  ["MAPE with zero or low demand", "Percentage error becomes unstable", "Documented zero-demand policy and RMSE fallback"],
                  ["Missing inventory data", "A recommendation could be invented", "Unavailable state; no order when stock or lead time is missing"],
                  ["Model versioning", "A forecast cannot be traced", "Run identifiers, model name, model version, and timestamps"],
                  ["Persistence and restart", "The API would retrain on every start", "Saved runs in SQLite; the API loads the latest completed run"],
                  ["UI and API consistency", "The dashboard may show different numbers", "A single backend payload for each view and API smoke checks"],
              ],
              widths=[1.4, 2.0, 2.8], font=7.7),

        section("8.9", "Stage I Coding Progress"),
        p("The Stage I requirement is approximately 30-40% coding progress with at least three or four working modules. The project meets this expectation through the following working modules: data preparation, feature engineering, forecasting and evaluation, inventory decision logic, and the prototype API/dashboard. The full production database, authentication, real-data validation, and deployment remain Stage II work."),
        pagebreak(),

        chapter("9", "TESTING AND TEST CASES"),
        section("9.1", "Testing Strategy"),
        p("Testing is organised from small units to the complete workflow. Unit tests check formulas and transformations. Integration tests check that the data, model, and inventory modules work together. API tests check request validation and response behaviour. System tests run the complete pipeline on a small dataset. The tests are designed to catch data leakage, invalid inputs, incorrect metrics, and inconsistent inventory calculations."),
        p("The project also uses a chronological validation protocol. A model is not accepted only because it fits the training data. It must produce a reasonable forecast on a later validation period. This is a form of time-aware testing that is separate from the software unit tests."),

        section("9.2", "Identification of Test Requirements"),
        table("9.1", "Test requirements",
              ["Area", "What must be tested", "Risk if untested"],
              [
                  ["Data validation", "Missing files, missing columns, invalid dates, duplicates, negative sales, missing SKU", "Bad data reaches the model"],
                  ["Feature engineering", "Lag boundaries, rolling leakage, calendar features", "The model sees future information"],
                  ["Splitting", "Training dates before validation and test dates", "Evaluation is optimistic"],
                  ["Forecasting", "Model output shape, non-negative forecasts, selected model exists", "Dashboard receives an invalid result"],
                  ["Metrics", "MAE, RMSE, and MAPE on known values", "Model comparison is wrong"],
                  ["Inventory", "LTD, SS, ROP, position, shortage and overstock status", "Wrong reorder advice"],
                  ["API", "Valid requests, unknown SKU, missing inventory, error responses", "Frontend receives an unclear failure"],
                  ["Dashboard", "Key values match the API payload; empty and error states", "Manager sees inconsistent numbers"],
                  ["End-to-end", "Data -> model -> inventory -> API -> dashboard", "The integrated workflow fails"],
              ],
              widths=[1.2, 2.6, 2.2], font=7.8),

        section("9.3", "Test Case Design"),
        p("The test cases use a mixture of normal, boundary, and negative inputs. The hand-calculation cases are important because they check the formulas independently of the code. The data-quality cases check that invalid rows are reported instead of silently used. The API cases check that the frontend receives a controlled response. The executed tests are marked separately from the proposed tests."),

        section("9.4", "Test Cases with Expected Results"),
        p("The expected result for each case is stated in Table 9.2. The expected values are based on the module specification and, for the metric and inventory cases, on hand calculations."),
        section("9.5", "Test Cases with Actual Results"),
        p("Table 9.2 lists the planned test cases, the expected result, the actual result where available, and whether the case was executed in Stage I. A case is not marked as passed unless it was actually run."),
        table("9.2", "Test cases with expected and actual results",
              ["ID", "Scenario", "Input / precondition", "Expected result", "Actual result", "Status / execution"],
              [
                  ["T01", "Valid sales file", "Well-formed synthetic data", "Accepted with expected row and column counts", "Accepted; automated tests passed", "Passed - automated"],
                  ["T02", "Missing SKU identifier", "A row without a SKU id", "Row rejected or quarantined with a reason", "Validation issue reported", "Passed - automated"],
                  ["T03", "Duplicate SKU-date", "Two rows share SKU and date", "Duplicate policy applied and logged", "Duplicate issue reported", "Passed - automated"],
                  ["T04", "Missing sales observation", "A date is absent for an active SKU", "Distinguished from true zero; reported", "Missing-date issue reported", "Passed - automated"],
                  ["T05", "Lag feature boundary", "Early rows lack 28 days", "Warm-up rows removed or flagged", "Warm-up rows removed", "Passed - automated"],
                  ["T06", "Rolling-window leakage", "Inspect feature for day t", "Target-day value excluded", "Shift verified by tests", "Passed - automated"],
                  ["T07", "Chronological split", "Generate train/validation/test", "Dates remain in order", "Split order verified", "Passed - automated"],
                  ["T08", "Metric with zero actual", "MAPE with a zero actual", "Documented zero policy applied", "Policy handled consistently", "Passed - automated"],
                  ["T09", "Unknown product", "Request a non-existent SKU", "Controlled not-found response", "Controlled error returned", "Passed - automated (simulator API)"],
                  ["T10", "Missing inventory snapshot", "No stock record", "Plan marked unavailable; no invented order", "Not executed in Stage I", "Proposed - Stage II"],
                  ["T11", "Inventory below ROP", "Position <= ROP", "Replenishment-review status", "Correct status from unit tests", "Passed - automated"],
                  ["T12", "Inventory above ROP", "Position > ROP", "No false shortage flag", "Correct monitor status", "Passed - automated"],
                  ["T13", "Model artifact missing", "Model file cannot be loaded", "Controlled error; no silent zero", "Not executed in Stage I", "Proposed - Stage II"],
                  ["T14", "Dashboard value comparison", "Compare UI with API", "Key values equal API payload", "Manual smoke check matched; automated UI test not yet added", "Manual passed; automation proposed"],
                  ["T15", "Model version change", "Deploy a new model version", "Forecast records preserve the version", "Not executed in Stage I", "Proposed - Stage II"],
                  ["T16", "Unauthorized request", "No valid credentials", "Access denied without data leakage", "Demo role gate only; production auth not implemented", "Not executed - Stage II"],
                  ["T17", "MAE hand check", "Actuals [10,12,8,15], preds [9,14,7,12]", "MAE = 1.75, RMSE ~ 1.94", "Hand calculation matches", "Passed - manual"],
                  ["T18", "Lead-time demand check", "Forecast [8,9,10,8,10], SS 12, position 54", "LTD = 45, ROP = 57, review", "Hand calculation matches", "Passed - manual"],
                  ["T19", "Load test", "Many simultaneous API requests", "Latency measured against a target", "Not executed in Stage I", "Proposed - Stage II"],
                  ["T20", "End-to-end run", "Data -> forecast -> inventory -> dashboard", "Recommendation produced with run metadata", "Full pipeline run and API/dashboard smoke check completed", "Passed - integration"],
              ],
              widths=[0.4, 1.25, 1.4, 1.5, 1.5, 1.35], font=6.7),

        section("9.6", "Testing Tools Used"),
        table("9.3", "Testing tools",
              ["Tool", "Purpose"],
              [
                  ["pytest", "Automated unit and integration tests for data, features, models, metrics, inventory, API, and pipeline"],
                  ["Flask test client", "API request and response tests without a live server"],
                  ["Python assertions", "Hand checks for formulas and data transformations"],
                  ["Browser smoke check", "Visual check of the manager and analyst pages and API values"],
                  ["Git diff and review", "Check that no unintended files or data are committed"],
              ],
              widths=[1.5, 4.5], font=7.8),
        p("The automated backend suite was executed on the current prototype. The suite completed with exit code 0, and the executed tests passed. The Stage I test cases that are not yet implemented are marked as proposed. The report does not claim that a proposed test has passed."),
        pagebreak(),

        chapter("10", "PROPOSED GUI, WORKING MODULES AND EXPERIMENTAL RESULTS"),
        section("10.1", "Proposed Graphical User Interface (GUI)"),
        p("The GUI is designed around two roles. The manager needs a quick view of stock risk and reorder decisions. The ML analyst needs a detailed view of model comparison and validation. The interface uses clear text labels for risk states, so a user does not have to rely on colour alone. The design also separates the forecast, the inventory plan, and the model evidence so that a recommendation can be understood step by step."),
        p("The figures in this chapter are interface layouts from the project report. Some contain illustrative values. They show the intended screen structure; they are not all live screenshots of the current build. The caption and the explanation state which parts are illustrative or proposed."),

        section("10.2", "Module-Wise Description"),
        table("10.1", "GUI modules",
              ["Module", "Purpose", "Main user"],
              [
                  ["Sign-in", "Select a workspace and enter the demo credentials", "Manager / ML Analyst"],
                  ["Manager dashboard", "Show active SKUs, review items, high-risk positions, lead-time demand, and the SKU table", "Manager"],
                  ["SKU forecast and inventory plan", "Show the forecast chart and the inventory calculation for one SKU", "Manager"],
                  ["ML analyst model comparison", "Show the leaderboard, per-SKU metrics, validation, and data-quality warnings", "ML Analyst"],
                  ["Data quality and validation", "Show rows, duplicates, missing values, invalid records, and corrections", "Administrator / Analyst"],
                  ["Review and override", "Record the original suggestion, revised decision, reason, role, and timestamp", "Manager"],
                  ["Scenario simulator", "Test a saved forecast against demand, stock, and supplier changes", "Manager / Analyst"],
              ],
              widths=[1.6, 3.6, 1.5], font=7.7),

        section("10.3", "Screenshots of Working Modules"),
        subsection("10.3.1", "Sign-in Page"),
        figure("10.1", "fig_13_gui_signin.png",
               "Sign-in page layout. The Stage I prototype uses a client-side demo role gate, not production authentication.", width=5.8),
        p("Purpose: let the user choose a manager or ML analyst workspace. Main components: workspace selector, email field, password field, and sign-in button. User interaction: select a role, enter the demo credentials, and submit. Information displayed: role name and the available workspace. Backend connection: the Stage I gate selects the dashboard view; production authentication would call a server endpoint and validate a session or token."),
        subsection("10.3.2", "Manager Dashboard"),
        figure("10.2", "fig_14_gui_manager.png",
               "Manager dashboard with illustrative values. The cards and SKU table show the information the manager needs for a review decision.", width=6.2),
        p("Purpose: give the manager a quick view of the store. Main components: four summary cards, filters, and a SKU table with stock position, lead-time demand, safety stock, ROP, status, and reason. User interaction: filter by category, risk, or SKU; select a SKU to inspect its plan. Information displayed: the values required to identify a shortage or overstock. Backend connection: the page reads the owner payload from the API. The values in the figure are illustrative, not a live result from the 24-SKU experiment."),
        subsection("10.3.3", "SKU Forecast and Inventory Plan"),
        figure("10.3", "fig_15_gui_sku_plan.png",
               "SKU forecast and inventory plan layout. The screen combines the daily forecast, lead-time demand, safety stock, reorder point, inventory position, and status.", width=6.2),
        p("Purpose: explain one SKU in detail. Main components: SKU and horizon selectors, forecast chart, and inventory plan fields. User interaction: change the SKU or horizon and review the updated plan. Information displayed: forecast origin, lead time, lead-time demand, safety stock, ROP, inventory position, and status. Backend connection: the page would call the forecast and inventory-plan endpoints. The layout is a proposed design for the Stage II screen; the current prototype exposes the same information in the manager detail panel."),
        subsection("10.3.4", "ML Analyst Model Comparison"),
        figure("10.4", "fig_16_gui_analyst.png",
               "ML analyst model comparison layout with model-level metrics, validation information, and per-SKU detail tabs.", width=6.2),
        p("Purpose: support a fair model comparison. Main components: model table, metric definitions, test-window label, and tabs for per-SKU metrics, forecast-versus-actual, residuals, and data quality. User interaction: select a model or SKU and inspect the evidence. Information displayed: MAE, mean per-SKU MAPE, validation and test labels, and data-quality warnings. Backend connection: the page reads the analyst payload and displays the same metrics that were stored with the run."),
        subsection("10.3.5", "Data Quality and Validation"),
        figure("10.5", "fig_17_gui_data_quality.png",
               "Data quality and validation report layout. The current prototype exposes validation results through the pipeline report; a dedicated screen is proposed for Stage II.", width=6.0),
        p("Purpose: show whether the input data is complete and valid. Main components: row count, SKU coverage, duplicate keys, missing values, invalid dates, negative sales, rejected records, and a download action. User interaction: review the report and correct the source data if needed. Information displayed: the checks that can change the forecast quality. Backend connection: the validation module produces the summary. The screen is a proposed Stage II view; it is not presented as an implemented screenshot."),
        subsection("10.3.6", "Review and Override Panel"),
        figure("10.6", "fig_18_gui_override.png",
               "Review and override panel layout. The original suggestion, revised decision, reason, role, and timestamp are preserved in the audit record.", width=6.0),
        p("Purpose: keep a human decision in the loop. Main components: original suggestion, revised decision, reason, user role, timestamp, save button, and cancel button. User interaction: accept, defer, or adjust the recommendation and record a reason. Information displayed: the original system suggestion and the human change. Backend connection: an override endpoint would store the record. The current prototype supports editing planning assumptions on the SKU detail page; the full audit panel is a proposed Stage II design."),

        section("10.4", "Experimental Setup"),
        p("The Stage I experiment uses a synthetic dataset of 24 SKUs and 1,096 daily observations from 2022 to 2024, giving 26,304 SKU-day records before feature warm-up rows are removed. The data includes weekly demand patterns, yearly trend, promotions, price sensitivity, holidays, volatility, and intermittent behaviour. Four models are compared: SARIMA, Prophet, Random Forest, and XGBoost. The evaluation uses a chronological split and a final test window of 160 days. The metrics are MAE, RMSE, and MAPE."),
        p("The current repository contains an extended 36-SKU demonstration catalogue used during later development. It is not used to replace the Stage I 24-SKU results reported here. This distinction is important because the report must preserve the documented Stage I experiment."),

        section("10.5", "Results Obtained"),
        table("10.2", "Forecasting results on the Stage I synthetic dataset",
              ["Model", "MAE", "Mean per-SKU MAPE"],
              [
                  ["SARIMA", "22.25", "25.48%"],
                  ["Prophet", "17.41", "19.32%"],
                  ["Random Forest", "12.89", "15.61%"],
                  ["XGBoost", "13.18", "15.89%"],
              ],
              widths=[2.0, 1.5, 2.0], font=8.0),
        p("Random Forest recorded the lowest MAE and the lowest mean per-SKU MAPE. XGBoost was close behind. Prophet improved on SARIMA, but both were behind the two tree-based models on this dataset. The difference between Random Forest and XGBoost is small, so the result supports Random Forest as the leading candidate for this prototype rather than a claim that it will always win."),

        section("10.6", "Graphical or Tabular Representation of Results"),
        graph("10.1", "fig_11_mape_comparison.png",
              "Mean per-SKU MAPE and mean absolute error for the four models on the 24-SKU synthetic dataset.", width=6.2),
        p("The graph shows both MAPE and MAE. The two views are useful because MAPE is relative and MAE is in demand units. Random Forest is best on both metrics in this experiment. The result should be read together with the limitations in Section 10.7."),

        section("10.7", "Analysis and Discussion of Results"),
        p("The results show that the tree-based models handled the synthetic demand patterns better than the two statistical models on the chosen data and split. This does not prove that Random Forest is always the best choice. The result depends on the data generator, the feature set, the forecast horizon, and the split. The correct conclusion is that model selection should be based on measured validation error for the products and period being forecast."),
        p("The reported metrics measure forecast accuracy. They do not measure stockout cost, fill rate, working capital, or profit. A lower MAE does not automatically produce a lower total inventory cost because the cost of over-forecasting can differ from the cost of under-forecasting. A Stage II evaluation should replay the reorder policy over historical periods and compare stockout events, average inventory, order frequency, and total cost."),
        p("The project also has limitations that affect interpretation. The data is synthetic. The catalogue is small and the inventory inputs are documented assumptions. The evaluation uses a fixed test window. The current prototype is a single-store demonstration. These limitations are stated again in Chapter 12 so that the results are not overgeneralized."),
        pagebreak(),

        chapter("11", "PROJECT PLANNING AND MANAGEMENT"),
        section("11.1", "Project Work Breakdown"),
        table("11.1", "Work breakdown structure",
              ["Phase", "Main work", "Output"],
              [
                  ["P1", "Requirement analysis and project setup", "Objectives, scope, tools, repository"],
                  ["P2", "Literature survey", "Reviewed papers, comparison table, gaps"],
                  ["P3", "Dataset collection and preparation", "24-SKU synthetic dataset and validation report"],
                  ["P4", "Data preprocessing and feature engineering", "Clean data, lag/rolling features, chronological split"],
                  ["P5", "Forecasting model development", "SARIMA, Prophet, Random Forest, XGBoost implementations"],
                  ["P6", "Model evaluation and selection", "MAE/RMSE/MAPE comparison and selected model"],
                  ["P7", "Inventory optimization", "LTD, SS, ROP, IP, risk rules"],
                  ["P8", "Backend development", "Flask API and run persistence"],
                  ["P9", "Database integration", "SQLite prototype; PostgreSQL plan"],
                  ["P10", "Frontend and dashboard", "Manager and analyst views"],
                  ["P11", "System integration", "End-to-end data-to-dashboard flow"],
                  ["P12", "Testing and debugging", "Unit, API, integration, and smoke tests"],
                  ["P13", "Performance evaluation", "Result tables, graphs, and limitations"],
                  ["P14", "Documentation and presentation", "Report, figures, slides, change log"],
                  ["P15", "Deployment preparation", "Stage II deployment plan"],
              ],
              widths=[0.6, 3.2, 3.0], font=7.7),

        section("11.2", "Project Timeline and Milestones"),
        table("11.2", "Project milestones",
              ["Milestone", "Target", "Evidence"],
              [
                  ["M1 - Problem and scope defined", "Month 1", "Objectives, scope, requirements"],
                  ["M2 - Literature and data ready", "Months 2-3", "Literature table, dataset, validation report"],
                  ["M3 - Features and models working", "Months 4-6", "Feature pipeline, four models, metrics"],
                  ["M4 - Inventory logic verified", "Months 7-8", "LTD, SS, ROP, IP tests"],
                  ["M5 - Backend and dashboard integrated", "Months 9-11", "API, SQLite runs, manager/analyst views"],
                  ["M6 - Stage I report and demonstration", "Month 12", "Report, test evidence, presentation"],
              ],
              widths=[2.2, 1.3, 3.2], font=7.8),

        section("11.3", "Project Plan and Gantt Chart"),
        figure("11.1", "fig_12_gantt_chart.png",
               "12-month project Gantt chart. Stage I and Stage II activities are distinguished; continuous documentation spans the project.", width=6.4),
        p("The Gantt chart shows the 12-month plan. The first six months focus on the Stage I foundation: requirements, literature, data preparation, feature engineering, model development, and evaluation. The second six months focus on the inventory layer, backend, dashboard, integration, testing, performance evaluation, documentation, and final presentation. Some activities, such as documentation and review, continue across the project."),

        section("11.4", "Task Allocation Among Team Members"),
        table("11.3", "Task allocation",
              ["Team member", "Primary responsibilities", "Shared responsibilities"],
              [
                  ["Suchit V. Manthen (Roll 14)", "Data preparation, feature engineering, forecasting models, evaluation, backend API", "Literature review, integration, testing, report"],
                  ["Tejas V. Khaire (Roll 10)", "Inventory optimization, database design, testing, run monitoring", "Literature review, integration, documentation"],
                  ["Hitesh D. Chaudhari (Roll 4)", "React dashboard, UI components, charts, GUI review, presentation", "Literature review, API integration, testing"],
              ],
              widths=[1.7, 3.4, 1.7], font=7.8),

        section("11.5", "Progress Achieved in Project Stage I"),
        p("Stage I delivered the core foundation. The data preparation and validation pipeline works on the synthetic dataset. Calendar, lag, and shifted rolling features are generated without future leakage. SARIMA, Prophet, Random Forest, and XGBoost are compared on the same evaluation windows. The inventory logic calculates lead-time demand, safety stock, reorder point, and inventory position. A Flask API and SQLite run store are in place, and a React dashboard presents manager and analyst views. The reported Stage I results and the test evidence are documented in this report."),
        p("The current Stage I progress is consistent with the expected 30-40% coding milestone and more than four working modules. The remaining work is mainly production integration, real-data validation, authentication, hierarchical forecasting, and deployment."),

        section("11.6", "Work Planned for Project Stage II"),
        bullets([
            "Replace or supplement SQLite with PostgreSQL and add stronger schema constraints and indexes.",
            "Add server-side authentication, role-based authorization, and a complete override/audit endpoint.",
            "Validate the pipeline on authorised real store data with rolling-origin backtests.",
            "Add hierarchical reconciliation across SKU, category, store, and regional levels.",
            "Add probabilistic forecasting and tie prediction intervals to safety stock.",
            "Add intermittent-demand models and promotion-effect modelling.",
            "Add data-freshness monitoring, drift alerts, and automated retraining.",
            "Prepare a deployment checklist, backup plan, and final demonstration.",
        ]),

        section("11.7", "Risk Management"),
        p("Table 11.4 lists the main project risks. Probability, impact, and severity are qualitative ratings. The mitigation column explains how the team plans to reduce or manage each risk. The table is a planning tool; it does not mean that every risk has already occurred."),
        table("11.4", "Risk register",
              ["ID", "Risk", "Probability", "Impact", "Severity", "Mitigation"],
              [
                  ["R1", "Synthetic-to-real gap: results may not generalise", "High", "High", "High", "Validate on authorised real data; report synthetic-data limitation clearly"],
                  ["R2", "Data leakage in features or split", "Medium", "High", "High", "Use time-based splits and shifted lag/rolling features; add leakage tests"],
                  ["R3", "Missing inventory or lead-time data", "Medium", "High", "High", "Show unavailable state; do not invent orders; request the missing input"],
                  ["R4", "Forecasting error is too high for some SKUs", "Medium", "Medium", "Medium", "Compare models per SKU; report error and uncertainty; review weak SKUs"],
                  ["R5", "Supplier lead-time variation", "Medium", "Medium", "Medium", "Record variability; test robust policies; add supplier data in Stage II"],
                  ["R6", "Data quality problems (duplicates, invalid dates)", "Medium", "Medium", "Medium", "Validation report, rejected-row log, and manual correction"],
                  ["R7", "API or database failure", "Low", "High", "Medium", "Controlled error handling, saved runs, backups, and health checks"],
                  ["R8", "Dashboard and backend mismatch", "Low", "Medium", "Medium", "Use one payload per view; add API contract and smoke tests"],
                  ["R9", "Credential exposure", "Low", "High", "Medium", "Keep secrets out of source; use environment variables and least privilege"],
                  ["R10", "Deployment difficulty", "Medium", "Medium", "Medium", "Prepare a deployment checklist and test on a staging environment"],
              ],
              widths=[0.35, 1.5, 0.75, 0.65, 0.75, 2.4], font=6.9),
        p("The highest-priority risks are the synthetic-to-real gap, data leakage, and missing inventory data. These are addressed by explicit limitations, time-aware validation, and an unavailable state instead of an invented recommendation. The remaining risks are managed through testing, logging, configuration control, and a staged deployment plan."),
        pagebreak(),

        chapter("12", "CONCLUSION AND FUTURE SCOPE"),
        section("12.1", "Summary of Work Completed"),
        p("This report presented an AI-based supply chain management system for demand forecasting and inventory optimization. The system prepares SKU-level sales data, creates calendar and lag features, compares SARIMA, Prophet, Random Forest, and XGBoost on chronological evaluation windows, and converts the selected forecast into lead-time demand, safety stock, reorder point, and inventory position. A prototype API and dashboard present the results to a manager and an ML analyst."),
        p("The Stage I experiment uses 24 SKUs and 1,096 days of synthetic data. Random Forest recorded the lowest MAE (12.89) and mean per-SKU MAPE (15.61%), with XGBoost close behind. The report explains the implementation, design, tests, GUI, project plan, and risks. It also states the limitations of synthetic data and the work required for real-world validation."),

        section("12.2", "Conclusion"),
        p("The project demonstrates a complete decision-support workflow from data preparation to a reviewable inventory recommendation. It shows that model comparison should be based on measured validation error rather than on an assumption that one algorithm is best. It also shows that a forecast becomes more useful when it is connected to lead-time demand, safety stock, and a reorder point."),
        p("The prototype is technically feasible with open-source tools and a standard laptop. However, the current results are from synthetic data and should not be generalised to live operations. The system is a foundation for Stage II, not a production purchasing system."),

        section("12.3", "Limitations of the Current Work"),
        bullets([
            "The dataset is synthetic and does not represent a real store, supplier, or customer population.",
            "The inventory inputs such as stock, lead time, and cost are documented assumptions.",
            "The experiment uses a fixed chronological split and a 160-day test window; rolling-origin evaluation across more origins is future work.",
            "The prototype is a single-store demonstration and does not reconcile SKU, category, store, and regional hierarchies.",
            "The login is a demo role gate, not production authentication.",
            "The system measures forecast accuracy but not stockout cost, fill rate, working capital, or profit.",
            "The current repository has an extended 36-SKU demo catalogue; the Stage I results remain the 24-SKU experiment.",
        ]),

        section("12.4", "Future Enhancements"),
        bullets([
            "Validate the pipeline on authorised real sales, stock, lead-time, and promotion data.",
            "Add hierarchical reconciliation and multi-store forecasting.",
            "Add probabilistic and intermittent-demand models and connect prediction intervals to safety stock.",
            "Simulate inventory policies over historical periods to compare stockouts, average inventory, order frequency, and total cost.",
            "Add server-side authentication, role-based access, and a complete override/audit workflow.",
            "Add data-freshness monitoring, drift alerts, and automated retraining.",
            "Prepare a staged deployment with PostgreSQL, backups, health checks, and a rollback plan.",
        ]),
        pagebreak(),
    ]


def refs_and_appendix():
    return [
        {"t": "references_title"},
        references([
            "[1] R. J. Hyndman and G. Athanasopoulos, Forecasting: Principles and Practice, 3rd ed. Melbourne, Australia: OTexts, 2021.",
            "[2] G. E. P. Box, G. M. Jenkins, G. C. Reinsel, and G. M. Ljung, Time Series Analysis: Forecasting and Control, 5th ed. Hoboken, NJ, USA: Wiley, 2015.",
            "[3] S. J. Taylor and B. Letham, \"Forecasting at scale,\" The American Statistician, vol. 72, no. 1, pp. 37-45, 2018.",
            "[4] L. Breiman, \"Random Forests,\" Machine Learning, vol. 45, no. 1, pp. 5-32, 2001.",
            "[5] T. Chen and C. Guestrin, \"XGBoost: A scalable tree boosting system,\" in Proc. 22nd ACM SIGKDD Int. Conf. Knowledge Discovery and Data Mining, 2016, pp. 785-794.",
            "[6] Y. Yang, M. Wang, J. Wang, P. Li, and M. Zhou, \"Multi-agent deep reinforcement learning for integrated demand forecasting and inventory optimization in sensor-enabled retail supply chains,\" Sensors, vol. 25, no. 8, p. 2428, 2025, doi: 10.3390/s25082428.",
            "[7] M. A. Jahin, A. Shahriar, and M. A. Amin, \"MCDFN: Supply chain demand forecasting via an explainable multi-channel data fusion network model,\" Evolutionary Intelligence, vol. 18, no. 3, p. 66, 2025, doi: 10.1007/s12065-025-01053-7.",
            "[8] S. Praveena and S. P. Devi, \"Optimizing retail operations through hybrid machine learning and deep learning techniques in demand forecasting,\" Cybernetics & Systems, vol. 57, no. 1, pp. 1-43, 2025, doi: 10.1080/01969722.2025.2583968.",
            "[9] J.-H. Kim and N.-W. Cho, \"Hybrid clustering for retail demand forecasting: Combining rule-based and machine learning methods,\" Forecasting, vol. 8, no. 3, p. 37, 2026, doi: 10.3390/forecast8030037.",
            "[10] A. K. Feda and E. Caglar, \"A metaheuristic-optimized extreme learning machine with SHAP-driven interpretability for retail demand forecasting,\" Discover Computing, vol. 29, no. 1, p. 257, 2026, doi: 10.1007/s10791-026-10075-3.",
            "[11] G. Hu, C. D. Giurcaneanu, Q. Chang, and Y. Yu, \"A graph neural network-based framework for hierarchical time series forecasting in retail,\" Knowledge-Based Systems, vol. 350, p. 116565, 2026, doi: 10.1016/j.knosys.2026.116565.",
            "[12] Z. Wang, S. Wang, W. Cao, and F. Yang, \"Robust optimal reconciliation for hierarchical time series forecasting with M-estimation,\" Journal of Forecasting, vol. 46, no. 1, pp. 172-193, 2026, doi: 10.1002/for.70216.",
            "[13] C. Anusha and S. Maiti, \"Optimizing retail inventory and sales through advanced time series forecasting using fine tuned PrGB regressor,\" IEEE Access, vol. 13, pp. 165328-165341, 2025, doi: 10.1109/ACCESS.2025.3605229.",
            "[14] N. Paranthaman, H. N. Perera, N. T. Thalagala, and D. Kosgoda, \"Evaluating intermittent demand forecasting techniques for spare part supply chains,\" IFAC-PapersOnLine, vol. 59, no. 10, pp. 136-141, 2025, doi: 10.1016/j.ifacol.2025.09.025.",
            "[15] S. Mirshahi, T. Falatouri, M. Nasseri, P. Brandtner, and Z. K. Oplatkova, \"Two-step framework for intermittent demand forecasting,\" Procedia Computer Science, vol. 278, pp. 648-654, 2026, doi: 10.1016/j.procs.2026.03.035.",
            "[16] I. Tsantilis, P. G. Giannopoulos, T. K. Dasaklis, and C. Patsakis, \"A novel tokenization-free GPT-2 mechanism for intermittent demand forecasting,\" IEEE Access, 2026, doi: 10.1109/ACCESS.2026.3730371.",
            "[17] L.-A. Pietersen and R. J. Rudman, \"Data-related risks for the use of machine learning in retail customer demand forecasting,\" South African Journal of Business Management, vol. 56, no. 1, 2025, doi: 10.4102/sajbm.v56i1.4766.",
            "[18] F. Pedregosa et al., \"Scikit-learn: Machine learning in Python,\" Journal of Machine Learning Research, vol. 12, pp. 2825-2830, 2011.",
            "[19] S. Seabold and J. Perktold, \"statsmodels: Econometric and statistical modeling with Python,\" in Proc. 9th Python in Science Conf., 2010.",
            "[20] Prophet developers, \"Prophet documentation.\" [Online]. Available: https://facebook.github.io/prophet/",
            "[21] Pallets Projects, \"Flask documentation.\" [Online]. Available: https://flask.palletsprojects.com/",
            "[22] Meta Open Source, \"React documentation.\" [Online]. Available: https://react.dev/",
        ]),
        pagebreak(),

        {"t": "appendix_title", "text": "APPENDICES"},
        section("A", "Plagiarism Report"),
        p("The plagiarism/similarity report for this project report and the research paper is to be generated with the institute-approved plagiarism-checking tool. It is not included here because the similarity check has not been performed in this environment. Insert the scan date, similarity percentage, and the checked document details when the report is submitted."),
        p("[Place the plagiarism scan report here.]"),
        pagebreak(),
        section("B", "Base Research Paper(s)"),
        p("The main base paper for the current work is [6]: Y. Yang, M. Wang, J. Wang, P. Li, and M. Zhou, \"Multi-agent deep reinforcement learning for integrated demand forecasting and inventory optimization in sensor-enabled retail supply chains,\" Sensors, vol. 25, no. 8, p. 2428, 2025, doi: 10.3390/s25082428. It was selected because it connects demand forecasting with inventory management, which is the central idea of this project."),
        p("Additional recent base papers are [7]-[17] in the reference list. The full texts are not reproduced here because they are copyrighted publications. Their bibliographic details and DOIs are provided so that the papers can be retrieved from the publisher or an institutional library."),
        table("B.1", "Base paper and related papers",
              ["Ref.", "Title", "Year", "DOI"],
              [
                  ["[6]", "Multi-agent deep reinforcement learning for integrated demand forecasting and inventory optimization", "2025", "10.3390/s25082428"],
                  ["[7]", "MCDFN: explainable multi-channel data fusion for supply-chain demand", "2025", "10.1007/s12065-025-01053-7"],
                  ["[8]", "Hybrid machine learning and deep learning for retail demand", "2025", "10.1080/01969722.2025.2583968"],
                  ["[9]", "Hybrid clustering for retail demand forecasting", "2026", "10.3390/forecast8030037"],
                  ["[10]", "Metaheuristic ELM with SHAP for retail demand", "2026", "10.1007/s10791-026-10075-3"],
                  ["[11]", "Graph neural hierarchical forecasting in retail", "2026", "10.1016/j.knosys.2026.116565"],
                  ["[12]", "Robust hierarchical reconciliation with M-estimation", "2026", "10.1002/for.70216"],
                  ["[13]", "Fine-tuned PrGB regressor for retail inventory and sales", "2025", "10.1109/ACCESS.2025.3605229"],
                  ["[14]", "Intermittent demand forecasting for spare-part supply chains", "2025", "10.1016/j.ifacol.2025.09.025"],
                  ["[15]", "Two-step framework for intermittent demand forecasting", "2026", "10.1016/j.procs.2026.03.035"],
                  ["[16]", "Tokenization-free GPT-2 for intermittent demand", "2026", "10.1109/ACCESS.2026.3730371"],
                  ["[17]", "Data-related risks in ML retail demand forecasting", "2025", "10.4102/sajbm.v56i1.4766"],
              ],
              widths=[0.5, 3.4, 0.6, 2.3], font=7.0),
        pagebreak(),
        section("C", "Hardware Component Specifications and Tools Used"),
        table("C.1", "Hardware and tools used or recommended",
              ["Item", "Specification / tool", "Use"],
              [
                  ["Development machine", "Windows laptop; exact CPU/RAM not recorded", "Development and demonstration"],
                  ["Minimum RAM", "8 GB", "Data preparation and model training"],
                  ["Recommended RAM", "16 GB", "Comfortable training and browser use"],
                  ["Storage", "20 GB free SSD", "Code, data, models, and reports"],
                  ["Python", "3.10+ (tested on 3.14)", "Data, models, API"],
                  ["Node.js", "18+", "React/Vite dashboard"],
                  ["SQLite", "Built into Python", "Prototype run storage"],
                  ["PostgreSQL", "15+ (proposed)", "Production storage"],
                  ["Git", "2.x", "Version control"],
                  ["VS Code", "Latest", "Code editing and debugging"],
                  ["pytest", "8.x", "Automated tests"],
              ],
              widths=[1.5, 3.3, 2.5], font=7.8),
        pagebreak(),
        section("D", "Published Papers and Certificates"),
        p("No published paper or participation certificate is included in this Stage I report. If a paper is published or a certificate is received, insert the title, authors, venue, date, and a scanned copy here. Do not add an unverified claim of publication."),
        p("[Place published paper and certificates here, if available.]"),
        pagebreak(),
        section("E", "Additional Supporting Documents"),
        p("This appendix lists supporting material that can be attached to the final submission."),
        table("E.1", "Supporting documents",
              ["Document", "Contents", "Status"],
              [
                  ["Dataset schema", "Field names, types, and validation rules", "Included in Chapter 5"],
                  ["API endpoint list", "Method, path, and purpose", "Included in Chapter 8/Appendix E"],
                  ["Test log", "Automated test areas and results", "Included in Chapter 9"],
                  ["Run metadata", "Run id, date, duration, dataset, model version", "Stored in the prototype database"],
                  ["GUI figures", "Interface layouts and captions", "Included in Chapter 10"],
                  ["Change log", "Revision history and professor-correction mapping", "Separate file: Report_Change_Log.md"],
              ],
              widths=[1.6, 3.4, 2.2], font=7.8),
        table("E.2", "Representative API endpoints",
              ["Method", "Path", "Purpose"],
              [
                  ["GET", "/api/status", "Training status and current run"],
                  ["GET", "/api/owner", "Manager dashboard payload"],
                  ["GET", "/api/analyst", "ML analyst workbench payload"],
                  ["GET", "/api/products", "Built-in and added product catalogue"],
                  ["POST", "/api/products", "Add a product to the catalogue"],
                  ["DELETE", "/api/products/{id}", "Remove an added product"],
                  ["POST", "/api/train", "Start a training run"],
                  ["POST", "/api/retrain", "Repeat the last run"],
                  ["GET", "/api/runs", "Training history"],
                  ["GET", "/api/monitoring", "Drift versus the previous run"],
                  ["GET", "/api/simulator/catalog", "SKUs available for simulation"],
                  ["POST", "/api/simulator/run", "Run a what-if scenario"],
              ],
              widths=[0.8, 2.6, 3.2], font=7.6),
        p("The API list is representative of the current prototype. The Stage I report describes the endpoints that exist in the repository; endpoints for production authentication, full override/audit, and PostgreSQL migration are proposed for Stage II."),
    ]
