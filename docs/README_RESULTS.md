# AI-Assisted Fibroid Mapping on MRI — the complete guide

**Design Experience I, Semester 5** · MPSTME, SVKM's NMIMS Mumbai
Soha Chand (I007) · Lavanyansh Kain (I029) · Swarangi Tillu (I062)
Mentor: Prof. Prateeksha Shanoj

This one file is everything. **Part 1** teaches the project from zero — no
machine-learning background needed. **Part 2** is the results. **Part 3** is the
slide-by-slide script for the presentation. **Part 4** is Ma'am's points. **Part 5**
is the question bank. **Part 6** is the numbers to memorise.

If you only have ten minutes before the viva, read Part 6.

---
---

# PART 1 · The project, explained from zero

## 1.1 What is a fibroid, and why does measuring it matter?

A **fibroid** (medical name: *leiomyoma*) is a lump of muscle tissue that grows in the
wall of the uterus. It is **benign** — not cancer — but it can cause heavy bleeding,
pain, pressure on the bladder, and difficulty conceiving.

About **119.5 million women worldwide** have them, and **South Asia has the highest
regional burden of any world region.** This is not a distant problem.

Here is the part that makes it a *computing* problem. Before deciding treatment, a
doctor needs three numbers:

1. **How big** is each fibroid?
2. **How many** are there?
3. **Where** does each one sit — pushing into the cavity, in the wall, or on the outside?

Those three decide everything: medication, or surgery to remove just the fibroid, or
blocking its blood supply, or burning it with focused ultrasound. The third one has a
formal classification called **FIGO**, which numbers positions 0 to 8.

To get those numbers today, a radiologist loads the MRI and **traces the outline of each
fibroid by hand, on every slice it appears in.** A scan in our dataset has 20 to 30
slices. A patient may have several fibroids.

So it is slow. It differs between doctors. And it is almost never redone the same way
six months later — which means you cannot reliably tell whether a fibroid grew.

**Our job: get a computer to draw that outline instead.**

## 1.2 What an MRI scan actually is, as data

Think of a loaf of bread. An MRI does not photograph the whole loaf — it photographs
**slices**, one after another, and you stack them to get the loaf back.

Each slice is a grey image. Stack 23 slices and you have a 3D block of numbers. Each tiny
cube in that block is called a **voxel** — the 3D version of a pixel.

**The single most important fact about our data:** those cubes are not cubes.

> In-plane (within one slice), a voxel is about **0.48 mm** across.
> Through-plane (slice to slice), it is about **6.3 mm**.
> That is a ratio of about **13 : 1**.

Back to the loaf: imagine beautifully detailed photographs of each slice, but the slices
are cut thick. You can see fine detail *within* a slice and very little *between* slices.
The word for this is **anisotropy**, and it drove three of our design decisions. Remember
the number 13:1 — you will use it three separate times in the viva.

## 1.3 What "segmentation" means

**Segmentation** = labelling every single voxel with what it is.

In our data each voxel gets one of five labels:

| Label | Meaning |
|---|---|
| 0 | Background (air, other tissue) |
| 1 | Uterine wall |
| 2 | Endometrial cavity |
| 3 | **Fibroid** ← the one we care about |
| 4 | Other structure |

So the computer's output is not a sentence or a number. It is a **mask** — a copy of the
scan where every voxel has been coloured in by class. The doctor's hand-drawn version is
the **ground truth**, the "right answer" we train against and score ourselves on.

## 1.4 Why this problem is hard: the 0.69% fact

Fibroid tissue is **0.69% of the voxels** in a scan. Roughly one voxel in 145.

This one number changes everything about how you train and how you score. Here is the
cleanest way to see it:

> A model that labels **every** voxel "background" — a model that does **literally
> nothing** — gets **97.99% accuracy** and finds **zero fibroids.**

That is why **we never report accuracy anywhere in this project.** If someone asks why,
give them that sentence. It is the single best answer in the whole project.

## 1.5 What a U-Net is

Nearly every model we built is a **U-Net**. It is the standard architecture for medical
segmentation and has been since 2015.

Picture a **V**, or a **U**. There are two halves:

**Going down (the encoder).** The image is repeatedly shrunk while the network extracts
more abstract features. Early layers see edges and texture. Deeper layers see shapes and
regions. By the bottom the network knows roughly *what* is in the image but has lost
track of exactly *where* — the resolution has been thrown away.

**Coming back up (the decoder).** The network expands back to full resolution so it can
produce a mask the same size as the input.

The problem: by the bottom of the U, precise boundaries are gone. Expanding back up gives
you a blurry blob in roughly the right place.

**The fix — skip connections.** At each level, the detailed early feature maps are
carried *across* the U and handed to the matching level on the way up. The decoder gets
both: "there is a fibroid around here" from the deep path, and "here is exactly where the
edge was" from the skip. That is what makes a U-Net work, and it is the thing attention
gates later modify.

## 1.6 The five models — what each one changes, and why

**Say this first, always:** these are not five attempts at the same job. **Each changes
exactly one thing**, so when the score moves you know what moved it. Preprocessing, loss
function, number of epochs, random seed and which patients are in which group are
**identical** across all five.

### Model 1 · 2D U-Net — the baseline

**What it sees:** one slice. That is all. It does not know slices exist above or below.

**Why it exists:** you cannot say anything improved without something to improve *on*.
This is the reference point.

**Analogy:** someone shown a single frame of a film and asked what is happening.

### Model 2 · 2D Attention U-Net — does learned focus help?

**What it sees:** the **exact same single slice.** The input is unchanged.

**What changed:** **attention gates** on the skip connections.

Remember from 1.5 that skip connections hand detailed early features across the U. The
problem is they hand across *everything* — fibroid edges and irrelevant background alike.

An attention gate makes the network produce a **relevance map**: a value between 0 and 1
for each position, meaning "how much does this spot matter?" The detailed features get
multiplied by that map before being handed across. Irrelevant regions get multiplied by
something near 0 and effectively disappear.

**Analogy:** a highlighter pen the network applies to its own notes before reading them
back. It learns *where to look*.

**What this isolates:** attention, and nothing else. Same input, same size. Any difference
is attributable to the gates.

### Model 3 · 2.5D U-Net — does through-plane context help? *(our own idea)*

**What it sees:** **three slices at once** — the one below, the one itself, the one above.

**How, technically:** a colour photo has three channels — red, green, blue — stacked at
each pixel. We use that same slot, but instead of three colours we put three *slices*. So
the network reads "channel 1 = slice below, channel 2 = this slice, channel 3 = slice
above". It still outputs a mask for the **middle slice only**, but it can now see whether
a lump continues through.

**Why we invented it:** the 13:1 anisotropy from 1.2. We had two obvious options and both
were bad:

- **Full 3D** — but at 13:1, the computer would have to *invent* about 13 slices of data
  for every 1 the scanner actually took, then train on its own invention.
- **Pure 2D** — ignores that fibroids are 3D objects entirely.

2.5D is the third option: get the context from **slices the scanner really acquired**, no
invention at all. Identical network body, identical 7.76 M parameters — the *only*
difference from Model 1 is 3 input channels instead of 1.

**This is the part of the project that is genuinely ours**, and it turned out to win.

### Model 4 · 3D U-Net — does 3D help, or does being *bigger* help?

**What it sees:** real 3D chunks, 128 × 128 × 32 voxels, cut out of the volume.

Two details worth knowing:

*Anisotropic strides.* Normally a 3D network shrinks equally in all directions. Ours
shrinks **in-plane only** for the first two stages — written as (2,2,1), (2,2,1), (2,2,2)
— because through-plane we only have 23 slices to begin with. Shrinking those early would
throw away most of what little we have. The 13:1 number again.

*Foreground-guided sampling.* 70% of chunks are deliberately centred on a non-background
voxel. Without this, almost every randomly placed chunk would be empty tissue and the
model would get nearly no useful signal.

**Why it exists — explain this properly, it earns marks:**

It is a **control**, not a contender. We built it deliberately **tiny: 0.60 M parameters,
26× smaller than SwinUNETR.**

Here is the logic. Suppose the transformer had won. Two explanations would fit equally
well: (a) transformers are better for this, or (b) the bigger model won because it is
bigger. You could not tell which. By running a **much smaller** convolutional network on
**identical** data, loader, learning rate and patch sampling, the comparison becomes
readable in either direction.

> **Without this control, a SwinUNETR win would have been uninterpretable.**

If someone says "your 3D U-Net is too small to be a fair comparison" — that is the point.
It is the control.

### Model 5 · 3D SwinUNETR — does a transformer help?

**What it sees:** the same 3D chunks as Model 4. Identical data, loader, learning rate.

**What changed:** the encoder is a **Swin Transformer** instead of convolutions.

A convolution looks at a small neighbourhood at a time. A **transformer** uses
*attention* to let every patch compare itself against every other patch, so it can relate
distant parts of an image directly. It is the same family of technology behind modern
language models, and in recent papers it is the strongest claim going.

It has **15.70 M parameters** — 26× the 3D U-Net.

**It failed.** Section 2.5 explains why, and that explanation is one of the stronger parts
of the project.

## 1.7 How we score: the five measures

### Dice — the main score

**Dice** asks: how much do the two coloured regions overlap?

> Dice = (2 × overlap) ÷ (size of prediction + size of truth)

- **1.0** = the model's region and the doctor's are identical
- **0.0** = no overlap at all

**A worked example.** Say the doctor marked 100 voxels as fibroid, the model marked 120,
and 80 of those agree.

> Dice = (2 × 80) ÷ (100 + 120) = 160 ÷ 220 = **0.73**

Why Dice and not accuracy: Dice is **scale-invariant**. It does not care how much
background exists, so you cannot inflate it by predicting background. A small fibroid
counts as much as a large uterine wall.

### HD95 — boundary error in millimetres

**The problem Dice cannot see:** a model can get roughly the right *amount* of red in
roughly the wrong *place* and still score reasonably.

**HD95** measures the distance from the predicted boundary to the nearest true boundary,
and reports the 95th percentile — the worst error with the extreme 5% thrown away, so one
stray voxel does not dominate. **Lower is better.**

SwinUNETR is the perfect illustration: HD95 of **129 mm** because it marks phantom blobs
out in the muscle wall, nowhere near any real fibroid.

### ASSD — average boundary distance

Same idea as HD95, but the average over the whole surface rather than the worst point.
HD95 says "how bad is the worst part", ASSD says "how good is it overall".

### Precision and recall — the two ways of being wrong

- **Precision:** of everything the model marked, how much was really fibroid?
  → catches **over**-painting.
- **Recall:** of the real fibroid, how much did the model find?
  → catches **under**-painting.

**Why both matter clinically:** over-segmentation inflates a volume measurement;
under-segmentation may **miss a lesion entirely.** Very different mistakes, and a single
Dice number hides which one you are making.

This shows up sharply in our results. The plain 2D U-Net has the **highest recall** and
the **lowest precision** — it finds the fibroid but paints too generously. The 3D U-Net
is the exact opposite — conservative, usually right about what it marks, but misses more.

## 1.8 How training actually works

**One epoch** = the model has seen every training example once. We ran **30 epochs**.

Each step: the model predicts, we measure how wrong it was (**the loss**), and nudge every
parameter slightly in the direction that would have made it less wrong. Repeat a few
thousand times.

### Our loss function — two parts, on purpose

> **Loss = 0.5 × cross-entropy + 0.5 × soft Dice**

**Cross-entropy** judges each voxel independently — "you said 20% fibroid here, it was
fibroid, you lose points." It gives useful signal from the very first step.

**Soft Dice** judges the predicted shape as a whole, and is scale-invariant.

**Why both:** at the start, the model's prediction barely overlaps the target at all, so
the Dice term is nearly flat and gives almost no direction. Cross-entropy gets things
moving. Once predictions are roughly in the right place, Dice shapes them properly.
Cross-entropy starts the engine; Dice steers.

### Class weighting — and why we used a square root

Because fibroid is 0.69% of voxels, the model would do very well by ignoring it. So rare
classes get extra weight in the loss.

The obvious choice — weight by **1 ÷ frequency** — breaks. It would give the rarest class
roughly **30,000×** the weight of background, and a single misclassified voxel would throw
training off a cliff.

We used **1 ÷ √frequency** instead. That compresses the ratio to about **175 : 1** —
still strongly corrective, but numerically stable.

### Validation and the checkpoint

After every epoch we score the model on the 40 **validation** patients — which it never
trains on. We keep the version from whichever epoch scored best. That saved version is the
**checkpoint**, and it is what gets tested at the end.

This matters for SwinUNETR: its best validation epoch was **2 of 30**, so the version we
saved is effectively a two-epoch-old model.

## 1.9 How we made sure the results are honest

Three controls. Be ready to list them.

### 1 · Split by patient, never by slice

**The trap:** slice 11 and slice 12 of the same patient look nearly identical. If you
shuffle all slices and split randomly, near-copies of training slices land in your test
set. The model is then tested on its own homework and the score is **fake** — often
dramatically so.

**What we did:** assign whole **patients** to train, validation or test. Every slice from
one patient stays in one group.

**And we check it in code:** the pipeline *asserts* the three groups do not overlap and
together cover all 266 patients. If that ever breaks, training **stops**.

| Group | Patients | Purpose |
|---|---|---|
| Train | 172 (64.7%) | The models learn from these |
| Validation | 40 (15.0%) | Pick the best epoch |
| **Test** | **54 (20.3%)** | **The final exam — opened once** |

### 2 · The test set was opened exactly once

All five models trained, every setting frozen, *then* we opened the 54 test patients.
Once. Nothing changed afterwards.

If you peek at the test set repeatedly while tuning, you slowly tune *to that set* and it
stops being a fair measure. Ours stayed sealed.

### 3 · Audit the data before trusting it

The dataset ships **317** image files, but only **266** have a matching hand-drawn
annotation. We compute that gap explicitly and exclude the 51 unpaired ones — rather than
hitting a mismatch halfway through training. We also verify that image and label shapes
agree for every case, and that no scan contains corrupted values.

### And two gates before spending GPU time

**The one-step test.** Push one batch through all five models, forward and backward, to
confirm shapes, loss and gradients are wired correctly end to end. All five passed.

**The overfit gate.** Train SwinUNETR on just **4 patients** for 30 iterations. A
correctly wired model *must* be able to memorise 4 examples — if it cannot, something is
broken. Its loss fell **33.6%** against a 20% threshold.

> This gate is why we can say SwinUNETR's later failure is a *training* problem and not a
> *wiring bug*. We proved the plumbing worked before we drew any conclusion from the
> failure.

## 1.10 What a p-value is, in one paragraph

You will be asked this, so have it ready.

A difference in averages can be real, or it can be luck. A **p-value** answers: *if there
were genuinely no difference, how often would I see a gap this big by chance?*

**p = 0.0013** means about 1 in 770 — so unlikely to be chance that we accept the
difference as real. **p = 0.9049** means it would happen about 90% of the time by chance —
so there is **no evidence of any difference at all.**

We used the **Wilcoxon signed-rank test, paired.** *Paired* because all 54 test patients
are scored by all five models, so we compare model A against model B **on the same
patient** and look at the 54 differences. That is far more sensitive than comparing two
averages, because it cancels out the fact that some patients are simply harder.

---
---

# PART 2 · The results

## 2.1 What happened during training

| Model | Best validation Dice | At epoch |
|---|---|---|
| 2D U-Net | 0.3116 | 19 of 30 |
| 2D Attention U-Net | 0.3422 | 30 of 30 |
| **2.5D U-Net** | **0.3568** | 28 of 30 |
| 3D U-Net | 0.2991 | 16 of 30 |
| 3D SwinUNETR | 0.0817 | **2 of 30** |

Three things to notice, and all three are worth saying out loud:

- The 2.5D U-Net led already at validation — the final result was not a fluke of the test
  set.
- The Attention U-Net was **still improving at epoch 30**. Our 30-epoch budget was a
  *limit*, not a natural stopping point. With more epochs it might have gone further.
- SwinUNETR peaked at **epoch 2** and then declined for 28 straight epochs.

## 2.2 The final results — 54 held-out patients

| Model | Dice | Median | HD95 mm | ASSD mm | Precision | Recall | Memory | Time/vol |
|---|---|---|---|---|---|---|---|---|
| **2.5D U-Net** | **0.387** | **0.419** | **70.2** | **28.4** | 0.369 | 0.574 | 4.98 GB | 0.051 s |
| 2D Attention U-Net | 0.383 | 0.353 | 93.5 | 34.4 | 0.384 | 0.544 | 5.43 GB | 0.038 s |
| 3D U-Net | 0.361 | 0.378 | 83.8 | 36.5 | **0.414** | 0.408 | **0.90 GB** | 0.036 s |
| 2D U-Net | 0.339 | 0.215 | 108.3 | 46.0 | 0.310 | **0.597** | 5.13 GB | 0.036 s |
| 3D SwinUNETR | 0.148 | 0.032 | 129.5 | 64.0 | 0.142 | 0.259 | 4.25 GB | 0.403 s |

Every number is computed **per patient**, in that patient's **own original voxel grid** —
so the millimetres are real millimetres, not resampled units — and then averaged.

### 2.2b The sixth model: nnU-Net (reference benchmark)

After the five-model comparison we trained **nnU-Net v2** once, on the same patient split and
the same 54 test patients. It is a ready-made, self-configuring framework and the strongest
published method for this task, so it shows how far our controlled models are from the
published level. Settings: `3d_fullres`, 100 epochs, **one fold**, two T4 GPUs, about 5 hours.

| Measure | nnU-Net 3d_fullres |
|---|---|
| **Fibroid Dice** (mean ± SD) | **0.641 ± 0.304** |
| Fibroid Dice, median | 0.767 |
| HD95 / ASSD | 14.5 mm / 5.1 mm |
| Precision / Recall | 0.766 / 0.612 |
| Patients above 0.5 / below 0.1 | 41 / 6 of 54 |
| Per class: wall / cavity / fibroid / cyst | 0.839 / 0.765 / 0.641 / 0.582 |
| **MACRO Dice** (mean of the four classes) | **0.725** |

- **0.254 higher than our best model** (2.5D U-Net, 0.387); higher on 47 of 54 patients;
  paired Wilcoxon p = 1.2 × 10⁻⁸. Against the other four models p is between 10⁻⁷ and 10⁻¹⁰.
- **Fibroid Dice (0.641) and macro Dice (0.725) are different things.** Macro averages wall,
  cavity, fibroid and cyst. The wall and cavity are big and easy, so macro is higher. Published
  benchmarks report macro (medRxiv: 0.761). Always say "macro" for 0.725.
- **Within one standard deviation of the published 0.70 ± 0.27** on UMD (Zhang 2025), with a
  tenth of their training (they used 1000 epochs and five folds).
- **Where it fails:** 6 patients below 0.1 — four complete misses (nothing predicted) and two
  partial. Of the 11 patients that failed on all five earlier models, nnU-Net scores above 0.5
  on four. In the qualitative figure the worst case is a very small fibroid it did not find.
  Small fibroids on thick slices are the likely cause; we have not yet measured fibroid volume
  per patient to prove it.
- **Caution on HD95:** the earlier models' HD95 came from a separate evaluation, so compare
  boundary error as indicative only. The Dice comparison is exact (same patients, same metric).

### 2.2c Why not 0.85 or 0.90?

- The published fibroid-only result on UMD is 0.70 ± 0.27. We found no paper with 0.85+
  fibroid Dice on UMD.
- Higher numbers (e.g. Hu 0.878) come from **private HIFU cohorts** of selected patients with
  large, clear fibroids. UMD is the only large **public** fibroid MRI dataset with masks that we
  found. An easier dataset gives a higher score without a better method.
- Honest extra gain: five folds, longer training, ensembling and post-processing might add
  a few hundredths, so the realistic ceiling is about 0.70–0.74.
- Not honest, so not done: dropping hard patients from the test set, tuning on the test set,
  or calling macro Dice "fibroid Dice".

### Reading the table out loud

**The 2.5D U-Net wins on the three that matter:** highest mean Dice, highest median, and
best boundary error by a clear **23 mm**.

**The precision/recall swap is the interesting part.** The plain 2D U-Net has the best
recall of all five (0.597) and the worst precision (0.310) — it finds the fibroid and
paints too much. The 3D U-Net inverts that: best precision (0.414), lowest recall among
the U-Nets (0.408) — conservative and tidy, but it misses more. Two genuinely different
behaviours that the Dice column alone would never reveal.

**The 3D U-Net is the efficiency story.** Within 0.03 Dice of the winner on **one sixth
of the memory**.

## 2.3 Which differences are actually real

This is where the marks are. Four apparent differences; only two survive testing.

| Comparison | p-value | Verdict |
|---|---|---|
| 2.5D vs 2D U-Net | **0.0013** | **Real improvement** |
| Attention vs 2D U-Net | **0.0020** | **Real improvement** |
| 3D U-Net vs 2D U-Net | 0.4997 | **No difference** — indistinguishable |
| 2.5D vs Attention | 0.9049 | **Dead tie** — do not rank these |
| SwinUNETR vs 2D U-Net | < 0.0001 | Significantly **worse** |

### The one sentence to memorise

> **Both ways of adding context — neighbouring slices, and learned attention — beat the
> plain baseline by a real margin. The two leading models are statistically tied with each
> other, so we do not rank them. Full 3D added nothing measurable. The transformer
> failed.**

Say "the 2.5D U-Net is the best model" and someone will point at p = 0.9049. Say the
sentence above and you are unarguable.

## 2.4 The finding that actually matters

**Lead with this if asked what you learned.**

> **Patients vary far more than models do.**

| Fact | Number |
|---|---|
| Mean Dice gap between our best and worst U-Net | **0.05** |
| Dice range across patients, for a single model | **≈ 0.60** |
| Patients scoring below 0.1 on **all five** models | **11 of 54** |
| Patients scoring above 0.5 on **all five** models | **6 of 54** |
| Patients no model handled well | **25 of 54** |

The spread between patients is **an order of magnitude larger** than the spread between
architectures.

**So a mean Dice of 0.36 does not mean "mediocre at everything."** It means **good on some
patients and failing completely on others** — and those 11 failures are a property of
*those patients*, not of any model we built.

There is a second reading of the same point. Count how often each model is best on an
**individual** patient:

| Model | Patients where it scored highest |
|---|---|
| **3D U-Net** | **20 of 54** |
| 2.5D U-Net | 16 |
| 2D Attention U-Net | 12 |
| 2D U-Net | 6 |
| 3D SwinUNETR | 0 |

**The model ranked third by average wins on more individual patients than anything
else.** Averaging destroys that information completely.

## 2.5 Why SwinUNETR failed — the diagnosis

**What we observed:** training loss fell steadily, 0.895 → 0.213. Validation fibroid Dice
*collapsed*, 0.082 → 0.007. Best epoch: 2 of 30.

**This is not overfitting, and saying so correctly will impress.** Overfitting means train
and validation diverge **on the same measure**. Here they diverge on **different**
measures: the loss averages across all four tissue classes, but the Dice we report is
**fibroid only**.

**Our hypothesis:** the model lowered its total loss by getting better at the two large,
easy classes — uterine wall and cavity — while **giving up on the rarest, hardest one**.
Total loss goes down; fibroid Dice goes to nothing. Both curves are consistent with that.

**The evidence it is a capacity problem, not a bug:**

| | SwinUNETR | 3D U-Net |
|---|---|---|
| Parameters | 15.70 M | 0.60 M |
| Patches per epoch | 1,376 | 1,376 (identical) |
| Learning rate | 1e-4 | 1e-4 (identical) |
| Loader | same | same |
| **Result** | **0.148** | **0.361** |

A model **26× smaller**, on *exactly* the same data, scored **more than twice as well**.
So the data pipeline is not the problem — the ratio of model capacity to available data
is. Transformers also normally need learning-rate **warm-up** and schedules far longer
than 30 epochs, and we gave neither.

**Say this plainly:** 0.148 is **not** what SwinUNETR can do on this task. It is what an
**undertrained** SwinUNETR does.

**Two things that make this a diagnosis and not an excuse:**

1. The overfit gate proved the model, loss and optimiser were correctly wired *before* we
   drew any conclusion (§1.9).
2. The **medRxiv 2026 benchmark**, on this *same public dataset*, also ranks Swin-UNETR
   **last of four architectures** (macro-Dice 0.592, against U-Net's 0.647). Our ordering
   independently reproduces published work.

**How to confirm it properly:** log per-class validation Dice, not just fibroid. If wall
and cavity improved while fibroid collapsed, the hypothesis is confirmed. It is a one-line
change and it is item 3 on our future-work list.

## 2.6 The hardest parts — real engineering

### The data-loader bug — the one that nearly killed the project

Training was crawling. We were close to cutting the dataset down to cope.

Instead, Lavanyansh profiled it — and found the loader was **decompressing an entire 3D
volume every time it wanted one 2D slice.** Each volume holds 20–30 slices and every epoch
visits all of them, so the same compressed file was being unpacked 20–30 times per epoch,
from network-backed storage.

**The code was functionally correct.** It returned the right slices. Only its *cost* was
wrong — which is exactly why nothing flagged it.

**The fix:** decompress each volume **once**, store it memory-mapped as float16, and build
a flat index from slice position straight to array offset. Measured against the old
loader on identical data: **105× faster.**

> **The lesson worth stating: correct code can still be the wrong code.** And had we cut
> the dataset instead, we would have weakened the whole study to work around a bug.

That single fix is what made a five-model comparison possible at all.

### The attention-gate bug — a completely silent one

Inside the attention gate, a convolution was declared **with a bias term**, immediately
followed by **batch normalisation**.

Batch norm subtracts the mean of its input. A bias adds a constant. Subtracting the mean
**cancels that constant exactly** — so those bias parameters could never receive any
gradient. They sat at their initial values forever, using memory, learning nothing.

**No error. No obviously wrong output.** Caught only by a test that asserts *every*
trainable parameter receives a non-zero gradient after one backward pass. Fixed by
declaring those convolutions `bias=False`.

### Choosing to report the failure

We argued about whether to include SwinUNETR at all.

*For cutting it:* an undertrained model gives a misleadingly bad number and invites the
wrong conclusion — that transformers do not work here, which our experiment does not
show.

*For keeping it:* dropping a finished experiment because its result is unflattering is
**selective reporting**.

We kept it, with an explicit diagnosis and an explicit statement of what it does **not**
prove. Then we found that the medRxiv benchmark reports the same ordering on the same
dataset — which confirmed it was the right call.

## 2.7 Where we sit against published work

| Study | Dataset | Patients | Plane | Model | Fibroid Dice |
|---|---|---|---|---|---|
| Zhang et al. 2025 | UMD (public) | 300 | Sagittal | nnU-Netv2 3D | 0.70 ± 0.27 |
| Hu et al. 2025 | Chongqing Haifu | 245 | Axial | 3D DA-VNet | 0.878 ± 0.037 |
| Zhao et al. 2026 | Tongren (private) | 620 | Multi-planar | FGAS | 0.706 |
| medRxiv 2026 | UMD + 3 others | 740 | Mixed | nnU-Net | 0.761 *(macro)* |
| **Ours** | **UMD** | **266** | **Sagittal** | **2.5D U-Net** | **0.387** |
| **Ours (nnU-Net)** | **UMD** | **266** | **Sagittal** | **nnU-Net 3d_fullres** | **0.641** *(macro 0.725)* |

### Why ours looks lower — three reasons, all honest

1. **Different label definition.** The medRxiv 0.761 is a **macro** Dice — averaged over
   *all* tissue classes, including the big easy uterine wall. Ours is **fibroid only**,
   the hardest class. Different quantities.
2. **Different patients.** Hu's 0.878 comes from patients selected for **HIFU ablation**,
   who typically present with one dominant, large, clearly bounded fibroid. A much easier
   population than an unselected cohort.
3. **Different effort.** nnU-Net **auto-configures** its own preprocessing, patch size and
   schedule per dataset. Ours are hand-written models at fixed settings, one run each,
   30 epochs.

Also worth noticing: Zhang's standard deviation is **± 0.27** — even a strong
auto-configured method varies enormously patient to patient on this data. That anticipates
our own §2.4 finding.

### What the comparison *does* support

- On **UMD specifically**, convolutional U-Nets beat Swin-UNETR. medRxiv ranks
  **nnU-Net 0.761 > MedNeXt 0.722 > U-Net 0.647 > Swin-UNETR 0.592.** Our ordering
  independently reproduces theirs.
- **Attention gates help.** Hu et al. measured **+0.029 Dice** from an attention gate in a
  controlled ablation. Our attention gain is significant at p = 0.0020. Two independent
  studies, same direction.
- **Through-plane context helps.** Two separate groups combine multiple orientations for
  the same reason we built 2.5D. Our gain is significant at p = 0.0013.

### What it does **not** support — never claim these

- That our 0.387 is "worse" than 0.878. Different plane, cohort, label definition.
- That transformers are unsuited to this task. Ours was undertrained.
- Any ranking of 2.5D against Attention U-Net. p = 0.9049.


---
---

# PART 3 · Slide-by-slide speaker notes

These are pulled directly out of `Fibroid_Mapping_Midterm_Updated.pptx`, so the README and the deck can never disagree. The same notes are already embedded in every slide's notes pane, and `Speaker_Notes_and_Viva_Script.pdf` is the printable version.

**Total speaking time at 130 words per minute: about 34 minutes** across the 20 presented slides.

| Speaker | Slides | Time |
|---|---|---|
| **Soha** | 1, 2, 3, 6, 10, 11, 18, 20 | 12.4 min |
| **Lavanyansh** | 7, 8, 9, 12, 17, 19 | 10.9 min |
| **Swarangi** | 4, 5, 13, 14, 15, 16 | 10.2 min |


### Slide 1 · Title slide
*Soha · about 0.8 min*

> Good morning. I am Soha, with Lavanyansh and Swarangi — team I007, I029, I062.

> Our Design Experience project uses deep learning to automatically outline uterine fibroids on MRI, which is a job radiologists currently do by hand, slice by slice.

> Since you last saw this we have completed the full experiment. All five models are trained, and we have opened the held-out test set. So today we have final numbers rather than work in progress.

> We have also addressed the six points you raised — the single versus multiple fibroid question, the dataset, the literature comparison, and the justification for which models we chose. Those come after the results.


### Slide 2 · What was asked, and where it is answered
*Soha · about 0.8 min*

> Before the results, this slide maps your six points to where each is answered, so nothing gets lost.

> The single-versus-multiple fibroid question turned out to be more interesting than we expected, and it is on slide 4.

> I want to flag one honest limitation up front, in the box at the bottom. We searched for a second public fibroid MRI dataset with annotations and lesion counts, and we could not find one. Slide 5 explains what exists, what is private, and what we did instead. We would rather tell you that directly than pad the slide with something that does not exist.


### Slide 3 · Segment fibroids on MRI, and test what context helps
*Soha · about 1.2 min*

> The task in one sentence: given an MRI volume, colour in every voxel that belongs to a fibroid, then compare that against what the radiologist drew.

> Why it matters clinically — 119.5 million women worldwide live with fibroids, and South Asia has the highest regional burden of any region, so this is a problem on our doorstep. Treatment choice depends on the size, number and location of the fibroids, so the measurement itself feeds a real medical decision.

> On the right are the five models. Notice they are not five attempts at the same thing — each one isolates a specific question. The baseline sees one slice. The 2.5D model adds the neighbouring slices. Attention adds learned focus without changing the input. And the two 3D models test whether full volumetric context helps, with the small U-Net acting as a control for the transformer. I will justify that design on slide 6.


### Slide 4 · Single or multiple fibroid? The dataset does not say
*Swarangi · about 1.9 min*

> This answers your first question directly, and the answer surprised us.

> UMD documents the FIGO type of each fibroid — that is its anatomical location, types 0 to 8. It gives pixel-level masks for four tissue classes. But it does NOT record how many fibroids each patient has. We checked the dataset paper carefully, and the 2026 npj Digital Medicine study, which reviews the same public dataset, independently reports the same omission.

> So the honest answer to 'is it single or multiple fibroid' is: the dataset does not tell us, and we should not pretend otherwise.

> But clinically, multiple is the norm. The Tongren hospital cohort in that same 2026 paper has 270 fibroids across 100 test patients — about 2.7 each.

> Why this matters for our metrics: our Dice is computed per patient over the whole fibroid class merged together. If a patient has three fibroids and the model finds two perfectly and misses one, that looks the same as finding all three poorly. Those are clinically very different failures.

> So we wrote a connected-component analysis — it finds spatially separate groups of fibroid-labelled voxels and counts them as distinct lesions. That gives us the breakdown UMD omits, and lets us report a per-lesion detection rate.

> I want to be clear in the gold box: the script is written and ready, but we are not quoting a count today because we have not finished running it across all 266 cases. We will have it for the final evaluation.


### Slide 5 · What a second dataset would require, and what exists
*Swarangi · about 1.8 min*

> You asked us to add a multiple-fibroid dataset. We took that seriously and searched properly. Here is what exists.

> UMD is what we use — public, open licence, 266 usable patients. Its weakness is the undocumented lesion count, which we are now measuring ourselves.

> Tongren is exactly the dataset we would want: 620 patients, multi-planar, and it explicitly reports 2.7 fibroids per patient. But it is private to the hospital and has not been released, so we cannot use it.

> Chongqing Haifu, 245 patients, is also institutional. And there is a second problem with it which is worth noting — those are patients selected for HIFU ablation, who typically have one dominant, large, clearly bounded fibroid. So even if we had it, it would be an easier population, not a harder one.

> The fourth is a new Scientific Data release this year on focused ultrasound. We found it late in the search and have not confirmed its licence or whether it includes segmentation masks. We list it as to-verify rather than claim it.

> So the conclusion in the box is honest: there is no second public annotated multi-fibroid MRI segmentation dataset available to us. Rather than leave the point unanswered, our substitute is to quantify the multi-fibroid cases inside UMD and add per-lesion detection metrics. That answers the same underlying question — does the model cope with multiple lesions — using data we can legally use.


### Slide 6 · Each model answers one question, not five guesses
*Soha · about 2.1 min*

> You asked us to justify the model selection. This is our answer, and the key idea is that these are not five attempts at the same thing. Each one isolates exactly one variable.

> The 2D U-Net is the reference point. It has been the standard for medical segmentation since 2015, and without a baseline no improvement can be measured.

> The Attention U-Net takes the identical input and changes only one thing — attention gates on the skip connections. So any difference is attributable to attention and nothing else. Hu and colleagues report a 0.029 Dice gain from exactly this mechanism.

> The 2.5D model uses the identical U-Net body with three input channels instead of one. It came from our own measurement — our voxels are 13 times deeper than they are wide — and Liu and colleagues use multi-orientation MRI for the same underlying reason.

> The 3D U-Net is the one I most want to explain, because it looks like a weak model and that is deliberate. It has 0.60 million parameters against SwinUNETR's 15.7 million — 26 times smaller. If the transformer had won, we would not have known whether that was because it was 3D or because it was bigger. The small 3D U-Net separates those two explanations. Without it, a SwinUNETR win would have been uninterpretable.

> And SwinUNETR itself is the strongest claim in the recent literature, so it deserved testing. Though as the right-hand column notes, the medRxiv 2026 study ranks it last on this exact dataset — which we did not know when we started, and which our own results went on to reproduce.


### Slide 7 · 266 paired volumes, split by patient and asserted in code
*Lavanyansh · about 1.4 min*

> Our dataset work was about verifying rather than assuming.

> UMD releases 317 T2 files, but only 266 have a matching label file. We compute that difference explicitly and exclude the 51 unpaired cases rather than discovering a mismatch mid-training. Every one of our 212 development patients contains a fibroid.

> On the left are the checks the notebook runs before any training. Shapes must match between image and label, intensities must be finite, and the three splits must be disjoint AND together cover all 266. If any of those fail the notebook stops.

> On the right, the split. The important word is patient-level. Our 2D models train on individual slices, and adjacent slices from one patient look almost identical. If a patient's slices went into both training and validation, the model would effectively be tested on its own training data and the score would be inflated. Splitting by patient first prevents that, and the assertion means it cannot silently break.

> And the 54 test patients were opened exactly once, at the very end, after every model and hyper-parameter choice was frozen.


### Slide 8 · Slice thickness kept native; in-plane resampled to 1 mm
*Lavanyansh · about 1.9 min*

> Four preprocessing steps, and two of them involve decisions worth defending.

> Step two, the resampling. Almost every tutorial says resample medical images to isotropic 1 millimetre cubes because it makes the maths tidy. We deliberately do not, and the reason is in the table on the left. Our in-plane resolution is about half a millimetre, but slice thickness is six and a third millimetres. That is a thirteen to one ratio. Forcing cubic voxels would mean the computer inventing roughly thirteen slices of data for every one the scanner actually took, and then training on that invention as though it were real. So we resample within each slice, where we have plenty of detail, and leave slice thickness exactly as recorded.

> Also in step two, note the word NEAREST for the label. Labels must be resampled with nearest-neighbour. With smooth interpolation you get a voxel valued 2.4 — halfway between cavity and fibroid — which is a class that does not exist. You would have silently corrupted your ground truth and nothing would warn you.

> Step three, normalising on non-zero voxels only. A pelvic MRI is mostly black air around the body. Including all that black drags the average toward zero and squashes the contrast in the actual tissue, which is the only part we care about.

> And that same 13:1 measurement is what produced the 2.5D model and the anisotropic strides in our 3D U-Net. One measurement, three design decisions.


### Slide 9 · Training setup, loss and the gates run before it
*Lavanyansh · about 1.8 min*

> The training settings. One honest point to flag: the 2D group uses a learning rate of 1e-3 and the 3D group 1e-4. That difference is a confound — it means a 2D versus 3D comparison is not perfectly controlled, and we say so on the limitations slide rather than hiding it.

> The loss combines two things. Cross-entropy judges each voxel on its own and gives useful gradients from the very first step. Soft Dice judges the shape as a whole and is scale-invariant, so a small fibroid matters as much as the large uterine wall. Early in training, Dice gives almost no signal because predictions barely overlap the target, so cross-entropy gets things moving and Dice shapes the result.

> The class weights are inverse square root of frequency, not inverse frequency. Pure inverse frequency would give the rarest class about thirty thousand times the weight of background, and a single misclassified voxel would destabilise training. The square root compresses that to about 175 to 1 — still strongly corrective, but survivable.

> And the gates at the bottom right. Before any full training we ran a one-step GPU test on all five models, and an overfit gate on SwinUNETR: train on only four cases for thirty iterations and check the loss falls. A correctly wired model must be able to memorise four examples. Ours dropped 33.6 percent, so the pipeline was verified before we spent hours on it.


### Slide 10 · Validation: the 2.5D U-Net reached the highest Dice
*Soha · about 1.4 min*

> The box plot on the left is the most informative chart we have, and it is not flattering.

> Look at how tall every box is. Each box covers the middle half of our test patients. For the 2.5D model that spans roughly 0.07 to 0.71, and the whiskers run from zero to about 0.88. The spread between patients is far bigger than the gap between any two of our models.

> That tells you the hard part is not the architecture — it is that some patients are easy and some are nearly impossible. A mean around 0.36 does not mean the model is mediocre on everything. It means it is good on some patients and fails completely on others. Slide 15 has the numbers on that.

> On the right, the validation table. The 2.5D model reached the highest validation Dice at 0.3568.

> And the gold box flags SwinUNETR. Its best validation score came at epoch two, then declined for twenty-eight more epochs while the training loss kept falling. I will explain what we think happened on slide 12.


### Slide 11 · Held-out test: 2.5D U-Net best on Dice and boundary
*Soha · about 1.8 min*

> These are the final numbers, on the 54 patients none of the models had ever seen, scored per patient in the original scan's own voxel grid.

> The 2.5D U-Net came first on mean Dice at 0.387, first on median at 0.419, and first on boundary error at 70.2 millimetres — 23 millimetres better than the next model. That is our own idea, built from our own anisotropy measurement, and it won.

> Now the statistics, bottom left, because only two of our four comparisons survive them. 2.5D beats the plain baseline with a p-value of 0.0013, and Attention beats it at 0.0020. Both are real.

> But 3D U-Net versus the baseline gives p equals 0.4997 — those two are indistinguishable. And 2.5D versus Attention gives 0.9049, which is a dead tie. So we will not claim 2.5D is better than Attention. The honest statement is the one in the right-hand box.

> One more thing worth reading from the table. Look at the precision and recall columns. The plain 2D U-Net has the highest recall of all five at 0.597 but the lowest precision at 0.310 — it finds the fibroid but paints too generously. The 3D U-Net is the opposite: highest precision at 0.414, lowest recall. It is conservative — when it marks something it is usually right, but it misses more. Those are genuinely different behaviours that a single Dice number hides.


### Slide 12 · Why SwinUNETR failed, and what we think caused it
*Lavanyansh · about 2.0 min*

> You will ask why the transformer failed, so here is our diagnosis with the evidence.

> What we observed: training loss fell steadily from 0.895 to 0.213, while validation fibroid Dice collapsed from 0.082 to 0.007. Best epoch was the second of thirty.

> The middle panel is the important distinction. This is NOT overfitting. Overfitting means train and validation diverge on the same measure. Here they diverge on different measures — our loss averages over all four tissue classes, but the Dice we report is fibroid only.

> So our hypothesis is that the model lowered its total loss by getting the big easy classes right — uterine wall and cavity — while giving up on the rarest and hardest one. The loss goes down; fibroid Dice goes to nothing.

> The evidence is in the middle band. SwinUNETR has 15.7 million parameters learning from 1,376 patches per epoch. The 3D U-Net has 0.6 million — 26 times smaller — on exactly the same loader, same learning rate, same patches, and it scored 0.361. So the data pipeline is not the problem. The capacity-to-data ratio is.

> And the green band matters for our credibility. The medRxiv 2026 benchmark, published on this same UMD dataset, ranks Swin-UNETR last of four architectures. Our finding reproduces theirs. This is not a bug on our side — it is consistent with the literature.

> To confirm the hypothesis we will log per-class validation Dice rather than fibroid only. If wall and cavity improved while fibroid collapsed, the diagnosis is confirmed. That is a one-line change.


### Slide 13 · Recent MRI studies, and their multi-fibroid reporting
*Swarangi · about 1.8 min*

> You asked us to find newer papers, confirm they use MRI, and check whether they involve multiple fibroids. This table is the answer.

> All six studies including ours are MRI, all T2-weighted. So the modality matches, which was your sixth point.

> On the multiple-fibroid question, the right-hand column is revealing. Only ONE of the five published studies reports lesion counts per patient — Zhao and colleagues, with 2.7 fibroids per patient. The medRxiv study mentions multiple coexisting lesions as a challenge but gives no numbers. The other three do not report it at all.

> That is itself a finding worth stating: the field largely does not report how many fibroids its patients have, even though that fundamentally changes the difficulty of the task. Our connected-component analysis is therefore not just answering your question — it is addressing a gap in how this problem is usually reported.

> And the gold box carries the warning I most want to make. These Dice values cannot be compared directly. The medRxiv 0.761 is a macro Dice averaged over all four tissue classes, including the large easy uterine wall — ours is fibroid only, the hardest class. And Hu's 0.878 comes from patients selected for HIFU ablation, who typically have one dominant large clearly bounded fibroid. That is a much easier population. So a higher number does not automatically mean a better method.


### Slide 14 · What the comparison does and does not support
*Swarangi · about 1.6 min*

> This slide separates what the literature comparison actually supports from what it does not, because that distinction is where most comparisons go wrong.

> In the supported column, three things. First, on UMD specifically, convolutional U-Nets beat Swin-UNETR — the medRxiv benchmark ranks U-Net above Swin, and our ordering independently reproduces theirs. Second, attention gates help: Hu and colleagues measured a 0.029 Dice gain from exactly that mechanism, and our attention gain is statistically significant. Third, through-plane context helps: two separate groups use multiple orientations for the same reason we built 2.5D, and our gain is significant too.

> So three of our findings are corroborated by independent work. That is the strongest thing we can say today.

> The middle column is what we must NOT claim. We cannot say our 0.387 is worse than someone else's 0.878, because those are different patients, a different imaging plane and a different label definition. We cannot say transformers are unsuited to this task, because ours was undertrained and the comparison is not yet fair to it. And we cannot rank 2.5D above Attention, because the p-value is 0.90.

> The right column is what would be needed to make the comparison properly fair, and it is also our next-steps list.


### Slide 15 · Patients vary far more than models do
*Swarangi · about 1.8 min*

> This is the analysis slide, and it is the one I would most want you to take away.

> Four numbers across the top. Eleven of our fifty-four test patients score below 0.1 on all five models — not one architecture manages them. Six patients score above 0.5 on all five. The mean Dice gap between our best and worst U-Net is 0.05. But the Dice range across patients, for a single model, is 0.60.

> So the spread between patients is an order of magnitude larger than the spread between architectures. That reframes the whole result. A mean of 0.36 is not 'mediocre on everything' — it is good on some patients and failing completely on others.

> And those eleven universally-failed patients are a property of the patients, not of the model. Which is exactly why your multiple-fibroid question matters: if those patients have several small fibroids and our models find only the largest, a merged per-patient Dice would show precisely this pattern. That is the first thing our connected-component analysis will test.

> The right-hand panel makes a related point. Counting how often each model is best on an individual patient, the 3D U-Net wins on twenty of fifty-four — more than anything else — despite ranking third on the mean. It is conservative: highest precision, lowest recall. Excellent on some patients, poor on others. Averaging destroys that signal entirely.


### Slide 16 · One test slice: green = truth, red = prediction
*Swarangi · about 1.4 min*

> Green is the radiologist's outline, red is the model's.

> Four of the five models — 2D, Attention, 2.5D and 3D U-Net — put their red outline on the right lesion, in the right place, at roughly the right size. That is four models agreeing with the expert.

> SwinUNETR, bottom right, marks the lesion area but also three or four phantom regions out in the muscle and body wall where there is no fibroid at all. That is why its HD95 is 129 millimetres — the metric measures distance to the nearest true boundary, and those stray blobs are far away.

> But I want to point out the box at the bottom right, because it keeps us honest. On this slice the predictions look good. Across the whole volume for this same patient, the Dice scores are 0.014 to 0.207 — poor. One slice happening to look right does not mean the volume is right, and we would be misleading you if we showed only this figure. This is one of the eleven hard patients from the previous slide.


### Slide 17 · nnU-Net reaches 0.64 fibroid Dice and 0.72 macro Dice
*Lavanyansh · about 2.2 min*

> After the controlled comparison, we trained nnU-Net once as a reference benchmark on the same patient split and the same 54 held-out patients. It is the strongest published method for this task, so it shows how far our controlled models are from the published level.

> The four cards at the top. Fibroid-only Dice is 0.641 with a median of 0.767. The macro Dice, which averages the wall, cavity, fibroid and cyst classes, is 0.725. 41 of 54 patients are above 0.5, and only 6 are below 0.1, down from 11 on our earlier models. The boundary error HD95 is 14.5 millimetres and ASSD 5.1.

> I want to be careful about the two Dice numbers. The 0.64 is the fibroid-only number and the one comparable with our earlier models. The 0.72 is macro Dice, which is what published multi-class benchmarks report, and it is higher because the uterine wall and cavity are large and easy. The medRxiv benchmark reports 0.761 for nnU-Net in the same way.

> Against our best earlier model, the 2.5D U-Net at 0.387, the gain is 0.254, nnU-Net is higher on 47 of 54 patients, and the paired test gives p of about 10 to the minus 8. The published result for nnU-Net on this dataset is 0.70 plus or minus 0.27, so 0.64 is within one standard deviation of it, even though we trained for only 100 epochs on one fold, against 1000 epochs and five folds in the paper.

> One caution on the boundary numbers: our earlier models' HD95 came from a separate evaluation pipeline, so treat that comparison as indicative. The Dice comparison uses identical patients and an identical metric, so that is the fair one.


### Slide 18 · Where it works, where it fails, and why not higher
*Soha · about 2.8 min*

> On the left, three test patients chosen by their mean Dice across all models: the best, the median and the worst. Green is the radiologist and red is the model.

> At the top, patient 257, Dice 0.949: one large, well-bounded fibroid, and the red outline follows the green almost exactly. In the middle, patient 097, Dice 0.767: several fibroids in one slice. The model finds the main ones and outlines them slightly tighter than the annotator, and it misses one of the smaller ones. At the bottom, patient 213, Dice 0.000: the annotated fibroid is very small and the model predicts nothing.

> Across the whole test set, six patients are below 0.1: four are complete misses where nothing was predicted as fibroid, and two are partial. But of the eleven patients that defeated all five of our earlier models, nnU-Net scores above 0.5 on four of them. And 22 patients are above 0.8 and 8 are above 0.9, so the model does reach the high range on many patients.

> Bottom left: why the mean does not go higher on this dataset. Fibroids vary a lot in size, number and position, and there are only 266 usable patients. The slices are thick, 6.3 millimetres against 0.48 in-plane, so small fibroids blur. The mean is per patient, so a few near-zero patients pull it down, which is why the median is 0.77. Fibroid edges on T2 are ambiguous even between experts. And the published result on this same dataset is 0.70 plus or minus 0.27. We have not yet measured fibroid volume per patient to confirm that the failures are the small ones; that is a listed next step.

> Bottom right: why not another dataset. UMD is the only large public fibroid MRI dataset with masks that we could find. Values of 0.85 and above in the literature, for example 0.878 by Hu, come from private hospital cohorts of patients selected for focused-ultrasound treatment, who usually have a large, clear fibroid, and their data is only available on request. A higher score on an easier dataset would not mean a better method. What we can do is request access and use such data as an external test set.


### Slide 19 · What is complete, and what is genuinely still open
*Lavanyansh · about 1.7 min*

> Our honest status. Three columns: done, current limits, next steps.

> The middle column is the one I want to read out properly, because these are real limitations and not hedging.

> One split and one training run per model. Every number we have shown comes from a single run with seed 42, so run-to-run variability is unknown.

> The learning rate differs between our 2D and 3D groups — 1e-3 against 1e-4. That means a 2D versus 3D comparison is confounded by the setting, not purely by the architecture.

> The nnU-Net benchmark was trained for only 100 epochs on a single fold, against 1000 epochs and five folds in the published work, so more training should add a few hundredths, not a step change. Our five controlled models still evaluate only the fibroid label.

> SwinUNETR is undertrained, so our result is not a fair test of transformers on this task. We will not claim it is.

> And the lesion counts are not yet computed, so the multiple-fibroid question is answered in method but not yet in numbers.

> The right column turns each of those into a specific action. The first one — the lesion count — is the direct answer to your review point, and it is first on the list. We would also extend nnU-Net to five folds and longer training, and ensemble it.


### Slide 20 · Adding context helped; the transformer did not
*Soha · about 1.6 min*

> To conclude.

> We set out to test whether extra spatial context improves fibroid segmentation, and it does. Our 2.5D U-Net and the Attention U-Net both beat the plain baseline by a statistically significant margin. Full 3D added nothing measurable. The transformer failed, and the published literature on this same dataset reproduces that finding.

> As a reference benchmark, nnU-Net trained once on the same split reaches 0.641 fibroid Dice and 0.725 macro Dice, 0.254 above our best controlled model with p of about 10 to the minus 8, and close to the published 0.70 on this dataset. The four numbers on the slide are our best controlled Dice, the nnU-Net fibroid Dice, its significance against our best model, and the six of fifty-four patients still below 0.1, down from eleven.

> I want to close on that last number, because it is the most useful one. The variation between patients is larger than the variation between models, and the remaining failures are mostly small fibroids. Finding out what makes those patients hard — and whether multiple fibroids is part of the answer, as your review point suggests — is the most valuable thing we can do next.

> Thank you. We are happy to take questions.


### Slide 21 · References

**Reference slide — do not present.** Keep it for questions about sources.

---
---

# PART 4 · Ma'am's six points — keep these separate

Six points were raised at the mid-term review. **When presenting, keep them apart from
the project itself:** this is the response to review, that is the work. Slide 2 of the
deck is a table that does exactly this mapping.

| # | Point raised | Deck | Report | Status |
|---|---|---|---|---|
| 1 | Single or multiple fibroid? | Slide 4 | §2.2.1, §3.3.5 | Answered — **count not yet run** |
| 2 | Add a multi-fibroid dataset | Slide 5 | §2.2.1, §6.2 | **Substituted** — none exists publicly |
| 3 | Newer papers for comparison | Slide 13 | §2.2.2, Table 2.1 | Done |
| 4 | Confirm those papers use multiple fibroids | Slide 13 | Table 2.1 | Done |
| 5 | Justify the model selection | Slide 6 | §3.2.3, §3.3.3 | Done |
| 6 | Compare between papers; confirm MRI | Slide 14 | §2.2.3, §4.4.1 | Done |

## Point 1 — is the dataset single or multiple fibroid?

**The honest answer: UMD does not document it.**

It records the **FIGO type** of each fibroid — where it sits anatomically, types 0 to 8 —
but **never how many fibroids a patient has.** We checked the dataset paper carefully. The
**npj Digital Medicine 2026** study, reviewing the same public dataset, independently
reports the same omission.

**Clinically, multiple is the norm** — the Tongren cohort averages **2.7 fibroids per
patient**.

**Why this matters for our own numbers, and this is the good bit:** our Dice is computed
per patient over the whole fibroid class **merged together**. So if a patient has three
fibroids and the model finds two perfectly and misses one entirely, that scores the same
as finding all three badly.

> Those are **clinically very different failures**, and a merged per-patient Dice cannot
> tell them apart.

**What we did:** wrote a **connected-component** procedure to recover the counts from
UMD's own label files.

*How it works, in plain words:* every fibroid voxel is marked `3`. If a patient has three
separate fibroids, all three are just groups of `3`s — nothing says which group is which.
Connected-component analysis finds the separate groups: two voxels belong to the same
fibroid if you can **walk** from one to the other through neighbouring fibroid voxels. If
you cannot walk between them, they are different fibroids. Count the groups and you have
the number the dataset never recorded.

**Status: scripted, not yet run.** Run `fibroid_lesion_count.ipynb` and it produces the
number in about a minute. No GPU needed.

## Point 2 — why we did not add a second dataset

We searched properly. **No second public, annotated, multi-fibroid MRI segmentation
dataset exists.**

| Dataset | Size | Why we cannot use it |
|---|---|---|
| **Tongren** | 620 patients, 2.7 lesions each | Exactly what we want — but **private to the hospital**, never released |
| **Chongqing Haifu** | 245 patients, axial | Institutional. *And* it is HIFU-ablation candidates — so even with access it would be an **easier** population, not a harder one |
| **FUAS multimodal** | Scientific Data 2026 | Found late; licence and whether it contains masks **not verified by us** |

**Our substitute** answers the same underlying question with data we can legally use:
quantify the multi-fibroid cases **inside UMD** and report per-lesion detection alongside
per-patient Dice.

And there is a bonus: only **one of the five** published studies we reviewed reports
lesion counts at all. So our analysis is not just answering Ma'am's question — it is
addressing a **gap in how the whole field reports this problem.**

**Both gaps close the moment someone runs that notebook.**

---
---

# PART 5 · Questions you will be asked

**Q · Your Dice is 0.387, published work says 0.70 and 0.878. Why so low?**
Three reasons. The 0.761 figure is a macro average across all four classes including the
easy uterine wall; ours is fibroid only. Hu's 0.878 comes from HIFU-ablation candidates,
who have one dominant clearly bounded fibroid — an easier population. And nnU-Net
auto-configures everything per dataset while ours are hand-written at fixed settings, one
run, 30 epochs. We do not claim state of the art and the report says so. We then trained
nnU-Net once as a reference: fibroid Dice 0.641 and macro 0.725 on the same 54 patients —
within one standard deviation of the published 0.70.

**Q · Then why not just use nnU-Net?**
Because it answers a different question. It changes many variables at once by design, so a
result from it tells us a well-engineered framework works well — already established —
but nothing about the contribution of spatial context, because it would be free to alter
patch size, resampling and schedule between configurations. We traded absolute accuracy
for interpretability, and the decision matrix in §3.2 of the report records that trade.
We did run it afterwards as a separate benchmark (§4.3.6): 0.641, i.e. 0.254 above our best
model, so the gap to the published level is largely framework engineering and training budget.

**Q · Can you reach 0.85 or 0.90 fibroid Dice on this dataset?**
Not that we can show. The published fibroid-only result on UMD is 0.70 ± 0.27 and ours is 0.641
after a short run. The 0.85+ values come from private HIFU cohorts of selected patients. More
training, five folds and an ensemble might add a few hundredths. We did not restrict the test
set or tune on it, because that would change the question rather than improve the model.

**Q · Why not a different dataset?**
UMD is the only large public fibroid MRI dataset with masks that we found; the others are
private and available on request only. An easier cohort would raise the score without a better
method and break the comparison with the published 0.70. We can request access and use such data
as an external test set.

**Q · What is the difference between 0.641 and 0.725?**
0.641 is fibroid-only Dice, the hardest class. 0.725 is macro Dice, the average over wall,
cavity, fibroid and cyst, which is what published multi-class benchmarks report (medRxiv 0.761).
It must always be labelled macro.

**Q · 0.387 vs 0.383 is nothing. Is that a real difference?**
No, and we do not claim it is. p = 0.9049, a dead tie. Our claim is that *either* beats
the plain baseline — p = 0.0013 and p = 0.0020 — not that one beats the other.

**Q · Why did the transformer fail?**
Capacity-to-data mismatch, not a bug. 15.7 M parameters on 1,376 patches per epoch versus
0.6 M on identical data scoring 0.361. Its loss averages over four classes while the
metric is fibroid only, so it could lower total loss by improving the easy classes and
abandoning the hardest. The overfit gate proved it was wired correctly, and the medRxiv
2026 benchmark ranks Swin-UNETR last on this same dataset.

**Q · Why is your 3D U-Net so small? Is that fair?**
It is deliberately small — it is a control, not a contender. If the transformer had beaten
a comparably sized network we could not have told whether it won on architecture or on
size. Varying capacity 26× while holding data, loader, learning rate and sampling
identical makes the result readable either way. Without it, a SwinUNETR win would have
been uninterpretable.

**Q · Why don't you report accuracy?**
Fibroid is 0.69% of voxels. A model that labels everything background — that does nothing
at all — scores 97.99% accuracy and finds zero fibroids.

**Q · Why not resample to isotropic 1 mm voxels, like everyone does?**
Because we measured first: 0.4839 mm in-plane against 6.325 mm slice thickness, about
13:1. Isotropic resampling means interpolating 13 synthetic slices for every acquired
slice and then training on that invention. We resample in-plane only. That same
measurement produced the 2.5D model and the anisotropic strides.

**Q · What is the most important thing you found?**
That patients vary far more than models do. Our best and worst U-Net differ by 0.05 while
a single model varies by 0.60 across patients. 11 of 54 patients fail on all five models.
So a mean of 0.36 means good on some patients and failing on others — and that redirects
the next stage from architecture toward understanding which patients fail.

**Q · What is the biggest weakness?**
Every figure comes from one run on one split with seed 42, so run-to-run variability is
unmeasured. Second, the learning rate differs between our 2D and 3D groups, which
confounds comparisons across that boundary. Both are in §4.5 and both are in future work.

**Q · How do you know there is no data leakage?**
Three controls. Patient-level split, never slice-level. The code asserts the three sets
are disjoint and cover all 266, and halts if not. And the 54 test patients were opened
exactly once, after everything was frozen.

**Q · Could this be used clinically?**
No, and we say so in three places. Research prototype, not a medical device, no
regulatory assessment, no clinical validation, single public dataset, no external
validation across scanners or populations. That last one is an equity risk as well as a
technical one.

**Q · What would you do with one more month?**
Run the lesion count across all 266 cases — scripted and cheap. Characterise the 11
universally failed patients. Add per-class validation logging and retrain SwinUNETR with
warm-up, which turns our diagnosis into a measurement.

**Q · What did each of you do?**
Soha: the 2D, Attention and 2.5D models, the statistics, and the 2.5D design from the
anisotropy measurement. Lavanyansh: dataset audit, preprocessing and caching — including
the fix that made the project feasible — and both 3D models. Swarangi: literature
comparison, evaluation metrics, the per-patient failure analysis that became our main
finding, and independent verification of every number. Chapter 5 has the full matrix with
evidence IDs.

---
---

# PART 6 · The ten-minute cheat sheet

**If you read nothing else, read this.**

## Numbers to know cold

| | |
|---|---|
| Patients used / released | **266** of 317 (51 had no annotation) |
| Split | **172 / 40 / 54** — by **patient**, test opened **once** |
| Fibroid share of voxels | **0.69%** → doing nothing scores **97.99% accuracy** |
| Anisotropy | **0.48 mm** in-plane vs **6.3 mm** thick = **13 : 1** |
| **Winner** | **2.5D U-Net — Dice 0.387, median 0.419, HD95 70.2 mm** |
| Runner-up (tied) | Attention U-Net — 0.383, **p = 0.9049 vs 2.5D** |
| Significant vs baseline | 2.5D **p = 0.0013** · Attention **p = 0.0020** |
| Not significant | 3D U-Net vs baseline **p = 0.4997** |
| Transformer | **0.148**, best epoch **2 of 30** |
| **The big finding** | **11 of 54 patients fail on all five models** |
| **nnU-Net benchmark** | **Fibroid Dice 0.641 · macro Dice 0.725** · +0.254 vs 2.5D · p = 1.2e-8 · 6 of 54 below 0.1 |
| Per-patient winners | 3D U-Net **20**, 2.5D 16, Attention 12, 2D 6, Swin 0 |
| Loader speed-up | **105×** |

## Five sentences that do the heavy lifting

1. **On accuracy:** "Fibroid is 0.69% of voxels, so a model that does nothing scores
   97.99% accuracy and finds zero fibroids."
2. **On the winner:** "Both ways of adding context beat the baseline significantly, the
   two leading models are statistically tied, full 3D added nothing, and the transformer
   failed."
3. **On the small 3D U-Net:** "It is a control, not a contender — without it a SwinUNETR
   win would have been uninterpretable."
4. **On the loader bug:** "The code was correct. Only its cost was wrong. Correct code can
   still be the wrong code."
5. **On what you learned:** "Patients vary far more than models do — eleven of fifty-four
   defeat every architecture we built."

## Three things to never claim

- ❌ That 0.387 is worse than someone's 0.878 → different plane, cohort, label definition
- ❌ That transformers do not work here → ours was undertrained
- ❌ That 2.5D beats Attention U-Net → p = 0.9049

## The limitations — say them before you are asked

One run, one split, seed 42 · learning rate differs between 2D and 3D groups · only the
fibroid class evaluated · SwinUNETR undertrained · lesion counts not yet computed ·
nnU-Net benchmark is only 100 epochs and one fold (published: 1000 epochs, five folds) ·
no external or clinical validation · two
literature sources could not be retrieved and are flagged as such.

## One paragraph, if they ask for a summary

> We trained five segmentation models on 266 patients from the public UMD dataset and
> tested them on 54 held-out patients, holding preprocessing, loss, schedule and seed
> identical so that each model differed in exactly one respect. Adding spatial context
> helped: our 2.5D U-Net, which sees three neighbouring slices, reached the highest Dice
> at 0.387 and the lowest boundary error at 70.2 mm, significantly beating the plain 2D
> baseline at p = 0.0013. An Attention U-Net performed equally well and is statistically
> tied with it. Full 3D added nothing measurable, and the SwinUNETR transformer failed —
> its best epoch was the second, and published work on the same dataset ranks Swin-UNETR
> last too. Absolute accuracy is modest, and variation between patients is larger than
> variation between models: eleven of our fifty-four test patients defeat every
> architecture we built. As a reference, nnU-Net trained once for 100 epochs reaches 0.641
> fibroid Dice and 0.725 macro Dice, close to the published 0.70 on this dataset, and
> the remaining failures are concentrated in a few small-fibroid patients. Finding out why
> is the next piece of work.
