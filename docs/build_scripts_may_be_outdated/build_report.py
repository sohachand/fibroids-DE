"""Build the NMIMS Design Experience project report."""
import sys
sys.path.insert(0, "/home/claude/fib")
from report_lib import Report, cell_text, shade
import content_front, content_1_3, content_4_6, content_end
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.shared import Pt, Inches
import json, pathlib
_pm = pathlib.Path("/home/claude/fib/pagemap.json")
PAGEMAP = json.loads(_pm.read_text()) if _pm.exists() else {}

OUT = "/home/claude/fib/Fibroid_Mapping_Design_Experience_Report.docx"

R = Report()
content_front.build(R)

# main body: decimal numbering restarts at 1, header appears from here
R.new_section("decimal", 1)
content_1_3.build(R)
content_4_6.build(R)
content_end.build(R)

# ── fill the List of Figures / List of Tables placeholders ──────────
figs = [f for f in R.figures]
tabs = [t for t in R.tables]


def fill(placeholder_text, rows, head, kind):
    """Replace the '[generated]' paragraph with a real table."""
    for par in R.doc.paragraphs:
        if par.text.strip() == placeholder_text:
            body = par._p.getparent()
            idx = list(body).index(par._p)
            t = R.doc.add_table(rows=1, cols=3)
            t.style = "Table Grid"
            for i, h in enumerate(head):
                cell_text(t.rows[0].cells[i], h, size=11, bold=True,
                          align=WD_ALIGN_PARAGRAPH.CENTER)
                shade(t.rows[0].cells[i], "D9D9D9")
            for label, caption in rows:
                cells = t.add_row().cells
                short = caption.split(". ")[0].rstrip(".")
                if len(short) > 110:
                    short = short[:107].rstrip() + "..."
                cell_text(cells[0], label, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)
                cell_text(cells[1], short, size=10.5)
                num = label.split()[-1].rstrip(":")
                pg = PAGEMAP.get(kind, {}).get(num, "—")
                cell_text(cells[2], pg, size=10.5, align=WD_ALIGN_PARAGRAPH.CENTER)
            for ri in range(len(t.rows)):
                for ci, w in enumerate([1.0, 4.1, 0.8]):
                    t.rows[ri].cells[ci].width = Inches(w)
            body.remove(t._tbl)
            body.insert(idx, t._tbl)
            body.remove(par._p)
            return True
    return False


assert fill("[generated]", figs, ["Fig. No.", "Name of the figure", "Page No."], "figs"), "LoF"
assert fill("[generated]", tabs, ["Table No.", "Name of the table", "Page No."], "tabs"), "LoT"

R.save(OUT)
print("saved", OUT)
print(f"figures: {len(figs)} | tables: {len(tabs)} | paragraphs: {len(R.doc.paragraphs)}")
for l, c in figs:
    print("  ", l)
