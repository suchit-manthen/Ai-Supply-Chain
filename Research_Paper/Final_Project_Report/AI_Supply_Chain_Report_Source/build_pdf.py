"""Build the formatted PDF report.

Two documents are produced and merged:
  1. chapters.pdf - Chapter 1 through Appendices, Arabic page numbers.
  2. prelims.pdf  - Abstract, TOC, abbreviations and lists, Roman page numbers.
The TOC and lists use the page numbers collected from the chapters PDF.
"""
from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT, TA_RIGHT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import cm, inch
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, Image, KeepTogether,
                                ListFlowable, ListItem, LongTable, PageBreak,
                                PageTemplate, Paragraph, Preformatted, Spacer,
                                Table, TableStyle)

import content

BASE = Path(__file__).resolve().parent.parent
ASSETS = BASE / "Diagrams"
FINAL = BASE / "AI_Supply_Chain_Final_Report.pdf"
CHAPTERS = BASE / "_build_chapters.pdf"
PRELIMS = BASE / "_build_prelims.pdf"

FONT_DIR = Path(r"C:\Windows\Fonts")
try:
    pdfmetrics.registerFont(TTFont("TNR", str(FONT_DIR / "times.ttf")))
    pdfmetrics.registerFont(TTFont("TNR-B", str(FONT_DIR / "timesbd.ttf")))
    pdfmetrics.registerFont(TTFont("TNR-I", str(FONT_DIR / "timesi.ttf")))
    pdfmetrics.registerFont(TTFont("TNR-BI", str(FONT_DIR / "timesbi.ttf")))
    F = "TNR"; FB = "TNR-B"; FI = "TNR-I"
except Exception:
    F = "Times-Roman"; FB = "Times-Bold"; FI = "Times-Italic"

PAGE_W, PAGE_H = A4
LEFT = 3.17 * cm
RIGHT = 2.54 * cm
TOP = 2.54 * cm
BOTTOM = 2.54 * cm
CONTENT_W = PAGE_W - LEFT - RIGHT
HEADER = "AI-Based Supply Chain Management: Demand Forecasting and Inventory Optimization"

BODY = ParagraphStyle("Body", fontName=F, fontSize=12, leading=18, alignment=TA_JUSTIFY,
                      firstLineIndent=18, spaceAfter=5)
ABSTRACT = ParagraphStyle("Abstract", fontName=F, fontSize=11.5, leading=17, alignment=TA_JUSTIFY,
                          spaceAfter=5)
KEYWORDS = ParagraphStyle("Keywords", fontName=F, fontSize=11.5, leading=17, alignment=TA_JUSTIFY,
                          spaceAfter=5)
CHAPTER = ParagraphStyle("Chapter", fontName=FB, fontSize=16, leading=20, alignment=TA_CENTER,
                         spaceBefore=0, spaceAfter=14, keepWithNext=True)
SECTION = ParagraphStyle("Section", fontName=FB, fontSize=14, leading=18, alignment=TA_LEFT,
                         spaceBefore=12, spaceAfter=6, keepWithNext=True)
SUBSECTION = ParagraphStyle("Subsection", fontName=FB, fontSize=12, leading=16, alignment=TA_LEFT,
                            spaceBefore=10, spaceAfter=4, keepWithNext=True)
CAPTION = ParagraphStyle("Caption", fontName=F, fontSize=9, leading=11.5, alignment=TA_CENTER,
                         spaceBefore=4, spaceAfter=10)
TABLE_CAP = ParagraphStyle("TableCap", fontName=FB, fontSize=9, leading=11.5, alignment=TA_LEFT,
                           spaceBefore=8, spaceAfter=4, keepWithNext=True)
EQUATION_EXPL = ParagraphStyle("EqExpl", fontName=F, fontSize=10.5, leading=14, alignment=TA_JUSTIFY,
                               spaceAfter=10)
BULLET = ParagraphStyle("Bullet", parent=BODY, leftIndent=16, firstLineIndent=0,
                        bulletIndent=4, spaceAfter=3)
NUMBER = ParagraphStyle("Number", parent=BODY, leftIndent=22, firstLineIndent=0,
                        bulletIndent=4, spaceAfter=3)
REF = ParagraphStyle("Ref", fontName=F, fontSize=9.5, leading=12, alignment=TA_JUSTIFY,
                     leftIndent=18, firstLineIndent=-18, spaceAfter=3)
CODE = ParagraphStyle("Code", fontName="Courier", fontSize=8.4, leading=10.4,
                      backColor=colors.HexColor("#f6f8fa"), borderColor=colors.HexColor("#d0d5dd"),
                      borderWidth=0.5, borderPadding=5, spaceBefore=4, spaceAfter=8)
TOC0 = ParagraphStyle("TOC0", fontName=FB, fontSize=9.8, leading=13, alignment=TA_LEFT, spaceBefore=2)
TOC1 = ParagraphStyle("TOC1", fontName=F, fontSize=9.5, leading=12.5, alignment=TA_LEFT, leftIndent=16)
TOCP = ParagraphStyle("TOCP", fontName=F, fontSize=9.5, leading=12.5, alignment=TA_RIGHT)
LIST = ParagraphStyle("List", fontName=F, fontSize=9.5, leading=12.5, alignment=TA_LEFT)
LISTP = ParagraphStyle("ListP", fontName=F, fontSize=9.5, leading=12.5, alignment=TA_RIGHT)


def esc(text) -> str:
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def roman(number: int) -> str:
    values = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
              (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    out = ""
    for value, symbol in values:
        while number >= value:
            out += symbol
            number -= value
    return out.lower()


class ReportHeading(Paragraph):
    def __init__(self, text, style, level=0, toc_text=None):
        self.report_level = level
        self.report_text = toc_text or text
        super().__init__(text, style)


class ReportCaption(Paragraph):
    def __init__(self, text, style, kind):
        self.report_kind = kind
        self.report_text = text
        super().__init__(text, style)


class ReportDoc(BaseDocTemplate):
    def __init__(self, filename, collect=False, **kwargs):
        super().__init__(filename, **kwargs)
        self.collect = collect
        self.headings = []
        self.captions = []

    def afterFlowable(self, flowable):
        if not self.collect:
            return
        if hasattr(flowable, "report_level"):
            self.headings.append((flowable.report_level, flowable.report_text, self.page))
        if hasattr(flowable, "report_kind"):
            self.captions.append((flowable.report_kind, flowable.report_text, self.page))


def header_footer(roman_pages=False):
    def draw(canvas, doc):
        canvas.saveState()
        canvas.setFont(F, 8)
        canvas.drawString(LEFT, PAGE_H - 1.35 * cm, HEADER)
        canvas.drawRightString(PAGE_W - RIGHT, PAGE_H - 1.35 * cm, "LoGMIEER, NASHIK")
        canvas.setLineWidth(0.5)
        canvas.line(LEFT, PAGE_H - 1.6 * cm, PAGE_W - RIGHT, PAGE_H - 1.6 * cm)
        page = roman(doc.page + 3) if roman_pages else str(doc.page)
        canvas.drawCentredString(PAGE_W / 2, 1.2 * cm, page)
        canvas.restoreState()
    return draw


def image_flowable(path, width_in):
    full = ASSETS / path
    reader = ImageReader(str(full))
    iw, ih = reader.getSize()
    width = min(width_in * inch, CONTENT_W)
    height = width * ih / iw
    max_height = PAGE_H - TOP - BOTTOM - 30
    if height > max_height:
        height = max_height
        width = height * iw / ih
    return Image(str(full), width=width, height=height)


def equation_image(path, max_width_in=4.8, max_height_in=0.75):
    full = ASSETS / path
    reader = ImageReader(str(full))
    iw, ih = reader.getSize()
    # Render at natural 300 DPI size so 12.5pt math matches 12pt body text uniformly
    width = (iw / 300.0) * inch
    height = (ih / 300.0) * inch
    if width > max_width_in * inch:
        width = max_width_in * inch
        height = width * ih / iw
    if height > max_height_in * inch:
        height = max_height_in * inch
        width = height * iw / ih
    return Image(str(full), width=width, height=height)


def table_style(font_size):
    return ParagraphStyle("cell", fontName=F, fontSize=font_size, leading=font_size * 1.22,
                          alignment=TA_LEFT)
    # end


def make_table(block):
    headers = [Paragraph(esc(h), ParagraphStyle("h", fontName=FB, fontSize=block["font"],
                                                leading=block["font"] * 1.22)) for h in block["headers"]]
    rows = []
    for row in block["rows"]:
        rows.append([Paragraph(esc(cell), table_style(block["font"])) for cell in row])
    data = [headers] + rows
    widths = block.get("widths")
    if widths:
        total = sum(widths)
        col_widths = [w / total * CONTENT_W for w in widths]
    else:
        col_widths = [CONTENT_W / len(headers)] * len(headers)
    table = LongTable(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("LINEABOVE", (0, 0), (-1, 0), 0.8, colors.black),
        ("LINEBELOW", (0, 0), (-1, 0), 0.6, colors.black),
        ("LINEBELOW", (0, -1), (-1, -1), 0.8, colors.black),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 3),
        ("RIGHTPADDING", (0, 0), (-1, -1), 3),
        ("TOPPADDING", (0, 0), (-1, -1), 2.5),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 2.5),
    ]))
    return table


def build_chapters():
    doc = ReportDoc(str(CHAPTERS), pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT,
                    topMargin=TOP, bottomMargin=BOTTOM, collect=True,
                    title="AI-Based Supply Chain Management: Demand Forecasting and Inventory Optimization",
                    author="Suchit V. Manthen, Tejas V. Khaire, Hitesh D. Chaudhari")
    frame = Frame(LEFT, BOTTOM, CONTENT_W, PAGE_H - TOP - BOTTOM, id="body",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="chapter", frames=[frame], onPage=header_footer(False))])

    blocks = content.CHAPTER_BLOCKS
    cleaned = []
    for i, block in enumerate(blocks):
        if block["t"] == "pagebreak" and i + 1 < len(blocks) and blocks[i + 1]["t"] in ("chapter", "appendix_title"):
            continue
        cleaned.append(block)

    story = []
    first_chapter = True
    skip_next = False
    for i, block in enumerate(cleaned):
        if skip_next:
            skip_next = False
            continue
        kind = block["t"]
        if kind == "chapter":
            if not first_chapter:
                story.append(PageBreak())
            first_chapter = False
            toc = f"CHAPTER {block['num']}: {block['title'].upper()}"
            story.append(ReportHeading(
                f"<font size=13>CHAPTER {esc(block['num'])}</font><br/>{esc(block['title'].upper())}",
                CHAPTER, level=0, toc_text=toc))
            story.append(Spacer(1, 6))
        elif kind in ("section", "subsection"):
            text = f"{block['num']} {block['title']}"
            style = SECTION if kind == "section" else SUBSECTION
            level = 1 if kind == "section" else 2
            heading = ReportHeading(esc(text), style, level=level, toc_text=text.upper())
            nxt = cleaned[i + 1] if i + 1 < len(cleaned) else None
            if nxt is not None and nxt["t"] in ("figure", "graph"):
                label = "Figure" if nxt["t"] == "figure" else "Graph"
                cap = f"{label} {nxt['num']}: {nxt['caption']}"
                story.append(KeepTogether([heading, image_flowable(nxt["path"], nxt["width"]),
                                           ReportCaption(esc(cap), CAPTION, label)]))
                skip_next = True
            else:
                story.append(heading)
        elif kind == "p":
            text = block["text"]
            style = KEYWORDS if text.startswith("Keywords:") else BODY
            story.append(Paragraph(esc(text), style))
        elif kind == "bullets":
            for item in block["items"]:
                story.append(Paragraph(esc(item), BULLET, bulletText="-"))
            story.append(Spacer(1, 3))
        elif kind == "numbered":
            for number, item in enumerate(block["items"], 1):
                story.append(Paragraph(esc(item), NUMBER, bulletText=f"{number}."))
            story.append(Spacer(1, 3))
        elif kind in ("figure", "graph"):
            label = "Figure" if kind == "figure" else "Graph"
            cap = f"{label} {block['num']}: {block['caption']}"
            story.append(KeepTogether([image_flowable(block["path"], block["width"]),
                                       ReportCaption(esc(cap), CAPTION, label)]))
        elif kind == "table":
            cap = f"Table {block['num']}: {block['caption']}"
            story.append(ReportCaption(esc(cap), TABLE_CAP, "Table"))
            story.append(make_table(block))
            story.append(Spacer(1, 8))
        elif kind == "equation":
            img = equation_image(block["image"])
            eq_table = Table([[img, Paragraph(f"({block['num']})", ParagraphStyle(
                "eqn", fontName=F, fontSize=11, leading=14, alignment=TA_RIGHT))]],
                colWidths=[CONTENT_W - 38, 38])
            eq_table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                                          ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                          ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                          ("TOPPADDING", (0, 0), (-1, -1), 2),
                                          ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
            story.append(KeepTogether([eq_table]))
            story.append(Paragraph(esc(block["explanation"]), EQUATION_EXPL))
        elif kind == "code":
            if block.get("caption"):
                story.append(Paragraph(f"<i>{esc(block['caption'])}</i>", TABLE_CAP))
            story.append(Preformatted(block["text"], CODE))
        elif kind == "references_title":
            story.append(ReportHeading("REFERENCES", CHAPTER, level=0, toc_text="REFERENCES"))
            story.append(Spacer(1, 6))
        elif kind == "references":
            for item in block["items"]:
                story.append(Paragraph(esc(item), REF))
            story.append(Spacer(1, 8))
        elif kind == "appendix_title":
            story.append(PageBreak())
            story.append(ReportHeading("APPENDICES", CHAPTER, level=0, toc_text="APPENDICES"))
            story.append(Spacer(1, 6))
        elif kind == "pagebreak":
            story.append(PageBreak())
    doc.build(story)
    return doc


def toc_table(headings):
    rows = []
    for level, text, page in headings:
        if level > 1:
            continue
        style = TOC0 if level == 0 else TOC1
        rows.append([Paragraph(esc(text), style), Paragraph(str(page), TOCP)])
    table = LongTable(rows, colWidths=[CONTENT_W - 38, 38])
    table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                ("TOPPADDING", (0, 0), (-1, -1), 1),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return table


def caption_table(captions, kind):
    rows = [[Paragraph(esc(text), LIST), Paragraph(str(page), LISTP)]
            for k, text, page in captions if k == kind]
    if not rows:
        return Paragraph("None.", LIST)
    table = LongTable(rows, colWidths=[CONTENT_W - 38, 38])
    table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 0),
                                ("TOPPADDING", (0, 0), (-1, -1), 1),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 1)]))
    return table


def abbreviation_table(items):
    data = [[Paragraph(esc(a), ParagraphStyle("ab", fontName=FB, fontSize=9.5, leading=12)),
             Paragraph(esc(b), LIST)] for a, b in items]
    table = LongTable(data, colWidths=[1.2 * inch, CONTENT_W - 1.2 * inch])
    table.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                                ("TOPPADDING", (0, 0), (-1, -1), 2),
                                ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return table


def build_prelims(chapters_doc):
    doc = ReportDoc(str(PRELIMS), pagesize=A4, leftMargin=LEFT, rightMargin=RIGHT,
                    topMargin=TOP, bottomMargin=BOTTOM, collect=False)
    frame = Frame(LEFT, BOTTOM, CONTENT_W, PAGE_H - TOP - BOTTOM, id="body",
                  leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate(id="prelim", frames=[frame], onPage=header_footer(True))])

    story = []
    prelim = list(content.PRELIM_BLOCKS)
    while prelim and prelim[-1]["t"] == "pagebreak":
        prelim.pop()
    for block in prelim:
        kind = block["t"]
        if kind == "abstract_title":
            story.append(Paragraph("ABSTRACT", CHAPTER))
        elif kind == "toc_title":
            story.append(Paragraph("TABLE OF CONTENTS", CHAPTER))
        elif kind == "toc_placeholder":
            story.append(toc_table(chapters_doc.headings))
        elif kind == "list_title":
            story.append(Paragraph(esc(block["text"]), CHAPTER))
        elif kind == "figure_list":
            story.append(caption_table(chapters_doc.captions, "Figure"))
        elif kind == "graph_list":
            story.append(caption_table(chapters_doc.captions, "Graph"))
        elif kind == "table_list":
            story.append(caption_table(chapters_doc.captions, "Table"))
        elif kind == "abbreviations":
            story.append(abbreviation_table(block["items"]))
        elif kind == "p":
            text = block["text"]
            style = KEYWORDS if text.startswith("Keywords:") else ABSTRACT
            story.append(Paragraph(esc(text), style))
        elif kind == "pagebreak":
            story.append(PageBreak())
        elif kind == "chapter":
            break
    doc.build(story)
    return doc


def merge():
    writer = PdfWriter()
    for path in (PRELIMS, CHAPTERS):
        reader = PdfReader(str(path))
        for page in reader.pages:
            writer.add_page(page)
    with open(FINAL, "wb") as handle:
        writer.write(handle)


def main():
    chapters_doc = build_chapters()
    prelims_doc = build_prelims(chapters_doc)
    merge()
    print("Wrote", FINAL)
    print("Chapters pages:", chapters_doc.page)
    print("Prelim pages:", prelims_doc.page)
    print("Final pages:", len(PdfReader(str(FINAL)).pages))


if __name__ == "__main__":
    main()
