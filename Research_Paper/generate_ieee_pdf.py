"""Generate the IEEE-style PDF directly with ReportLab.

Run with the backend venv:
    cd backend
    venv\\Scripts\\python.exe ..\\Research_Paper\\generate_ieee_pdf.py
"""
from __future__ import annotations

from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, FrameBreak, Image, KeepTogether,
                                LongTable, NextPageTemplate, PageTemplate, Paragraph,
                                Spacer, Table, TableStyle)

OUT = Path(__file__).resolve().parent
ROOT = OUT.parent
FIG = ROOT / "report" / "figures" / "fig_leaderboard.png"
PDF = OUT / "IEEE_Review_Paper.pdf"

# Times New Roman registered from Windows for Unicode support.
FONT_DIR = Path(r"C:\Windows\Fonts")
try:
    pdfmetrics.registerFont(TTFont("TNR", str(FONT_DIR / "times.ttf")))
    pdfmetrics.registerFont(TTFont("TNR-B", str(FONT_DIR / "timesbd.ttf")))
    pdfmetrics.registerFont(TTFont("TNR-I", str(FONT_DIR / "timesi.ttf")))
    pdfmetrics.registerFont(TTFont("TNR-BI", str(FONT_DIR / "timesbi.ttf")))
    pdfmetrics.registerFontFamily("TNR", normal="TNR", bold="TNR-B", italic="TNR-I", boldItalic="TNR-BI")
    PDF_FONT = "TNR"
except Exception:
    PDF_FONT = "Times-Roman"
    pdfmetrics.registerFont(TTFont("TNR", str(FONT_DIR / "times.ttf")))

BOLD = "TNR-B" if PDF_FONT == "TNR" else "Times-Bold"
ITAL = "TNR-I" if PDF_FONT == "TNR" else "Times-Italic"
BITAL = "TNR-BI" if PDF_FONT == "TNR" else "Times-BoldItalic"

PAGE_W, PAGE_H = A4
LEFT = 1.6 * cm
RIGHT = 1.6 * cm
TOP = 1.9 * cm
BOTTOM = 2.2 * cm
GUTTER = 0.6 * cm
BODY_W = PAGE_W - LEFT - RIGHT
COL_W = (BODY_W - GUTTER) / 2
TITLE_H = 142

BODY = ParagraphStyle("Body", fontName=PDF_FONT, fontSize=10.0, leading=12.0,
                      alignment=TA_JUSTIFY, firstLineIndent=10, spaceAfter=2.6)
ABSTRACT = ParagraphStyle("Abstract", fontName=PDF_FONT, fontSize=9.0, leading=10.9,
                          alignment=TA_JUSTIFY, spaceAfter=3)
INDEX = ParagraphStyle("Index", fontName=PDF_FONT, fontSize=9.0, leading=10.9,
                       alignment=TA_JUSTIFY, spaceAfter=3)
HEAD = ParagraphStyle("Head", fontName=BOLD, fontSize=10.0, leading=12.0,
                      alignment=TA_CENTER, spaceBefore=7, spaceAfter=2)
SUB = ParagraphStyle("Sub", fontName=ITAL, fontSize=10.0, leading=12.0,
                     alignment=TA_LEFT, spaceBefore=4, spaceAfter=1)
CAP = ParagraphStyle("Cap", fontName=PDF_FONT, fontSize=7.8, leading=9.4,
                     alignment=TA_LEFT, spaceAfter=2)
CAPC = ParagraphStyle("CapC", fontName=PDF_FONT, fontSize=7.8, leading=9.4,
                      alignment=TA_CENTER, spaceAfter=3)
CELL = ParagraphStyle("Cell", fontName=PDF_FONT, fontSize=7.0, leading=8.2)
CELLH = ParagraphStyle("CellH", fontName=BOLD, fontSize=7.0, leading=8.2)
REF = ParagraphStyle("Ref", fontName=PDF_FONT, fontSize=7.8, leading=9.4,
                     alignment=TA_JUSTIFY, leftIndent=12, firstLineIndent=-12, spaceAfter=1)
TITLE = ParagraphStyle("Title", fontName=BOLD, fontSize=21, leading=25,
                       alignment=TA_CENTER, spaceAfter=7)
AUTHOR = ParagraphStyle("Author", fontName=PDF_FONT, fontSize=10.5, leading=12.5,
                        alignment=TA_CENTER, spaceAfter=2)
AFFIL = ParagraphStyle("Affil", fontName=PDF_FONT, fontSize=8.6, leading=10.2,
                       alignment=TA_CENTER, spaceAfter=1)
GUIDE = ParagraphStyle("Guide", fontName=ITAL, fontSize=8.6, leading=10.2,
                       alignment=TA_CENTER, spaceAfter=8)


def esc(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def P(text, style=BODY, markup=False):
    return Paragraph(text if markup else esc(text), style)


def H(text):
    return Paragraph(text.upper(), HEAD)


def SH(text):
    return Paragraph(esc(text), SUB)


def caption(label, text):
    return [Paragraph(label.upper(), CAP), Paragraph(esc(text), CAP)]


def cell(text, header=False):
    return Paragraph(esc(text), CELLH if header else CELL)


def comparison_table():
    headers = ["Ref.", "Method / context", "Principal strength", "Main limitation"]
    rows = [
        ["[1]", "Transformer + multi-agent DRL; sensor-enabled retail", "Joint forecast and inventory optimization; 18.2% lower error, 23.5% fewer stockouts", "Requires IoT/RFID infrastructure; high complexity"],
        ["[2]", "CNN-LSTM-GRU multi-channel fusion; supply chain", "Multi-modal features plus explainability; strong error metrics", "Complex architecture; multi-channel data required"],
        ["[3]", "Stacked ML/DL ensemble + inventory classifier", "Combines complementary models; 98.95% classification accuracy", "Large hyperparameter space; computational cost"],
        ["[4]", "Rule-based classification + ML clustering; FMCG", "Handles heterogeneous SKUs; 5-15% accuracy gain; less experimentation", "Needs large data; clusters can drift over time"],
        ["[5]", "GWO-ELM + SHAP; retail", "Interpretable and accurate; R² 0.992; identifies key drivers", "Single dataset; offline evaluation"],
        ["[6]", "Graph neural reconciliation; retail hierarchy", "End-to-end coherence; exploits hierarchy and promotions", "Graph construction and training complexity"],
        ["[7]", "Robust M-estimation reconciliation; hierarchy", "Robust to outliers and non-normal errors", "Requires a defined hierarchy; optimization overhead"],
        ["[8]", "Prophet + gradient boosting; retail inventory", "Captures seasonality and nonlinear promotion effects", "Ensemble tuning; limited external validation"],
        ["[9]-[11]", "Croston/SBA/ARIMA/NN/Prophet; CNN-XGBoost; GPT-2", "Specialized treatment of intermittent demand; multiple metrics", "Mostly forecasting-only; limited inventory integration"],
        ["[12]", "Structured review of data-related risks", "Connects data governance to forecast quality", "No empirical forecasting model"],
    ]
    data = [[cell(h, True) for h in headers]]
    for row in rows:
        data.append([cell(v) for v in row])
    table = LongTable(data, colWidths=[0.42 * inch, 0.95 * inch, 1.03 * inch, 0.92 * inch], repeatRows=1)
    table.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.6, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return table


def results_table():
    rows = [
        ["Selected-model mean MAPE", "14.47%"],
        ["Naive lag-7 mean MAPE", "29.24%"],
        ["Improvement", "14.77 points (50.5% lower error)"],
        ["Model selections", "RF 13, ARIMA 10, Prophet 7, XGBoost 6"],
        ["Store snapshot", "7 critical, 2 overstock, 27 healthy"],
    ]
    data = [[cell("Metric", True), cell("Result", True)]]
    data += [[cell(a), cell(b)] for a, b in rows]
    table = Table(data, colWidths=[1.45 * inch, 1.85 * inch], repeatRows=1)
    table.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.6, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 2),
        ("RIGHTPADDING", (0, 0), (-1, -1), 2),
        ("TOPPADDING", (0, 0), (-1, -1), 2),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    return table


def build_story():
    story = []
    story.append(Paragraph("Recent Advances in Machine Learning-Based Demand Forecasting and Inventory Optimization for Retail Supply Chains: A Review", TITLE))
    story.append(Paragraph("Suchit Manthen, Tejas Khaire, Hitesh Chaudhari", AUTHOR))
    story.append(Paragraph("Department of Artificial Intelligence and Machine Learning, LoGMIEER, Nashik, Maharashtra, India", AFFIL))
    story.append(Paragraph("Project Guide: Prof. N. V. Kapade", GUIDE))

    story.append(NextPageTemplate("later"))
    story.append(FrameBreak())

    story.append(Paragraph("<b><i>Abstract</i></b>&mdash;Retail supply chains face a persistent trade-off between stockouts and excess inventory. Accurate demand forecasts are necessary but not sufficient: forecasts must be linked to replenishment decisions and must remain reliable when demand is seasonal, intermittent, or affected by promotions. This paper reviews 12 peer-reviewed studies published between 2025 and 2026 on machine-learning-based demand forecasting and inventory optimization. The reviewed work is organized into hybrid and deep forecasting, integrated forecasting-inventory optimization, hierarchical reconciliation, intermittent-demand modeling, and data-quality governance. Reported results show substantial gains&mdash;for example, an 18.2% reduction in forecast error and a 23.5% reduction in stockouts in a sensor-enabled multi-agent framework [1], 5-15% accuracy improvements from hybrid clustering [4], and 98.95% classification accuracy from a stacked ensemble [3]&mdash;but the studies use different datasets and metrics, so the numbers are not directly comparable. The review identifies gaps in per-SKU model selection, stockout-censored demand, intermittent demand, hierarchical coherence, uncertainty-aware inventory, and reproducible deployment. These findings are then related to a prototype that evaluates ARIMA, Prophet, XGBoost, and Random Forest per SKU using walk-forward validation and converts forecasts into safety-stock and reorder recommendations; on its 36-SKU synthetic dataset, the selected models achieved 14.47% MAPE versus 29.24% for a naive lag-7 baseline, a 50.5% reduction in error.", ABSTRACT))
    story.append(Paragraph("<b><i>Index Terms</i></b>&mdash;demand forecasting, inventory optimization, machine learning, retail supply chains, walk-forward validation, intermittent demand.", INDEX))

    story.append(H("I. Introduction"))
    story.append(P("Demand uncertainty creates two opposite costs in a retail supply chain. Underestimating demand causes stockouts, lost sales, and customer dissatisfaction; overestimating it ties up working capital and increases holding, markdown, and obsolescence costs. A forecast becomes useful only when it is connected to a replenishment decision: how much safety stock to hold, when to reorder, and how much to order. This connection is especially important in grocery retail, where demand is influenced by weekday rhythms, seasons, holidays, promotions, price, and weather."))
    story.append(P("Machine learning has widened the set of available forecasting methods. Statistical models such as ARIMA capture autocorrelation and weekly cycles; decomposition models such as Prophet represent trend and calendar effects; tree ensembles such as Random Forest and XGBoost learn nonlinear interactions; and deep networks can represent long-range and multi-modal patterns. Recent studies combine these families, add explainability, and integrate forecasting with inventory decisions [1]-[3], [8]. However, the literature is fragmented across datasets, metrics, and deployment assumptions, and no single model is universally best [4]."))
    story.append(P("This review examines recent peer-reviewed work published between December 2024 and December 2026. The objectives are to (i) synthesize current forecasting and inventory-optimization approaches, (ii) compare their methodological choices, strengths, and limitations, (iii) identify unresolved research gaps, and (iv) relate the findings to the project under review. Only studies with verifiable bibliographic metadata and publication dates inside the review window are included. The reviewed work is grouped into hybrid and deep forecasting, integrated forecasting-inventory optimization, hierarchical reconciliation, intermittent-demand modeling, and data-quality governance."))

    story.append(H("II. Literature Review"))
    story.append(P("A structured search was conducted in IEEE Xplore, SpringerLink, ScienceDirect, the ACM Digital Library, and Google Scholar using combinations of the terms demand forecasting, inventory optimization, retail supply chain, machine learning, intermittent demand, and hierarchical forecasting. The search was filtered to peer-reviewed journal and conference articles published between December 2024 and December 2026. Studies were retained if they addressed retail or supply-chain demand forecasting or inventory decisions, reported an empirical evaluation, and provided verifiable bibliographic metadata. Generic AI commentary, non-peer-reviewed preprints, and studies outside the window were excluded. Twelve studies were retained and grouped into the five themes below. The comparison focuses on method, data context, reported evidence, strengths, and limitations rather than on a single leaderboard, because the datasets and metrics differ."))
    story.append(SH("A. Hybrid and Deep Forecasting"))
    story.append(P("Jahin et al. [2] propose MCDFN, a multi-channel data-fusion network that combines convolutional layers, long short-term memory (LSTM), and gated recurrent units to extract spatial and temporal features from supply-chain demand series. The model is compared with seven deep-learning baselines and reports MSE 23.5738, RMSE 4.8553, MAE 3.9991, MAPE 20.1575%, and Theil U 0.1181. Its distinguishing contribution is interpretability: ShapTime and permutation feature importance explain predictions. The strength of this line of work is the combination of multi-modal feature extraction and post-hoc explanation; its limitation is architectural complexity and dependence on multiple data channels."))
    story.append(P("Praveena and Devi [3] introduce StackRetailNet, a meta-learning ensemble that combines LightGBM, Random Forest, and XGBoost with LSTM, recurrent neural network, Transformer, and feed-forward networks. A meta-learner adapts the base-model outputs, and a second stage classifies forecast-aware inventory states. The reported accuracy is 98.95%, with precision 96.25% and recall 95.12%. The design combines models with complementary inductive biases and links forecasting to inventory classification. The cost is a large hyperparameter space, longer training time, and reduced transparency compared with a single statistical model."))
    story.append(P("Feda and Çağlar [5] optimize an extreme learning machine with a Grey Wolf Optimizer and use SHAP to interpret the resulting model. On a real retail dataset, the hybrid reports an R² of 0.992 and identifies units sold, price, and competitor pricing as the most influential predictors. The study shows that metaheuristic tuning can improve a lightweight learner and that explainability can be integrated without abandoning predictive accuracy. Its evidence is limited to one dataset and an offline evaluation."))
    story.append(P("Kim and Cho [4] address the heterogeneity of fast-moving consumer goods. They combine the Syntetos-Boylan demand classification with time-series embeddings and unsupervised clustering, then select and enhance models per cluster. Using more than 3.8 million weekly sales records for 12,661 products across 691 stores, the framework improves forecasting accuracy by approximately 5-15% and reduces experimental effort by 25-50%. The study reports that machine-learning clustering outperforms rule-based grouping for stable demand, while rule-based grouping remains competitive for volatile demand. This finding supports the view that no single forecasting paradigm is universally optimal."))
    story.append(P("Anusha and Maiti [8] combine a fine-tuned Prophet model with a gradient-boosting regressor for retail sales and inventory planning. Prophet captures seasonality, holidays, and weather, while the boosting component learns nonlinear relationships involving promotions and pricing. The ensemble is evaluated on daily retail data and is motivated by the need for timely stock decisions. The approach is practical and interpretable, but ensemble weight selection and external validation remain open issues."))

    story.append(SH("B. Integrated Forecasting and Inventory Optimization"))
    story.append(P("Yang et al. [1] propose a multi-agent deep reinforcement learning framework that jointly optimizes demand forecasting and inventory management in sensor-enabled retail supply chains. Transformer-based sequence modeling captures temporal demand patterns, while hierarchical reinforcement-learning agents coordinate inventory decisions across a distribution network. The framework uses historical sales together with real-time IoT, RFID, and smart-shelf data, including temperature and humidity. The authors report 18.2% lower forecast error and 23.5% lower stockout rates than state-of-the-art baselines, with particular gains during promotional and seasonal transitions. This study treats forecasting and inventory as a coupled decision problem rather than separate stages. Its main limitation is the infrastructure requirement: many retailers do not have the assumed sensor coverage."))
    story.append(P("StackRetailNet [3] and the PrGB ensemble [8] also connect forecasting to inventory outcomes, although less tightly than [1]. In [3], predicted sales are passed to a neural inventory classifier; in [8], the forecast supports stock and sales decisions. These studies suggest that forecast accuracy alone is an incomplete objective: the downstream decision rule and the cost of forecast errors should influence model choice."))

    story.append(SH("C. Hierarchical Forecasting"))
    story.append(P("Retail demand is naturally hierarchical: SKU-level sales aggregate to category, store, region, and company totals. Hu et al. [6] propose an end-to-end graph neural reconciliation framework that jointly models hierarchy-aware dependencies, temporal dynamics, and coherent aggregation in a single differentiable architecture. The framework combines graph neural networks, gated recurrent units, and an explicit bottom-up reconciliation module that guarantees exact aggregation consistency. Experiments on Italian and Walmart retail datasets, with and without promotions, show that the strongest variants outperform statistical and deep-learning baselines, especially when promotional information is included. The work highlights a limitation of two-stage forecast-then-reconcile pipelines: they do not exploit hierarchical structure during learning."))
    story.append(P("Wang et al. [7] study robust optimal reconciliation under abnormal errors. They incorporate M-estimation into hierarchical time-series reconciliation, transforming a group of base forecasts subject to aggregation constraints. A modified Newton-Raphson procedure solves the resulting optimization problem. Numerical experiments show robustness to non-normal errors and outliers, and a real-data study on Australian domestic tourism demonstrates practical applicability. The study is relevant to retail hierarchies where promotions, stockouts, or data errors create heavy-tailed residuals."))

    story.append(SH("D. Intermittent Demand"))
    story.append(P("Many retail SKUs, especially slow movers and spare parts, exhibit intermittent demand with long zero runs. Paranthaman et al. [9] compare Croston's method, exponential smoothing, ARIMA, neural networks, Prophet, the Syntetos-Boylan Approximation, and moving averages on a real spare-part supply chain. The evaluation considers accuracy and bias and identifies the most suitable model for practical applications. The study is valuable because it compares classical and machine-learning methods on the same intermittent-demand problem, but it focuses on forecasting rather than the downstream inventory policy."))
    story.append(P("Mirshahi et al. [10] propose a two-step framework that combines convolutional neural networks with XGBoost for intermittent demand. Three architectures&mdash;dual CNN, hybrid CNN-XGBoost, and a fully XGBoost-based model&mdash;are evaluated on 4,406 raw materials from a tailor-made production company using MAE, RMSE, R², and zero-prediction accuracy. The results indicate that the fully XGBoost model yields lower errors, while the hybrid model achieves superior explanatory power. The study shows that the best architecture depends on whether accuracy or interpretability is the primary objective.", markup=True))
    story.append(P("Tsantilis et al. [11] introduce a tokenization-free GPT-2 mechanism for intermittent demand forecasting. The approach avoids hand-crafted tokenization and learns patterns directly from the series, which is relevant when demand is sparse and irregular. The work illustrates the growing interest in foundation-model-style architectures for structured time series. Its practical adoption is constrained by computational cost and the limited availability of long, clean intermittent series."))

    story.append(SH("E. Data Quality and Governance"))
    story.append(P("Pietersen and Rudman [12] conduct a structured literature review of data-related risks in machine-learning-based retail demand forecasting. Using the DAMA Data Management Body of Knowledge and COBIT-2019 as organizing frameworks, they identify risks across the machine-learning system life cycle and link them to data governance mechanisms. The study is not a forecasting model, but it addresses a cross-cutting issue: forecast quality is bounded by data quality, and stockouts, missing observations, inconsistent identifiers, and late data can invalidate otherwise strong models. This perspective is directly relevant to pipelines that correct censored demand or ingest heterogeneous store data."))

    story.append(H("III. Comparative Analysis"))
    story.append(P("Table I compares the reviewed studies by method, context, principal strength, and main limitation. The comparison is qualitative because the studies use different datasets, forecast horizons, and error metrics. Reported improvements therefore indicate the potential of an approach rather than a ranking."))
    story.extend(caption("Table I", "Comparison of reviewed approaches"))
    story.append(comparison_table())
    story.append(Spacer(1, 4))
    story.append(P("Three patterns emerge. First, hybrid and ensemble methods generally improve accuracy by combining models with different biases, but they increase tuning and maintenance effort [2], [3], [5], [8]. Second, approaches that integrate forecasting with inventory decisions [1], [3], [8] are more aligned with business value than forecast-only studies, because the cost of an error depends on the resulting stock decision. Third, hierarchical [6], [7] and intermittent-demand [9]-[11] studies show that specialized structure matters; a single flat model is unlikely to serve all SKUs equally well."))
    story.append(P("A methodological concern is evaluation. Many studies report a single aggregate metric, often on a private dataset, and few report rolling-origin validation, per-SKU results, or uncertainty. This makes cross-study comparison difficult and creates a gap between reported accuracy and operational reliability. The project under review addresses this gap by comparing four model families per SKU on identical walk-forward windows and by reporting per-SKU selection rather than a single global winner."))

    story.append(H("IV. Research Gaps and Challenges"))
    story.append(P("<b>G1&mdash;Per-SKU model selection under non-stationarity.</b> Most studies propose one model or one ensemble for all products [2], [3], [8]. Retail catalogs contain fast, slow, seasonal, and promotional SKUs whose best model can differ. Systematic per-SKU selection with leakage-safe validation remains underexplored.", markup=True))
    story.append(P("<b>G2&mdash;Stockout-censored demand.</b> Recorded sales are not demand when the shelf is empty. Data-quality reviews identify this risk [12], but many forecasting pipelines still train on censored values. Causal correction or censored-demand modeling is needed before model comparison.", markup=True))
    story.append(P("<b>G3&mdash;Intermittent demand and inventory integration.</b> Intermittent-demand methods are well studied [9]-[11], but their outputs are rarely connected to safety-stock and reorder decisions. Low-volume SKUs can have unstable percentage errors, so evaluation and inventory rules must adapt.", markup=True))
    story.append(P("<b>G4&mdash;Hierarchical coherence.</b> Retail forecasts must reconcile SKU, category, store, and regional levels. Recent graph and robust reconciliation methods [6], [7] are promising, but few end-to-end retail systems expose hierarchical forecasts through an operational dashboard.", markup=True))
    story.append(P("<b>G5&mdash;Uncertainty-aware inventory.</b> Point forecasts are insufficient for safety stock. Prediction intervals or probabilistic forecasts should feed the inventory policy, and interval calibration should be evaluated alongside point accuracy.", markup=True))
    story.append(P("<b>G6&mdash;Explainability and deployment.</b> Explainable models [2], [5] improve trust, but explanation quality, monitoring, drift detection, and human-in-the-loop review are not yet standard in retail deployments.", markup=True))
    story.append(P("<b>G7&mdash;Reproducibility and comparable evaluation.</b> Different datasets, horizons, and metrics prevent fair comparison. Public benchmarks, fixed splits, and reported per-SKU results would strengthen the evidence base.", markup=True))

    story.append(H("V. Relevance to the Proposed Project"))
    story.append(P("The project under review is a demand forecasting and inventory optimization prototype for a supermarket. It uses a synthetic but realistic catalog of 36 SKUs across 12 departments and three years of daily sales. The catalog includes fast-moving dairy and bakery items, seasonal products, and slow-moving pet and household SKUs. Daily demand is generated from weekday, seasonal, holiday, payday, promotion, temperature, and noise factors; promotions cover about 16% of days, and stockout days censor recorded sales. Before modeling, censored days are repaired with a causal same-weekday estimate from the previous four weeks, so the correction does not use future information."))
    story.append(P("The forecasting layer evaluates ARIMA (SARIMAX), Prophet, XGBoost, and Random Forest independently for every SKU. Each model is scored with three rolling-origin folds and a 28-day test window; MAE, RMSE, and MAPE are computed, and the naive lag-7 forecast is used as a baseline. The model with the lowest mean validation MAPE is selected per SKU, refit on all history, and used to generate a 28-day forecast with an 80% prediction interval derived from backtest residuals. The inventory layer converts the forecast into safety stock, reorder point, days of cover, recommended order quantity, and stockout/overstock status. A Flask API and SQLite store persist runs, while a React dashboard exposes store-owner and analyst views."))
    story.append(P("The literature maps directly onto these design choices. The comparison of four model families is supported by evidence that no single paradigm is universally best [4] and that hybrid or stacked models can improve accuracy [2], [3], [8]. The analyst view, which explains model choice and validation, follows the interpretability emphasis in [2] and [5]. The inventory layer reflects the integrated view in [1] and [8], where forecasts are judged by stock outcomes rather than accuracy alone. The causal stockout correction responds to the data-quality risks identified in [12]. The treatment of slow-moving SKUs is motivated by the intermittent-demand literature [9]-[11]."))
    story.append(P("On the current prototype, the selected models achieved a mean validation MAPE of 14.47% against 29.24% for the naive lag-7 baseline, a 14.77-point and 50.5% reduction in error. Random Forest was selected for 13 SKUs, ARIMA for 10, Prophet for 7, and XGBoost for 6. The store snapshot contains 7 critical SKUs, 2 overstocked SKUs, and 27 healthy SKUs, with an inventory value of about $70,601 and a 28-day demand of 97,972 units. These are prototype results on a synthetic dataset, not a published benchmark; they demonstrate that per-SKU selection can outperform a simple baseline while producing actionable inventory signals."))
    story.extend(caption("Table II", "Prototype results on the 36-SKU synthetic dataset"))
    story.append(KeepTogether([results_table()]))
    story.append(Spacer(1, 4))
    if FIG.exists():
        img = ImageReader(str(FIG))
        iw, ih = img.getSize()
        width = 3.2 * inch
        height = width * ih / iw
        story.append(KeepTogether([
            Image(str(FIG), width=width, height=height),
            Paragraph("Fig. 1. Mean validation MAPE of the four candidate models on the prototype, compared with the naive lag-7 baseline.", CAPC),
        ]))
    story.append(P("The prototype also exposes limitations that mirror the research gaps. It forecasts a single store and does not reconcile SKU forecasts into a hierarchy; it uses a fixed 28-day horizon and three folds; it assumes one supplier lead time per SKU; and its inventory parameters are synthetic. Low-volume cat litter is the hardest SKU, with negative R2 despite a better MAPE than the baseline, which is consistent with the intermittent-demand challenge [9]-[11]. These limitations define the next stage of the work rather than invalidating the current design."))

    story.append(H("VI. Conclusion and Future Scope"))
    story.append(P("This review synthesized 12 recent studies on machine-learning-based demand forecasting and inventory optimization. The evidence supports hybrid and ensemble forecasting, integrated forecast-inventory decision-making, hierarchical reconciliation, specialized intermittent-demand models, and data-quality governance. It also shows that reported accuracy is difficult to compare across studies and that per-SKU validation, censored-demand handling, uncertainty-aware inventory, and reproducible deployment remain open problems."))
    story.append(P("The project under review applies these lessons in a complete prototype: four model families are compared per SKU with walk-forward validation, forecasts are converted into safety-stock and reorder recommendations, and the results are exposed through a web dashboard. Future work will extend the prototype to hierarchical reconciliation, intermittent-demand models, probabilistic inventory policies, real or multi-store data, drift monitoring, and production deployment."))

    story.append(H("References"))
    refs = [
        "[1] Y. Yang, M. Wang, J. Wang, P. Li, and M. Zhou, \"Multi-agent deep reinforcement learning for integrated demand forecasting and inventory optimization in sensor-enabled retail supply chains,\" Sensors, vol. 25, no. 8, p. 2428, 2025, doi: 10.3390/s25082428.",
        "[2] M. A. Jahin, A. Shahriar, and M. A. Amin, \"MCDFN: Supply chain demand forecasting via an explainable multi-channel data fusion network model,\" Evolutionary Intelligence, vol. 18, no. 3, p. 66, 2025, doi: 10.1007/s12065-025-01053-7.",
        "[3] S. Praveena and S. P. Devi, \"Optimizing retail operations through hybrid machine learning and deep learning techniques in demand forecasting,\" Cybernetics & Systems, vol. 57, no. 1, pp. 1-43, 2025, doi: 10.1080/01969722.2025.2583968.",
        "[4] J.-H. Kim and N.-W. Cho, \"Hybrid clustering for retail demand forecasting: Combining rule-based and machine learning methods,\" Forecasting, vol. 8, no. 3, p. 37, 2026, doi: 10.3390/forecast8030037.",
        "[5] A. K. Feda and E. Çağlar, \"A metaheuristic-optimized extreme learning machine with SHAP-driven interpretability for retail demand forecasting,\" Discover Computing, vol. 29, no. 1, p. 257, 2026, doi: 10.1007/s10791-026-10075-3.",
        "[6] G. Hu, C. D. Giurcăneanu, Q. Chang, and Y. Yu, \"A graph neural network-based framework for hierarchical time series forecasting in retail,\" Knowledge-Based Systems, vol. 350, p. 116565, 2026, doi: 10.1016/j.knosys.2026.116565.",
        "[7] Z. Wang, S. Wang, W. Cao, and F. Yang, \"Robust optimal reconciliation for hierarchical time series forecasting with M-estimation,\" Journal of Forecasting, vol. 46, no. 1, pp. 172-193, 2026, doi: 10.1002/for.70216.",
        "[8] C. Anusha and S. Maiti, \"Optimizing retail inventory and sales through advanced time series forecasting using fine tuned PrGB regressor,\" IEEE Access, vol. 13, pp. 165328-165341, 2025, doi: 10.1109/ACCESS.2025.3605229.",
        "[9] N. Paranthaman, H. N. Perera, N. T. Thalagala, and D. Kosgoda, \"Evaluating intermittent demand forecasting techniques for spare part supply chains,\" IFAC-PapersOnLine, vol. 59, no. 10, pp. 136-141, 2025, doi: 10.1016/j.ifacol.2025.09.025.",
        "[10] S. Mirshahi, T. Falatouri, M. Nasseri, P. Brandtner, and Z. K. Oplatková, \"Two-step framework for intermittent demand forecasting,\" Procedia Computer Science, vol. 278, pp. 648-654, 2026, doi: 10.1016/j.procs.2026.03.035.",
        "[11] I. Tsantilis, P. G. Giannopoulos, T. K. Dasaklis, and C. Patsakis, \"A novel tokenization-free GPT-2 mechanism for intermittent demand forecasting,\" IEEE Access, 2026, doi: 10.1109/ACCESS.2026.3730371.",
        "[12] L.-A. Pietersen and R. J. Rudman, \"Data-related risks for the use of machine learning in retail customer demand forecasting,\" South African Journal of Business Management, vol. 56, no. 1, 2025, doi: 10.4102/sajbm.v56i1.4766.",
    ]
    for ref in refs:
        story.append(Paragraph(esc(ref), REF))
    return story


def on_page(canvas, doc):
    canvas.saveState()
    canvas.setFont(PDF_FONT, 8)
    canvas.drawCentredString(PAGE_W / 2, 0.9 * cm, str(doc.page))
    canvas.restoreState()


def build():
    doc = BaseDocTemplate(str(PDF), pagesize=A4,
                          leftMargin=LEFT, rightMargin=RIGHT,
                          topMargin=TOP, bottomMargin=BOTTOM,
                          title="Recent Advances in Machine Learning-Based Demand Forecasting and Inventory Optimization for Retail Supply Chains: A Review",
                          author="Suchit Manthen, Tejas Khaire, Hitesh Chaudhari")

    body_height_first = PAGE_H - TOP - TITLE_H - 6 - BOTTOM
    body_height_later = PAGE_H - TOP - BOTTOM
    first = PageTemplate(
        id="first",
        frames=[
            Frame(LEFT, PAGE_H - TOP - TITLE_H, BODY_W, TITLE_H, id="title", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(LEFT, BOTTOM, COL_W, body_height_first, id="left", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(LEFT + COL_W + GUTTER, BOTTOM, COL_W, body_height_first, id="right", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        ],
        onPage=on_page,
    )
    later = PageTemplate(
        id="later",
        frames=[
            Frame(LEFT, BOTTOM, COL_W, body_height_later, id="left", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
            Frame(LEFT + COL_W + GUTTER, BOTTOM, COL_W, body_height_later, id="right", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0),
        ],
        onPage=on_page,
    )
    doc.addPageTemplates([first, later])
    doc.build(build_story())
    print("Wrote", PDF)
    print("PAGES", doc.page)


if __name__ == "__main__":
    build()
