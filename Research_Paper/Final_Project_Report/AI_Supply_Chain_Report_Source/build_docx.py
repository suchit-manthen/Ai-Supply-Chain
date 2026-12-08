"""Build the editable DOCX report from the shared content model."""
from __future__ import annotations

import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Inches, Pt, RGBColor
from PIL import Image as PILImage

import content

BASE = Path(__file__).resolve().parent.parent
ASSETS = BASE / "Diagrams"
OUT = BASE / "AI_Supply_Chain_Final_Report.docx"


def set_run_font(run, name="Times New Roman", size=None, bold=None, italic=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if italic is not None:
        run.font.italic = italic
    if color is not None:
        run.font.color.rgb = color


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def remove_table_borders(table):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "nil")
        borders.append(element)
    tbl_pr.append(borders)


def add_field(paragraph, instruction, placeholder):
    run = paragraph.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = instruction
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = placeholder
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_sep)
    run._r.append(text)
    run._r.append(fld_end)


def add_page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_field(paragraph, "PAGE", "1")


def set_page_number_format(section, fmt, start):
    sect_pr = section._sectPr
    pg_num = sect_pr.find(qn("w:pgNumType"))
    if pg_num is None:
        pg_num = OxmlElement("w:pgNumType")
        sect_pr.append(pg_num)
    pg_num.set(qn("w:fmt"), fmt)
    pg_num.set(qn("w:start"), str(start))


def add_header_footer(section):
    header = section.header
    header.is_linked_to_previous = False
    p = header.paragraphs[0]
    p.text = ""
    p.paragraph_format.tab_stops.add_tab_stop(Inches(6.0), WD_TAB_ALIGNMENT.RIGHT)
    r = p.add_run("AI-Based Supply Chain Management: Demand Forecasting and Inventory Optimization")
    set_run_font(r, size=8)
    r2 = p.add_run("\tLoGMIEER, NASHIK")
    set_run_font(r2, size=8)
    p_pr = p._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "2")
    bottom.set(qn("w:color"), "808080")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)
    footer = section.footer
    footer.is_linked_to_previous = False
    add_page_number(footer.paragraphs[0])


def setup_styles(doc):
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    normal.font.size = Pt(12)
    normal.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal.paragraph_format.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    normal.paragraph_format.first_line_indent = Inches(0.25)
    normal.paragraph_format.space_after = Pt(5)

    h1 = styles["Heading 1"]
    h1.font.name = "Times New Roman"
    h1._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    h1.font.size = Pt(16)
    h1.font.bold = True
    h1.font.color.rgb = RGBColor(0, 0, 0)
    h1.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    h1.paragraph_format.space_before = Pt(0)
    h1.paragraph_format.space_after = Pt(14)
    h1.paragraph_format.keep_with_next = True

    h2 = styles["Heading 2"]
    h2.font.name = "Times New Roman"
    h2._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    h2.font.size = Pt(14)
    h2.font.bold = True
    h2.font.color.rgb = RGBColor(0, 0, 0)
    h2.paragraph_format.space_before = Pt(12)
    h2.paragraph_format.space_after = Pt(6)
    h2.paragraph_format.keep_with_next = True

    h3 = styles["Heading 3"]
    h3.font.name = "Times New Roman"
    h3._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
    h3.font.size = Pt(12)
    h3.font.bold = True
    h3.font.color.rgb = RGBColor(0, 0, 0)
    h3.paragraph_format.space_before = Pt(10)
    h3.paragraph_format.space_after = Pt(4)
    h3.paragraph_format.keep_with_next = True

    front = styles.add_style("Front Title", WD_STYLE_TYPE.PARAGRAPH)
    front.font.name = "Times New Roman"
    front.font.size = Pt(16)
    front.font.bold = True
    front.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    front.paragraph_format.space_after = Pt(14)

    caption = styles.add_style("Figure Caption", WD_STYLE_TYPE.PARAGRAPH)
    caption.font.name = "Times New Roman"
    caption.font.size = Pt(9)
    caption.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    caption.paragraph_format.space_before = Pt(4)
    caption.paragraph_format.space_after = Pt(10)

    gcap = styles.add_style("Graph Caption", WD_STYLE_TYPE.PARAGRAPH)
    gcap.font.name = "Times New Roman"
    gcap.font.size = Pt(9)
    gcap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    gcap.paragraph_format.space_before = Pt(4)
    gcap.paragraph_format.space_after = Pt(10)

    tcap = styles.add_style("Table Caption", WD_STYLE_TYPE.PARAGRAPH)
    tcap.font.name = "Times New Roman"
    tcap.font.size = Pt(9)
    tcap.font.bold = True
    tcap.paragraph_format.space_before = Pt(8)
    tcap.paragraph_format.space_after = Pt(4)
    tcap.paragraph_format.keep_with_next = True

    ref = styles.add_style("Reference", WD_STYLE_TYPE.PARAGRAPH)
    ref.font.name = "Times New Roman"
    ref.font.size = Pt(9.5)
    ref.paragraph_format.left_indent = Inches(0.25)
    ref.paragraph_format.first_line_indent = Inches(-0.25)
    ref.paragraph_format.space_after = Pt(3)
    ref.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    code = styles.add_style("Code Block", WD_STYLE_TYPE.PARAGRAPH)
    code.font.name = "Courier New"
    code.font.size = Pt(8.5)
    code.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    code.paragraph_format.space_before = Pt(4)
    code.paragraph_format.space_after = Pt(8)

    kw = styles.add_style("Keywords", WD_STYLE_TYPE.PARAGRAPH)
    kw.font.name = "Times New Roman"
    kw.font.size = Pt(11.5)
    kw.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    kw.paragraph_format.space_after = Pt(5)

    for name in ("List Bullet", "List Number"):
        st = styles[name]
        st.font.name = "Times New Roman"
        st.font.size = Pt(12)
        st.paragraph_format.space_after = Pt(3)

    for name, size, indent in (("TOC 1", 11, 0.0), ("TOC 2", 10.5, 0.2), ("TOC 3", 10.5, 0.4)):
        try:
            st = styles[name]
        except KeyError:
            st = styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.font.name = "Times New Roman"
        st.font.size = Pt(size)
        st.font.all_caps = True
        st.paragraph_format.left_indent = Inches(indent)
        st.paragraph_format.space_after = Pt(2)


def add_table(doc, block):
    headers = block["headers"]
    rows = block["rows"]
    widths = block.get("widths")
    total = sum(widths) if widths else len(headers)
    inches = [(w / total) * 6.0 for w in widths] if widths else [6.0 / len(headers)] * len(headers)
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        p = cell.paragraphs[0]
        run = p.add_run(str(header))
        set_run_font(run, size=block["font"], bold=True)
        shade_cell(cell, "D9E2F3")
        cell.width = Inches(inches[i])
    for row in rows:
        cells = table.add_row().cells
        for i, value in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            run = p.add_run(str(value))
            set_run_font(run, size=block["font"])
            cells[i].width = Inches(inches[i])
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    doc.add_paragraph()


def add_equation(doc, block):
    table = doc.add_table(rows=1, cols=2)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    remove_table_borders(table)
    table.columns[0].width = Inches(5.6)
    table.columns[1].width = Inches(0.4)
    cell = table.rows[0].cells[0]
    cell.width = Inches(5.6)
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    img_path = ASSETS / block["image"]
    iw, ih = PILImage.open(img_path).size
    eq_width = iw / 300.0
    eq_height = ih / 300.0
    if eq_width > 4.8:
        eq_width = 4.8
        eq_height = eq_width * ih / iw
    if eq_height > 0.75:
        eq_height = 0.75
        eq_width = eq_height * iw / ih
    p.add_run().add_picture(str(img_path), width=Inches(eq_width))
    cell2 = table.rows[0].cells[1]
    cell2.width = Inches(0.4)
    p2 = cell2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    run = p2.add_run(f"({block['num']})")
    set_run_font(run, size=11)
    p3 = doc.add_paragraph(block["explanation"])
    p3.paragraph_format.space_after = Pt(10)


def add_code(doc, block):
    p = doc.add_paragraph(style="Code Block")
    lines = block["text"].splitlines()
    for i, line in enumerate(lines):
        run = p.add_run(line)
        set_run_font(run, name="Courier New", size=8.5)
        if i < len(lines) - 1:
            run.add_break()
    p_pr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), "F6F8FA")
    p_pr.append(shd)


def add_figure(doc, block, kind):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(str(ASSETS / block["path"]), width=Inches(min(block["width"], 6.0)))
    label = "Figure" if kind == "figure" else "Graph"
    caption_style = "Figure Caption" if kind == "figure" else "Graph Caption"
    cap = doc.add_paragraph(style=caption_style)
    run = cap.add_run(f"{label} {block['num']}: {block['caption']}")
    set_run_font(run, size=9)


def add_abbreviations(doc, items):
    table = doc.add_table(rows=0, cols=2)
    table.style = "Table Grid"
    table.autofit = False
    for abbr, full in items:
        cells = table.add_row().cells
        cells[0].width = Inches(1.2)
        cells[1].width = Inches(4.8)
        r1 = cells[0].paragraphs[0].add_run(abbr)
        set_run_font(r1, size=9.5, bold=True)
        r2 = cells[1].paragraphs[0].add_run(full)
        set_run_font(r2, size=9.5)
    doc.add_paragraph()


def render_blocks(doc, blocks, chapter_mode=False):
    first_chapter = True
    for block in blocks:
        kind = block["t"]
        if kind == "abstract_title":
            doc.add_paragraph("ABSTRACT", style="Front Title")
        elif kind == "toc_title":
            doc.add_paragraph("TABLE OF CONTENTS", style="Front Title")
        elif kind == "toc_placeholder":
            p = doc.add_paragraph()
            add_field(p, 'TOC \\o "1-2" \\h \\z \\u',
                      "Right-click and select Update Field to build the table of contents.")
        elif kind == "list_title":
            doc.add_paragraph(block["text"], style="Front Title")
        elif kind == "figure_list":
            p = doc.add_paragraph()
            add_field(p, 'TOC \\h \\z \\t "Figure Caption,1"',
                      "Right-click and select Update Field to list the figures.")
        elif kind == "graph_list":
            p = doc.add_paragraph()
            add_field(p, 'TOC \\h \\z \\t "Graph Caption,1"',
                      "Right-click and select Update Field to list the graphs.")
        elif kind == "table_list":
            p = doc.add_paragraph()
            add_field(p, 'TOC \\h \\z \\t "Table Caption,1"',
                      "Right-click and select Update Field to list the tables.")
        elif kind == "abbreviations":
            add_abbreviations(doc, block["items"])
        elif kind == "chapter":
            if not first_chapter:
                pass
            first_chapter = False
            doc.add_paragraph(f"CHAPTER {block['num']}: {block['title'].upper()}", style="Heading 1")
        elif kind == "section":
            doc.add_paragraph(f"{block['num']} {block['title']}", style="Heading 2")
        elif kind == "subsection":
            doc.add_paragraph(f"{block['num']} {block['title']}", style="Heading 3")
        elif kind == "p":
            style = "Keywords" if block["text"].startswith("Keywords:") else "Normal"
            doc.add_paragraph(block["text"], style=style)
        elif kind == "bullets":
            for item in block["items"]:
                doc.add_paragraph(item, style="List Bullet")
        elif kind == "numbered":
            for item in block["items"]:
                doc.add_paragraph(item, style="List Number")
        elif kind in ("figure", "graph"):
            add_figure(doc, block, kind)
        elif kind == "table":
            cap = doc.add_paragraph(style="Table Caption")
            run = cap.add_run(f"Table {block['num']}: {block['caption']}")
            set_run_font(run, size=9, bold=True)
            add_table(doc, block)
        elif kind == "equation":
            add_equation(doc, block)
        elif kind == "code":
            if block.get("caption"):
                cap = doc.add_paragraph()
                run = cap.add_run(block["caption"])
                set_run_font(run, size=9, italic=True)
            add_code(doc, block)
        elif kind == "references_title":
            doc.add_paragraph("REFERENCES", style="Heading 1")
        elif kind == "references":
            for item in block["items"]:
                doc.add_paragraph(item, style="Reference")
        elif kind == "appendix_title":
            doc.add_paragraph("APPENDICES", style="Heading 1")
        elif kind == "pagebreak":
            doc.add_page_break()


def main():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(2.54)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    setup_styles(doc)
    add_header_footer(section)
    set_page_number_format(section, "lowerRoman", 4)

    prelim = list(content.PRELIM_BLOCKS)
    while prelim and prelim[-1]["t"] == "pagebreak":
        prelim.pop()
    render_blocks(doc, prelim, chapter_mode=False)

    chapter_section = doc.add_section(WD_SECTION.NEW_PAGE)
    chapter_section.page_width = Cm(21.0)
    chapter_section.page_height = Cm(29.7)
    chapter_section.left_margin = Cm(3.17)
    chapter_section.right_margin = Cm(2.54)
    chapter_section.top_margin = Cm(2.54)
    chapter_section.bottom_margin = Cm(2.54)
    chapter_section.header.is_linked_to_previous = True
    chapter_section.footer.is_linked_to_previous = True
    set_page_number_format(chapter_section, "decimal", 1)

    render_blocks(doc, content.CHAPTER_BLOCKS, chapter_mode=True)

    settings = doc.settings.element
    update = OxmlElement("w:updateFields")
    update.set(qn("w:val"), "true")
    settings.append(update)

    doc.core_properties.title = "AI-Based Supply Chain Management: Demand Forecasting and Inventory Optimization"
    doc.core_properties.author = "Suchit V. Manthen, Tejas V. Khaire, Hitesh D. Chaudhari"
    doc.core_properties.subject = "B.E. AIML Project Stage I Report"
    doc.core_properties.keywords = "supply chain, demand forecasting, inventory optimization, machine learning"

    doc.save(str(OUT))
    print("Wrote", OUT)
    print("Paragraphs:", len(doc.paragraphs))
    print("Tables:", len(doc.tables))
    print("Inline shapes:", len(doc.inline_shapes))


if __name__ == "__main__":
    main()
