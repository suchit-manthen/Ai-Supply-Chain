# Report Change Log

## 1. Deliverables

- `AI_Supply_Chain_Final_Report.pdf` — formatted report, 80 pages (8 preliminary pages + 72 chapter/reference/appendix pages).
- `AI_Supply_Chain_Final_Report.docx` — editable Word report with automatic TOC, figure list, graph list, and table list fields.
- `AI_Supply_Chain_Report_Source/` — content model and build scripts used to generate both files.
- `Diagrams/` — individual high-resolution figures and equation images.
- `Report_Change_Log.md` — this file.

The original `AI_Supply_Chain_Report_Preview (1).pdf` was not modified.

## 2. Starting Point

The revision used the existing 58-page project report, the official Stage I contents document, and the professor's handwritten feedback as the primary sources. Useful existing content was preserved and expanded. New material was added only where the official structure or the feedback required it.

## 3. Page Numbering and First Three Pages

The first three preliminary pages are prepared separately by the student. The generated report starts with the Abstract.

- Preliminary pages use lowercase Roman numerals starting at **iv**, assuming the student's first three pages occupy i–iii.
- Chapter 1 starts at Arabic page **1**.
- If the student's first three pages use a different numbering convention, the starting number in the first section needs to be adjusted.

## 4. Chapter-Wise Changes

### Preliminary pages

- Abstract rewritten and expanded with the 24-SKU / 1,096-day / 26,304-record dataset, the four models, the reported Random Forest result, and the synthetic-data limitation.
- Table of Contents generated with all entries in capitals.
- List of Abbreviations added.
- List of Figures, List of Graphs, and List of Tables generated with page numbers.

### Chapter 1 — Introduction

- 1.2 Background and Motivation converted to bullet points.
- Language simplified and the motivation for forecasting and inventory optimization explained in more detail.
- Aim, objectives, scope, applications, and report organization expanded.
- The 24-SKU Stage I scope and the synthetic-data limitation are stated clearly.

### Chapter 2 — Literature Survey

- Square-bracket citations `[1]`–`[17]` used throughout.
- A summary added for every reviewed paper, including the research problem, method, findings, and limitations.
- Foundational works [1]–[5] preserved and distinguished from recent research [6]–[17].
- Comparative table (Table 2.2) and summary of method families (Table 2.1) added.
- Research gaps stated as a separate section.
- No paper, author, DOI, or result was invented.

### Chapter 3 — Problem Statement and Definition

- Problem definition and detailed problem statement expanded.
- Limitations of the manual/spreadsheet process explained.
- Need for the proposed system, stakeholders/actors table, feasibility study, and expected outcomes added.

### Chapter 4 — Software Requirement Specification

- Purpose and scope of the SRS expanded.
- User requirements, functional requirements, and non-functional requirements presented as tables.
- Hardware requirements added with minimum, recommended, and deployment columns.
- Software requirements table explains why each framework is needed, its role, and the module that depends on it.
- Detailed use cases added for Manager, ML Analyst, and Administrator.

### Chapter 5 — Project Requirement Specification

- Hardware requirements detailed and separated into development and deployment.
- Software/technology stack, tools, frameworks, and libraries explained.
- Dataset requirements and schema table added.
- Development/testing environment and indicative resource/cost table added.

### Chapter 6 — Proposed System Architecture

- Architecture explained layer by layer and component by component.
- DFD Level 0 and Level 1 added with explanations.
- 22-step system flowchart added with validation and inventory decision branches.
- Input/output specifications and advantages added.
- Implemented prototype components and proposed Stage II components are distinguished.

### Chapter 7 — High-Level and Detailed Design

- Use case, class, sequence, activity, ER, DFD Level 2, and component-level diagrams added.
- DFD Level 2 focuses on Inventory Planning, including forecast aggregation, lead-time demand, safety stock, reorder point, inventory position, threshold comparison, risk, recommendation, storage, and human review.
- Database design table and algorithm design discussion added.
- Models, methods, and techniques summarized in a table.

### Chapter 8 — System Implementation and Code Documentation

- Implementation overview, technology stack, and methodology expanded.
- Nine numbered equations added: rolling mean, MAE, RMSE, MAPE, lead-time demand, safety stock, reorder point, inventory position, and EOQ.
- Every equation is followed by an explanation of its variables and its use in the project.
- SARIMA, Prophet, Random Forest, XGBoost, walk-forward validation, model selection, and inventory planning explained.
- Module-wise implementation table added.
- Representative code segments for feature engineering, metrics, inventory, API, and dashboard added.
- Implementation challenges and Stage I coding progress documented.

### Chapter 9 — Testing and Test Cases

- Testing strategy and test requirements expanded.
- Test-case table includes Test ID, scenario, input/precondition, expected result, actual result, and status.
- Executed tests are distinguished from proposed tests.
- The backend pytest suite was executed and completed with exit code 0.
- Cases that were not executed are marked as proposed or Stage II.
- Testing tools table added.

### Chapter 10 — Proposed GUI, Working Modules and Experimental Results

- GUI modules described in a table.
- Six interface figures added and explained: sign-in, manager dashboard, SKU forecast/inventory plan, ML analyst comparison, data-quality report, and review/override panel.
- Illustrative or proposed screens are labelled as such.
- Experimental setup documented: 24 SKUs, 1,096 days, 26,304 records, four models, 160-day test window.
- Results table and graph added: SARIMA 22.25 / 25.48%, Prophet 17.41 / 19.32%, Random Forest 12.89 / 15.61%, XGBoost 13.18 / 15.89%.
- Analysis and limitations added, including the synthetic-data limitation and the difference between forecast accuracy and business cost.

### Chapter 11 — Project Planning and Management

- Work breakdown structure and milestone table added.
- 12-month Gantt chart added.
- Task allocation for Suchit, Tejas, and Hitesh added.
- Stage I completed work and Stage II planned work separated.
- Risk register added with Risk ID, description, probability, impact, severity, and mitigation, followed by a narrative explanation.

### Chapter 12 — Conclusion and Future Scope

- Summary, conclusion, limitations, and future enhancements added.
- Limitations include synthetic data, fixed test window, single-store scope, demo authentication, and the absence of business-cost evaluation.

### References

- IEEE numbered references [1]–[22] added.
- Every in-text citation has a matching reference.
- Foundational references and recent research are both included.
- No DOI or publication detail was fabricated.

### Appendices

- Appendix A: plagiarism report placeholder; no similarity check was claimed.
- Appendix B: base paper identification and a verified list of related papers with DOIs; full texts are not reproduced due to copyright.
- Appendix C: hardware/tools table.
- Appendix D: published paper/certificate placeholder.
- Appendix E: supporting documents, dataset schema reference, API endpoint list, and test log reference.

## 5. Professor Feedback Mapping

| Feedback item | Where implemented |
|---|---|
| NASHIK in capitals | Header, institutional affiliation, and report title references |
| Index/Table of Contents all capitals | PDF TOC entries and DOCX TOC styles |
| Add gap in signature sections | Student-prepared first three pages; no signature block is generated |
| Remove unnecessary bold | Body text is normal; bold is limited to headings, table headers, and captions |
| Section 1.2: bullets instead of numbering | Section 1.2 uses bullet points |
| Square brackets in literature survey | Chapter 2 uses [1]–[17] |
| Abstract of every paper | Chapter 2 paper-by-paper summaries |
| Software requirements and use cases | Chapter 4, Tables 4.2–4.8 |
| Increase points in flowchart | 22-step flowchart, Figure 6.4 |
| Hardware system requirements | Sections 4.6 and 5.1 |
| Use of easy language | Whole report edited for simpler academic English |
| System architecture detail | Sections 6.2–6.3 and Figure 6.1 |
| DFD Level 2 | Section 7.7 and Figure 7.6 |
| Flow diagram / activity diagram | 22-step flowchart (Figure 6.4) and UML activity diagram (Figure 7.4) |
| Numbering in equations | Equations (1)–(9) in Section 8.4 |
| Explanation to equations | Explanation after every equation |
| Explain coding and algorithm | Sections 8.4–8.6 |
| Test cases and which were executed | Chapter 9 and Table 9.2 |
| Gantt chart | Section 11.3 and Figure 11.1 |
| 12 months development | Sections 11.1–11.3 |
| Explain risk table | Section 11.7 and Table 11.4 |
| Explain GUI screenshots | Section 10.3 |
| Square brackets | IEEE citations throughout |
| Base paper | Appendix B |

## 6. Technical Accuracy Notes

- The Stage I report preserves the documented 24-SKU experiment: 1,096 days, 2022–2024, 26,304 SKU-day records before warm-up rows are removed.
- Reported results: SARIMA MAE 22.25 / MAPE 25.48%; Prophet 17.41 / 19.32%; Random Forest 12.89 / 15.61%; XGBoost 13.18 / 15.89%.
- The current repository contains an extended 36-SKU demonstration catalogue. The report notes this but does not use it to replace the Stage I 24-SKU results.
- The Stage I prototype is described as using Flask and SQLite. PostgreSQL is described as the proposed production database, not as an implemented component.
- The login is described as a client-side demo role gate, not production authentication.
- The report does not claim reduced stockout cost, improved fill rate, or lower inventory cost; those outcomes require a policy simulation or field measurement.
- The report does not claim that the document has passed a plagiarism checker.

## 7. Build and Verification

Build source:

```bat
cd backend
venv\Scripts\activate
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\diagrams.py
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\equations.py
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\build_pdf.py
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\build_docx.py
```

Verification performed:

- PDF: 80 pages, front matter and chapter page numbering checked, TOC and lists checked, figures/tables/equations spot-checked page by page.
- DOCX: two sections with lower-Roman and decimal page numbering, 14 chapter-level headings, 93 section-level headings, 44 tables, 28 embedded images, TOC/figure/graph/table fields present, and `updateFields` set so Word refreshes the fields on open.
- Backend automated test suite executed with exit code 0.

## 8. Known Limitations

- The plagiarism report, full base-paper texts, and certificates are not available and are left as clearly labelled placeholders.
- Word COM automation is not reliable in this environment, so the PDF was rendered with ReportLab rather than Word or LaTeX.
- The DOCX TOC and lists are Word fields; they need one field update in Microsoft Word to populate final page numbers.
- The report uses interface mockups for screens that are proposed for Stage II; those figures are explicitly labelled as illustrative or proposed.

## 9. Post-Review Polish Pass

The following fixes were made after the first PDF review:

- **List formatting:** bullet and numbered lists now use tight hanging indents, so the marker is close to the text instead of leaving a large gap.
- **Equation sizing:** equations are capped at approximately 3.2 in wide and 0.6 in tall in the PDF (3.0 in / 0.65 in in the DOCX), so they remain readable without overwhelming the body text.
- **Diagram fonts:** architecture, DFD, UML, flowchart, Gantt, results, and GUI diagrams were regenerated with larger, better-proportioned text.
- **Arrow alignment:** architecture, DFD, and component connectors now start and end on exact box edges; the redundant dangling “persist” arrow was removed.
- **Component diagram:** redesigned as a clean, layered top-to-bottom flow with orthogonal connectors and aligned arrowheads.
- **DFD text overflow:** explicit line breaks are preserved, long labels were split into deliberate multi-line blocks, and box widths/fonts were adjusted so labels stay inside their shapes.
- **GUI mockups:** rendered at a smaller canvas so the text is legible when the figure is placed in the report.
- **Rebuild:** the PDF and DOCX were rebuilt from the final content and assets.
