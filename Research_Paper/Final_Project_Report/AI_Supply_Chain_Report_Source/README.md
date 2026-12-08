# Report Source and Build Instructions

This folder contains the editable source used to generate:

- `../AI_Supply_Chain_Final_Report.pdf`
- `../AI_Supply_Chain_Final_Report.docx`
- `../Diagrams/` figures and equation images

## Files

| File | Purpose |
|---|---|
| `blocks.py` | Small block helpers for the content model. |
| `content.py` | Assembles the complete report content. |
| `content_front.py` | Abstract, Chapter 1, and front-matter blocks. |
| `content_lit.py` | Chapter 2 (Literature Survey) and Chapter 3 (Problem Statement). |
| `content_mid.py` | Chapters 4–7 (SRS, requirements, architecture, design). |
| `content_back.py` | Chapters 8–12, references, and appendices. |
| `diagrams.py` | Generates all architecture, DFD, UML, flowchart, Gantt, results, and GUI figures. |
| `equations.py` | Generates the numbered equation images. |
| `build_pdf.py` | Builds the formatted PDF (chapters first, prelims second, then merges). |
| `build_docx.py` | Builds the editable DOCX with Word TOC/caption fields. |

## Build

Run from the project's `backend` folder so the existing Python virtual environment is used:

```bat
cd backend
venv\Scripts\activate
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\diagrams.py
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\equations.py
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\build_pdf.py
python ..\Research_Paper\Final_Project_Report\AI_Supply_Chain_Report_Source\build_docx.py
```

Dependencies already used by the project: Python 3.10+, `python-docx`, `reportlab`, `pypdf`, `matplotlib`, and `Pillow`.

## Page Numbering

- Preliminary pages: lowercase Roman, starting at **iv**.
- Chapter 1 onward: Arabic, starting at **1**.

The first three preliminary pages (cover, certificates, acknowledgement) are prepared separately. The generated PDF/DOCX starts with the Abstract. If the first three pages use a different numbering convention, change the starting page number in the first section of the report.

## DOCX Fields

The DOCX contains Word fields for the Table of Contents, List of Figures, List of Graphs, and List of Tables. `w:updateFields` is set so Word refreshes them when the document is opened. If a field does not refresh, right-click it and choose **Update Field**.

## Notes

- The PDF is rendered with ReportLab because Microsoft Word COM automation is unreliable in this environment and no LaTeX engine is installed.
- The report preserves the documented Stage I 24-SKU experiment. The current repository also contains a 36-SKU demonstration catalogue; the report notes this but does not replace the Stage I results.
- Plagiarism report, full base-paper texts, and certificates are not available and are left as clearly labelled placeholders.
