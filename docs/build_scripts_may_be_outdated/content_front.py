"""Front matter: cover (T1), certificate (T2), acknowledgement + team +
declaration (T3), abstract, table of contents / lists (T4)."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Inches
from report_lib import TITLE, YEAR, cell_text, shade
from docx.enum.table import WD_TABLE_ALIGNMENT
import json, pathlib
_pm = pathlib.Path("/home/claude/fib/pagemap.json")
PAGEMAP = json.loads(_pm.read_text()) if _pm.exists() else {}

TEAM = [("Soha Chand", "I007", "70572300007"),
        ("Lavanyansh Kain", "I029", "70572300029"),
        ("Swarangi Tillu", "I062", "70572300062")]
MENTOR = "Prof. Prateeksha Shanoj"
MENTOR_DESIG = "Department of Artificial Intelligence, MPSTME"
PROGRAMME = "Bachelor of Technology (B.Tech.)"
STREAM = "Artificial Intelligence"
NAMES_LINE = ", ".join(f"{n} ({r})" for n, r, _ in TEAM)


def build(R):
    C = WD_ALIGN_PARAGRAPH.CENTER

    # ─────────────────────────── T1 cover page
    R.p(after=36)
    R.p(TITLE, size=24, bold=True, align=C, after=18, ls=1.0)
    R.p("Design Experience I Project Report", size=14, bold=True, align=C, after=4, ls=1.0)
    R.p("submitted in partial fulfilment of the requirements of", size=12,
        align=C, after=4, ls=1.0)
    R.p(PROGRAMME, size=13, bold=True, align=C, after=2, ls=1.0)
    R.p("in", size=12, align=C, after=2, ls=1.0)
    R.p(STREAM, size=13, bold=True, align=C, after=16, ls=1.0)
    R.p("Vertical: VIP (Vertically Integrated Project)", size=12, bold=True,
        align=C, after=20, ls=1.0)
    R.p("by", size=12, align=C, after=8, ls=1.0)
    for n, r, s in TEAM:
        R.p(f"{n} ({r} · SAP ID {s})", size=12.5, align=C, after=3, ls=1.0)
    R.p("Under the supervision of", size=12, align=C, before=20, after=6, ls=1.0)
    R.p(MENTOR, size=13, bold=True, align=C, after=2, ls=1.0)
    R.p(MENTOR_DESIG, size=11.5, align=C, after=30, ls=1.0)
    R.p("MUKESH PATEL SCHOOL OF TECHNOLOGY,", size=12.5, bold=True,
        align=C, after=2, ls=1.0)
    R.p("MANAGEMENT & ENGINEERING", size=12.5, bold=True, align=C, after=6, ls=1.0)
    R.p("MPSTME, SVKM’s NMIMS (Deemed-to-be University), Mumbai",
        size=12, align=C, after=6, ls=1.0)
    R.p(f"Academic Year {YEAR}", size=12, bold=True, align=C, after=0, ls=1.0)

    # ─────────────────────────── T2 certificate
    R.page_break()
    R.p("SVKM’s NMIMS University", size=16, bold=True, align=C, after=2, ls=1.0)
    R.p("(Deemed-to-be University)", size=11, align=C, after=18, ls=1.0)
    R.p("MUKESH PATEL SCHOOL OF TECHNOLOGY", size=13, bold=True, align=C,
        after=2, ls=1.0)
    R.p("MANAGEMENT & ENGINEERING (MPSTME)", size=13, bold=True, align=C,
        after=4, ls=1.0)
    R.p("Vile Parle (W), Mumbai-56", size=11.5, align=C, after=2, ls=1.0)
    R.p(f"Academic Year {YEAR}", size=11.5, align=C, after=28, ls=1.0)
    R.p("CERTIFICATE", size=16, bold=True, align=C, after=20, ls=1.0)
    R.p(f"This is to certify that the Design Experience I project entitled "
        f"“{TITLE}” has been carried out by {NAMES_LINE} under my guidance "
        f"and supervision, and has been submitted in partial fulfilment of the "
        f"requirements of {PROGRAMME} in {STREAM} of MPSTME, SVKM’s NMIMS "
        f"(Deemed-to-be University), Mumbai, India.", after=48)

    t = R.doc.add_table(rows=2, cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, (a, b) in enumerate([("__________________", "__________________"),
                                ("__________________", "__________________")]):
        pass
    labels = [("__________________", "__________________", "__________________"),
              ("Project mentor\n(name and signature)\n(Internal Guide)",
               "Vertical SPOC\n(name and signature)",
               "HoD\n(name and signature)")]
    for ri, row in enumerate(labels):
        for ci, v in enumerate(row):
            cell_text(t.rows[ri].cells[ci], v, size=11,
                      align=WD_ALIGN_PARAGRAPH.CENTER)
            t.rows[ri].cells[ci].width = Inches(1.83)
    R.p("Date:", size=12, before=36, after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
    R.p("Place: Mumbai", size=12, after=0, align=WD_ALIGN_PARAGRAPH.LEFT)

    # ─────────────────────────── Roman front matter begins
    R.new_section("lowerRoman", 1)

    R.plain_h("ACKNOWLEDGEMENT", 15, after=14)
    R.p("We thank our faculty mentor, " + MENTOR + ", " + MENTOR_DESIG +
        ", for guiding this project from the first problem definition through to the "
        "evaluation protocol. Her review of our mid-term results directed us to three "
        "issues that materially improved the work: whether the dataset contains single "
        "or multiple fibroids per patient, whether a second multi-fibroid dataset could "
        "be added, and whether our architecture choices could be justified against recent "
        "published work rather than asserted. Chapters 2 and 3 and Section 4.4 record how "
        "each of those was addressed.")
    R.p("We thank the Design Experience vertical SPOC and the Department of Artificial "
        "Intelligence, MPSTME, for the structure of the Design Experience programme and "
        "for access to computing resources. We acknowledge the authors of the Uterine "
        "Myoma MRI Dataset (UMD), released under CC BY 4.0, whose pixel-level expert "
        "annotations made this study possible; without a publicly released, expertly "
        "annotated dataset an undergraduate team could not attempt this problem at all. "
        "We also thank the maintainers of PyTorch, MONAI, SimpleITK and nibabel, the "
        "open-source libraries on which our implementation is built.")
    R.p("Finally we thank our peers in the cohort, whose questions after our mid-term "
        "presentation prompted the per-patient failure analysis reported in Section 4.3.",
        after=20)

    tb = R.doc.add_table(rows=1, cols=3); tb.style = "Table Grid"
    tb.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["Name", "Roll No.", "SAP ID"]):
        cell_text(tb.rows[0].cells[i], h, size=11, bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
        shade(tb.rows[0].cells[i], "D9D9D9")
    for n, r, s in TEAM:
        cells = tb.add_row().cells
        for i, v in enumerate([n, r, s]):
            cell_text(cells[i], v, size=11,
                      align=WD_ALIGN_PARAGRAPH.CENTER if i else None)
    for ri in range(len(tb.rows)):
        for ci, w in enumerate([2.4, 1.3, 1.8]):
            tb.rows[ri].cells[ci].width = Inches(w)

    R.page_break()
    R.plain_h("DECLARATION", 15, after=12)
    R.p("We declare that this report is our original work and reflects our own "
        "contribution in the semester of registration. We have acknowledged all "
        "contributors and cited all sources. The use of AI tools is disclosed in "
        "Section 5.5 and Appendix VII, and all AI-generated content has been verified "
        "by us against primary sources, against our own training logs, or by "
        "re-execution of the code.", after=28)
    R.p("Signatures of students:  ______________   ______________   ______________",
        align=WD_ALIGN_PARAGRAPH.LEFT, after=8)
    R.p("Date: ____________", align=WD_ALIGN_PARAGRAPH.LEFT, after=0)

    # ─────────────────────────── Abstract
    R.page_break()
    R.plain_h("ABSTRACT", 15, after=14)
    R.p("Uterine fibroids (leiomyomas) are the most common benign tumours of the female "
        "reproductive tract, affecting an estimated 119.5 million women worldwide, with "
        "South Asia carrying the highest regional burden. Treatment planning depends on "
        "the size, number and anatomical location of each lesion, which a radiologist "
        "currently establishes by outlining fibroids slice by slice on magnetic resonance "
        "images — a task that is slow, subject to inter-observer variation and poorly "
        "suited to repeated follow-up measurement.")
    R.p("This project asks a narrow and testable question: for fibroid segmentation on "
        "T2-weighted MRI, how much does additional spatial context actually help? We "
        "trained five segmentation models on the public Uterine Myoma MRI Dataset (UMD), "
        "using 266 verified image–label pairs split by patient into 172 training, 40 "
        "validation and 54 held-out test cases. Each model isolates one variable: a 2D "
        "U-Net baseline; an Attention U-Net differing only in its skip connections; a 2.5D "
        "U-Net receiving the two neighbouring slices as extra channels; a deliberately "
        "small 3D U-Net as a convolutional control; and a 3D SwinUNETR transformer. All "
        "five shared the same preprocessing, loss, schedule and seed.")
    R.p("On the held-out test set the 2.5D U-Net achieved the highest fibroid Dice "
        "(0.387 ± 0.315), the highest median (0.419) and the lowest 95th-percentile "
        "Hausdorff distance (70.2 mm). Paired Wilcoxon signed-rank tests show that both "
        "the 2.5D U-Net (p = 0.0013) and the Attention U-Net (p = 0.0020) improve "
        "significantly on the plain 2D baseline, while the 3D U-Net does not "
        "(p = 0.4997) and the two leading models are statistically indistinguishable "
        "from each other (p = 0.9049). The SwinUNETR transformer failed, reaching its "
        "best validation score at epoch 2 of 30; an independent 2026 benchmark on the "
        "same dataset likewise ranks Swin-UNETR last, so the result reproduces published "
        "behaviour rather than an implementation fault.")
    R.p("The principal analytical contribution is a per-patient failure analysis: "
        "variation between patients is an order of magnitude larger than variation "
        "between architectures, with eleven of the fifty-four test patients scoring below "
        "0.1 on all five models and six exceeding 0.5 on all five. We also establish that "
        "the UMD release documents FIGO type but not fibroid count per patient, and "
        "specify a connected-component procedure to recover those counts.",
        after=0)

    # ─────────────────────────── Table of contents (T4)
    R.page_break()
    R.plain_h("TABLE OF CONTENTS", 15, after=14)
    toc = [
        ("Acknowledgement, Team Details and Declaration", "ack", 0),
        ("Abstract", "abs", 0),
        ("Table of Contents", "toc", 0),
        ("List of Figures", "lof", 0),
        ("List of Tables", "lot", 0),
        ("Abbreviations", "abbr", 0),
        ("Chapter 1  Introduction", "ch1", 0),
        ("1.1  Background of the project topic", "s1.1", 1),
        ("1.2  Motivation and scope of the report", "s1.2", 1),
        ("1.3  Problem statement, need and stakeholders", "s1.3", 1),
        ("1.4  Objectives and expected outcomes", "s1.4", 1),
        ("1.5  Project context and continuity", "s1.5", 1),
        ("1.6  Organization of the report", "s1.6", 1),
        ("Chapter 2  Background Study", "ch2", 0),
        ("2.1  Overview of the domain and its context", "s2.1", 1),
        ("2.2  Review of relevant sources", "s2.2", 1),
        ("2.3  Gap identified and problem definition", "s2.3", 1),
        ("Chapter 3  Design and Development Process", "ch3", 0),
        ("3.1  Stakeholder needs and specifications", "s3.1", 1),
        ("3.2  Design alternatives considered and the decision", "s3.2", 1),
        ("3.3  Selected design: architecture and methodology", "s3.3", 1),
        ("3.4  Standards, constraints, ethical and societal considerations", "s3.4", 1),
        ("3.5  Project plan, work breakdown and task allocation", "s3.5", 1),
        ("Chapter 4  Implementation, Results and Analysis", "ch4", 0),
        ("4.1  Implementation", "s4.1", 1),
        ("4.2  Testing, validation and verification", "s4.2", 1),
        ("4.3  Results and analysis", "s4.3", 1),
        ("4.4  Feedback received and iterations made", "s4.4", 1),
        ("4.5  Advantages, limitations and applications", "s4.5", 1),
        ("Chapter 5  Individual Contribution, Teamwork and Reflection", "ch5", 0),
        ("5.1  Team structure, roles and responsibilities", "s5.1", 1),
        ("5.2  Individual contribution statements", "s5.2", 1),
        ("5.3  Teamwork and leadership", "s5.3", 1),
        ("5.4  Reflection by each student", "s5.4", 1),
        ("5.5  Project management, professional conduct and AI-use disclosure", "s5.5", 1),
        ("Chapter 6  Conclusion and Future Scope", "ch6", 0),
        ("6.1  Work carried out and conclusions drawn", "s6.1", 1),
        ("6.2  Future scope and hand-over notes", "s6.2", 1),
        ("References", "refs", 0),
        ("Appendix I \u2013 Appendix VII", "appx", 0),
    ]
    width = Inches(5.9)
    from docx.enum.text import WD_TAB_ALIGNMENT
    for text, key, lvl in toc:
        page = PAGEMAP.get("toc", {}).get(key, "")
        par = R.doc.add_paragraph()
        pf = par.paragraph_format
        pf.space_after = Pt(1.5); pf.line_spacing = 1.0
        pf.left_indent = Inches(0.3 * lvl)
        pf.tab_stops.clear_all()
        pf.tab_stops.add_tab_stop(width, WD_TAB_ALIGNMENT.RIGHT, 2)  # 2 = dotted
        r = par.add_run(f"{text}\t{page}")
        r.font.name = "Times New Roman"; r.font.size = Pt(12)
        r.font.bold = (lvl == 0)

    # lists of figures / tables / abbreviations get filled after the body
    R.page_break()
    R._lof_anchor = len(R.doc.paragraphs)
    R.plain_h("LIST OF FIGURES", 15, after=12)
    R._lof_mark = R.doc.paragraphs[-1]
    R.p("[generated]", after=0)

    R.page_break()
    R.plain_h("LIST OF TABLES", 15, after=12)
    R.p("[generated]", after=0)

    R.page_break()
    R.plain_h("ABBREVIATIONS", 15, after=12)
    abbr = [
        ("AdamW", "Adam optimiser with decoupled weight decay"),
        ("ASSD", "Average Symmetric Surface Distance"),
        ("CC BY 4.0", "Creative Commons Attribution 4.0 International licence"),
        ("CE", "Cross-Entropy (loss)"),
        ("CNN", "Convolutional Neural Network"),
        ("DICOM", "Digital Imaging and Communications in Medicine"),
        ("DSC / Dice", "Dice Similarity Coefficient"),
        ("FIGO", "International Federation of Gynecology and Obstetrics (fibroid classification)"),
        ("GPU", "Graphics Processing Unit"),
        ("HD95", "95th-percentile Hausdorff Distance"),
        ("HIFU / FUAS", "High-Intensity Focused Ultrasound / Focused Ultrasound Ablation Surgery"),
        ("IoU", "Intersection over Union"),
        ("MRI", "Magnetic Resonance Imaging"),
        ("NIfTI", "Neuroimaging Informatics Technology Initiative (file format)"),
        ("nnU-Net", "no-new-U-Net, a self-configuring segmentation framework"),
        ("ReLU", "Rectified Linear Unit"),
        ("SwinUNETR", "Swin Transformer UNEt TRansformers"),
        ("T2WI", "T2-Weighted Imaging"),
        ("UMD", "Uterine Myoma MRI Dataset"),
        ("VIP", "Vertically Integrated Project"),
    ]
    ta = R.doc.add_table(rows=1, cols=2); ta.style = "Table Grid"
    ta.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, h in enumerate(["Abbreviation", "Full form"]):
        cell_text(ta.rows[0].cells[i], h, size=11, bold=True,
                  align=WD_ALIGN_PARAGRAPH.CENTER)
        shade(ta.rows[0].cells[i], "D9D9D9")
    for a, b in abbr:
        cells = ta.add_row().cells
        cell_text(cells[0], a, size=10.5)
        cell_text(cells[1], b, size=10.5)
    for ri in range(len(ta.rows)):
        ta.rows[ri].cells[0].width = Inches(1.5)
        ta.rows[ri].cells[1].width = Inches(4.4)
