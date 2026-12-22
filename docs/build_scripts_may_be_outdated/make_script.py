"""Printable speaker script: deck notes (read out of the PPTX so they cannot
drift) plus a viva question bank for the report."""
from pptx import Presentation
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH

PPTX = "/home/claude/fib/Fibroid_Mapping_Midterm_Updated.pptx"
OUT = "/home/claude/fib/Speaker_Notes_and_Viva_Script.docx"
WPM = 130

MAROON = RGBColor(0x8B, 0x22, 0x38)
GREY = RGBColor(0x60, 0x60, 0x60)
INK = RGBColor(0x1F, 0x1A, 0x1A)

SPEAKER = {1: "Soha", 2: "Soha", 3: "Soha", 4: "Swarangi", 5: "Swarangi",
           6: "Soha", 7: "Lavanyansh", 8: "Lavanyansh", 9: "Lavanyansh",
           10: "Soha", 11: "Soha", 12: "Lavanyansh", 13: "Swarangi",
           14: "Swarangi", 15: "Swarangi", 16: "Swarangi",
           17: "Lavanyansh", 18: "Soha", 19: "— (not presented)"}

VIVA = [
 ("Your Dice is 0.387. Published work reports 0.70 and even 0.878. Why is yours so much lower?",
  "Three reasons, and we state all of them in the report. First, label definition: the 0.761 "
  "figure from the medRxiv benchmark is a macro average across all four tissue classes, "
  "including the large and easy uterine wall. Ours is fibroid only, the hardest class. Second, "
  "cohort: Hu's 0.878 comes from patients selected for HIFU ablation, who typically have one "
  "dominant, large, clearly bounded fibroid — a much easier population. Third, effort: "
  "nnU-Net auto-configures preprocessing, patch size and schedule per dataset; ours are "
  "hand-written models at fixed settings, one run each, thirty epochs. We are not claiming "
  "state of the art, and Section 4.5 says so explicitly."),
 ("Then why not just use nnU-Net and get a better number?",
  "Because it answers a different question. nnU-Net changes many variables at once by design, "
  "so a result from it would tell us that a well-engineered framework works well — which "
  "references 1 and 6 already establish — but nothing about the contribution of spatial "
  "context, because the framework would be free to alter patch size, resampling and schedule "
  "between configurations. We traded absolute accuracy for interpretability, and we recorded "
  "that trade in the decision matrix in Section 3.2."),
 ("Your best two models differ by 0.004 Dice. Is that a real difference?",
  "No, and we do not claim it is. The paired Wilcoxon test between the 2.5D U-Net and the "
  "Attention U-Net returns p = 0.9049, which is a dead tie. Our defensible claim is that "
  "either of those two beats the plain baseline — at p = 0.0013 and p = 0.0020 "
  "respectively — not that one beats the other."),
 ("Why did the transformer fail?",
  "Our evidence points to a capacity-to-data mismatch rather than an implementation fault. "
  "SwinUNETR has 15.7 million parameters learning from 1,376 patches per epoch; the 3D U-Net "
  "has 0.6 million — twenty-six times smaller — on exactly the same loader, learning "
  "rate and patches, and scored 0.361. Our hypothesis is that it reduced its total loss by "
  "improving the two large easy classes while abandoning the rarest one, since the loss "
  "averages over all four classes but the metric we report is fibroid only. Two things support "
  "this: the overfit gate proved the model was correctly wired, since it dropped its loss "
  "33.6 per cent on four cases; and the medRxiv 2026 benchmark ranks Swin-UNETR last on this "
  "same dataset. Our figure measures an undertrained model, not the architecture's potential."),
 ("Does your dataset contain single or multiple fibroids per patient?",
  "The dataset does not say, and we are not going to pretend otherwise. UMD documents FIGO "
  "type — the anatomical location, types 0 to 8 — and gives pixel-level masks for "
  "four classes, but it does not record lesion count. The npj Digital Medicine 2026 study, "
  "reviewing the same public set, independently reports the same omission. Clinically multiple "
  "is the norm: the Tongren cohort averages 2.7 fibroids per patient. So we wrote a "
  "connected-component procedure to recover the counts from UMD's own label files. It is "
  "scripted and in Appendix III, but we have not run it across all 266 cases, so we quote no "
  "count anywhere."),
 ("Why did you not add a second multi-fibroid dataset as asked?",
  "We searched and it does not exist publicly. The two cohorts that report multiplicity "
  "— Tongren with 620 patients and Chongqing Haifu with 245 — are both institutional "
  "and unreleased. A 2026 Scientific Data release on focused ultrasound is the one remaining "
  "candidate, and we have not confirmed its licence or whether it includes masks, so we list "
  "it as to-verify rather than claim it. Our substitute answers the same underlying question "
  "with data we can legally use: quantify the multi-fibroid cases inside UMD and report a "
  "per-lesion detection rate alongside per-patient Dice."),
 ("Why did you not resample to isotropic 1 mm voxels, as is standard?",
  "Because we measured the geometry first. Our in-plane spacing has a median of 0.4839 mm and "
  "our slice thickness a median of 6.325 mm — a ratio of about 13 to 1. Isotropic "
  "resampling would mean interpolating roughly thirteen synthetic slices for every slice the "
  "scanner actually acquired, and then training on that invention as though it were real "
  "measurement. We resample in-plane only and leave slice thickness native. The same "
  "measurement produced the 2.5D design and the anisotropic strides in the 3D U-Net."),
 ("Your 3D U-Net has only 0.6 million parameters. Is that not too small to be fair?",
  "It is deliberately small, and that is its purpose. It is a control, not a contender. If "
  "SwinUNETR had beaten a comparably sized convolutional network, we would not have known "
  "whether that was because it is a transformer or simply because it is bigger. Holding the "
  "data, loader, learning rate and patch sampling identical while varying capacity by a factor "
  "of twenty-six makes the comparison interpretable in either direction. Without it, a "
  "SwinUNETR win would have been uninterpretable."),
 ("Why do you never report accuracy?",
  "Because it is meaningless here. Fibroid tissue is 0.69 per cent of the voxels in our "
  "training split, so a model that labels every voxel background — that is, a model that "
  "does nothing at all — would score 97.99 per cent accuracy and find zero fibroids. Dice "
  "measures overlap and is scale-invariant, so it cannot be inflated by predicting background."),
 ("What is HD95 and why do you report it alongside Dice?",
  "HD95 is the 95th-percentile Hausdorff distance — effectively the worst boundary error "
  "in millimetres, with the extreme 5 per cent discarded so one stray voxel does not dominate. "
  "We report it because a model can get roughly the right amount of red in roughly the wrong "
  "place and still score a respectable Dice. SwinUNETR is the clear example: its HD95 is "
  "129 mm because it marks phantom regions out in the muscle wall, far from any true boundary."),
 ("What is the single most important thing you found?",
  "That variation between patients is an order of magnitude larger than variation between "
  "architectures. Our best and worst U-Net differ by 0.05 in mean Dice; a single model varies "
  "by about 0.60 across patients. Eleven of our fifty-four test patients score below 0.1 on "
  "all five models and six exceed 0.5 on all five. So a mean of 0.36 does not mean mediocre "
  "on everything — it means good on some patients and failing completely on others. That "
  "redirects the next stage of work from architecture toward understanding which patients fail."),
 ("What is the biggest weakness of this study?",
  "That every figure comes from a single training run on a single split with seed 42, so "
  "run-to-run variability is unmeasured. Close behind it, the learning rate differs between "
  "our 2D and 3D groups — 1e-3 against 1e-4 — which confounds any comparison drawn "
  "across that boundary. We state both in Section 4.5 and both are in the future-work table."),
 ("If you had one more month, what would you do?",
  "The first three items in Table 6.1, in order. Run the connected-component lesion count "
  "across all 266 cases, which is scripted and cheap. Characterise the eleven universally "
  "failed patients — lesion size, count, FIGO type, image quality — because they "
  "dominate our error. And add per-class validation logging and retrain SwinUNETR with "
  "warm-up, which turns our diagnosis from a hypothesis into a measurement."),
 ("Could this be used clinically?",
  "No, and we say so explicitly in Sections 3.4, 4.5 and 6.2. It is a research prototype, not "
  "a medical device; it has had no regulatory assessment and no clinical validation. It is "
  "also trained on a single public dataset with no external validation across scanners, "
  "institutions or populations, which is a precondition before any clinical consideration, "
  "and which we flag as an equity risk as well as a technical one."),
 ("Precision and recall differ a lot between your models. What does that mean practically?",
  "They describe genuinely different error modes that Dice alone hides. The plain 2D U-Net has "
  "the highest recall of all five at 0.597 and the lowest precision at 0.310 — it finds "
  "the fibroid but paints too generously, capturing surrounding myometrium. The 3D U-Net is "
  "the opposite, highest precision at 0.414 and lowest recall among the U-Nets at 0.408 — "
  "conservative, usually right about what it marks but missing more. Clinically that matters: "
  "over-segmentation inflates a volume measurement, under-segmentation may omit a lesion."),
 ("How do you know your results are not inflated by data leakage?",
  "Three controls. The split is at patient level, never slice level — adjacent slices from "
  "one patient are nearly identical, so a slice-level split would put near-duplicates of "
  "training data into evaluation. The pipeline asserts in code that the three sets are "
  "pairwise disjoint and together cover all 266 cases, and halts if that fails. And the 54 "
  "test patients were opened exactly once, after all five models were trained and every "
  "hyper-parameter frozen."),
 ("What did each of you personally do?",
  "Soha implemented and trained the 2D, Attention and 2.5D models, ran the statistical "
  "analysis and built the 2.5D design from the anisotropy measurement. Lavanyansh audited the "
  "dataset, built the preprocessing and caching pipeline — including the fix that made "
  "the project feasible at all — and trained both 3D models. Swarangi built the literature "
  "comparison, implemented the evaluation metrics, produced the per-patient failure analysis "
  "that became our main finding, and independently verified every number we report. Chapter 5 "
  "has the full contribution matrix with evidence IDs."),
 ("Why 2.5D rather than full 3D, if 3D sees more?",
  "Because full 3D as configured here sees more interpolated data, not more measured data. At "
  "a 13:1 anisotropy, true volumetric context would have to be manufactured between slices. "
  "2.5D gives the network the two neighbouring slices the scanner actually acquired, with no "
  "interpolation at all, at identical parameter count to the baseline. Empirically it worked: "
  "0.387 against the 3D U-Net's 0.361, and 70.2 mm boundary error against 83.8."),
]

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Georgia"; st.font.size = Pt(11)
st.paragraph_format.line_spacing = 1.25
st.paragraph_format.space_after = Pt(6)
for s in doc.sections:
    s.left_margin = s.right_margin = Inches(0.8)
    s.top_margin = s.bottom_margin = Inches(0.7)


def para(text, size=11, bold=False, italic=False, color=INK, before=0, after=6,
         align=WD_ALIGN_PARAGRAPH.LEFT, indent=0, font="Georgia", ls=1.25):
    p = doc.add_paragraph(); p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(before); pf.space_after = Pt(after); pf.line_spacing = ls
    if indent:
        pf.left_indent = Inches(indent)
    if text:
        r = p.add_run(text)
        r.font.name = font; r.font.size = Pt(size)
        r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = color
    return p


prs = Presentation(PPTX)
slides = []
for i, sl in enumerate(prs.slides, 1):
    title = ""
    for shp in sl.shapes:
        if shp.has_text_frame and shp.text_frame.text.strip():
            t = shp.text_frame.text.strip().split("\n")[0]
            if len(t) > len(title) and not t.isupper():
                title = t
    notes = sl.notes_slide.notes_text_frame.text.strip() if sl.has_notes_slide else ""
    slides.append((i, title, notes))

total_words = sum(len(n.split()) for _, _, n in slides[:-1])

para("SPEAKER NOTES & VIVA SCRIPT", 10, bold=True, color=MAROON, font="Calibri", after=2)
para("AI-Assisted Fibroid Mapping on MRI", 22, bold=True, after=4)
para("Design Experience, Semester 5 · Soha Chand (I007), Lavanyansh Kain (I029), "
     "Swarangi Tillu (I062)", 11, color=GREY, font="Calibri", after=10)
para(f"Part A is the deck, slide by slide, read directly out of the PowerPoint file so the two "
     f"cannot drift apart. Estimated speaking time at {WPM} words per minute is "
     f"{total_words / WPM:.0f} minutes for the 18 presented slides. Part B is a question bank "
     f"for the report defence.", 11, color=GREY, italic=True, after=4)

tot = {"Soha": 0, "Lavanyansh": 0, "Swarangi": 0}
for i, _, n in slides[:-1]:
    tot[SPEAKER[i]] += len(n.split())
para("Speaker split: " + "  ·  ".join(
    f"{k} {v / WPM:.1f} min" for k, v in tot.items()), 11, bold=True,
    font="Calibri", after=14)

para("PART A — DECK SCRIPT", 15, bold=True, color=MAROON, before=8, after=10)
for i, title, notes in slides:
    words = len(notes.split())
    para(f"Slide {i}  ·  {SPEAKER[i]}  ·  {words / WPM:.1f} min", 9.5, bold=True,
         color=MAROON, font="Calibri", before=14, after=2)
    para(title or "(no title)", 13.5, bold=True, after=4)
    if i == len(slides):
        para("Reference slide. Do not present — keep it for questions about sources.",
             11, italic=True, color=GREY, indent=0.2)
        continue
    for block in [b.strip() for b in notes.split("\n") if b.strip()]:
        para(block, 11, indent=0.2, after=5)

doc.add_page_break()
para("PART B — REPORT DEFENCE / VIVA QUESTION BANK", 15, bold=True,
     color=MAROON, after=4)
para("Eighteen questions the report invites, with the answer the report actually supports. "
     "Every figure quoted below appears in Chapter 4 or in Table 2.1 — none is "
     "improvised.", 11, italic=True, color=GREY, after=12)
for n, (q, a) in enumerate(VIVA, 1):
    para(f"Q{n}.  {q}", 12, bold=True, before=12, after=3)
    para(a, 11, indent=0.25, after=4)

para("If a question goes somewhere the evidence does not reach, say so. The three things we "
     "are not claiming are: that our 0.387 is worse than someone else's 0.878 (different "
     "plane, cohort and label definition), that transformers are unsuited to this task (ours "
     "was undertrained), and that the 2.5D U-Net beats the Attention U-Net (p = 0.9049).",
     11, italic=True, color=MAROON, before=16, after=0)

doc.save(OUT)
print("saved", OUT)
print(f"slides {len(slides)} | deck words {total_words} "
      f"(~{total_words / WPM:.0f} min) | viva questions {len(VIVA)}")
print("split:", {k: round(v / WPM, 1) for k, v in tot.items()})
