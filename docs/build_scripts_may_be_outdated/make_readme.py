"""Build README_RESULTS.md. The slide-by-slide script is pulled out of the
PPTX itself, so the README and the deck can never disagree."""
from pptx import Presentation
from pathlib import Path

PPTX = "/home/claude/fib/Fibroid_Mapping_Midterm_Updated.pptx"
OUT = Path("/home/claude/fib/README_RESULTS.md")

TITLES = {
 1: "Title slide", 2: "What was asked, and where it is answered",
 3: "Segment fibroids on MRI, and test what context helps",
 4: "Single or multiple fibroid? The dataset does not say",
 5: "What a second dataset would require, and what exists",
 6: "Each model answers one question, not five guesses",
 7: "266 paired volumes, split by patient and asserted in code",
 8: "Slice thickness kept native; in-plane resampled to 1 mm",
 9: "Training setup, loss and the gates run before it",
 10: "Validation: the 2.5D U-Net reached the highest Dice",
 11: "Held-out test: 2.5D U-Net best on Dice and boundary",
 12: "Why SwinUNETR failed, and what we think caused it",
 13: "Recent MRI studies, and their multi-fibroid reporting",
 14: "What the comparison does and does not support",
 15: "Patients vary far more than models do",
 16: "One test slice: green = truth, red = prediction",
 17: "What is complete, and what is genuinely still open",
 18: "Adding context helped; the transformer did not",
 19: "References",
}
SPEAKER = {1: "Soha", 2: "Soha", 3: "Soha", 4: "Swarangi", 5: "Swarangi",
           6: "Soha", 7: "Lavanyansh", 8: "Lavanyansh", 9: "Lavanyansh",
           10: "Soha", 11: "Soha", 12: "Lavanyansh", 13: "Swarangi",
           14: "Swarangi", 15: "Swarangi", 16: "Swarangi",
           17: "Lavanyansh", 18: "Soha", 19: "not presented"}
WPM = 130

TEACH = r"""# AI-Assisted Fibroid Mapping on MRI — the complete guide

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

"""

CLOSING = r"""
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
run, 30 epochs. We do not claim state of the art and the report says so.

**Q · Then why not just use nnU-Net?**
Because it answers a different question. It changes many variables at once by design, so a
result from it tells us a well-engineered framework works well — already established —
but nothing about the contribution of spatial context, because it would be free to alter
patch size, resampling and schedule between configurations. We traded absolute accuracy
for interpretability, and the decision matrix in §3.2 of the report records that trade.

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
absolute accuracy modest against nnU-Net's 0.70 · no external or clinical validation · two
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
> architecture we built. Finding out why is the next piece of work.
"""


def build():
    prs = Presentation(PPTX)
    notes = {}
    for i, sl in enumerate(prs.slides, 1):
        notes[i] = (sl.notes_slide.notes_text_frame.text.strip()
                    if sl.has_notes_slide else "")

    presented = [n for i, n in notes.items() if i != len(notes)]
    words = sum(len(n.split()) for n in presented)

    tot = {"Soha": 0, "Lavanyansh": 0, "Swarangi": 0}
    for i, n in notes.items():
        if SPEAKER.get(i) in tot:
            tot[SPEAKER[i]] += len(n.split())

    p = ["\n---\n---\n\n# PART 3 · Slide-by-slide speaker notes\n",
         "These are pulled directly out of `Fibroid_Mapping_Midterm_Updated.pptx`, so the "
         "README and the deck can never disagree. The same notes are already embedded in "
         "every slide's notes pane, and `Speaker_Notes_and_Viva_Script.pdf` is the "
         "printable version.\n",
         f"**Total speaking time at {WPM} words per minute: about "
         f"{words / WPM:.0f} minutes** across the 18 presented slides.\n",
         "| Speaker | Slides | Time |",
         "|---|---|---|"]
    for who in ("Soha", "Lavanyansh", "Swarangi"):
        sl = [str(i) for i in sorted(notes) if SPEAKER.get(i) == who]
        p.append(f"| **{who}** | {', '.join(sl)} | {tot[who] / WPM:.1f} min |")
    p.append("")

    for i in sorted(notes):
        mins = len(notes[i].split()) / WPM
        if i == len(notes):
            p.append(f"\n### Slide {i} · {TITLES[i]}\n")
            p.append("**Reference slide — do not present.** Keep it for questions about "
                     "sources.\n")
            continue
        p.append(f"\n### Slide {i} · {TITLES[i]}")
        p.append(f"*{SPEAKER[i]} · about {mins:.1f} min*\n")
        for block in [b.strip() for b in notes[i].split("\n") if b.strip()]:
            p.append(f"> {block}\n")

    OUT.write_text(TEACH + "\n".join(p) + CLOSING)
    print("saved", OUT)
    print(f"slides {len(notes)} | deck ~{words / WPM:.0f} min | "
          f"README {len(OUT.read_text().splitlines())} lines, "
          f"{len(OUT.read_text().split())} words")


if __name__ == "__main__":
    build()
