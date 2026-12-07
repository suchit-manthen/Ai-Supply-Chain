# StockSense LaTeX report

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
`\studentname`, `\rollnumber`, `\guidename`, `\collegename`,
`\deptname` and `\academicyear`.

## Regenerate

From the backend folder:

```powershell
.\venv\Scripts\python.exe ..\report\generate_report.py
```
