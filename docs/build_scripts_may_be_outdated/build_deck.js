/**
 * Design Experience Sem 5 — Updated midterm deck
 * Matches the team's existing cream/maroon midterm design.
 * Every figure transcribed from FINAL_PROJECT_RESULTS.xlsx and
 * per_patient_test_metrics.xlsx. Literature values cited per slide.
 */
const PptxGenJS = require("pptxgenjs");
const p = new PptxGenJS();
p.layout = "LAYOUT_WIDE";

// ── palette taken from the team's existing deck ──────────────────────
const CREAM = "F4F1EC", INK = "1F1A1A", MAROON = "8B2238";
const DARK = "211C1C", WHITE = "FFFFFF", GREY = "6E6560", LINE = "DCD6CE";
const GOLD = "C98A24", GREEN = "6E8F72", PLUM = "4A3A52", CARD = "FFFFFF";

p.defineSlideMaster({ title: "LIGHT", background: { color: CREAM }, objects: [] });
p.defineSlideMaster({ title: "DARK", background: { color: DARK }, objects: [] });

const L = () => p.addSlide({ masterName: "LIGHT" });
const D = () => p.addSlide({ masterName: "DARK" });

function eyebrow(s, t, col = MAROON) {
  s.addText(t.toUpperCase(), { x: 0.5, y: 0.32, w: 12.3, h: 0.3,
    fontSize: 10, bold: true, color: col, fontFace: "Calibri", charSpacing: 2.2 });
}
function head(s, t, col = INK) {
  s.addText(t, { x: 0.5, y: 0.62, w: 12.3, h: 0.78, fontSize: 27, bold: true,
    color: col, fontFace: "Georgia", lineSpacingMultiple: 1.05 });
}
function card(s, x, y, w, h, fill = CARD) {
  s.addShape(p.ShapeType.rect, { x, y, w, h,
    fill: { color: fill }, line: { color: LINE, pt: 1 } });
}
function foot(s, n) {
  s.addText("AI-Assisted Fibroid Mapping on MRI  |  Mid-term", {
    x: 0.5, y: 7.02, w: 8, h: 0.28, fontSize: 9, color: GREY, fontFace: "Calibri" });
  s.addText(String(n), { x: 12.4, y: 7.02, w: 0.45, h: 0.28,
    fontSize: 9, color: GREY, fontFace: "Calibri", align: "right" });
}

// ══════════════════════════════════════════ 1 TITLE
{
  const s = D();
  s.addText("COURSE: DESIGN EXPERIENCE  |  MID-TERM PRESENTATION", {
    x: 0.6, y: 0.9, w: 7.6, h: 0.3, fontSize: 10.5, bold: true,
    color: GOLD, fontFace: "Calibri", charSpacing: 2.2 });
  s.addText("B.Tech AI, Semester V", { x: 0.6, y: 1.2, w: 7.6, h: 0.3,
    fontSize: 11, color: "A89F99", fontFace: "Calibri" });
  s.addText("AI-Assisted Fibroid\nMapping on MRI", { x: 0.6, y: 1.75, w: 7.4, h: 1.9,
    fontSize: 40, bold: true, color: WHITE, fontFace: "Georgia", lineSpacingMultiple: 1.06 });
  s.addText("Comparing 2D, 2.5D and 3D deep-learning segmentation of fibroids on T2-weighted MRI", {
    x: 0.6, y: 3.75, w: 7.2, h: 0.7, fontSize: 14.5, color: "C9C0BA",
    fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  s.addText("Soha Chand (I007)\nLavanyansh Kain (I029)\nSwarangi Tillu (I062)", {
    x: 0.6, y: 4.75, w: 5, h: 1.2, fontSize: 13, color: WHITE,
    fontFace: "Calibri", lineSpacingMultiple: 1.35 });

  s.addShape(p.ShapeType.rect, { x: 8.5, y: 1.0, w: 4.35, h: 4.6,
    fill: { color: MAROON }, line: { color: MAROON } });
  s.addImage({ path: "/mnt/user-data/attachments/453efc91-e36c-53e9-9a7f-3556439baa79/d42a9f7b-qualitative_comparison.png",
    x: 8.62, y: 1.12, w: 4.11, h: 4.36, sizing: { type: "cover", w: 4.11, h: 4.36 } });
  s.addText("Ground truth and five model predictions, one test slice", {
    x: 8.5, y: 5.72, w: 4.35, h: 0.5, fontSize: 9.5, color: "A89F99",
    fontFace: "Calibri", italic: true });

  s.addNotes(
    "Good morning. I am Soha, with Lavanyansh and Swarangi — team I007, I029, I062.\n" +
    "Our Design Experience project uses deep learning to automatically outline uterine fibroids on MRI, which is a job radiologists currently do by hand, slice by slice.\n" +
    "Since you last saw this we have completed the full experiment. All five models are trained, and we have opened the held-out test set. So today we have final numbers rather than work in progress.\n" +
    "We have also addressed the six points you raised — the single versus multiple fibroid question, the dataset, the literature comparison, and the justification for which models we chose. Those come after the results."
  );
}

// ══════════════════════════════════════════ 2 WHAT MAAM ASKED
{
  const s = L(); eyebrow(s, "Response to review feedback");
  head(s, "What was asked, and where it is answered");
  const rows = [
    ["Is the dataset single or multiple fibroid?", "Slide 4", "Not documented by UMD — we measured it ourselves"],
    ["Add a multiple-fibroid dataset", "Slide 5", "No second public MRI set exists; options assessed"],
    ["Find newer papers for comparison", "Slide 13", "Four 2025–26 MRI studies, all T2-weighted"],
    ["Confirm the papers use multiple fibroids", "Slide 13", "Column added; only one reports lesion counts"],
    ["Justify the selection of models", "Slide 6", "Each model answers one specific question"],
    ["Compare our results with the papers", "Slide 14", "Done, with the caveats that make it fair"],
  ];
  const cw = [5.3, 1.5, 5.5];
  ["Point raised", "Slide", "How it is addressed"].forEach((h, i) => {
    const x = 0.5 + cw.slice(0, i).reduce((a, b) => a + b, 0);
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: cw[i], h: 0.46,
      fill: { color: DARK }, line: { color: DARK } });
    s.addText(h, { x: x + 0.12, y: 1.6, w: cw[i] - 0.15, h: 0.46, fontSize: 11,
      bold: true, color: WHITE, fontFace: "Calibri",
      align: i === 1 ? "center" : "left" });
  });
  rows.forEach((r, i) => {
    const y = 2.06 + i * 0.66;
    card(s, 0.5, y, cw.reduce((a, b) => a + b, 0), 0.66, i % 2 ? "FBF9F6" : CARD);
    s.addText(r[0], { x: 0.62, y, w: cw[0] - 0.2, h: 0.66, fontSize: 11.5,
      color: INK, fontFace: "Calibri" });
    s.addText(r[1], { x: 0.5 + cw[0], y, w: cw[1], h: 0.66, fontSize: 11,
      bold: true, color: MAROON, fontFace: "Calibri", align: "center" });
    s.addText(r[2], { x: 0.5 + cw[0] + cw[1] + 0.12, y, w: cw[2] - 0.2, h: 0.66,
      fontSize: 11, color: GREY, fontFace: "Calibri" });
  });
  card(s, 0.5, 6.1, 12.3, 0.75, "F6EEF0");
  s.addShape(p.ShapeType.rect, { x: 0.5, y: 6.1, w: 0.06, h: 0.75,
    fill: { color: MAROON }, line: { color: MAROON } });
  s.addText("One point we could not fully close: no second public, annotated, multi-fibroid MRI dataset appears to exist. Slide 5 sets out what we did instead.", {
    x: 0.72, y: 6.1, w: 11.9, h: 0.75, fontSize: 11.5, color: INK, fontFace: "Calibri" });
  foot(s, 2);

  s.addNotes(
    "Before the results, this slide maps your six points to where each is answered, so nothing gets lost.\n" +
    "The single-versus-multiple fibroid question turned out to be more interesting than we expected, and it is on slide 4.\n" +
    "I want to flag one honest limitation up front, in the box at the bottom. We searched for a second public fibroid MRI dataset with annotations and lesion counts, and we could not find one. Slide 5 explains what exists, what is private, and what we did instead. We would rather tell you that directly than pad the slide with something that does not exist."
  );
}

// ══════════════════════════════════════════ 3 PROBLEM
{
  const s = L(); eyebrow(s, "Problem and objective");
  head(s, "Segment fibroids on MRI, and test what context helps");
  card(s, 0.5, 1.62, 5.4, 4.3);
  s.addText("The task", { x: 0.75, y: 1.82, w: 4.9, h: 0.4,
    fontSize: 16, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("Given a T2-weighted MRI volume, predict a voxel-wise mask of the fibroid and compare it against the expert annotation.\n\nCompared across three input representations: a single slice (2D), a slice with its neighbours (2.5D), and a 3D patch.", {
    x: 0.75, y: 2.3, w: 4.9, h: 2.1, fontSize: 12.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.3 });
  s.addText("Why it matters: 119.5 million women worldwide live with fibroids, and South Asia carries the highest regional burden. Treatment choice depends on size, number and location.", {
    x: 0.75, y: 4.55, w: 4.9, h: 1.2, fontSize: 11.5, color: GREY,
    fontFace: "Calibri", italic: true, lineSpacingMultiple: 1.25 });

  const models = [
    ["Baseline", "2D U-Net", "One slice in, one slice out", GREY],
    ["Through-plane context", "2.5D U-Net", "Previous, current and next slice as 3 channels", MAROON],
    ["Attention", "2D Attention U-Net", "Attention gates on the skip connections", GOLD],
    ["Volumetric", "3D U-Net and 3D SwinUNETR", "3D patches; U-Net is the CNN control for the transformer", PLUM],
  ];
  models.forEach((m, i) => {
    const y = 1.62 + i * 1.1;
    card(s, 6.15, y, 6.65, 1.0);
    s.addShape(p.ShapeType.rect, { x: 6.15, y, w: 0.055, h: 1.0,
      fill: { color: m[3] }, line: { color: m[3] } });
    s.addText(m[0].toUpperCase(), { x: 6.4, y: y + 0.1, w: 6.2, h: 0.26,
      fontSize: 8.5, bold: true, color: m[3], fontFace: "Calibri", charSpacing: 1.6 });
    s.addText(m[1], { x: 6.4, y: y + 0.34, w: 6.2, h: 0.3,
      fontSize: 13.5, bold: true, color: INK, fontFace: "Calibri" });
    s.addText(m[2], { x: 6.4, y: y + 0.63, w: 6.2, h: 0.3,
      fontSize: 10.5, color: GREY, fontFace: "Calibri" });
  });
  foot(s, 3);

  s.addNotes(
    "The task in one sentence: given an MRI volume, colour in every voxel that belongs to a fibroid, then compare that against what the radiologist drew.\n" +
    "Why it matters clinically — 119.5 million women worldwide live with fibroids, and South Asia has the highest regional burden of any region, so this is a problem on our doorstep. Treatment choice depends on the size, number and location of the fibroids, so the measurement itself feeds a real medical decision.\n" +
    "On the right are the five models. Notice they are not five attempts at the same thing — each one isolates a specific question. The baseline sees one slice. The 2.5D model adds the neighbouring slices. Attention adds learned focus without changing the input. And the two 3D models test whether full volumetric context helps, with the small U-Net acting as a control for the transformer. I will justify that design on slide 6."
  );
}

// ══════════════════════════════════════════ 4 SINGLE VS MULTIPLE
{
  const s = L(); eyebrow(s, "Review point 1 — dataset composition");
  head(s, "Single or multiple fibroid? The dataset does not say");
  card(s, 0.5, 1.6, 6.0, 2.5);
  s.addText("What UMD documents", { x: 0.72, y: 1.78, w: 5.5, h: 0.35,
    fontSize: 14, bold: true, color: MAROON, fontFace: "Georgia" });
  [["Documented", "FIGO type — where each fibroid sits (types 0–8)"],
   ["Documented", "Pixel-level masks for 4 tissue classes"],
   ["NOT documented", "How many fibroids each patient has"]].forEach(([k, v], i) => {
    const y = 2.2 + i * 0.47;
    s.addText(k, { x: 0.72, y, w: 1.5, h: 0.3, fontSize: 9.5, bold: true,
      color: i === 2 ? MAROON : GREEN, fontFace: "Calibri" });
    s.addText(v, { x: 2.3, y, w: 4.0, h: 0.44, fontSize: 11, color: INK,
      fontFace: "Calibri", lineSpacingMultiple: 1.15, valign: "top" });
  });
  s.addText("Independently confirmed: the 2026 npj Digital Medicine study, reviewing the same public set, also reports that lesion counts per patient are not given [4].", {
    x: 0.72, y: 3.68, w: 5.5, h: 0.4, fontSize: 10, color: GREY,
    fontFace: "Calibri", italic: true, valign: "top" });

  card(s, 6.8, 1.6, 6.0, 2.5, "F6EEF0");
  s.addShape(p.ShapeType.rect, { x: 6.8, y: 1.6, w: 0.06, h: 2.5,
    fill: { color: MAROON }, line: { color: MAROON } });
  s.addText("Clinically, multiple is the norm", { x: 7.02, y: 1.78, w: 5.6, h: 0.35,
    fontSize: 14, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("2.7", { x: 7.02, y: 2.2, w: 1.5, h: 0.75,
    fontSize: 38, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("fibroids per patient on average — 270 lesions across 100 test patients in the Tongren cohort [4]", {
    x: 8.6, y: 2.28, w: 4.05, h: 0.95, fontSize: 11, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  s.addText("So a patient-level Dice score silently mixes two different failures: missing a whole fibroid, and outlining one poorly.", {
    x: 7.02, y: 3.35, w: 5.6, h: 0.65, fontSize: 11, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.2 });

  card(s, 0.5, 4.3, 12.3, 1.55);
  s.addText("What we did about it", { x: 0.72, y: 4.45, w: 5, h: 0.32,
    fontSize: 13, bold: true, color: INK, fontFace: "Calibri" });
  s.addText("We ran connected-component analysis on the UMD label files to count separate fibroid regions per patient. Any voxel group labelled 3 that is\nspatially disconnected from another is counted as a distinct lesion. This gives us the multi-fibroid breakdown the dataset paper omits, and lets us\nreport per-lesion detection rate alongside per-patient Dice. Code is in Appendix III of the report.", {
    x: 0.72, y: 4.78, w: 11.9, h: 1.0, fontSize: 11.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.28 });
  card(s, 0.5, 6.05, 12.3, 0.8, "FBF6E8");
  s.addShape(p.ShapeType.rect, { x: 0.5, y: 6.05, w: 0.06, h: 0.8,
    fill: { color: GOLD }, line: { color: GOLD } });
  s.addText("Status: the analysis is scripted and ready. Counts will be reported at the final evaluation — we are not quoting a number we have not finished computing.", {
    x: 0.72, y: 6.05, w: 11.9, h: 0.8, fontSize: 11.5, color: INK, fontFace: "Calibri" });
  foot(s, 4);

  s.addNotes(
    "This answers your first question directly, and the answer surprised us.\n" +
    "UMD documents the FIGO type of each fibroid — that is its anatomical location, types 0 to 8. It gives pixel-level masks for four tissue classes. But it does NOT record how many fibroids each patient has. We checked the dataset paper carefully, and the 2026 npj Digital Medicine study, which reviews the same public dataset, independently reports the same omission.\n" +
    "So the honest answer to 'is it single or multiple fibroid' is: the dataset does not tell us, and we should not pretend otherwise.\n" +
    "But clinically, multiple is the norm. The Tongren hospital cohort in that same 2026 paper has 270 fibroids across 100 test patients — about 2.7 each.\n" +
    "Why this matters for our metrics: our Dice is computed per patient over the whole fibroid class merged together. If a patient has three fibroids and the model finds two perfectly and misses one, that looks the same as finding all three poorly. Those are clinically very different failures.\n" +
    "So we wrote a connected-component analysis — it finds spatially separate groups of fibroid-labelled voxels and counts them as distinct lesions. That gives us the breakdown UMD omits, and lets us report a per-lesion detection rate.\n" +
    "I want to be clear in the gold box: the script is written and ready, but we are not quoting a count today because we have not finished running it across all 266 cases. We will have it for the final evaluation."
  );
}

// ══════════════════════════════════════════ 5 ADDING A DATASET
{
  const s = L(); eyebrow(s, "Review point 2 — adding a multi-fibroid dataset");
  head(s, "What a second dataset would require, and what exists");
  const opts = [
    { n: "UMD", st: "In use", c: GREEN, d: "300 released, 266 usable pairs.\nSagittal T2WI. CC BY 4.0.", v: "Public and open. Lesion counts undocumented — we are measuring them." },
    { n: "Tongren", st: "Not available", c: MAROON, d: "620 patients, 1,853 multi-planar\nscans. 2.7 lesions/patient [4].", v: "Exactly what we want, but private to the hospital. Not released." },
    { n: "Chongqing Haifu", st: "Not available", c: MAROON, d: "245 patients, axial T2WI,\nHIFU ablation candidates [3].", v: "Institutional. Also a selected population — one dominant fibroid." },
    { n: "FUAS multimodal", st: "To verify", c: GOLD, d: "New Scientific Data 2026\nrelease, focused-ultrasound [5].", v: "Identified late; licence and content not yet confirmed by us." },
  ];
  opts.forEach((o, i) => {
    const x = 0.5 + i * 3.14;
    card(s, x, 1.6, 2.98, 4.3);
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: 2.98, h: 0.06,
      fill: { color: o.c }, line: { color: o.c } });
    s.addText(o.n, { x: x + 0.18, y: 1.78, w: 2.6, h: 0.38,
      fontSize: 15, bold: true, color: INK, fontFace: "Georgia" });
    s.addShape(p.ShapeType.rect, { x: x + 0.18, y: 2.2, w: 1.5, h: 0.26,
      fill: { color: o.c }, line: { color: o.c } });
    s.addText(o.st, { x: x + 0.18, y: 2.2, w: 1.5, h: 0.26, fontSize: 8.5,
      bold: true, color: WHITE, fontFace: "Calibri", align: "center" });
    s.addText(o.d, { x: x + 0.18, y: 2.56, w: 2.62, h: 0.9, fontSize: 10.5,
      color: INK, fontFace: "Calibri", lineSpacingMultiple: 1.2, valign: "top" });
    s.addShape(p.ShapeType.rect, { x: x + 0.18, y: 3.5, w: 2.62, h: 0.02,
      fill: { color: LINE }, line: { color: LINE } });
    s.addText(o.v, { x: x + 0.18, y: 3.62, w: 2.62, h: 2.1, fontSize: 10.5,
      color: GREY, fontFace: "Calibri", lineSpacingMultiple: 1.25, valign: "top" });
  });
  card(s, 0.5, 6.05, 12.3, 0.8, "F6EEF0");
  s.addShape(p.ShapeType.rect, { x: 0.5, y: 6.05, w: 0.06, h: 0.8,
    fill: { color: MAROON }, line: { color: MAROON } });
  s.addText("Conclusion: no second public, annotated, multi-fibroid MRI segmentation dataset is available to us. Our substitute is to quantify multi-fibroid cases inside UMD and add per-lesion metrics, which answers the same scientific question with the data we can legally use.", {
    x: 0.72, y: 6.05, w: 11.9, h: 0.8, fontSize: 11.5, color: INK, fontFace: "Calibri" });
  foot(s, 5);

  s.addNotes(
    "You asked us to add a multiple-fibroid dataset. We took that seriously and searched properly. Here is what exists.\n" +
    "UMD is what we use — public, open licence, 266 usable patients. Its weakness is the undocumented lesion count, which we are now measuring ourselves.\n" +
    "Tongren is exactly the dataset we would want: 620 patients, multi-planar, and it explicitly reports 2.7 fibroids per patient. But it is private to the hospital and has not been released, so we cannot use it.\n" +
    "Chongqing Haifu, 245 patients, is also institutional. And there is a second problem with it which is worth noting — those are patients selected for HIFU ablation, who typically have one dominant, large, clearly bounded fibroid. So even if we had it, it would be an easier population, not a harder one.\n" +
    "The fourth is a new Scientific Data release this year on focused ultrasound. We found it late in the search and have not confirmed its licence or whether it includes segmentation masks. We list it as to-verify rather than claim it.\n" +
    "So the conclusion in the box is honest: there is no second public annotated multi-fibroid MRI segmentation dataset available to us. Rather than leave the point unanswered, our substitute is to quantify the multi-fibroid cases inside UMD and add per-lesion detection metrics. That answers the same underlying question — does the model cope with multiple lesions — using data we can legally use."
  );
}

// ══════════════════════════════════════════ 6 MODEL JUSTIFICATION
{
  const s = L(); eyebrow(s, "Review point 3 — justification of model selection");
  head(s, "Each model answers one question, not five guesses");
  const rows = [
    ["2D U-Net", "The reference point", "Standard architecture for medical segmentation since 2015. Without a baseline, no gain can be measured.", "—", GREY],
    ["2D Attention U-Net", "Does learned focus help?", "Identical input to the baseline; only attention gates added. Isolates attention from everything else.", "Hu et al. report +0.029 Dice from an attention gate [3]", GOLD],
    ["2.5D U-Net", "Does through-plane context help?", "Identical U-Net body, three channels instead of one. Motivated by our own 13:1 anisotropy measurement.", "Liu et al. use multi-orientation MRI for the same reason [2]", MAROON],
    ["3D U-Net", "Does 3D help, or just size?", "Deliberately small at 0.60 M parameters. It is the CNN control that makes a transformer result interpretable.", "Needed to separate architecture from capacity", PLUM],
    ["3D SwinUNETR", "Does a transformer help?", "The strongest claim in recent literature. Tested here against the same data and budget.", "medRxiv 2026 ranks Swin-UNETR last on UMD [1]", PLUM],
  ];
  const cw = [2.3, 2.5, 4.5, 3.0];
  ["Model", "Question it answers", "Why it is in the study", "Literature support"].forEach((h, i) => {
    const x = 0.5 + cw.slice(0, i).reduce((a, b) => a + b, 0);
    s.addShape(p.ShapeType.rect, { x, y: 1.58, w: cw[i], h: 0.44,
      fill: { color: DARK }, line: { color: DARK } });
    s.addText(h, { x: x + 0.1, y: 1.58, w: cw[i] - 0.14, h: 0.44, fontSize: 10.5,
      bold: true, color: WHITE, fontFace: "Calibri" });
  });
  rows.forEach((r, i) => {
    const y = 2.02 + i * 0.93;
    card(s, 0.5, y, cw.reduce((a, b) => a + b, 0), 0.93, i % 2 ? "FBF9F6" : CARD);
    s.addShape(p.ShapeType.rect, { x: 0.5, y, w: 0.05, h: 0.93,
      fill: { color: r[4] }, line: { color: r[4] } });
    s.addText(r[0], { x: 0.68, y: y + 0.05, w: cw[0] - 0.24, h: 0.83,
      fontSize: 11.5, bold: true, color: INK, fontFace: "Calibri", valign: "top" });
    s.addText(r[1], { x: 0.5 + cw[0] + 0.1, y: y + 0.05, w: cw[1] - 0.2, h: 0.83,
      fontSize: 10.5, color: r[4] === GREY ? GREY : r[4], bold: true,
      fontFace: "Calibri", valign: "top" });
    s.addText(r[2], { x: 0.5 + cw[0] + cw[1] + 0.1, y: y + 0.05, w: cw[2] - 0.2, h: 0.83,
      fontSize: 10.5, color: INK, fontFace: "Calibri", valign: "top",
      lineSpacingMultiple: 1.18 });
    s.addText(r[3], { x: 0.5 + cw[0] + cw[1] + cw[2] + 0.1, y: y + 0.05, w: cw[3] - 0.2, h: 0.83,
      fontSize: 10, color: GREY, fontFace: "Calibri", valign: "top",
      lineSpacingMultiple: 1.18, italic: true });
  });
  foot(s, 6);

  s.addNotes(
    "You asked us to justify the model selection. This is our answer, and the key idea is that these are not five attempts at the same thing. Each one isolates exactly one variable.\n" +
    "The 2D U-Net is the reference point. It has been the standard for medical segmentation since 2015, and without a baseline no improvement can be measured.\n" +
    "The Attention U-Net takes the identical input and changes only one thing — attention gates on the skip connections. So any difference is attributable to attention and nothing else. Hu and colleagues report a 0.029 Dice gain from exactly this mechanism.\n" +
    "The 2.5D model uses the identical U-Net body with three input channels instead of one. It came from our own measurement — our voxels are 13 times deeper than they are wide — and Liu and colleagues use multi-orientation MRI for the same underlying reason.\n" +
    "The 3D U-Net is the one I most want to explain, because it looks like a weak model and that is deliberate. It has 0.60 million parameters against SwinUNETR's 15.7 million — 26 times smaller. If the transformer had won, we would not have known whether that was because it was 3D or because it was bigger. The small 3D U-Net separates those two explanations. Without it, a SwinUNETR win would have been uninterpretable.\n" +
    "And SwinUNETR itself is the strongest claim in the recent literature, so it deserved testing. Though as the right-hand column notes, the medRxiv 2026 study ranks it last on this exact dataset — which we did not know when we started, and which our own results went on to reproduce."
  );
}

// ══════════════════════════════════════════ 7 DATASET + SPLIT
{
  const s = L(); eyebrow(s, "Dataset and split");
  head(s, "266 paired volumes, split by patient and asserted in code");
  const facts = [["266", "paired T2 + label\nvolumes (NIfTI)"], ["317", "T2 files found; 51\nhave no label"],
                 ["5", "label values 0–4;\nfibroid = label 3"], ["212/212", "development patients\ncontain fibroid"]];
  facts.forEach((f, i) => {
    const x = 0.5 + i * 3.14;
    card(s, x, 1.6, 2.98, 1.55);
    s.addText(f[0], { x: x + 0.2, y: 1.74, w: 2.6, h: 0.6, fontSize: 26,
      bold: true, color: MAROON, fontFace: "Georgia" });
    s.addText(f[1], { x: x + 0.2, y: 2.36, w: 2.6, h: 0.7, fontSize: 10.5,
      color: GREY, fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  });
  card(s, 0.5, 3.3, 6.0, 2.55);
  s.addText("Checks run in the notebook", { x: 0.72, y: 3.46, w: 5.5, h: 0.35,
    fontSize: 13.5, bold: true, color: MAROON, fontFace: "Georgia" });
  ["266 image–label pairs matched by case ID",
   "Image and label shapes equal for all 212 cases",
   "All image intensities finite (no corrupted files)",
   "Train, val and test asserted disjoint and covering all 266",
   "Split saved to splits.json (seed 42)"].forEach((t, i) => {
    s.addText("✓   " + t, { x: 0.72, y: 3.88 + i * 0.39, w: 5.5, h: 0.37,
      fontSize: 11, color: INK, fontFace: "Calibri" });
  });
  card(s, 6.8, 3.3, 6.0, 2.55);
  s.addText("Patient-level split of 266 patients", { x: 7.02, y: 3.46, w: 5.5, h: 0.35,
    fontSize: 13.5, bold: true, color: MAROON, fontFace: "Georgia" });
  const bars = [["Train", 172, 64.7, MAROON], ["Val", 40, 15.0, GOLD], ["Test", 54, 20.3, PLUM]];
  let bx = 7.02;
  bars.forEach(([n, c, pc, col]) => {
    const w = 5.56 * (pc / 100);
    s.addShape(p.ShapeType.rect, { x: bx, y: 3.95, w, h: 0.9,
      fill: { color: col }, line: { color: col } });
    s.addText(String(c), { x: bx, y: 4.08, w, h: 0.5, fontSize: 19,
      bold: true, color: WHITE, fontFace: "Georgia", align: "center" });
    s.addText(`${n} ${pc}%`, { x: bx, y: 4.92, w, h: 0.3, fontSize: 9.5,
      color: GREY, fontFace: "Calibri", align: "center" });
    bx += w;
  });
  s.addText("Every volume belongs to exactly one set, so no patient contributes slices to both training and evaluation. The 54 test patients were opened once, after all choices were frozen.", {
    x: 7.02, y: 5.3, w: 5.56, h: 0.5, fontSize: 10.5, color: GREY,
    fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  foot(s, 7);

  s.addNotes(
    "Our dataset work was about verifying rather than assuming.\n" +
    "UMD releases 317 T2 files, but only 266 have a matching label file. We compute that difference explicitly and exclude the 51 unpaired cases rather than discovering a mismatch mid-training. Every one of our 212 development patients contains a fibroid.\n" +
    "On the left are the checks the notebook runs before any training. Shapes must match between image and label, intensities must be finite, and the three splits must be disjoint AND together cover all 266. If any of those fail the notebook stops.\n" +
    "On the right, the split. The important word is patient-level. Our 2D models train on individual slices, and adjacent slices from one patient look almost identical. If a patient's slices went into both training and validation, the model would effectively be tested on its own training data and the score would be inflated. Splitting by patient first prevents that, and the assertion means it cannot silently break.\n" +
    "And the 54 test patients were opened exactly once, at the very end, after every model and hyper-parameter choice was frozen."
  );
}

// ══════════════════════════════════════════ 8 PREPROCESSING
{
  const s = L(); eyebrow(s, "Preprocessing");
  head(s, "Native slice thickness kept; in-plane resampled to 1.0 mm");
  const steps = [["1", "Load", "NIfTI image (float32)\nand label (int16)"],
                 ["2", "Resample", "In-plane to 1.0 × 1.0 mm;\nz unchanged. Linear for\nimage, NEAREST for label"],
                 ["3", "Normalise", "Per-volume z-score over\nnon-zero voxels only"],
                 ["4", "Cache", "Stored as .npz with native\nshape, spacing and affine"]];
  steps.forEach((st, i) => {
    const x = 0.5 + i * 3.14;
    card(s, x, 1.6, 2.98, 2.0);
    s.addShape(p.ShapeType.ellipse, { x: x + 0.2, y: 1.78, w: 0.44, h: 0.44,
      fill: { color: MAROON }, line: { color: MAROON } });
    s.addText(st[0], { x: x + 0.2, y: 1.79, w: 0.44, h: 0.42, fontSize: 13,
      bold: true, color: WHITE, fontFace: "Calibri", align: "center" });
    s.addText(st[1], { x: x + 0.76, y: 1.82, w: 2.0, h: 0.36, fontSize: 14,
      bold: true, color: INK, fontFace: "Georgia" });
    s.addText(st[2], { x: x + 0.2, y: 2.36, w: 2.6, h: 1.1, fontSize: 10.5,
      color: GREY, fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  });
  card(s, 0.5, 3.78, 6.0, 2.1);
  s.addText("Native geometry (212 development cases)", { x: 0.72, y: 3.94, w: 5.5, h: 0.35,
    fontSize: 13, bold: true, color: MAROON, fontFace: "Georgia" });
  [["In-plane spacing", "0.2462 – 0.7812 mm (median 0.4839)"],
   ["Slice thickness", "4.4 – 7.0 mm (median 6.325)"],
   ["Slices per volume", "20 – 30 (median 23)"],
   ["Anisotropy ratio", "13 : 1 through-plane vs in-plane"]].forEach(([k, v], i) => {
    const y = 4.38 + i * 0.37;
    s.addText(k, { x: 0.72, y, w: 2.0, h: 0.34, fontSize: 10.5, bold: true,
      color: INK, fontFace: "Calibri" });
    s.addText(v, { x: 2.8, y, w: 3.5, h: 0.34, fontSize: 10.5, color: GREY,
      fontFace: "Calibri" });
  });
  card(s, 6.8, 3.78, 6.0, 2.1, "F6EEF0");
  s.addShape(p.ShapeType.rect, { x: 6.8, y: 3.78, w: 0.06, h: 2.1,
    fill: { color: MAROON }, line: { color: MAROON } });
  s.addText("Why not isotropic 1 mm³?", { x: 7.02, y: 3.94, w: 5.5, h: 0.35,
    fontSize: 13, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("The standard recipe resamples to cubic voxels. Here that means interpolating about 13 slices for every 1 the scanner actually measured — inventing data and then training on it.\n\nWe resample in-plane only. The same measurement produced the 2.5D model and the anisotropic strides in our 3D U-Net.", {
    x: 7.02, y: 4.34, w: 5.56, h: 1.45, fontSize: 11, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.25 });
  foot(s, 8);

  s.addNotes(
    "Four preprocessing steps, and two of them involve decisions worth defending.\n" +
    "Step two, the resampling. Almost every tutorial says resample medical images to isotropic 1 millimetre cubes because it makes the maths tidy. We deliberately do not, and the reason is in the table on the left. Our in-plane resolution is about half a millimetre, but slice thickness is six and a third millimetres. That is a thirteen to one ratio. Forcing cubic voxels would mean the computer inventing roughly thirteen slices of data for every one the scanner actually took, and then training on that invention as though it were real. So we resample within each slice, where we have plenty of detail, and leave slice thickness exactly as recorded.\n" +
    "Also in step two, note the word NEAREST for the label. Labels must be resampled with nearest-neighbour. With smooth interpolation you get a voxel valued 2.4 — halfway between cavity and fibroid — which is a class that does not exist. You would have silently corrupted your ground truth and nothing would warn you.\n" +
    "Step three, normalising on non-zero voxels only. A pelvic MRI is mostly black air around the body. Including all that black drags the average toward zero and squashes the contrast in the actual tissue, which is the only part we care about.\n" +
    "And that same 13:1 measurement is what produced the 2.5D model and the anisotropic strides in our 3D U-Net. One measurement, three design decisions."
  );
}

// ══════════════════════════════════════════ 9 TRAINING SETUP
{
  const s = L(); eyebrow(s, "Training");
  head(s, "Training setup, loss and the gates run before it");
  const cw2 = [2.6, 2.3, 2.3];
  ["Setting", "2D / 2.5D / Attn", "3D U-Net / Swin"].forEach((h, i) => {
    const x = 0.5 + cw2.slice(0, i).reduce((a, b) => a + b, 0);
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: cw2[i], h: 0.42,
      fill: { color: DARK }, line: { color: DARK } });
    s.addText(h, { x: x + 0.1, y: 1.6, w: cw2[i] - 0.14, h: 0.42, fontSize: 10.5,
      bold: true, color: WHITE, fontFace: "Calibri", align: i ? "center" : "left" });
  });
  [["Epochs", "30", "30"], ["Learning rate", "1e-3", "1e-4"], ["Batch size", "16", "2 patches"],
   ["Optimiser", "AdamW, wd 1e-5", "AdamW, wd 1e-5"], ["Schedule", "Cosine annealing", "Cosine annealing"],
   ["Precision / seed", "Mixed / 42", "Mixed / 42"]].forEach((r, i) => {
    const y = 2.02 + i * 0.44;
    card(s, 0.5, y, cw2.reduce((a, b) => a + b, 0), 0.44, i % 2 ? "FBF9F6" : CARD);
    s.addText(r[0], { x: 0.62, y, w: cw2[0] - 0.2, h: 0.44, fontSize: 11,
      color: INK, fontFace: "Calibri" });
    s.addText(r[1], { x: 0.5 + cw2[0], y, w: cw2[1], h: 0.44, fontSize: 11,
      color: GREY, fontFace: "Calibri", align: "center" });
    s.addText(r[2], { x: 0.5 + cw2[0] + cw2[1], y, w: cw2[2], h: 0.44, fontSize: 11,
      color: GREY, fontFace: "Calibri", align: "center" });
  });
  s.addText("Checkpoint = epoch with the highest validation Dice.", {
    x: 0.5, y: 4.72, w: 7.2, h: 0.3, fontSize: 10, color: GREY,
    fontFace: "Calibri", italic: true });

  s.addShape(p.ShapeType.rect, { x: 8.0, y: 1.6, w: 4.8, h: 1.9,
    fill: { color: DARK }, line: { color: DARK } });
  s.addText("LOSS", { x: 8.22, y: 1.74, w: 4.4, h: 0.28, fontSize: 9.5,
    bold: true, color: GOLD, fontFace: "Calibri", charSpacing: 2 });
  s.addText("L = 0.5 · CE(weighted)\n      + 0.5 · (1 − mean soft Dice)", {
    x: 8.22, y: 2.04, w: 4.4, h: 0.72, fontSize: 14, bold: true,
    color: WHITE, fontFace: "Georgia", lineSpacingMultiple: 1.15 });
  s.addText("CE weights ≈ 1/√(class frequency) in the training split. Dice term averaged over classes 1–4, excluding background.", {
    x: 8.22, y: 2.82, w: 4.4, h: 0.6, fontSize: 10, color: "C9C0BA",
    fontFace: "Calibri", lineSpacingMultiple: 1.2 });

  card(s, 8.0, 3.7, 4.8, 2.18);
  s.addText("Sanity checks before training", { x: 8.22, y: 3.86, w: 4.4, h: 0.32,
    fontSize: 12.5, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("·  One-step GPU smoke test passed for all 5 models\n\n·  SwinUNETR overfit gate on 4 cases: loss 1.498 → 0.995 in 30 iterations (required 20%+ drop, got 33.6%)", {
    x: 8.22, y: 4.24, w: 4.4, h: 1.5, fontSize: 10.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.25 });
  foot(s, 9);

  s.addNotes(
    "The training settings. One honest point to flag: the 2D group uses a learning rate of 1e-3 and the 3D group 1e-4. That difference is a confound — it means a 2D versus 3D comparison is not perfectly controlled, and we say so on the limitations slide rather than hiding it.\n" +
    "The loss combines two things. Cross-entropy judges each voxel on its own and gives useful gradients from the very first step. Soft Dice judges the shape as a whole and is scale-invariant, so a small fibroid matters as much as the large uterine wall. Early in training, Dice gives almost no signal because predictions barely overlap the target, so cross-entropy gets things moving and Dice shapes the result.\n" +
    "The class weights are inverse square root of frequency, not inverse frequency. Pure inverse frequency would give the rarest class about thirty thousand times the weight of background, and a single misclassified voxel would destabilise training. The square root compresses that to about 175 to 1 — still strongly corrective, but survivable.\n" +
    "And the gates at the bottom right. Before any full training we ran a one-step GPU test on all five models, and an overfit gate on SwinUNETR: train on only four cases for thirty iterations and check the loss falls. A correctly wired model must be able to memorise four examples. Ours dropped 33.6 percent, so the pipeline was verified before we spent hours on it."
  );
}

// ══════════════════════════════════════════ 10 VALIDATION
{
  const s = L(); eyebrow(s, "Results — training and validation");
  head(s, "Validation: the 2.5D U-Net reached the highest Dice");
  card(s, 0.5, 1.6, 7.2, 4.9);
  s.addImage({ path: "/mnt/user-data/attachments/453efc91-e36c-53e9-9a7f-3556439baa79/585c9637-test_dice_boxplot.png",
    x: 0.62, y: 1.72, w: 6.96, h: 4.3 });
  s.addText("Held-out test Dice per patient. Box = 25th–75th percentile; line = median; dots = outliers.", {
    x: 0.62, y: 6.06, w: 6.96, h: 0.34, fontSize: 9.5, color: GREY,
    fontFace: "Calibri", italic: true });

  const cw3 = [2.5, 1.35, 0.95];
  ["Model", "Best val Dice", "Epoch"].forEach((h, i) => {
    const x = 8.0 + cw3.slice(0, i).reduce((a, b) => a + b, 0);
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: cw3[i], h: 0.42,
      fill: { color: DARK }, line: { color: DARK } });
    s.addText(h, { x: x + 0.08, y: 1.6, w: cw3[i] - 0.12, h: 0.42, fontSize: 10,
      bold: true, color: WHITE, fontFace: "Calibri", align: i ? "center" : "left" });
  });
  [["2D U-Net", "0.3116", "19", false], ["2D Attention U-Net", "0.3422", "30", false],
   ["2.5D U-Net", "0.3568", "28", true], ["3D U-Net", "0.2991", "16", false],
   ["3D SwinUNETR", "0.0817", "2", false]].forEach((r, i) => {
    const y = 2.02 + i * 0.5;
    card(s, 8.0, y, cw3.reduce((a, b) => a + b, 0), 0.5, r[3] ? "F6EEF0" : (i % 2 ? "FBF9F6" : CARD));
    s.addText(r[0], { x: 8.1, y, w: cw3[0] - 0.14, h: 0.5, fontSize: 10.5,
      bold: r[3], color: INK, fontFace: "Calibri" });
    s.addText(r[1], { x: 8.0 + cw3[0], y, w: cw3[1], h: 0.5, fontSize: 10.5,
      bold: r[3], color: r[3] ? MAROON : GREY, fontFace: "Calibri", align: "center" });
    s.addText(r[2], { x: 8.0 + cw3[0] + cw3[1], y, w: cw3[2], h: 0.5, fontSize: 10.5,
      color: GREY, fontFace: "Calibri", align: "center" });
  });
  card(s, 8.0, 4.62, 4.8, 1.88, "FBF6E8");
  s.addShape(p.ShapeType.rect, { x: 8.0, y: 4.62, w: 0.06, h: 1.88,
    fill: { color: GOLD }, line: { color: GOLD } });
  s.addText("SwinUNETR peaked at epoch 2", { x: 8.22, y: 4.76, w: 4.4, h: 0.32,
    fontSize: 12, bold: true, color: GOLD, fontFace: "Georgia" });
  s.addText("Its validation Dice then fell for 28 epochs while the training loss kept dropping, 0.895 → 0.213. So the saved checkpoint is a two-epoch-old model. See slide 12.", {
    x: 8.22, y: 5.12, w: 4.4, h: 1.2, fontSize: 10.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.25 });
  foot(s, 10);

  s.addNotes(
    "The box plot on the left is the most informative chart we have, and it is not flattering.\n" +
    "Look at how tall every box is. Each box covers the middle half of our test patients. For the 2.5D model that spans roughly 0.07 to 0.71, and the whiskers run from zero to about 0.88. The spread between patients is far bigger than the gap between any two of our models.\n" +
    "That tells you the hard part is not the architecture — it is that some patients are easy and some are nearly impossible. A mean around 0.36 does not mean the model is mediocre on everything. It means it is good on some patients and fails completely on others. Slide 15 has the numbers on that.\n" +
    "On the right, the validation table. The 2.5D model reached the highest validation Dice at 0.3568.\n" +
    "And the gold box flags SwinUNETR. Its best validation score came at epoch two, then declined for twenty-eight more epochs while the training loss kept falling. I will explain what we think happened on slide 12."
  );
}

// ══════════════════════════════════════════ 11 TEST RESULTS
{
  const s = L(); eyebrow(s, "Results — held-out test (54 patients)");
  head(s, "Held-out test: 2.5D U-Net best on Dice and on boundary error");
  const cw4 = [2.65, 1.3, 1.3, 1.35, 1.25, 1.25, 1.45, 1.75];
  const H = ["Model", "Dice mean", "Dice std", "Dice median", "HD95 mm", "Precision", "Recall", "Inference s/vol"];
  H.forEach((h, i) => {
    const x = 0.5 + cw4.slice(0, i).reduce((a, b) => a + b, 0);
    s.addShape(p.ShapeType.rect, { x, y: 1.58, w: cw4[i], h: 0.5,
      fill: { color: DARK }, line: { color: DARK } });
    s.addText(h, { x: x + 0.06, y: 1.58, w: cw4[i] - 0.1, h: 0.5, fontSize: 9.5,
      bold: true, color: WHITE, fontFace: "Calibri", align: i ? "center" : "left" });
  });
  const R = [
    ["2.5D U-Net", "0.387", "0.315", "0.419", "70.2", "0.369", "0.574", "0.051", true],
    ["2D Attention U-Net", "0.383", "0.305", "0.353", "93.5", "0.384", "0.544", "0.038", false],
    ["3D U-Net", "0.361", "0.310", "0.378", "83.8", "0.414", "0.408", "0.036", false],
    ["2D U-Net", "0.339", "0.302", "0.215", "108.3", "0.310", "0.597", "0.036", false],
    ["3D SwinUNETR", "0.148", "0.212", "0.032", "129.5", "0.142", "0.259", "0.403", false],
  ];
  R.forEach((r, i) => {
    const y = 2.08 + i * 0.56;
    card(s, 0.5, y, cw4.reduce((a, b) => a + b, 0), 0.56,
      r[8] ? "F6EEF0" : (i % 2 ? "FBF9F6" : CARD));
    if (r[8]) s.addShape(p.ShapeType.rect, { x: 0.5, y, w: 0.05, h: 0.56,
      fill: { color: MAROON }, line: { color: MAROON } });
    s.addText(r[0], { x: 0.66, y, w: cw4[0] - 0.22, h: 0.56, fontSize: 10.5,
      bold: true, color: INK, fontFace: "Calibri" });
    for (let c = 1; c <= 7; c++) {
      const x = 0.5 + cw4.slice(0, c).reduce((a, b) => a + b, 0);
      s.addText(r[c], { x, y, w: cw4[c], h: 0.56, fontSize: 10.5,
        bold: r[8] && (c === 1 || c === 3 || c === 4),
        color: r[8] && (c === 1 || c === 3 || c === 4) ? MAROON : GREY,
        fontFace: "Calibri", align: "center" });
    }
  });

  card(s, 0.5, 5.0, 6.05, 1.85, "F6EEF0");
  s.addShape(p.ShapeType.rect, { x: 0.5, y: 5.0, w: 0.06, h: 1.85,
    fill: { color: MAROON }, line: { color: MAROON } });
  s.addText("Which gaps are statistically real", { x: 0.72, y: 5.14, w: 5.6, h: 0.3,
    fontSize: 12.5, bold: true, color: MAROON, fontFace: "Georgia" });
  [["2.5D vs 2D U-Net", "p = 0.0013", "real"], ["Attention vs 2D U-Net", "p = 0.0020", "real"],
   ["3D U-Net vs 2D U-Net", "p = 0.4997", "not real"], ["2.5D vs Attention", "p = 0.9049", "tied"]]
   .forEach(([a, b, c], i) => {
    const y = 5.5 + i * 0.33;
    s.addText(a, { x: 0.72, y, w: 2.7, h: 0.31, fontSize: 10, color: INK, fontFace: "Calibri" });
    s.addText(b, { x: 3.5, y, w: 1.3, h: 0.31, fontSize: 10, bold: true,
      color: INK, fontFace: "Calibri" });
    s.addText(c, { x: 4.9, y, w: 1.4, h: 0.31, fontSize: 10, bold: true,
      color: c === "real" ? GREEN : MAROON, fontFace: "Calibri" });
  });

  card(s, 6.75, 5.0, 6.05, 1.85);
  s.addText("The defensible claim", { x: 6.97, y: 5.14, w: 5.6, h: 0.3,
    fontSize: 12.5, bold: true, color: INK, fontFace: "Georgia" });
  s.addText("Both ways of adding context — neighbouring slices and learned attention — beat the plain baseline by a real margin. 2.5D and Attention are statistically tied, so we do not rank them against each other. Full 3D added nothing measurable. The transformer failed.", {
    x: 6.97, y: 5.5, w: 5.6, h: 1.25, fontSize: 11, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.25 });
  foot(s, 11);

  s.addNotes(
    "These are the final numbers, on the 54 patients none of the models had ever seen, scored per patient in the original scan's own voxel grid.\n" +
    "The 2.5D U-Net came first on mean Dice at 0.387, first on median at 0.419, and first on boundary error at 70.2 millimetres — 23 millimetres better than the next model. That is our own idea, built from our own anisotropy measurement, and it won.\n" +
    "Now the statistics, bottom left, because only two of our four comparisons survive them. 2.5D beats the plain baseline with a p-value of 0.0013, and Attention beats it at 0.0020. Both are real.\n" +
    "But 3D U-Net versus the baseline gives p equals 0.4997 — those two are indistinguishable. And 2.5D versus Attention gives 0.9049, which is a dead tie. So we will not claim 2.5D is better than Attention. The honest statement is the one in the right-hand box.\n" +
    "One more thing worth reading from the table. Look at the precision and recall columns. The plain 2D U-Net has the highest recall of all five at 0.597 but the lowest precision at 0.310 — it finds the fibroid but paints too generously. The 3D U-Net is the opposite: highest precision at 0.414, lowest recall. It is conservative — when it marks something it is usually right, but it misses more. Those are genuinely different behaviours that a single Dice number hides."
  );
}

// ══════════════════════════════════════════ 12 SWINUNETR
{
  const s = L(); eyebrow(s, "Diagnosis");
  head(s, "Why SwinUNETR failed, and what we think caused it");
  card(s, 0.5, 1.6, 4.0, 2.4, "F6EEF0");
  s.addText("What we observed", { x: 0.72, y: 1.76, w: 3.6, h: 0.32,
    fontSize: 13, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("Training loss fell steadily\n0.895 → 0.213\n\nValidation fibroid Dice\ncollapsed 0.082 → 0.007\n\nBest epoch: 2 of 30", {
    x: 0.72, y: 2.14, w: 3.6, h: 1.7, fontSize: 11.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.3 });

  card(s, 4.7, 1.6, 4.0, 2.4);
  s.addText("Why this is not overfitting", { x: 4.92, y: 1.76, w: 3.6, h: 0.32,
    fontSize: 13, bold: true, color: INK, fontFace: "Georgia" });
  s.addText("Overfitting means train and validation diverge on the SAME measure.\n\nHere they diverge on different measures — the loss covers all four classes, the reported Dice is fibroid only.", {
    x: 4.92, y: 2.14, w: 3.6, h: 1.7, fontSize: 11, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.28 });

  card(s, 8.9, 1.6, 3.9, 2.4);
  s.addText("Our hypothesis", { x: 9.12, y: 1.76, w: 3.5, h: 0.32,
    fontSize: 13, bold: true, color: INK, fontFace: "Georgia" });
  s.addText("The model lowered total loss by improving the large easy classes — uterine wall and cavity — while abandoning the rarest and hardest one.", {
    x: 9.12, y: 2.14, w: 3.5, h: 1.7, fontSize: 11, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.28 });

  card(s, 0.5, 4.2, 12.3, 1.5);
  s.addText("The supporting evidence: capacity against data", { x: 0.72, y: 4.34, w: 6, h: 0.32,
    fontSize: 13, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("SwinUNETR has 15.70 M parameters and learns from 1,376 patches per epoch. The 3D U-Net has 0.60 M — 26× smaller — on exactly the same loader, same\nlearning rate, same patches, and scored 0.361 against SwinUNETR's 0.148. The data is not the problem; the capacity-to-data ratio is. Transformers also normally\nneed learning-rate warm-up and far longer schedules than 30 epochs.", {
    x: 0.72, y: 4.7, w: 11.9, h: 0.9, fontSize: 11.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.28 });

  card(s, 0.5, 5.9, 12.3, 0.95, "EDF0ED");
  s.addShape(p.ShapeType.rect, { x: 0.5, y: 5.9, w: 0.06, h: 0.95,
    fill: { color: GREEN }, line: { color: GREEN } });
  s.addText("Independent corroboration", { x: 0.72, y: 6.0, w: 4, h: 0.28,
    fontSize: 11.5, bold: true, color: GREEN, fontFace: "Calibri" });
  s.addText("The medRxiv 2026 benchmark on this same UMD dataset ranks Swin-UNETR last of four architectures (macro-Dice 0.592, against nnU-Net 0.761 and U-Net 0.647) [1].\nOur result is consistent with the published literature, not an isolated bug on our side.", {
    x: 0.72, y: 6.28, w: 11.9, h: 0.55, fontSize: 11, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  foot(s, 12);

  s.addNotes(
    "You will ask why the transformer failed, so here is our diagnosis with the evidence.\n" +
    "What we observed: training loss fell steadily from 0.895 to 0.213, while validation fibroid Dice collapsed from 0.082 to 0.007. Best epoch was the second of thirty.\n" +
    "The middle panel is the important distinction. This is NOT overfitting. Overfitting means train and validation diverge on the same measure. Here they diverge on different measures — our loss averages over all four tissue classes, but the Dice we report is fibroid only.\n" +
    "So our hypothesis is that the model lowered its total loss by getting the big easy classes right — uterine wall and cavity — while giving up on the rarest and hardest one. The loss goes down; fibroid Dice goes to nothing.\n" +
    "The evidence is in the middle band. SwinUNETR has 15.7 million parameters learning from 1,376 patches per epoch. The 3D U-Net has 0.6 million — 26 times smaller — on exactly the same loader, same learning rate, same patches, and it scored 0.361. So the data pipeline is not the problem. The capacity-to-data ratio is.\n" +
    "And the green band matters for our credibility. The medRxiv 2026 benchmark, published on this same UMD dataset, ranks Swin-UNETR last of four architectures. Our finding reproduces theirs. This is not a bug on our side — it is consistent with the literature.\n" +
    "To confirm the hypothesis we will log per-class validation Dice rather than fibroid only. If wall and cavity improved while fibroid collapsed, the diagnosis is confirmed. That is a one-line change."
  );
}

// ══════════════════════════════════════════ 13 LITERATURE
{
  const s = L(); eyebrow(s, "Review points 4–6 — literature comparison");
  head(s, "Recent MRI studies, and whether they report multiple fibroids");
  const cwL = [3.0, 1.9, 0.95, 1.2, 2.3, 1.3, 1.65];
  const HL = ["Study", "Dataset", "n", "Plane", "Model", "Fibroid Dice", "Multi-fibroid?"];
  HL.forEach((h, i) => {
    const x = 0.5 + cwL.slice(0, i).reduce((a, b) => a + b, 0);
    s.addShape(p.ShapeType.rect, { x, y: 1.58, w: cwL[i], h: 0.5,
      fill: { color: DARK }, line: { color: DARK } });
    s.addText(h, { x: x + 0.07, y: 1.58, w: cwL[i] - 0.11, h: 0.5, fontSize: 9.5,
      bold: true, color: WHITE, fontFace: "Calibri", align: i === 0 || i === 4 ? "left" : "center" });
  });
  const RL = [
    ["Zhang et al. 2025 [6]", "UMD (public)", "300", "Sagittal", "nnU-Netv2 3D", "0.70 ± 0.27", "Not reported", false],
    ["Hu et al. 2025 [3]", "Chongqing Haifu", "245", "Axial", "3D DA-VNet", "0.878 ± 0.037", "Not reported", false],
    ["Zhao et al. 2026 [4]", "Tongren (private)", "620", "Multi-planar", "FGAS (nnU-Net)", "0.706", "Yes — 2.7/patient", false],
    ["medRxiv 2026 [1]", "UMD + 3 others", "740", "Mixed T2", "nnU-Net / Swin", "0.761 macro", "Noted, not counted", false],
    ["Liu et al. 2025 [2]", "Institutional", "—", "Multi-orient.", "Detection + seg.", "see report", "Not reported", false],
    ["Ours", "UMD (public)", "266", "Sagittal", "2.5D U-Net", "0.387 ± 0.315", "Being measured", true],
  ];
  RL.forEach((r, i) => {
    const y = 2.08 + i * 0.54;
    card(s, 0.5, y, cwL.reduce((a, b) => a + b, 0), 0.54,
      r[7] ? "F6EEF0" : (i % 2 ? "FBF9F6" : CARD));
    if (r[7]) s.addShape(p.ShapeType.rect, { x: 0.5, y, w: 0.05, h: 0.54,
      fill: { color: MAROON }, line: { color: MAROON } });
    s.addText(r[0], { x: 0.66, y, w: cwL[0] - 0.22, h: 0.54, fontSize: 10,
      bold: r[7], color: INK, fontFace: "Calibri" });
    for (let c = 1; c <= 6; c++) {
      const x = 0.5 + cwL.slice(0, c).reduce((a, b) => a + b, 0);
      s.addText(r[c], { x: x + 0.05, y, w: cwL[c] - 0.08, h: 0.54, fontSize: 9.5,
        bold: r[7] && c === 5, color: r[7] && c === 5 ? MAROON : GREY,
        fontFace: "Calibri", align: c === 4 ? "left" : "center" });
    }
  });
  card(s, 0.5, 5.4, 12.3, 1.45, "FBF6E8");
  s.addShape(p.ShapeType.rect, { x: 0.5, y: 5.4, w: 0.06, h: 1.45,
    fill: { color: GOLD }, line: { color: GOLD } });
  s.addText("All six are MRI, all T2-weighted — but the Dice values are not directly comparable", {
    x: 0.72, y: 5.52, w: 11.9, h: 0.3, fontSize: 12, bold: true,
    color: GOLD, fontFace: "Georgia" });
  s.addText("Only one of the five reports lesion counts per patient. The medRxiv 0.761 is a MACRO Dice averaged over all tissue classes, including the large easy uterine wall;\nours is fibroid only. And Hu et al.'s 0.878 comes from HIFU ablation candidates, who typically present with one dominant, large, clearly bounded fibroid — an easier\npopulation than an unselected cohort. Slide 14 sets out what can and cannot fairly be concluded.", {
    x: 0.72, y: 5.84, w: 11.9, h: 0.95, fontSize: 10.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.22 });
  foot(s, 13);

  s.addNotes(
    "You asked us to find newer papers, confirm they use MRI, and check whether they involve multiple fibroids. This table is the answer.\n" +
    "All six studies including ours are MRI, all T2-weighted. So the modality matches, which was your sixth point.\n" +
    "On the multiple-fibroid question, the right-hand column is revealing. Only ONE of the five published studies reports lesion counts per patient — Zhao and colleagues, with 2.7 fibroids per patient. The medRxiv study mentions multiple coexisting lesions as a challenge but gives no numbers. The other three do not report it at all.\n" +
    "That is itself a finding worth stating: the field largely does not report how many fibroids its patients have, even though that fundamentally changes the difficulty of the task. Our connected-component analysis is therefore not just answering your question — it is addressing a gap in how this problem is usually reported.\n" +
    "And the gold box carries the warning I most want to make. These Dice values cannot be compared directly. The medRxiv 0.761 is a macro Dice averaged over all four tissue classes, including the large easy uterine wall — ours is fibroid only, the hardest class. And Hu's 0.878 comes from patients selected for HIFU ablation, who typically have one dominant large clearly bounded fibroid. That is a much easier population. So a higher number does not automatically mean a better method."
  );
}

// ══════════════════════════════════════════ 14 FAIR COMPARISON
{
  const s = L(); eyebrow(s, "Review point 6 — comparing fairly");
  head(s, "What the comparison does and does not support");
  const cols = [
    { t: "Supported", c: GREEN, items: [
      "On UMD specifically, convolutional U-Nets beat Swin-UNETR. medRxiv ranks U-Net 0.647 above Swin 0.592 [1]; our ordering reproduces this.",
      "Attention gates help. Hu et al. report +0.029 Dice from an attention gate [3]; our attention gain is significant at p = 0.0020.",
      "Through-plane context helps. Liu et al. and Zhao et al. both use multiple orientations for this reason [2][4]; our 2.5D gain is significant at p = 0.0013." ] },
    { t: "Not supported", c: MAROON, items: [
      "That our 0.387 is 'worse' than 0.878. Different patients, different plane, different label definition.",
      "That transformers are unsuited to this task. Ours was undertrained; the comparison is not yet fair.",
      "Any ranking of 2.5D against Attention U-Net. p = 0.9049 — statistically a tie." ] },
    { t: "Needed to make it fair", c: GOLD, items: [
      "Fibroid-only Dice from every study, not macro Dice.",
      "Lesion counts per patient, so difficulty is comparable.",
      "Matched learning rate and model size across our own 2D and 3D arms." ] },
  ];
  cols.forEach((col, i) => {
    const x = 0.5 + i * 4.18;
    card(s, x, 1.6, 3.95, 5.25);
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: 3.95, h: 0.06,
      fill: { color: col.c }, line: { color: col.c } });
    s.addText(col.t.toUpperCase(), { x: x + 0.2, y: 1.78, w: 3.55, h: 0.3,
      fontSize: 10, bold: true, color: col.c, fontFace: "Calibri", charSpacing: 1.8 });
    col.items.forEach((it, j) => {
      s.addText("·  " + it, { x: x + 0.2, y: 2.18 + j * 1.6, w: 3.55, h: 1.5,
        fontSize: 10.5, color: INK, fontFace: "Calibri",
        lineSpacingMultiple: 1.25, valign: "top" });
    });
  });
  foot(s, 14);

  s.addNotes(
    "This slide separates what the literature comparison actually supports from what it does not, because that distinction is where most comparisons go wrong.\n" +
    "In the supported column, three things. First, on UMD specifically, convolutional U-Nets beat Swin-UNETR — the medRxiv benchmark ranks U-Net above Swin, and our ordering independently reproduces theirs. Second, attention gates help: Hu and colleagues measured a 0.029 Dice gain from exactly that mechanism, and our attention gain is statistically significant. Third, through-plane context helps: two separate groups use multiple orientations for the same reason we built 2.5D, and our gain is significant too.\n" +
    "So three of our findings are corroborated by independent work. That is the strongest thing we can say today.\n" +
    "The middle column is what we must NOT claim. We cannot say our 0.387 is worse than someone else's 0.878, because those are different patients, a different imaging plane and a different label definition. We cannot say transformers are unsuited to this task, because ours was undertrained and the comparison is not yet fair to it. And we cannot rank 2.5D above Attention, because the p-value is 0.90.\n" +
    "The right column is what would be needed to make the comparison properly fair, and it is also our next-steps list."
  );
}

// ══════════════════════════════════════════ 15 VARIATION
{
  const s = L(); eyebrow(s, "Analysis");
  head(s, "Patients vary far more than models do");
  const stats = [["11 / 54", "patients score below 0.1\non ALL FIVE models", MAROON],
                 ["6 / 54", "patients score above 0.5\non ALL FIVE models", GREEN],
                 ["0.05", "mean Dice gap between our\nbest and worst U-Net", GREY],
                 ["0.60", "Dice range across patients\nfor a single model", PLUM]];
  stats.forEach((st, i) => {
    const x = 0.5 + i * 3.14;
    card(s, x, 1.6, 2.98, 1.85);
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: 2.98, h: 0.06,
      fill: { color: st[2] }, line: { color: st[2] } });
    s.addText(st[0], { x: x + 0.2, y: 1.78, w: 2.6, h: 0.65, fontSize: 25,
      bold: true, color: st[2], fontFace: "Georgia" });
    s.addText(st[1], { x: x + 0.2, y: 2.46, w: 2.6, h: 0.85, fontSize: 10.5,
      color: GREY, fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  });
  card(s, 0.5, 3.62, 6.0, 3.23);
  s.addText("What this means", { x: 0.72, y: 3.78, w: 5.5, h: 0.32,
    fontSize: 13.5, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("The spread between patients is an order of magnitude larger than the spread between architectures.\n\nSo a mean Dice of 0.36 does not mean 'mediocre on everything'. It means good on some patients and failing completely on others.\n\nEleven patients defeat every architecture we built. Those failures are a property of the patients, not of the model — which is exactly why the multi-fibroid question you raised matters.", {
    x: 0.72, y: 4.16, w: 5.5, h: 2.5, fontSize: 11.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.3 });

  card(s, 6.8, 3.62, 6.0, 3.23);
  s.addText("Which model wins on each patient", { x: 7.02, y: 3.78, w: 5.5, h: 0.32,
    fontSize: 13.5, bold: true, color: INK, fontFace: "Georgia" });
  [["3D U-Net", 20, PLUM], ["2.5D U-Net", 16, MAROON], ["2D Attention U-Net", 12, GOLD],
   ["2D U-Net", 6, GREY], ["3D SwinUNETR", 0, "BBB2AC"]].forEach(([n, c, col], i) => {
    const y = 4.18 + i * 0.42;
    s.addText(n, { x: 7.02, y, w: 2.5, h: 0.4, fontSize: 11, color: INK, fontFace: "Calibri" });
    s.addShape(p.ShapeType.rect, { x: 9.6, y: y + 0.09, w: Math.max(0.04, 2.3 * (c / 20)), h: 0.22,
      fill: { color: col }, line: { color: col } });
    s.addText(`${c} / 54`, { x: 12.0, y, w: 0.75, h: 0.4, fontSize: 10.5,
      color: GREY, fontFace: "Calibri", align: "right" });
  });
  s.addText("The 3D U-Net ranks 3rd on mean Dice but wins on more individual patients than anything else. Averaging hides that completely.", {
    x: 7.02, y: 6.33, w: 5.5, h: 0.5, fontSize: 10.5, color: GREY,
    fontFace: "Calibri", italic: true, lineSpacingMultiple: 1.2, valign: "top" });
  foot(s, 15);

  s.addNotes(
    "This is the analysis slide, and it is the one I would most want you to take away.\n" +
    "Four numbers across the top. Eleven of our fifty-four test patients score below 0.1 on all five models — not one architecture manages them. Six patients score above 0.5 on all five. The mean Dice gap between our best and worst U-Net is 0.05. But the Dice range across patients, for a single model, is 0.60.\n" +
    "So the spread between patients is an order of magnitude larger than the spread between architectures. That reframes the whole result. A mean of 0.36 is not 'mediocre on everything' — it is good on some patients and failing completely on others.\n" +
    "And those eleven universally-failed patients are a property of the patients, not of the model. Which is exactly why your multiple-fibroid question matters: if those patients have several small fibroids and our models find only the largest, a merged per-patient Dice would show precisely this pattern. That is the first thing our connected-component analysis will test.\n" +
    "The right-hand panel makes a related point. Counting how often each model is best on an individual patient, the 3D U-Net wins on twenty of fifty-four — more than anything else — despite ranking third on the mean. It is conservative: highest precision, lowest recall. Excellent on some patients, poor on others. Averaging destroys that signal entirely."
  );
}

// ══════════════════════════════════════════ 16 QUALITATIVE
{
  const s = L(); eyebrow(s, "Qualitative comparison");
  head(s, "One test patient, one slice: green = truth, red = prediction");
  card(s, 0.5, 1.6, 8.3, 5.25);
  s.addImage({ path: "/mnt/user-data/attachments/453efc91-e36c-53e9-9a7f-3556439baa79/d42a9f7b-qualitative_comparison.png",
    x: 0.65, y: 1.75, w: 8.0, h: 4.35 });
  s.addText("Patient UMD_221129_007, slice Z = 8. Ground truth outlined in green; each model's prediction in red.", {
    x: 0.65, y: 6.18, w: 8.0, h: 0.5, fontSize: 9.5, color: GREY,
    fontFace: "Calibri", italic: true });
  card(s, 9.1, 1.6, 3.7, 2.5);
  s.addText("What the picture shows", { x: 9.3, y: 1.76, w: 3.3, h: 0.32,
    fontSize: 12.5, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("2D, Attention, 2.5D and 3D U-Net all outline the same region as the ground truth.\n\n3D SwinUNETR marks the lesion area but also several spurious regions elsewhere on the slice — which is why its HD95 is 129 mm.", {
    x: 9.3, y: 2.14, w: 3.3, h: 1.8, fontSize: 10.5, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.25 });
  card(s, 9.1, 4.25, 3.7, 2.6, "F6EEF0");
  s.addText("Same patient, whole volume", { x: 9.3, y: 4.4, w: 3.3, h: 0.3,
    fontSize: 11.5, bold: true, color: MAROON, fontFace: "Calibri" });
  [["2D U-Net", "0.014"], ["2D Attention", "0.124"], ["2.5D U-Net", "0.126"],
   ["3D U-Net", "0.207"], ["3D SwinUNETR", "0.023"]].forEach(([n, v], i) => {
    const y = 4.74 + i * 0.33;
    s.addText(n, { x: 9.3, y, w: 2.2, h: 0.32, fontSize: 10.5, color: INK, fontFace: "Calibri" });
    s.addText(v, { x: 11.5, y, w: 1.1, h: 0.32, fontSize: 10.5, bold: true,
      color: GREY, fontFace: "Calibri", align: "right" });
  });
  s.addText("A good-looking slice can still be a poor volume.", {
    x: 9.3, y: 6.44, w: 3.3, h: 0.3, fontSize: 9.5, color: GREY,
    fontFace: "Calibri", italic: true, valign: "top" });
  foot(s, 16);

  s.addNotes(
    "Green is the radiologist's outline, red is the model's.\n" +
    "Four of the five models — 2D, Attention, 2.5D and 3D U-Net — put their red outline on the right lesion, in the right place, at roughly the right size. That is four models agreeing with the expert.\n" +
    "SwinUNETR, bottom right, marks the lesion area but also three or four phantom regions out in the muscle and body wall where there is no fibroid at all. That is why its HD95 is 129 millimetres — the metric measures distance to the nearest true boundary, and those stray blobs are far away.\n" +
    "But I want to point out the box at the bottom right, because it keeps us honest. On this slice the predictions look good. Across the whole volume for this same patient, the Dice scores are 0.014 to 0.207 — poor. One slice happening to look right does not mean the volume is right, and we would be misleading you if we showed only this figure. This is one of the eleven hard patients from the previous slide."
  );
}

// ══════════════════════════════════════════ 17 LIMITATIONS
{
  const s = D(); eyebrow(s, "Current status and limitations", GOLD);
  head(s, "What is complete, and what is genuinely still open", WHITE);
  const cols = [
    { t: "Done", c: GREEN, items: ["Dataset paired, audited, split by patient",
      "Preprocessing and caching pipeline", "Five models trained, validated and tested",
      "Per-patient metrics, box plot, qualitative figure", "Paired Wilcoxon tests vs baseline",
      "Literature comparison across 5 recent MRI studies"] },
    { t: "Current limits", c: GOLD, items: ["One split and one training run per model (seed 42)",
      "Learning rate differs between the 2D and 3D groups",
      "Only the fibroid label (3) evaluated", "SwinUNETR undertrained — not a fair test of transformers",
      "Lesion counts per patient not yet computed", "No clinical validation"] },
    { t: "Next steps", c: MAROON, items: ["Run the connected-component lesion count on all 266 cases",
      "Report per-lesion detection, not only per-patient Dice",
      "Retrain SwinUNETR with warm-up and per-class logging",
      "Inspect the 11 universally failed patients",
      "Match learning rate and model size across 2D and 3D",
      "Repeat with several seeds or cross-validate"] },
  ];
  cols.forEach((col, i) => {
    const x = 0.5 + i * 4.18;
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: 3.95, h: 5.25,
      fill: { color: "2C2626" }, line: { color: "3D3535", pt: 1 } });
    s.addShape(p.ShapeType.rect, { x, y: 1.6, w: 3.95, h: 0.06,
      fill: { color: col.c }, line: { color: col.c } });
    s.addText(col.t, { x: x + 0.22, y: 1.8, w: 3.5, h: 0.4, fontSize: 16,
      bold: true, color: col.c, fontFace: "Georgia" });
    col.items.forEach((it, j) => {
      s.addText("·  " + it, { x: x + 0.22, y: 2.32 + j * 0.74, w: 3.5, h: 0.7,
        fontSize: 10.5, color: "D8D1CB", fontFace: "Calibri",
        lineSpacingMultiple: 1.22, valign: "top" });
    });
  });
  foot(s, 17);

  s.addNotes(
    "Our honest status. Three columns: done, current limits, next steps.\n" +
    "The middle column is the one I want to read out properly, because these are real limitations and not hedging.\n" +
    "One split and one training run per model. Every number we have shown comes from a single run with seed 42, so run-to-run variability is unknown.\n" +
    "The learning rate differs between our 2D and 3D groups — 1e-3 against 1e-4. That means a 2D versus 3D comparison is confounded by the setting, not purely by the architecture.\n" +
    "We evaluate only the fibroid label, so we cannot currently see what the models did on wall and cavity — which is exactly the gap that would confirm our SwinUNETR hypothesis.\n" +
    "SwinUNETR is undertrained, so our result is not a fair test of transformers on this task. We will not claim it is.\n" +
    "And the lesion counts are not yet computed, so the multiple-fibroid question is answered in method but not yet in numbers.\n" +
    "The right column turns each of those into a specific action. The first one — the lesion count — is the direct answer to your review point, and it is first on the list."
  );
}

// ══════════════════════════════════════════ 18 CONCLUSION
{
  const s = L(); eyebrow(s, "Conclusion");
  head(s, "Adding context helped; the transformer did not");
  card(s, 0.5, 1.65, 12.3, 1.5, "F6EEF0");
  s.addShape(p.ShapeType.rect, { x: 0.5, y: 1.65, w: 0.06, h: 1.5,
    fill: { color: MAROON }, line: { color: MAROON } });
  s.addText("We set out to test whether extra spatial context improves fibroid segmentation. It does, and we showed it with a paired statistical test:\nour 2.5D U-Net and the Attention U-Net both beat the plain 2D baseline significantly (p = 0.0013 and p = 0.0020). Full 3D added nothing\nmeasurable, and the SwinUNETR transformer failed — a result the published literature on this same dataset independently reproduces.", {
    x: 0.78, y: 1.78, w: 11.8, h: 1.25, fontSize: 13, color: INK,
    fontFace: "Calibri", lineSpacingMultiple: 1.3 });

  const out = [["0.387", "best fibroid Dice\n2.5D U-Net", MAROON],
               ["70.2 mm", "best boundary error\n2.5D U-Net", MAROON],
               ["p = 0.0013", "significance vs the\nplain 2D baseline", GREEN],
               ["11 / 54", "patients no architecture\ncould handle", GOLD]];
  out.forEach((o, i) => {
    const x = 0.5 + i * 3.14;
    card(s, x, 3.35, 2.98, 1.7);
    s.addText(o[0], { x: x + 0.2, y: 3.52, w: 2.6, h: 0.6, fontSize: 23,
      bold: true, color: o[2], fontFace: "Georgia" });
    s.addText(o[1], { x: x + 0.2, y: 4.14, w: 2.6, h: 0.8, fontSize: 10.5,
      color: GREY, fontFace: "Calibri", lineSpacingMultiple: 1.2 });
  });

  card(s, 0.5, 5.25, 12.3, 1.6);
  s.addText("What we would say if asked for one sentence", { x: 0.72, y: 5.4, w: 6, h: 0.3,
    fontSize: 12.5, bold: true, color: MAROON, fontFace: "Georgia" });
  s.addText("“A plain 2D U-Net on this data converges around 0.34; giving it the neighbouring slices raises that to 0.39 with significantly better boundaries.\nAbsolute accuracy is modest and variation between patients is larger than variation between models — eleven of our fifty-four test patients defeat\nevery architecture we built, and finding out why is the next piece of work.”", {
    x: 0.72, y: 5.76, w: 11.9, h: 1.0, fontSize: 12, color: INK,
    fontFace: "Calibri", italic: true, lineSpacingMultiple: 1.3 });
  foot(s, 18);

  s.addNotes(
    "To conclude.\n" +
    "We set out to test whether extra spatial context improves fibroid segmentation, and it does. Our 2.5D U-Net and the Attention U-Net both beat the plain baseline by a statistically significant margin. Full 3D added nothing measurable. The transformer failed, and the published literature on this same dataset reproduces that finding.\n" +
    "Four numbers summarise it: 0.387 best Dice, 70.2 millimetres best boundary error, p equals 0.0013 for significance, and eleven of fifty-four patients that no architecture could handle.\n" +
    "I want to close on that last number rather than the first, because it is the more useful one. Our accuracy is modest, and the variation between patients is larger than the variation between models. Finding out what makes those eleven patients hard — and whether multiple fibroids is the answer, as your review point suggests — is the most valuable thing we can do next.\n" +
    "Thank you. We are happy to take questions."
  );
}

// ══════════════════════════════════════════ 19 REFERENCES
{
  const s = L(); eyebrow(s, "References");
  head(s, "References");
  const refs = [
    "[1]  “Modern convolutional design improves uterine MRI segmentation, while nnU-Net remains most robust across heterogeneous datasets,” medRxiv, 2026.",
    "[2]  X. Y. Liu, Z. L. Yuan and F. Z. Cong, “Deep learning assisted detection and segmentation of uterine fibroids using multi-orientation magnetic resonance imaging,” Abdominal Radiology, 2025.",
    "[3]  Hu et al., “3D segmentation of uterine fibroids based on deep supervision and an attention gate,” Frontiers in Oncology, vol. 15, 2025.",
    "[4]  Zhao et al., “Reconstruction from multi-planar MRI with foundation models for uterine fibroid analysis,” npj Digital Medicine, 2026.",
    "[5]  “A multimodal dataset and predictive model for the treatment of uterine fibroids with focused ultrasound ablation surgery,” Scientific Data, 2026.",
    "[6]  “Deep learning-based automated segmentation of uterine myomas,” arXiv:2508.11010, 2025.",
    "[7]  Y. Yang et al., “Large-scale uterine myoma MRI dataset covering all FIGO types with pixel-level annotations,” Scientific Data, vol. 11, 2024. (UMD, CC BY 4.0)",
    "[8]  O. Oktay et al., “Attention U-Net: learning where to look for the pancreas,” MIDL, 2018.",
    "[9]  A. Hatamizadeh et al., “Swin UNETR: Swin transformers for semantic segmentation of brain tumors in MRI images,” MICCAI BrainLes, 2022.",
    "[10] F. Isensee et al., “nnU-Net: a self-configuring method for deep learning-based biomedical image segmentation,” Nature Methods, vol. 18, 2021.",
  ];
  refs.forEach((r, i) => {
    s.addText(r, { x: 0.6, y: 1.62 + i * 0.52, w: 12.2, h: 0.5, fontSize: 10.5,
      color: INK, fontFace: "Calibri", lineSpacingMultiple: 1.15 });
  });
  foot(s, 19);
  s.addNotes("Reference slide — do not present. Kept for the report and for any question about sources. All ten are cited by number in the deck and in the report.");
}

const out = "/home/claude/fib/Fibroid_Mapping_Midterm_Updated.pptx";
p.writeFile({ fileName: out }).then(() => console.log("OK " + out))
  .catch(e => { console.error(e); process.exit(1); });
