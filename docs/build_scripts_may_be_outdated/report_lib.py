"""NMIMS Design Experience report scaffolding: A4, Times New Roman 12/1.5,
margins L1.5" T/B/R 1", header (title left | academic year right), footer
(page number right), Roman front matter then decimal main body."""
from docx import Document
from docx.shared import Pt, Inches, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_BREAK
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

TITLE = "AI-Assisted Fibroid Mapping on MRI"
YEAR = "2026–27"
BODY_PT, LS = 12, 1.5
INK = RGBColor(0, 0, 0)
GREY = RGBColor(0x55, 0x55, 0x55)


# ── low-level xml helpers ────────────────────────────────────────────
def _el(tag, **attrs):
    e = OxmlElement(tag)
    for k, v in attrs.items():
        e.set(qn("w:" + k), v)
    return e


def page_field(par):
    """Insert a { PAGE } field."""
    r = par.add_run()
    r._r.append(_el("w:fldChar", fldCharType="begin"))
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve")
    it.text = " PAGE "
    r._r.append(it)
    r._r.append(_el("w:fldChar", fldCharType="end"))
    r.font.name = "Times New Roman"; r.font.size = Pt(10)
    return r


def set_pgnum(section, fmt, start=None):
    """fmt: 'decimal' | 'lowerRoman' | None (no numbering restart)."""
    sectPr = section._sectPr
    for old in sectPr.findall(qn("w:pgNumType")):
        sectPr.remove(old)
    attrs = {"fmt": fmt}
    if start is not None:
        attrs["start"] = str(start)
    sectPr.append(_el("w:pgNumType", **attrs))


def shade(cell, hexcolor):
    cell._tc.get_or_add_tcPr().append(_el("w:shd", val="clear", color="auto", fill=hexcolor))


def cell_text(cell, text, size=10.5, bold=False, align=None, color=INK):
    cell.text = ""
    par = cell.paragraphs[0]
    par.paragraph_format.space_before = Pt(2)
    par.paragraph_format.space_after = Pt(2)
    par.paragraph_format.line_spacing = 1.0
    if align:
        par.alignment = align
    run = par.add_run(str(text))
    run.font.name = "Times New Roman"; run.font.size = Pt(size)
    run.font.bold = bold; run.font.color.rgb = color
    return par


# ── document ─────────────────────────────────────────────────────────
class Report:
    def __init__(self):
        self.doc = Document()
        self.fig_no = {}
        self.tab_no = {}
        self.figures = []   # (label, caption)
        self.tables = []
        self._style()
        self._first_section()

    def _style(self):
        st = self.doc.styles["Normal"]
        st.font.name = "Times New Roman"
        st.font.size = Pt(BODY_PT)
        st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
        pf = st.paragraph_format
        pf.line_spacing = LS
        pf.space_after = Pt(6)
        pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def _page(self, section):
        section.page_width = Mm(210); section.page_height = Mm(297)
        section.left_margin = Inches(1.5)
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.right_margin = Inches(1)
        section.header_distance = Inches(0.5)
        section.footer_distance = Inches(0.5)

    def _first_section(self):
        s = self.doc.sections[0]
        self._page(s)
        set_pgnum(s, "decimal", 1)
        # cover/certificate section carries no header or footer text
        for p in list(s.header.paragraphs) + list(s.footer.paragraphs):
            p.text = ""

    def _decorate(self, section, with_header=True):
        section.header.is_linked_to_previous = False
        section.footer.is_linked_to_previous = False
        width = section.page_width - section.left_margin - section.right_margin
        if with_header:
            h = section.header.paragraphs[0]
            h.text = ""
            h.paragraph_format.tab_stops.clear_all()
            h.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
            r = h.add_run(f"{TITLE}\t{YEAR}")
            r.font.name = "Times New Roman"; r.font.size = Pt(10)
            pbdr = h._p.get_or_add_pPr()
            bd = OxmlElement("w:pBdr")
            bd.append(_el("w:bottom", val="single", sz="4", space="4", color="999999"))
            pbdr.append(bd)
        f = section.footer.paragraphs[0]
        f.text = ""
        f.paragraph_format.tab_stops.clear_all()
        f.paragraph_format.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT)
        f.add_run("\t")
        page_field(f)

    def new_section(self, fmt, start, with_header=True):
        s = self.doc.add_section(WD_SECTION.NEW_PAGE)
        self._page(s)
        set_pgnum(s, fmt, start)
        self._decorate(s, with_header)
        return s

    # ── blocks ──────────────────────────────────────────────────────
    def p(self, text="", size=BODY_PT, bold=False, italic=False,
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=6, ls=LS,
          color=INK, indent=0):
        par = self.doc.add_paragraph()
        par.alignment = align
        pf = par.paragraph_format
        pf.space_before = Pt(before); pf.space_after = Pt(after)
        pf.line_spacing = ls
        if indent:
            pf.left_indent = Inches(indent)
        if text:
            r = par.add_run(text)
            r.font.name = "Times New Roman"; r.font.size = Pt(size)
            r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = color
        return par

    def rich(self, parts, size=BODY_PT, align=WD_ALIGN_PARAGRAPH.JUSTIFY, after=6):
        """parts: list of (text, bold, italic)"""
        par = self.doc.add_paragraph(); par.alignment = align
        par.paragraph_format.space_after = Pt(after)
        par.paragraph_format.line_spacing = LS
        for t, b, i in parts:
            r = par.add_run(t)
            r.font.name = "Times New Roman"; r.font.size = Pt(size)
            r.font.bold = b; r.font.italic = i
        return par

    def bullets(self, items, size=BODY_PT, indent=0.3):
        for it in items:
            par = self.doc.add_paragraph(style="List Bullet")
            par.paragraph_format.left_indent = Inches(indent + 0.25)
            par.paragraph_format.space_after = Pt(4)
            par.paragraph_format.line_spacing = LS
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            if isinstance(it, tuple):
                lead, rest = it
                r = par.add_run(lead); r.font.bold = True
                r.font.name = "Times New Roman"; r.font.size = Pt(size)
                r2 = par.add_run(rest)
                r2.font.name = "Times New Roman"; r2.font.size = Pt(size)
            else:
                r = par.add_run(it)
                r.font.name = "Times New Roman"; r.font.size = Pt(size)

    def page_break(self):
        self.doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    # ── headings ────────────────────────────────────────────────────
    def chapter(self, num, title):
        self.page_break()
        for txt, sz in ((f"Chapter {num}", 18), (title, 18)):
            par = self.doc.add_paragraph()
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            par.paragraph_format.space_after = Pt(4 if sz == 18 and txt.startswith("Chapter") else 16)
            par.paragraph_format.line_spacing = 1.0
            r = par.add_run(txt)
            r.font.name = "Times New Roman"; r.font.size = Pt(sz); r.font.bold = True
        self.cur_ch = num
        self.fig_no[num] = 0; self.tab_no[num] = 0

    def section_h(self, num, title):
        par = self.doc.add_paragraph()
        pf = par.paragraph_format
        pf.space_before = Pt(14); pf.space_after = Pt(6); pf.line_spacing = 1.0
        pf.keep_with_next = True
        r = par.add_run(f"{num} {title}")
        r.font.name = "Times New Roman"; r.font.size = Pt(14); r.font.bold = True

    def subsection_h(self, num, title):
        par = self.doc.add_paragraph()
        pf = par.paragraph_format
        pf.space_before = Pt(10); pf.space_after = Pt(4); pf.line_spacing = 1.0
        pf.keep_with_next = True
        r = par.add_run(f"{num} {title}")
        r.font.name = "Times New Roman"; r.font.size = Pt(12); r.font.bold = True

    def plain_h(self, title, size=16, align=WD_ALIGN_PARAGRAPH.CENTER, after=12):
        par = self.doc.add_paragraph(); par.alignment = align
        par.paragraph_format.space_after = Pt(after)
        par.paragraph_format.line_spacing = 1.0
        r = par.add_run(title)
        r.font.name = "Times New Roman"; r.font.size = Pt(size); r.font.bold = True
        return par

    # ── figures and tables ──────────────────────────────────────────
    def figure(self, path, caption, width=5.6, label=None):
        par = self.doc.add_paragraph(); par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.space_before = Pt(8); par.paragraph_format.space_after = Pt(4)
        par.paragraph_format.line_spacing = 1.0
        par.add_run().add_picture(path, width=Inches(width))
        if label is None:
            self.fig_no[self.cur_ch] += 1
            label = f"Fig. {self.cur_ch}.{self.fig_no[self.cur_ch]}"
        cap = self.doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_after = Pt(12); cap.paragraph_format.line_spacing = 1.0
        r = cap.add_run(f"{label}: {caption}")
        r.font.name = "Times New Roman"; r.font.size = Pt(10)
        self.figures.append((label, caption))
        return label

    def table(self, caption, header, rows, widths=None, label=None,
              size=10.5, head_fill="D9D9D9", align_body=None):
        if label is None:
            self.tab_no[self.cur_ch] += 1
            label = f"Table {self.cur_ch}.{self.tab_no[self.cur_ch]}"
        cap = self.doc.add_paragraph(); cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cap.paragraph_format.space_before = Pt(10); cap.paragraph_format.space_after = Pt(4)
        cap.paragraph_format.line_spacing = 1.0; cap.paragraph_format.keep_with_next = True
        r = cap.add_run(f"{label}: {caption}")
        r.font.name = "Times New Roman"; r.font.size = Pt(10)

        t = self.doc.add_table(rows=1, cols=len(header))
        t.style = "Table Grid"
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        for i, h in enumerate(header):
            cell_text(t.rows[0].cells[i], h, size=size, bold=True,
                      align=WD_ALIGN_PARAGRAPH.CENTER)
            shade(t.rows[0].cells[i], head_fill)
        for row in rows:
            cells = t.add_row().cells
            for i, v in enumerate(row):
                a = None
                if align_body and align_body[i] == "c":
                    a = WD_ALIGN_PARAGRAPH.CENTER
                cell_text(cells[i], v, size=size, align=a)
        if widths:
            for ri in range(len(t.rows)):
                for ci, w in enumerate(widths):
                    t.rows[ri].cells[ci].width = Inches(w)
        self.doc.add_paragraph().paragraph_format.space_after = Pt(6)
        self.tables.append((label, caption))
        return label

    def summary(self, text):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = par.paragraph_format
        pf.space_before = Pt(14); pf.space_after = Pt(6); pf.line_spacing = LS
        pf.left_indent = Inches(0.25)
        r = par.add_run("Chapter summary. ")
        r.font.name = "Times New Roman"; r.font.size = Pt(BODY_PT); r.font.bold = True
        r2 = par.add_run(text)
        r2.font.name = "Times New Roman"; r2.font.size = Pt(BODY_PT); r2.font.italic = True

    def save(self, path):
        self.doc.save(path)
