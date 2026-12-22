"""Build the standalone lesion-count notebook."""
import json, pathlib

def md(text):
    return {"cell_type": "markdown", "metadata": {}, "source": text.split("\n")}

def code(text):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": text.split("\n")}

cells = []

cells.append(md("""# Fibroid lesion count — UMD dataset

**AI-Assisted Fibroid Mapping on MRI** · Design Experience, Semester 5
Soha Chand (I007) · Lavanyansh Kain (I029) · Swarangi Tillu (I062)

---

## What this notebook answers

Ma'am asked whether the dataset contains **single or multiple fibroids per patient**.

The UMD release does not say. It records the FIGO *type* of each fibroid — where it
sits anatomically — but never how many fibroids a patient has. This notebook recovers
that number from the label files themselves.

## How it works, in plain words

Your label files mark every fibroid voxel with the number **3**. If a patient has three
separate fibroids, all three are marked 3 — nothing in the file says "this blob is
fibroid #1 and that blob is fibroid #2". They are just groups of 3s in different places.

**Connected components** finds those separate groups. Two voxels belong to the same
fibroid if you can walk from one to the other through neighbouring fibroid voxels.
If you cannot walk between them, they are different fibroids. Counting the groups
gives the number the dataset never recorded.

It then joins those counts against your test results to answer the question *behind*
the question: are the 11 patients that every model failed on the ones carrying several
small fibroids?

## What you need

Only the label files. **No GPU, no training, runs in about a minute.**

Run the cells in order, top to bottom."""))

cells.append(md("## 1 · Mount Drive and load the libraries"))

cells.append(code("""from google.colab import drive
drive.mount('/content/drive')"""))

cells.append(code("""from pathlib import Path
import numpy as np
import pandas as pd
import nibabel as nib
from scipy import ndimage
from scipy.stats import mannwhitneyu, spearmanr
import matplotlib.pyplot as plt

print('nibabel', nib.__version__, '| numpy', np.__version__, '| pandas', pd.__version__)"""))

cells.append(md("""## 2 · Settings

These paths match `fibroid_neww.ipynb`. Change them only if you moved the folders.

`MIN_VOXELS = 50` throws away blobs smaller than 50 voxels. Hand annotation often leaves
a few stray voxels at a boundary, and counting those as separate fibroids would inflate
every number. 50 voxels is roughly 12 mm&sup3; at this resolution — far smaller than any
real fibroid, so it removes noise without removing lesions."""))

cells.append(code("""LABEL_DIR    = Path('/content/drive/MyDrive/Fibroid_Project/UMD_raw/labels')
OUT_DIR      = Path('/content/drive/MyDrive/Fibroid_Project/runs_final')
METRICS_XLSX = OUT_DIR / 'per_patient_test_metrics.xlsx'

FIBROID_LABEL = 3
MIN_VOXELS    = 50
STRUCTURE     = ndimage.generate_binary_structure(3, 3)   # 26-connectivity

OUT_DIR.mkdir(parents=True, exist_ok=True)
label_files = sorted(LABEL_DIR.glob('*_seg.nii.gz'))
assert label_files, f'No label files found in {LABEL_DIR} - check the path'
print(f'Found {len(label_files)} label files')"""))

cells.append(md("""## 3 · Count the lesions

Goes through every label file, finds the separate fibroid blobs, and records how many
there are plus their volumes in cubic millimetres."""))

cells.append(code("""rows = []

for n, lp in enumerate(label_files, 1):
    cid = lp.name[:-len('_seg.nii.gz')]
    img = nib.load(str(lp))
    lab = np.asarray(img.dataobj)
    mask = (lab == FIBROID_LABEL)

    if not mask.any():
        rows.append(dict(patient_id=cid, n_lesions=0, total_mm3=0.0,
                         largest_mm3=0.0, smallest_mm3=0.0))
        continue

    # label() numbers each disconnected blob 1, 2, 3, ...
    cc, n_raw = ndimage.label(mask, structure=STRUCTURE)
    sizes = ndimage.sum(mask, cc, index=range(1, n_raw + 1))
    kept = sorted([s for s in sizes if s >= MIN_VOXELS], reverse=True)

    # convert voxel counts to real-world volume using this scan's own spacing
    vox_mm3 = float(np.prod(img.header.get_zooms()[:3]))
    vols = [s * vox_mm3 for s in kept]

    rows.append(dict(
        patient_id   = cid,
        n_lesions    = len(kept),
        total_mm3    = round(float(sum(vols)), 1),
        largest_mm3  = round(float(vols[0]), 1) if vols else 0.0,
        smallest_mm3 = round(float(vols[-1]), 1) if vols else 0.0,
    ))

    if n % 50 == 0:
        print(f'  ...{n}/{len(label_files)}')

L = pd.DataFrame(rows)
L.to_excel(OUT_DIR / 'lesion_counts.xlsx', index=False)
print(f'\\nDone. Saved lesion_counts.xlsx ({len(L)} patients)')
L.head(10)"""))

cells.append(md("""## 4 · The answer to Ma'am's question

This is the output to screenshot and put on slide 4."""))

cells.append(code("""withf = L[L.n_lesions > 0]
single = int((L.n_lesions == 1).sum())
multi  = int((L.n_lesions >= 2).sum())
none   = int((L.n_lesions == 0).sum())

print('=' * 70)
print('IS THE UMD DATASET SINGLE OR MULTIPLE FIBROID?')
print('=' * 70)
print(f'Patients analysed            : {len(L)}')
print(f'  no fibroid labelled        : {none}')
print(f'  exactly 1 fibroid          : {single:3d}  ({100*single/len(L):5.1f}%)')
print(f'  2 or more fibroids         : {multi:3d}  ({100*multi/len(L):5.1f}%)')
print()
print(f'Mean lesions per patient     : {withf.n_lesions.mean():.2f}')
print(f'Median                       : {withf.n_lesions.median():.0f}')
print(f'Maximum in a single patient  : {int(L.n_lesions.max())}')
print()
print('Distribution:')
vc = L.n_lesions.value_counts().sort_index()
for k, v in vc.items():
    print(f'  {k:2d} lesion(s) : {v:3d} patients  {"#" * int(45 * v / len(L))}')

print()
print('For comparison, the Tongren cohort reports 2.7 fibroids per patient')
print('(Zhao et al. 2026, reference [4] in the report).')"""))

cells.append(md("""## 5 · Does lesion count explain the failures?

The report's main finding is that 11 of the 54 test patients score below 0.1 on **all
five** models. Our leading hypothesis was that those patients carry several small
fibroids, and the models find only the largest — which a merged per-patient Dice would
hide completely.

This cell tests that hypothesis. Two possible outcomes, both useful:

- **A small p-value** means the failed patients really are different, and you can say so.
- **A large p-value** means the hypothesis is wrong and the cause lies elsewhere. That is
  also a real result — it rules something out, which is better than carrying an untested
  guess into the viva."""))

cells.append(code("""if not METRICS_XLSX.exists():
    print(f'Not found: {METRICS_XLSX}')
    print('Skipping - run the main notebook first, or fix the path.')
else:
    d = pd.read_excel(METRICS_XLSX)
    M = ['2D U-Net', '2D Attention U-Net', '2.5D U-Net', '3D U-Net', '3D SwinUNETR']
    P = pd.DataFrame({m: d[d.Model == m].sort_values('patient_id')
                        .set_index('patient_id')['dice'] for m in M})

    J = P.join(L.set_index('patient_id')[['n_lesions', 'largest_mm3', 'total_mm3']],
               how='inner')
    J['best_dice'] = J[M].max(axis=1)
    J['all_fail']  = (J[M] < 0.1).all(axis=1)

    fail = J[J.all_fail]
    ok   = J[~J.all_fail]

    print('=' * 70)
    print('DOES LESION COUNT EXPLAIN THE UNIVERSAL FAILURES?')
    print('=' * 70)
    print(f'Test patients matched to a lesion count : {len(J)}')
    print()
    print(f'Failed on all five models  : {len(fail)}')
    print(f'   mean lesion count       : {fail.n_lesions.mean():.2f}')
    print(f'   mean largest lesion     : {fail.largest_mm3.mean():.0f} mm3')
    print(f'Handled by >= 1 model      : {len(ok)}')
    print(f'   mean lesion count       : {ok.n_lesions.mean():.2f}')
    print(f'   mean largest lesion     : {ok.largest_mm3.mean():.0f} mm3')

    if len(fail) > 2 and len(ok) > 2:
        p_cnt = mannwhitneyu(fail.n_lesions,   ok.n_lesions).pvalue
        p_siz = mannwhitneyu(fail.largest_mm3, ok.largest_mm3).pvalue
        r_c, pc = spearmanr(J.n_lesions,   J.best_dice)
        r_s, ps = spearmanr(J.largest_mm3, J.best_dice)

        print()
        print(f'Lesion COUNT differs between groups : p = {p_cnt:.4f}')
        print(f'Lesion SIZE  differs between groups : p = {p_siz:.4f}')
        print(f'Correlation count vs best Dice      : rho = {r_c:+.3f} (p = {pc:.4f})')
        print(f'Correlation size  vs best Dice      : rho = {r_s:+.3f} (p = {ps:.4f})')

        print()
        print('-' * 70)
        print('WHAT THIS MEANS - say this in the viva')
        print('-' * 70)
        if p_siz < 0.05 and p_cnt >= 0.05:
            print('SIZE explains the failures, not count.')
            print('"The universally failed patients have significantly SMALLER')
            print(' fibroids, not more of them. Our multiplicity hypothesis was')
            print(' wrong; lesion size is the driver."')
        elif p_cnt < 0.05 and p_siz >= 0.05:
            print('COUNT explains the failures - hypothesis confirmed.')
            print('"The universally failed patients carry significantly MORE')
            print(' fibroids, which supports the hypothesis that a merged')
            print(' per-patient Dice conceals missed lesions."')
        elif p_cnt < 0.05 and p_siz < 0.05:
            print('BOTH differ.')
            print('"Failed patients have more fibroids AND smaller ones. Both')
            print(' factors contribute; disentangling them needs per-lesion metrics."')
        else:
            print('NEITHER is significant - hypothesis NOT supported.')
            print('"Lesion count and lesion size do not explain the universal')
            print(' failures. Our leading hypothesis is ruled out; the cause lies')
            print(' elsewhere, most likely image quality or unusual lesion')
            print(' location. That is the next thing to examine."')

    J.to_excel(OUT_DIR / 'lesion_count_vs_dice.xlsx')
    print()
    print('Saved lesion_count_vs_dice.xlsx')
    display(J.sort_values('best_dice').head(15))"""))

cells.append(md("## 6 · The figure for the deck and the report"))

cells.append(code("""if METRICS_XLSX.exists():
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))

    vc = L.n_lesions.value_counts().sort_index()
    a1.bar(vc.index, vc.values, color='#8B2238')
    a1.set_xlabel('Fibroids per patient')
    a1.set_ylabel('Number of patients')
    a1.set_title('Lesion count across the UMD dataset')

    a2.scatter(J.n_lesions, J.best_dice,
               c=np.where(J.all_fail, '#8B2238', '#4A3A52'), s=36, alpha=0.85)
    a2.set_xlabel('Fibroids in that patient')
    a2.set_ylabel('Best Dice of the five models')
    a2.set_title('Does having more fibroids make a patient harder?')
    a2.axhline(0.1, color='#C98A24', lw=1, ls='--')
    a2.text(a2.get_xlim()[1], 0.115, 'universal-failure threshold  ', ha='right',
            fontsize=8, color='#C98A24')

    for ax in (a1, a2):
        ax.grid(alpha=0.3)
        ax.set_axisbelow(True)
        for sp in ('top', 'right'):
            ax.spines[sp].set_visible(False)

    fig.tight_layout()
    fig.savefig(OUT_DIR / 'fig_lesion_count.png', dpi=220,
                bbox_inches='tight', facecolor='white')
    plt.show()
    print('Saved fig_lesion_count.png')"""))

cells.append(md("""## 7 · What to do with the output

Three files are now in `runs_final/`:

| File | Contents |
|---|---|
| `lesion_counts.xlsx` | Lesion count and volumes for every patient |
| `lesion_count_vs_dice.xlsx` | Those counts joined against your test results |
| `fig_lesion_count.png` | The figure, ready to drop into the deck |

**Send me the printed output from cells 4 and 5** and I will put the numbers into:

- Slide 4 of the deck, replacing the "Status: analysis is scripted and ready" box
- Report §3.3.5, which currently specifies the procedure without results
- Report §4.3.4, where the per-patient failure analysis is
- Report §6.2, where this is listed as future work item 1

That closes the two review points that are currently answered in method but not in
numbers."""))

nb = {
    "cells": cells,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.11"},
        "colab": {"provenance": [], "toc_visible": True},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}

out = pathlib.Path("/home/claude/fib/fibroid_lesion_count.ipynb")
out.write_text(json.dumps(nb, indent=1))
print("saved", out)
print("cells:", len(cells), "| code:", sum(1 for c in cells if c["cell_type"] == "code"))
