"""Generate the IEEE-format review paper (DOCX) and reference list.

Run with the backend venv (python-docx is installed there):
    cd backend
    venv\\Scripts\\python.exe ..\\Research_Paper\\generate_ieee_paper.py
"""
from __future__ import annotations

import os
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
FIG = ROOT / "report" / "figures" / "fig_leaderboard.png"

FONT = "Times New Roman"
BODY = 10
SMALL = 8


def set_run(run, size=BODY, bold=False, italic=False, small_caps=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.append(rFonts)
    rFonts.set(qn("w:ascii"), FONT)
    rFonts.set(qn("w:hAnsi"), FONT)
    rFonts.set(qn("w:eastAsia"), FONT)
    if small_caps:
        rPr.append(OxmlElement("w:smallCaps"))


def paragraph(doc, text="", size=BODY, bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
              before=0, after=0, first_indent=None, left_indent=None, keep=False, line=1.0):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before)
    pf.space_after = Pt(after)
    pf.line_spacing = line
    pf.keep_with_next = keep
    if first_indent is not None:
        pf.first_line_indent = first_indent
    if left_indent is not None:
        pf.left_indent = left_indent
    if text:
        run = p.add_run(text)
        set_run(run, size, bold, italic)
    return p


def body(doc, text, after=2):
    return paragraph(doc, text, size=BODY, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=after,
                     first_indent=Inches(0.2))


def heading(doc, number, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    label = f"{number}. {text}" if number else text
    run = p.add_run(label.upper())
    set_run(run, BODY, bold=True, small_caps=True)


def subheading(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run(text)
    set_run(run, BODY, bold=False, italic=True)


def set_columns(section, num, space_twips=360):
    sectPr = section._sectPr
    cols = sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        sectPr.append(cols)
    cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), str(space_twips))


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom", "insideH"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    for edge in ("left", "right", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "nil")
        borders.append(el)
    tblPr.append(borders)


def add_table(doc, headers, rows, widths, size=7.0):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    set_table_borders(table)
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        cell.width = widths[i]
        p = cell.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.space_before = Pt(0)
        r = p.add_run(header)
        set_run(r, size, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            cells[i].width = widths[i]
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_before = Pt(0)
            r = p.add_run(value)
            set_run(r, size)
    return table


def table_caption(doc, label, title):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(label.upper())
    set_run(r, SMALL, bold=True)
    p2 = doc.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(2)
    p2.paragraph_format.keep_with_next = True
    r2 = p2.add_run(title)
    set_run(r2, SMALL, bold=False)


def add_figure(doc, path, caption, width_in=3.25):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width_in))
    c = doc.add_paragraph()
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    c.paragraph_format.space_after = Pt(4)
    r = c.add_run(caption)
    set_run(r, SMALL)


def add_reference(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Inches(0.18)
    p.paragraph_format.first_line_indent = Inches(-0.18)
    p.paragraph_format.space_after = Pt(1)
    p.paragraph_format.line_spacing = 1.0
    r = p.add_run(text)
    set_run(r, 8)


def build():
    doc = Document()

    style = doc.styles["Normal"]
    style.font.name = FONT
    style.font.size = Pt(BODY)
    style.paragraph_format.space_before = Pt(0)
    style.paragraph_format.space_after = Pt(0)
    style.paragraph_format.line_spacing = 1.0

    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(1.9)
    section.bottom_margin = Cm(2.2)
    section.left_margin = Cm(1.6)
    section.right_margin = Cm(1.6)
    section.header_distance = Cm(1.0)
    section.footer_distance = Cm(1.0)
    set_columns(section, 1)

    # Title block (single column)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run("Recent Advances in Machine Learning-Based Demand Forecasting and Inventory Optimization for Retail Supply Chains: A Review")
    set_run(r, 24, bold=True)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(2)
    r = p.add_run("Suchit Manthen, Tejas Khaire, Hitesh Chaudhari")
    set_run(r, 11)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(0)
    r = p.add_run("Department of Artificial Intelligence and Machine Learning, LoGMIEER, Nashik, Maharashtra, India")
    set_run(r, 9)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run("Project Guide: Prof. N. V. Kapade")
    set_run(r, 9, italic=True)

    # Two-column body
    body_section = doc.add_section(WD_SECTION.CONTINUOUS)
    body_section.page_width = Cm(21.0)
    body_section.page_height = Cm(29.7)
    body_section.top_margin = Cm(1.9)
    body_section.bottom_margin = Cm(2.2)
    body_section.left_margin = Cm(1.6)
    body_section.right_margin = Cm(1.6)
    set_columns(body_section, 2)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run("Abstract—")
    set_run(r, 9, bold=True, italic=True)
    r = p.add_run(
        "Retail supply chains face a persistent trade-off between stockouts and excess inventory. "
        "Accurate demand forecasts are necessary but not sufficient: forecasts must be linked to replenishment "
        "decisions and must remain reliable when demand is seasonal, intermittent, or affected by promotions. "
        "This paper reviews 12 peer-reviewed studies published between 2025 and 2026 on machine-learning-based "
        "demand forecasting and inventory optimization. The reviewed work is organized into hybrid and deep "
        "forecasting, integrated forecasting-inventory optimization, hierarchical reconciliation, intermittent-demand "
        "modeling, and data-quality governance. Reported results show substantial gains—for example, an 18.2% "
        "reduction in forecast error and a 23.5% reduction in stockouts in a sensor-enabled multi-agent framework [1], "
        "5–15% accuracy improvements from hybrid clustering [4], and 98.95% classification accuracy from a stacked "
        "ensemble [3]—but the studies use different datasets and metrics, so the numbers are not directly comparable. "
        "The review identifies gaps in per-SKU model selection, stockout-censored demand, intermittent demand, "
        "hierarchical coherence, uncertainty-aware inventory, and reproducible deployment. These findings are then "
        "related to a prototype that evaluates ARIMA, Prophet, XGBoost, and Random Forest per SKU using walk-forward "
        "validation and converts forecasts into safety-stock and reorder recommendations; on its 36-SKU synthetic "
        "dataset, the selected models achieved 14.47% MAPE versus 29.24% for a naive lag-7 baseline, a 50.5% reduction in error."
    )
    set_run(r, 9)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run("Index Terms—")
    set_run(r, 9, bold=True, italic=True)
    r = p.add_run("demand forecasting, inventory optimization, machine learning, retail supply chains, walk-forward validation, intermittent demand.")
    set_run(r, 9)

    # I. Introduction
    heading(doc, "I", "Introduction")
    body(doc, "Demand uncertainty creates two opposite costs in a retail supply chain. Underestimating demand causes stockouts, lost sales, and customer dissatisfaction; overestimating it ties up working capital and increases holding, markdown, and obsolescence costs. A forecast becomes useful only when it is connected to a replenishment decision: how much safety stock to hold, when to reorder, and how much to order. This connection is especially important in grocery retail, where demand is influenced by weekday rhythms, seasons, holidays, promotions, price, and weather.")
    body(doc, "Machine learning has widened the set of available forecasting methods. Statistical models such as ARIMA capture autocorrelation and weekly cycles; decomposition models such as Prophet represent trend and calendar effects; tree ensembles such as Random Forest and XGBoost learn nonlinear interactions; and deep networks can represent long-range and multi-modal patterns. Recent studies combine these families, add explainability, and integrate forecasting with inventory decisions [1]–[3], [8]. However, the literature is fragmented across datasets, metrics, and deployment assumptions, and no single model is universally best [4].")
    body(doc, "This review examines recent peer-reviewed work published between December 2024 and December 2026. The objectives are to (i) synthesize current forecasting and inventory-optimization approaches, (ii) compare their methodological choices, strengths, and limitations, (iii) identify unresolved research gaps, and (iv) relate the findings to the project under review. Only studies with verifiable bibliographic metadata and publication dates inside the review window are included. The reviewed work is grouped into hybrid and deep forecasting, integrated forecasting-inventory optimization, hierarchical reconciliation, intermittent-demand modeling, and data-quality governance.")

    # II. Literature Review
    heading(doc, "II", "Literature Review")
    body(doc, "A structured search was conducted in IEEE Xplore, SpringerLink, ScienceDirect, the ACM Digital Library, and Google Scholar using combinations of the terms demand forecasting, inventory optimization, retail supply chain, machine learning, intermittent demand, and hierarchical forecasting. The search was filtered to peer-reviewed journal and conference articles published between December 2024 and December 2026. Studies were retained if they addressed retail or supply-chain demand forecasting or inventory decisions, reported an empirical evaluation, and provided verifiable bibliographic metadata. Generic AI commentary, non-peer-reviewed preprints, and studies outside the window were excluded. Twelve studies were retained and grouped into the five themes below. The comparison focuses on method, data context, reported evidence, strengths, and limitations rather than on a single leaderboard, because the datasets and metrics differ.")
    subheading(doc, "A. Hybrid and Deep Forecasting")
    body(doc, "Jahin et al. [2] propose MCDFN, a multi-channel data-fusion network that combines convolutional layers, long short-term memory (LSTM), and gated recurrent units to extract spatial and temporal features from supply-chain demand series. The model is compared with seven deep-learning baselines and reports MSE 23.5738, RMSE 4.8553, MAE 3.9991, MAPE 20.1575%, and Theil U 0.1181. Its distinguishing contribution is interpretability: ShapTime and permutation feature importance are used to explain predictions. The strength of this line of work is the combination of multi-modal feature extraction and post-hoc explanation; its limitation is architectural complexity and dependence on the availability of multiple data channels.")
    body(doc, "Praveena and Devi [3] introduce StackRetailNet, a meta-learning ensemble that combines LightGBM, Random Forest, and XGBoost with LSTM, recurrent neural network, Transformer, and feed-forward networks. A meta-learner adapts the base-model outputs, and a second stage classifies forecast-aware inventory states. The reported accuracy is 98.95%, with precision 96.25% and recall 95.12%. The design is attractive because it combines models with complementary inductive biases and links forecasting to inventory classification. The cost is a large hyperparameter space, longer training time, and reduced transparency compared with a single statistical model.")
    body(doc, "Feda and Çağlar [5] optimize an extreme learning machine with a Grey Wolf Optimizer and use SHAP to interpret the resulting model. On a real retail dataset, the hybrid reports an R² of 0.992 and identifies units sold, price, and competitor pricing as the most influential predictors. The study demonstrates that metaheuristic tuning can improve a lightweight learner and that explainability can be integrated without abandoning predictive accuracy. Its evidence is, however, limited to one dataset and an offline evaluation.")
    body(doc, "Kim and Cho [4] address the heterogeneity of fast-moving consumer goods. They combine the Syntetos–Boylan demand classification with time-series embeddings and unsupervised clustering, then select and enhance models per cluster. Using more than 3.8 million weekly sales records for 12,661 products across 691 stores, the framework improves forecasting accuracy by approximately 5–15% and reduces experimental effort by 25–50%. The study also reports that machine-learning clustering outperforms rule-based grouping for stable demand, while rule-based grouping remains competitive for volatile demand. This finding supports the view that no single forecasting paradigm is universally optimal.")
    body(doc, "Anusha and Maiti [8] combine a fine-tuned Prophet model with a gradient-boosting regressor for retail sales and inventory planning. Prophet captures seasonality, holidays, and weather, while the boosting component learns nonlinear relationships involving promotions and pricing. The ensemble is evaluated on daily retail data and is motivated by the need for timely stock decisions. The approach is practical and interpretable, but ensemble weight selection and external validation remain open issues.")

    subheading(doc, "B. Integrated Forecasting and Inventory Optimization")
    body(doc, "Yang et al. [1] propose a multi-agent deep reinforcement learning framework that jointly optimizes demand forecasting and inventory management in sensor-enabled retail supply chains. Transformer-based sequence modeling captures temporal demand patterns, while hierarchical reinforcement-learning agents coordinate inventory decisions across a distribution network. The framework uses historical sales together with real-time IoT, RFID, and smart-shelf data, including temperature and humidity. The authors report 18.2% lower forecast error and 23.5% lower stockout rates than state-of-the-art baselines, with particular gains during promotional and seasonal transitions. This study is important because it treats forecasting and inventory as a coupled decision problem rather than separate stages. Its main limitation is the infrastructure requirement: many retailers do not have the sensor coverage assumed by the design.")
    body(doc, "StackRetailNet [3] and the PrGB ensemble [8] also connect forecasting to inventory outcomes, although less tightly than [1]. In [3], predicted sales are passed to a neural inventory classifier; in [8], the forecast is used to support stock and sales decisions. These studies suggest that forecast accuracy alone is an incomplete objective: the downstream decision rule and the cost of forecast errors should influence model choice.")

    subheading(doc, "C. Hierarchical Forecasting")
    body(doc, "Retail demand is naturally hierarchical: SKU-level sales aggregate to category, store, region, and company totals. Hu et al. [6] propose an end-to-end graph neural reconciliation framework that jointly models hierarchy-aware dependencies, temporal dynamics, and coherent aggregation in a single differentiable architecture. The framework combines graph neural networks, gated recurrent units, and an explicit bottom-up reconciliation module that guarantees exact aggregation consistency. Experiments on Italian and Walmart retail datasets, with and without promotions, show that the strongest variants outperform statistical and deep-learning baselines, especially when promotional information is included. The work highlights a limitation of two-stage forecast-then-reconcile pipelines: they do not exploit hierarchical structure during learning.")
    body(doc, "Wang et al. [7] study robust optimal reconciliation under abnormal errors. They incorporate M-estimation into hierarchical time-series reconciliation, transforming a group of base forecasts subject to aggregation constraints. A modified Newton–Raphson procedure solves the resulting optimization problem. Numerical experiments show robustness to non-normal errors and outliers, and a real-data study on Australian domestic tourism demonstrates practical applicability. The study is relevant to retail hierarchies where promotions, stockouts, or data errors create heavy-tailed residuals.")

    subheading(doc, "D. Intermittent Demand")
    body(doc, "Many retail SKUs, especially slow movers and spare parts, exhibit intermittent demand with long zero runs. Paranthaman et al. [9] compare Croston’s method, exponential smoothing, ARIMA, neural networks, Prophet, the Syntetos–Boylan Approximation, and moving averages on a real spare-part supply chain. The evaluation considers accuracy and bias and identifies the most suitable model for practical applications. The study is valuable because it compares classical and machine-learning methods on the same intermittent-demand problem, but it focuses on forecasting rather than the downstream inventory policy.")
    body(doc, "Mirshahi et al. [10] propose a two-step framework that combines convolutional neural networks with XGBoost for intermittent demand. Three architectures—dual CNN, hybrid CNN-XGBoost, and a fully XGBoost-based model—are evaluated on 4,406 raw materials from a tailor-made production company using MAE, RMSE, R², and zero-prediction accuracy. The results indicate that the fully XGBoost model yields lower errors, while the hybrid model achieves superior explanatory power. The study shows that the best architecture depends on whether accuracy or interpretability is the primary objective.")
    body(doc, "Tsantilis et al. [11] introduce a tokenization-free GPT-2 mechanism for intermittent demand forecasting. The approach avoids hand-crafted tokenization and learns patterns directly from the series, which is relevant when demand is sparse and irregular. The work illustrates the growing interest in foundation-model-style architectures for structured time series. Its practical adoption is constrained by computational cost and the limited availability of long, clean intermittent series.")

    subheading(doc, "E. Data Quality and Governance")
    body(doc, "Pietersen and Rudman [12] conduct a structured literature review of data-related risks in machine-learning-based retail demand forecasting. Using the DAMA Data Management Body of Knowledge and COBIT-2019 as organizing frameworks, they identify risks across the machine-learning system life cycle and link them to data governance mechanisms. The study is not a forecasting model, but it addresses a cross-cutting issue: forecast quality is bounded by data quality, and stockouts, missing observations, inconsistent identifiers, and late data can invalidate otherwise strong models. This perspective is directly relevant to pipelines that correct censored demand or ingest heterogeneous store data.")

    # III. Comparative Analysis
    heading(doc, "III", "Comparative Analysis")
    body(doc, "Table I compares the reviewed studies by method, context, principal strength, and main limitation. The comparison is qualitative because the studies use different datasets, forecast horizons, and error metrics. Reported improvements therefore indicate the potential of an approach rather than a ranking.")
    table_caption(doc, "Table I", "Comparison of reviewed approaches")
    add_table(
        doc,
        ["Ref.", "Method / context", "Principal strength", "Main limitation"],
        [
            ["[1]", "Transformer + multi-agent DRL; sensor-enabled retail", "Joint forecast and inventory optimization; 18.2% lower error, 23.5% fewer stockouts", "Requires IoT/RFID infrastructure; high complexity"],
            ["[2]", "CNN-LSTM-GRU multi-channel fusion; supply chain", "Multi-modal features plus explainability; strong error metrics", "Complex architecture; multi-channel data required"],
            ["[3]", "Stacked ML/DL ensemble + inventory classifier", "Combines complementary models; 98.95% classification accuracy", "Large hyperparameter space; computational cost"],
            ["[4]", "Rule-based classification + ML clustering; FMCG", "Handles heterogeneous SKUs; 5–15% accuracy gain; less experimentation", "Needs large data; clusters can drift over time"],
            ["[5]", "GWO-ELM + SHAP; retail", "Interpretable and accurate; R² 0.992; identifies key drivers", "Single dataset; offline evaluation"],
            ["[6]", "Graph neural reconciliation; retail hierarchy", "End-to-end coherence; exploits hierarchy and promotions", "Graph construction and training complexity"],
            ["[7]", "Robust M-estimation reconciliation; hierarchy", "Robust to outliers and non-normal errors", "Requires a defined hierarchy; optimization overhead"],
            ["[8]", "Prophet + gradient boosting; retail inventory", "Captures seasonality and nonlinear promotion effects", "Ensemble tuning; limited external validation"],
            ["[9]–[11]", "Croston/SBA/ARIMA/NN/Prophet; CNN-XGBoost; GPT-2", "Specialized treatment of intermittent demand; multiple metrics", "Mostly forecasting-only; limited inventory integration"],
            ["[12]", "Structured review of data-related risks", "Connects data governance to forecast quality", "No empirical forecasting model"],
        ],
        [Inches(0.42), Inches(1.0), Inches(1.05), Inches(0.9)],
        size=6.8,
    )
    body(doc, "Three patterns emerge. First, hybrid and ensemble methods generally improve accuracy by combining models with different biases, but they increase tuning and maintenance effort [2], [3], [5], [8]. Second, approaches that integrate forecasting with inventory decisions [1], [3], [8] are more aligned with business value than forecast-only studies, because the cost of an error depends on the resulting stock decision. Third, hierarchical [6], [7] and intermittent-demand [9]–[11] studies show that specialized structure matters; a single flat model is unlikely to serve all SKUs equally well.")
    body(doc, "A methodological concern is evaluation. Many studies report a single aggregate metric, often on a private dataset, and few report rolling-origin validation, per-SKU results, or uncertainty. This makes cross-study comparison difficult and creates a gap between reported accuracy and operational reliability. The project under review addresses this gap by comparing four model families per SKU on identical walk-forward windows and by reporting per-SKU selection rather than a single global winner.")

    # IV. Gaps
    heading(doc, "IV", "Research Gaps and Challenges")
    body(doc, "G1—Per-SKU model selection under non-stationarity. Most studies propose one model or one ensemble for all products [2], [3], [8]. Retail catalogs contain fast, slow, seasonal, and promotional SKUs whose best model can differ. Systematic per-SKU selection with leakage-safe validation remains underexplored.")
    body(doc, "G2—Stockout-censored demand. Recorded sales are not demand when the shelf is empty. Data-quality reviews identify this risk [12], but many forecasting pipelines still train on censored values. Causal correction or censored-demand modeling is needed before model comparison.")
    body(doc, "G3—Intermittent demand and inventory integration. Intermittent-demand methods are well studied [9]–[11], but their outputs are rarely connected to safety-stock and reorder decisions. Low-volume SKUs can have unstable percentage errors, so evaluation and inventory rules must adapt.")
    body(doc, "G4—Hierarchical coherence. Retail forecasts must reconcile SKU, category, store, and regional levels. Recent graph and robust reconciliation methods [6], [7] are promising, but few end-to-end retail systems expose hierarchical forecasts through an operational dashboard.")
    body(doc, "G5—Uncertainty-aware inventory. Point forecasts are insufficient for safety stock. Prediction intervals or probabilistic forecasts should feed the inventory policy, and interval calibration should be evaluated alongside point accuracy.")
    body(doc, "G6—Explainability and deployment. Explainable models [2], [5] improve trust, but explanation quality, monitoring, drift detection, and human-in-the-loop review are not yet standard in retail deployments.")
    body(doc, "G7—Reproducibility and comparable evaluation. Different datasets, horizons, and metrics prevent fair comparison. Public benchmarks, fixed splits, and reported per-SKU results would strengthen the evidence base.")

    # V. Relevance
    heading(doc, "V", "Relevance to the Proposed Project")
    body(doc, "The project under review is a demand forecasting and inventory optimization prototype for a supermarket. It uses a synthetic but realistic catalog of 36 SKUs across 12 departments and three years of daily sales. The catalog includes fast-moving dairy and bakery items, seasonal products, and slow-moving pet and household SKUs. Daily demand is generated from weekday, seasonal, holiday, payday, promotion, temperature, and noise factors; promotions cover about 16% of days, and stockout days censor recorded sales. Before modeling, censored days are repaired with a causal same-weekday estimate from the previous four weeks, so the correction does not use future information.")
    body(doc, "The forecasting layer evaluates ARIMA (SARIMAX), Prophet, XGBoost, and Random Forest independently for every SKU. Each model is scored with three rolling-origin folds and a 28-day test window; MAE, RMSE, and MAPE are computed, and the naive lag-7 forecast is used as a baseline. The model with the lowest mean validation MAPE is selected per SKU, refit on all history, and used to generate a 28-day forecast with an 80% prediction interval derived from backtest residuals. The inventory layer converts the forecast into safety stock, reorder point, days of cover, recommended order quantity, and stockout/overstock status. A Flask API and SQLite store persist runs, while a React dashboard exposes store-owner and analyst views.")
    body(doc, "The literature maps directly onto these design choices. The comparison of four model families is supported by evidence that no single paradigm is universally best [4] and that hybrid or stacked models can improve accuracy [2], [3], [8]. The analyst view, which explains model choice and validation, follows the interpretability emphasis in [2] and [5]. The inventory layer reflects the integrated view in [1] and [8], where forecasts are judged by stock outcomes rather than accuracy alone. The causal stockout correction responds to the data-quality risks identified in [12]. The treatment of slow-moving SKUs is motivated by the intermittent-demand literature [9]–[11].")
    body(doc, "On the current prototype, the selected models achieved a mean validation MAPE of 14.47% against 29.24% for the naive lag-7 baseline, a 14.77-point and 50.5% reduction in error. Random Forest was selected for 13 SKUs, ARIMA for 10, Prophet for 7, and XGBoost for 6. The store snapshot contains 7 critical SKUs, 2 overstocked SKUs, and 27 healthy SKUs, with an inventory value of about $70,601 and a 28-day demand of 97,972 units. These are prototype results on a synthetic dataset, not a published benchmark; they demonstrate that per-SKU selection can outperform a simple baseline while producing actionable inventory signals.")
    table_caption(doc, "Table II", "Prototype results on the 36-SKU synthetic dataset")
    add_table(
        doc,
        ["Metric", "Result"],
        [
            ["Selected-model mean MAPE", "14.47%"],
            ["Naive lag-7 mean MAPE", "29.24%"],
            ["Improvement", "14.77 points (50.5% lower error)"],
            ["Model selections", "RF 13, ARIMA 10, Prophet 7, XGBoost 6"],
            ["Store snapshot", "7 critical, 2 overstock, 27 healthy"],
        ],
        [Inches(1.55), Inches(1.8)],
        size=7.2,
    )
    add_figure(doc, FIG, "Fig. 1. Mean validation MAPE of the four candidate models on the prototype, compared with the naive lag-7 baseline.")
    body(doc, "The prototype also exposes limitations that mirror the research gaps. It forecasts a single store and does not reconcile SKU forecasts into a hierarchy; it uses a fixed 28-day horizon and three folds; it assumes one supplier lead time per SKU; and its inventory parameters are synthetic. Low-volume cat litter is the hardest SKU, with negative R² despite a better MAPE than the baseline, which is consistent with the intermittent-demand challenge [9]–[11]. These limitations define the next stage of the work rather than invalidating the current design.")

    # VI. Conclusion
    heading(doc, "VI", "Conclusion and Future Scope")
    body(doc, "This review synthesized 12 recent studies on machine-learning-based demand forecasting and inventory optimization. The evidence supports hybrid and ensemble forecasting, integrated forecast-inventory decision-making, hierarchical reconciliation, specialized intermittent-demand models, and data-quality governance. It also shows that reported accuracy is difficult to compare across studies and that per-SKU validation, censored-demand handling, uncertainty-aware inventory, and reproducible deployment remain open problems.")
    body(doc, "The project under review applies these lessons in a complete prototype: four model families are compared per SKU with walk-forward validation, forecasts are converted into safety-stock and reorder recommendations, and the results are exposed through a web dashboard. Future work will extend the prototype to hierarchical reconciliation, intermittent-demand models, probabilistic inventory policies, real or multi-store data, drift monitoring, and production deployment.")

    # References
    heading(doc, "", "References")
    refs = [
        "[1] Y. Yang, M. Wang, J. Wang, P. Li, and M. Zhou, “Multi-agent deep reinforcement learning for integrated demand forecasting and inventory optimization in sensor-enabled retail supply chains,” Sensors, vol. 25, no. 8, p. 2428, 2025, doi: 10.3390/s25082428.",
        "[2] M. A. Jahin, A. Shahriar, and M. A. Amin, “MCDFN: Supply chain demand forecasting via an explainable multi-channel data fusion network model,” Evolutionary Intelligence, vol. 18, no. 3, p. 66, 2025, doi: 10.1007/s12065-025-01053-7.",
        "[3] S. Praveena and S. P. Devi, “Optimizing retail operations through hybrid machine learning and deep learning techniques in demand forecasting,” Cybernetics & Systems, vol. 57, no. 1, pp. 1–43, 2025, doi: 10.1080/01969722.2025.2583968.",
        "[4] J.-H. Kim and N.-W. Cho, “Hybrid clustering for retail demand forecasting: Combining rule-based and machine learning methods,” Forecasting, vol. 8, no. 3, p. 37, 2026, doi: 10.3390/forecast8030037.",
        "[5] A. K. Feda and E. Çağlar, “A metaheuristic-optimized extreme learning machine with SHAP-driven interpretability for retail demand forecasting,” Discover Computing, vol. 29, no. 1, p. 257, 2026, doi: 10.1007/s10791-026-10075-3.",
        "[6] G. Hu, C. D. Giurcăneanu, Q. Chang, and Y. Yu, “A graph neural network-based framework for hierarchical time series forecasting in retail,” Knowledge-Based Systems, vol. 350, p. 116565, 2026, doi: 10.1016/j.knosys.2026.116565.",
        "[7] Z. Wang, S. Wang, W. Cao, and F. Yang, “Robust optimal reconciliation for hierarchical time series forecasting with M-estimation,” Journal of Forecasting, vol. 46, no. 1, pp. 172–193, 2026, doi: 10.1002/for.70216.",
        "[8] C. Anusha and S. Maiti, “Optimizing retail inventory and sales through advanced time series forecasting using fine tuned PrGB regressor,” IEEE Access, vol. 13, pp. 165328–165341, 2025, doi: 10.1109/ACCESS.2025.3605229.",
        "[9] N. Paranthaman, H. N. Perera, N. T. Thalagala, and D. Kosgoda, “Evaluating intermittent demand forecasting techniques for spare part supply chains,” IFAC-PapersOnLine, vol. 59, no. 10, pp. 136–141, 2025, doi: 10.1016/j.ifacol.2025.09.025.",
        "[10] S. Mirshahi, T. Falatouri, M. Nasseri, P. Brandtner, and Z. K. Oplatková, “Two-step framework for intermittent demand forecasting,” Procedia Computer Science, vol. 278, pp. 648–654, 2026, doi: 10.1016/j.procs.2026.03.035.",
        "[11] I. Tsantilis, P. G. Giannopoulos, T. K. Dasaklis, and C. Patsakis, “A novel tokenization-free GPT-2 mechanism for intermittent demand forecasting,” IEEE Access, 2026, doi: 10.1109/ACCESS.2026.3730371.",
        "[12] L.-A. Pietersen and R. J. Rudman, “Data-related risks for the use of machine learning in retail customer demand forecasting,” South African Journal of Business Management, vol. 56, no. 1, 2025, doi: 10.4102/sajbm.v56i1.4766.",
    ]
    for ref in refs:
        add_reference(doc, ref)

    doc.save(OUT / "IEEE_Review_Paper.docx")
    print("Wrote", OUT / "IEEE_Review_Paper.docx")


REFERENCES_TXT = """IEEE-Format Review Paper - Verified References
Generated: 2026-12-07
Inclusion window: December 2024 to December 2026
Verification: metadata checked against OpenAlex/Crossref records and publisher DOI links.

[1] Y. Yang, M. Wang, J. Wang, P. Li, and M. Zhou, "Multi-Agent Deep Reinforcement Learning for Integrated Demand Forecasting and Inventory Optimization in Sensor-Enabled Retail Supply Chains," Sensors, vol. 25, no. 8, p. 2428, 2025.
DOI: https://doi.org/10.3390/s25082428

[2] M. A. Jahin, A. Shahriar, and M. A. Amin, "MCDFN: supply chain demand forecasting via an explainable multi-channel data fusion network model," Evolutionary Intelligence, vol. 18, no. 3, p. 66, 2025.
DOI: https://doi.org/10.1007/s12065-025-01053-7

[3] S. Praveena and S. P. Devi, "Optimizing Retail Operations through Hybrid Machine Learning and Deep Learning Techniques in Demand Forecasting," Cybernetics & Systems, vol. 57, no. 1, pp. 1-43, 2025.
DOI: https://doi.org/10.1080/01969722.2025.2583968

[4] J.-H. Kim and N.-W. Cho, "Hybrid Clustering for Retail Demand Forecasting: Combining Rule-Based and Machine Learning Methods," Forecasting, vol. 8, no. 3, p. 37, 2026.
DOI: https://doi.org/10.3390/forecast8030037

[5] A. K. Feda and E. Çağlar, "A metaheuristic-optimized extreme learning machine with SHAP-driven interpretability for retail demand forecasting," Discover Computing, vol. 29, no. 1, p. 257, 2026.
DOI: https://doi.org/10.1007/s10791-026-10075-3

[6] G. Hu, C. D. Giurcăneanu, Q. Chang, and Y. Yu, "A graph neural network-based framework for hierarchical time series forecasting in retail," Knowledge-Based Systems, vol. 350, p. 116565, 2026.
DOI: https://doi.org/10.1016/j.knosys.2026.116565

[7] Z. Wang, S. Wang, W. Cao, and F. Yang, "Robust Optimal Reconciliation for Hierarchical Time Series Forecasting With M-Estimation," Journal of Forecasting, vol. 46, no. 1, pp. 172-193, 2026.
DOI: https://doi.org/10.1002/for.70216

[8] C. Anusha and S. Maiti, "Optimizing Retail Inventory and Sales Through Advanced Time Series Forecasting Using Fine Tuned PrGB Regressor," IEEE Access, vol. 13, pp. 165328-165341, 2025.
DOI: https://doi.org/10.1109/ACCESS.2025.3605229

[9] N. Paranthaman, H. N. Perera, N. T. Thalagala, and D. Kosgoda, "Evaluating intermittent demand forecasting techniques for spare part supply chains," IFAC-PapersOnLine, vol. 59, no. 10, pp. 136-141, 2025.
DOI: https://doi.org/10.1016/j.ifacol.2025.09.025

[10] S. Mirshahi, T. Falatouri, M. Nasseri, P. Brandtner, and Z. K. Oplatková, "Two-Step Framework for Intermittent Demand Forecasting," Procedia Computer Science, vol. 278, pp. 648-654, 2026.
DOI: https://doi.org/10.1016/j.procs.2026.03.035

[11] I. Tsantilis, P. G. Giannopoulos, T. K. Dasaklis, and C. Patsakis, "A Novel Tokenization-Free GPT-2 Mechanism for Intermittent Demand Forecasting," IEEE Access, 2026.
DOI: https://doi.org/10.1109/ACCESS.2026.3730371

[12] L.-A. Pietersen and R. J. Rudman, "Data-related risks for the use of machine learning in retail customer demand forecasting," South African Journal of Business Management, vol. 56, no. 1, 2025.
DOI: https://doi.org/10.4102/sajbm.v56i1.4766
"""


if __name__ == "__main__":
    build()
    (OUT / "References_and_DOI.txt").write_text(REFERENCES_TXT, encoding="utf-8")
    print("Wrote", OUT / "References_and_DOI.txt")
