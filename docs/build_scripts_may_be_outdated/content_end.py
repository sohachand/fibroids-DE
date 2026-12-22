"""References and Appendices I-VII."""
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Pt, Inches

REFS = [
 "“Modern convolutional design improves uterine MRI segmentation, while nnU-Net remains "
 "most robust across heterogeneous datasets,” medRxiv preprint, 2026.",
 "X. Y. Liu, Z. L. Yuan and F. Z. Cong, “Deep learning assisted detection and "
 "segmentation of uterine fibroids using multi-orientation magnetic resonance imaging,” "
 "Abdominal Radiology, 2025. [Full text not retrieved during the review period; cited for "
 "stated approach only.]",
 "Y. Hu et al., “3D segmentation of uterine fibroids based on deep supervision and an "
 "attention gate,” Frontiers in Oncology, vol. 15, 2025.",
 "Y. Zhao et al., “Reconstruction from multi-planar MRI with foundation models for "
 "uterine fibroid analysis,” npj Digital Medicine, 2026.",
 "“A multimodal dataset and predictive model for the treatment of uterine fibroids with "
 "focused ultrasound ablation surgery,” Scientific Data, 2026. [Licence terms and "
 "presence of segmentation masks not verified by the authors; see Section 2.2.1.]",
 "“Deep learning-based automated segmentation of uterine myomas on MRI,” arXiv "
 "preprint arXiv:2508.11010, 2025.",
 "Y. Yang et al., “A large-scale uterine myoma MRI dataset covering all FIGO types with "
 "pixel-level annotations,” Scientific Data, vol. 11, 2024. Released under the Creative "
 "Commons Attribution 4.0 International (CC BY 4.0) licence.",
 "O. Ronneberger, P. Fischer and T. Brox, “U-Net: convolutional networks for biomedical "
 "image segmentation,” Medical Image Computing and Computer-Assisted Intervention "
 "(MICCAI), Lecture Notes in Computer Science, vol. 9351, pp. 234–241, 2015.",
 "O. Oktay et al., “Attention U-Net: learning where to look for the pancreas,” "
 "Medical Imaging with Deep Learning (MIDL), 2018.",
 "F. Isensee, P. F. Jaeger, S. A. A. Kohl, J. Petersen and K. H. Maier-Hein, “nnU-Net: a "
 "self-configuring method for deep learning-based biomedical image segmentation,” Nature "
 "Methods, vol. 18, no. 2, pp. 203–211, Feb. 2021.",
 "A. Hatamizadeh, V. Nath, Y. Tang, D. Yang, H. R. Roth and D. Xu, “Swin UNETR: Swin "
 "transformers for semantic segmentation of brain tumors in MRI images,” MICCAI BrainLes "
 "Workshop, Lecture Notes in Computer Science, vol. 12962, pp. 272–284, 2022.",
 "A. Paszke et al., “PyTorch: an imperative style, high-performance deep learning "
 "library,” Advances in Neural Information Processing Systems (NeurIPS), vol. 32, "
 "pp. 8024–8035, 2019.",
 "M. J. Cardoso et al., “MONAI: an open-source framework for deep learning in "
 "healthcare,” arXiv preprint arXiv:2211.02701, 2022.",
 "F. Wilcoxon, “Individual comparisons by ranking methods,” Biometrics Bulletin, "
 "vol. 1, no. 6, pp. 80–83, Dec. 1945.",
 "P. Virtanen et al., “SciPy 1.0: fundamental algorithms for scientific computing in "
 "Python,” Nature Methods, vol. 17, no. 3, pp. 261–272, Mar. 2020.",
]


def build(R):
    # ══════════════════════════════════ REFERENCES
    R.page_break()
    R.plain_h("REFERENCES", 18, after=16)
    R.p("References are numbered in order of first citation in the text, in IEEE style. "
        "Every reference listed is cited in the report.", italic=True, after=12)
    for i, ref in enumerate(REFS, 1):
        par = R.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        pf = par.paragraph_format
        pf.left_indent = Inches(0.45); pf.first_line_indent = Inches(-0.45)
        pf.space_after = Pt(8); pf.line_spacing = 1.25
        r = par.add_run(f"[{i}]\t{ref}")
        r.font.name = "Times New Roman"; r.font.size = Pt(11.5)

    # ══════════════════════════════════ APPENDICES
    def appx(num, title, intro=None):
        R.page_break()
        R.plain_h(f"Appendix {num}", 18, after=4)
        R.plain_h(title, 14, after=14)
        R.cur_ch = num
        R.fig_no[num] = 0; R.tab_no[num] = 0
        if intro:
            R.p(intro)

    # ── Appendix I
    appx("I", "Summary of the IER and Evidence Register",
         "The Evidence Register lists the artefacts produced during the semester, each with "
         "an Evidence ID referenced from the individual contribution statements in Section "
         "5.2. All artefacts are held in the team repository.")
    R.table("Evidence register",
            ["Evidence ID", "Description", "Produced by", "Location"],
            [["EV-01", "Model definitions for 2D U-Net, 2D Attention U-Net and 2.5D U-Net, "
                       "with unit tests", "Soha Chand", "repo: /fibroid_seg/models/"],
             ["EV-02", "Dataset audit log: 317 files scanned, 266 pairs retained, 51 "
                       "exclusions recorded", "Lavanyansh Kain", "repo: /logs/audit.txt"],
             ["EV-03", "Preprocessing module and memory-mapped slice cache, with the 105× "
                       "loading benchmark", "Lavanyansh Kain", "repo: /fibroid_seg/cache.py"],
             ["EV-04", "Training logs and checkpoints, 2D / Attention / 2.5D (30 epochs each)",
               "Soha Chand", "repo: /logs/, /ckpt/"],
             ["EV-05", "Training logs and checkpoints, 3D U-Net and 3D SwinUNETR",
               "Lavanyansh Kain", "repo: /logs/, /ckpt/"],
             ["EV-06", "SwinUNETR overfit-gate record (loss 1.498 → 0.995 in 30 "
                       "iterations on 4 cases)", "Lavanyansh Kain", "repo: /logs/gates.txt"],
             ["EV-07", "Statistical analysis script and output, including all Wilcoxon tests",
               "Soha Chand", "repo: /analysis/stats.py"],
             ["EV-08", "Literature comparison matrix underlying Table 2.3",
               "Swarangi Tillu", "repo: /docs/literature.xlsx"],
             ["EV-09", "Figures 4.1 and 4.3, with the scripts that generate them",
               "Soha Chand", "repo: /figs/"],
             ["EV-10", "Per-patient test metrics, 54 patients × 5 models = 270 rows",
               "Swarangi Tillu", "per_patient_test_metrics.xlsx"],
             ["EV-11", "Mid-term presentation, 19 slides with speaker notes",
               "Soha Chand", "repo: /docs/midterm.pptx"],
             ["EV-12", "Environment and library version record; seeding configuration",
               "Lavanyansh Kain", "repo: /environment.txt"],
             ["EV-13", "This project report", "Soha Chand", "repo: /docs/report.docx"],
             ["EV-14", "Per-patient failure analysis underlying Table 4.8",
               "Swarangi Tillu", "repo: /analysis/per_patient.py"],
             ["EV-15", "Independent verification record: every reported statistic "
                       "recomputed from raw results", "Swarangi Tillu",
               "repo: /analysis/verify.md"]],
            widths=[0.9, 2.5, 1.2, 1.3], size=10, label="Table I.1")

    # ── Appendix II
    appx("II", "Specifications, Architecture and Flowcharts",
         "This appendix collects the configuration detail required to reproduce the "
         "experiments. The pipeline block diagram is reproduced as Figure 3.1 in the main "
         "body and is not repeated here.")
    R.table("Model architecture specifications",
            ["Property", "2D U-Net", "2D Attention U-Net", "2.5D U-Net", "3D U-Net",
             "3D SwinUNETR"],
            [["Input channels", "1", "1", "3", "1", "1"],
             ["Output classes", "5", "5", "5", "5", "5"],
             ["Spatial input", "H × W slice", "H × W slice", "H × W slice",
              "128×128×32", "128×128×32"],
             ["Parameters", "7.76 M", "7.86 M", "7.76 M", "0.60 M", "15.70 M"],
             ["Encoder levels", "5", "5", "5", "4", "4 (Swin stages)"],
             ["Downsampling", "2×2 per level", "2×2 per level", "2×2 per level",
              "(2,2,1),(2,2,1),(2,2,2)", "Swin patch merging"],
             ["Normalisation", "BatchNorm", "BatchNorm", "BatchNorm", "InstanceNorm",
              "InstanceNorm"],
             ["Activation", "ReLU", "ReLU", "ReLU", "LeakyReLU", "GELU"],
             ["Peak GPU memory", "5.13 GB", "5.43 GB", "4.98 GB", "0.90 GB", "4.25 GB"]],
            widths=[1.05, 0.85, 1.1, 0.9, 1.1, 1.0], size=9, label="Table II.1")
    R.table("Preprocessing and patch-sampling specifications",
            ["Parameter", "Value"],
            [["In-plane target spacing", "1.0 × 1.0 mm"],
             ["Through-plane spacing", "Native, unchanged"],
             ["Image interpolation", "Linear"],
             ["Label interpolation", "Nearest neighbour (required for categorical labels)"],
             ["Intensity normalisation", "Per-volume z-score over non-zero voxels"],
             ["Cache dtype", "float16 image, uint8 label, memory-mapped"],
             ["3D patch size", "128 × 128 × 32"],
             ["3D patches per patient per epoch", "8"],
             ["Foreground sampling ratio", "0.7"],
             ["3D patches per epoch (total)", "1,376"],
             ["Sliding-window overlap", "0.5 with Gaussian blending"],
             ["Loss", "0.5 × weighted CE + 0.5 × (1 − mean soft Dice over "
                      "classes 1–4)"],
             ["CE class weighting", "Inverse square root of class frequency (≈ 175:1 "
                                    "fibroid:background)"]],
            widths=[2.6, 3.3], size=10, label="Table II.2")

    # ── Appendix III
    appx("III", "Source Code and Raw Observations",
         "The complete implementation is held in the team repository. The modules listed "
         "below constitute the pipeline; the connected-component procedure specified in "
         "Section 3.3.5 is reproduced in full because it is the task carried into the next "
         "semester.")
    R.table("Source modules",
            ["Module", "Purpose"],
            [["fibroid_seg/data.py", "Dataset pairing, audit and patient-level splitting"],
             ["fibroid_seg/cache.py", "Slice cache construction and the cached dataset "
                                      "(105× loading improvement)"],
             ["fibroid_seg/preprocess.py", "Resampling, normalisation and affine handling"],
             ["fibroid_seg/models/unet2d.py", "2D U-Net and the 2.5D channel-stacked variant"],
             ["fibroid_seg/models/attention.py", "Attention gate and Attention U-Net"],
             ["fibroid_seg/models/vol.py", "3D U-Net with anisotropic strides; SwinUNETR "
                                           "construction guard"],
             ["fibroid_seg/losses.py", "Composite CE + soft Dice loss and class weighting"],
             ["fibroid_seg/train.py", "Training loop, mixed precision, checkpoint selection"],
             ["fibroid_seg/evaluate.py", "Sliding-window inference and per-patient metrics"],
             ["analysis/stats.py", "Paired Wilcoxon tests and summary tables"],
             ["analysis/per_patient.py", "Per-patient agreement and winner analysis"],
             ["analysis/lesion_count.py", "Connected-component lesion counting (specified, "
                                          "pending full execution)"]],
            widths=[2.2, 3.7], size=10, label="Table III.1")
    R.p("Listing III.1 — connected-component lesion counting (analysis/lesion_count.py)",
        size=10, italic=True, before=10, after=4, align=WD_ALIGN_PARAGRAPH.LEFT)
    code = """import numpy as np, nibabel as nib
from scipy import ndimage

FIBROID_LABEL = 3
MIN_VOXELS    = 50          # rejects annotation speckle
STRUCTURE     = ndimage.generate_binary_structure(3, 3)   # 26-connectivity

def count_lesions(label_path):
    img  = nib.load(str(label_path))
    lab  = np.asarray(img.dataobj)
    mask = (lab == FIBROID_LABEL)
    if not mask.any():
        return 0, []
    cc, n = ndimage.label(mask, structure=STRUCTURE)
    sizes = ndimage.sum(mask, cc, index=range(1, n + 1))
    keep  = [int(s) for s in sizes if s >= MIN_VOXELS]
    zooms = img.header.get_zooms()[:3]
    vox_mm3 = float(np.prod(zooms))
    volumes_mm3 = [round(s * vox_mm3, 1) for s in keep]
    return len(keep), volumes_mm3"""
    for line in code.split("\n"):
        par = R.doc.add_paragraph()
        pf = par.paragraph_format
        pf.space_after = Pt(0); pf.line_spacing = 1.0; pf.left_indent = Inches(0.35)
        r = par.add_run(line if line else " ")
        r.font.name = "Consolas"; r.font.size = Pt(9.5)
    R.p("Raw per-patient observations for all 54 test patients across all 5 models (270 "
        "rows, with Dice, HD95, ASSD, precision and recall for each) are held as "
        "per_patient_test_metrics.xlsx (Evidence ID EV-10). The complete training logs for "
        "all five runs, covering 150 epochs in total, are held as EV-04 and EV-05.",
        before=10)

    # ── Appendix IV
    appx("IV", "Meeting Minutes, Peer Feedback and Mentor Feedback")
    R.table("Summary of recorded meetings",
            ["Week", "Attendees", "Principal decisions and actions"],
            [["1–2", "All three, mentor", "Topic approved. UMD identified as the only "
              "viable public dataset. Roles assigned."],
             ["3", "All three", "Dataset audit reported: 266 of 317 usable. Decision to "
              "exclude unpaired volumes explicitly rather than silently."],
             ["4", "All three", "Native geometry measured (13:1 anisotropy). Decision taken "
              "against isotropic resampling; 2.5D design proposed."],
             ["5–6", "All three", "Data-loader performance profiled; cache redesign "
              "agreed and implemented."],
             ["7–8", "All three", "2D, Attention and 2.5D models trained. Attention-gate "
              "bias defect found and fixed."],
             ["9–10", "All three", "3D U-Net configured deliberately small as a capacity "
              "control, after discussion. SwinUNETR overfit gate passed."],
             ["11", "All three", "Held-out test opened once. Wilcoxon tests run; two of four "
              "comparisons found non-significant."],
             ["12", "All three, mentor", "Mid-term presentation and mentor review. Six points "
              "raised (Table 4.9). Peer question prompts the per-patient analysis."],
             ["13", "All three", "Literature search for a second multi-fibroid dataset "
              "concluded: none publicly available. Connected-component substitute agreed."],
             ["14–15", "All three, mentor", "Per-patient analysis completed. Report and "
              "updated presentation assembled and verified."]],
            widths=[0.7, 1.3, 3.9], size=10, label="Table IV.1")
    R.table("Feedback received and disposition",
            ["Source", "Feedback", "Disposition"],
            [["Faculty mentor (Week 12)",
              "Six points: dataset multiplicity, add a multi-fibroid dataset, newer papers, "
              "confirm multiplicity in those papers, justify model selection, compare "
              "against the papers and confirm MRI modality.",
              "All six addressed; see Table 4.9 for the action and location of each."],
             ["Peer (Week 12)", "Asked whether the mean Dice concealed structure in the "
              "per-patient results.",
              "Prompted the analysis of Section 4.3.4, which became the project's principal "
              "finding."],
             ["Internal review (Week 12)", "A claim about the share of epoch time spent in "
              "validation was stale after a batch-size change.",
              "Corrected in the deck and in the explanatory material; recorded in Section 5.3."],
             ["Internal review (Week 9)", "Disagreement over whether to report the SwinUNETR "
              "failure at all.",
              "Resolved in favour of reporting it with an explicit diagnosis and an explicit "
              "statement of what it does not establish (Section 5.3)."]],
            widths=[1.3, 2.6, 2.0], size=10, label="Table IV.2")

    # ── Appendix V
    appx("V", "Vertical-Specific Evidence (VIP)",
         "The VIP vertical calls for evidence of the research gap, the methodology, the "
         "experiments and the analysis of results. The items below map that requirement to "
         "the relevant material.")
    R.table("VIP evidence mapping",
            ["VIP requirement", "Evidence in this report"],
            [["Research gap", "Five gaps identified in Section 2.3.1, derived from the "
              "comparison of five recent studies in Table 2.3"],
             ["Methodology", "Section 3.3: pipeline, preprocessing justified by measured "
              "geometry, model configurations isolating one variable each, evaluation "
              "protocol"],
             ["Experiments", "Five complete training runs of 30 epochs each (150 epochs "
              "total), logged as EV-04 and EV-05; pre-training gates in Section 4.2.2"],
             ["Technical outputs", "Five trained checkpoints; per-patient metrics for 54 "
              "patients × 5 models; reproducible split and cache"],
             ["Analysis of results", "Sections 4.3.2 to 4.3.5: statistical testing, failure "
              "diagnosis, per-patient analysis and qualitative assessment"],
             ["Draft publication material", "The comparison of Table 2.3 and the per-patient "
              "analysis of Section 4.3.4 constitute the basis of a short paper; no "
              "submission has been made (Appendix VI)"],
             ["Partner requirements and confidentiality", "Not applicable: no industry or "
              "community partner; all data are public under CC BY 4.0"]],
            widths=[1.9, 4.0], size=10, label="Table V.1")

    # ── Appendix VI
    appx("VI", "Publications, Certificates and Intellectual Property")
    R.p("No publication, competition certificate, patent or other intellectual-property "
        "filing arose from this semester's work. No paper has been submitted or presented. "
        "The team records the position for completeness.")
    R.table("Status of outputs under this heading",
            ["Item", "Status"],
            [["Journal or conference papers submitted", "None"],
             ["Papers presented", "None"],
             ["Competition participation and certificates", "None"],
             ["Patent or IP filings", "None"],
             ["Intended future output", "The literature comparison and the per-patient "
              "failure analysis are the candidate basis for a short paper once the "
              "lesion-count work of Section 6.2 is complete"],
             ["IP position", "Governed by the IPR Policy of SVKM’s NMIMS. No public "
              "disclosure of potentially patentable material has been made"]],
            widths=[2.4, 3.5], size=10, label="Table VI.1")

    # ── Appendix VII
    appx("VII", "AI-Tool Use Disclosure Log",
         "This log records each category of AI-tool use during the semester, its purpose and "
         "the verification applied to the output, as required by Section 6 of the Design "
         "Experience report format. The summary disclosure is given in Section 5.5.2.")
    R.table("AI-tool use disclosure log",
            ["#", "Purpose", "Where used", "Verification applied"],
            [["1", "Literature search support: locating candidate papers and datasets on "
                   "fibroid MRI segmentation",
              "Chapter 2 review", "Every paper opened and read at the primary source. Two "
              "sources could not be retrieved and are marked as such in Section 2.2.2 and in "
              "the References rather than cited for a figure."],
             ["2", "Coding assistance: drafting and refactoring of pipeline, model and "
                   "evaluation code",
              "fibroid_seg modules", "All code executed; unit tests written for the attention "
              "gate (gradient-flow) and the slice cache (output equivalence against the "
              "uncached loader)."],
             ["3", "Debugging assistance: diagnosis of the data-loader performance fault and "
                   "the attention-gate bias fault",
              "Sections 4.1.2, 4.1.3", "Both diagnoses confirmed empirically — the "
              "loader by a timing benchmark (105×), the gate by a gradient-flow assertion "
              "that failed before the fix and passed after."],
             ["4", "Figure generation: plotting code for the pipeline diagram, the project "
                   "plan and the per-patient analysis",
              "Figures 3.1, 3.2, 4.3", "All plotted values recomputed from the raw "
              "per-patient results; figures inspected against the underlying tables."],
             ["5", "Drafting and editorial support for the report and the presentation",
              "This report; mid-term deck", "Every factual claim and every number checked "
              "against the team's own logs, result files or the cited primary source by a "
              "member other than the drafter."],
             ["6", "Explanatory material: plain-language description of the results for team "
                   "study and for the viva",
              "README_RESULTS.md", "Checked line by line against Table 4.6 and Table 4.7."],
             ["—", "Experimental results, metrics and statistics",
              "Chapter 4", "NOT AI-generated. All training runs and all metric and "
              "statistical computations were executed by the team; the repository logs are "
              "the record of execution."]],
            widths=[0.35, 1.6, 1.25, 2.7], size=9.5, label="Table VII.1")
    R.p("One correction arising from this process is recorded for transparency: an "
        "AI-assisted claim about the proportion of each epoch spent in validation was "
        "accurate when first measured but became incorrect after the team changed the batch "
        "size. The error was caught by the review rule of Section 5.3 and corrected in both "
        "the presentation and the explanatory material.", before=10)
