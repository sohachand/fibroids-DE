"""
Generate the Colab notebook for training on the real UMD dataset.

The notebook embeds the *verified* fibroid_seg source files via %%writefile
cells, read straight off disk at build time. That way the notebook can never
drift from the code that passed the test suite, and it needs nothing from
Google Drive except the dataset itself.
"""

from __future__ import annotations

import json
from pathlib import Path

PKG = Path("fibroid_seg")
TESTS = Path("tests")
OUT = Path("Fibroid_Segmentation_UMD_Colab.ipynb")


def md(text: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": text.splitlines(keepends=True)}


def code(text: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": text.splitlines(keepends=True),
    }


def writefile_cell(path: Path, dest: str) -> dict:
    body = path.read_text()
    return code(f"%%writefile {dest}\n{body}")


cells: list[dict] = []

# ---------------------------------------------------------------- header
cells.append(md("""# AI-Assisted Fibroid Mapping on MRI — UMD Training Pipeline

**Semester 5 Design Experience**
Soha Chand (I007) · Lavanyansh Kain (I029) · Swarangi Tillu (I062)

---

## What this notebook does

Trains and evaluates three segmentation models on the **UMD (Uterine Myoma Dataset)**
and produces the real numbers for the report:

| Model | Type | Why it is included |
|---|---|---|
| U-Net (2D) | convolutional baseline | the standard reference point in medical segmentation |
| Attention U-Net (2D) | conv + attention gates | tests whether learned spatial focus helps on small fibroids |
| SwinUNETR (3D) | transformer encoder | tests whether long-range 3D context helps |

It also runs a **5-fold cross-validation** and an **ablation study**
(single-channel vs dual-channel input), which is the project's novel contribution.

## Before you start

1. Runtime → Change runtime type → **GPU** (T4 is enough).
2. Download UMD (4.12 GB) from figshare and put it in your Drive under
   `MyDrive/Fibroid_Project/UMD_raw/`.
3. Run the cells in order. Cell 3 runs the test suite — if it fails, stop and fix
   that before training, because the metrics feed straight into your report.

## Honesty note

Every number this notebook prints is measured on the real dataset by the code in
this notebook. Do **not** put a number in the report that did not come out of a
run you can point to — each run writes a JSON file under `runs/` with its config,
per-epoch history and final metrics, so every figure is traceable."""))

# ---------------------------------------------------------------- setup
cells.append(md("## 1 · Environment"))
cells.append(code("""import subprocess, sys, torch

# MONAI is needed for SwinUNETR; nibabel reads the NIfTI volumes;
# SimpleITK does the N4 bias-field correction.
subprocess.run([sys.executable, "-m", "pip", "install", "-q",
                "monai", "nibabel", "SimpleITK", "pytest"], check=True)

print("torch:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
    print("VRAM: %.1f GB" % (torch.cuda.get_device_properties(0).total_memory / 1e9))
else:
    print("!! No GPU. Runtime -> Change runtime type -> GPU, then rerun.")"""))

# ---------------------------------------------------------------- package
cells.append(md("""## 2 · Write the `fibroid_seg` package

These cells contain the models, losses, metrics and training engine. This is the
exact code that passes the test suite in the next section — it is not a sketch."""))

cells.append(code("import os\nos.makedirs('fibroid_seg', exist_ok=True)\nos.makedirs('tests', exist_ok=True)\nprint('ok')"))

for fname in ["__init__.py", "metrics.py", "losses.py", "models.py", "data.py", "train.py"]:
    cells.append(writefile_cell(PKG / fname, f"fibroid_seg/{fname}"))

for fname in ["test_metrics.py", "test_models_and_data.py"]:
    cells.append(writefile_cell(TESTS / fname, f"tests/{fname}"))

# ---------------------------------------------------------------- tests
cells.append(md("""## 3 · Run the test suite

57 tests covering metric correctness (hand-computed Dice/HD95 cases), model
output shapes in 2D and 3D, gradient flow, class weighting, and image/label
alignment under augmentation.

**If anything fails, do not train.** A broken metric produces confident,
wrong numbers, which is worse than no numbers."""))
cells.append(code("""!python -m pytest tests/ -q"""))

# ---------------------------------------------------------------- dataset
cells.append(md("""## 4 · Locate the dataset

Mount Drive and find the image/label pairs. UMD's exact folder naming varies by
download, so this cell searches rather than assuming a layout — adjust `ROOT`
if your copy sits elsewhere."""))

cells.append(code('''from google.colab import drive
drive.mount('/content/drive')'''))

cells.append(code('''from pathlib import Path
import collections

ROOT = Path('/content/drive/MyDrive/Fibroid_Project/UMD_raw')
assert ROOT.exists(), f"{ROOT} not found — check where you put the dataset"

nii = sorted(ROOT.rglob('*.nii*'))
print(f"found {len(nii)} NIfTI files under {ROOT}\\n")

# group by parent folder so the image/label split becomes obvious
by_dir = collections.Counter(p.parent.relative_to(ROOT).as_posix() for p in nii)
for d, n in by_dir.most_common(20):
    print(f"  {n:>5}  {d or '.'}")

print("\\nfirst few files:")
for p in nii[:6]:
    print("  ", p.relative_to(ROOT))'''))

cells.append(md("""Set the two directories below from the listing above, then inspect the
actual content: voxel spacing, volume shape, and which label values are
present. The label map should be `{0,1,2,3,4}` with **3 = myoma/fibroid**.
If your copy uses different integers, set `FIBROID_LABEL` accordingly —
getting this wrong silently measures the wrong organ."""))

cells.append(code('''import numpy as np, nibabel as nib

IMAGE_DIR = ROOT / 'images'     # <-- edit to match your layout
LABEL_DIR = ROOT / 'labels'     # <-- edit to match your layout
FIBROID_LABEL = 3

assert IMAGE_DIR.exists() and LABEL_DIR.exists(), "fix IMAGE_DIR / LABEL_DIR above"

case_ids = sorted(p.name.replace('.nii.gz','').replace('.nii','')
                  for p in IMAGE_DIR.glob('*.nii*'))
print(f"{len(case_ids)} cases\\n")

label_hist = collections.Counter()
shapes, spacings, fib_frac = [], [], []

for cid in case_ids[:25]:            # sample 25 for speed
    ip = next(IMAGE_DIR.glob(cid + '.nii*'))
    lp = next(LABEL_DIR.glob(cid + '.nii*'))
    im, lb = nib.load(str(ip)), nib.load(str(lp))
    arr = np.asanyarray(lb.dataobj)
    shapes.append(im.shape)
    spacings.append(tuple(round(float(z),2) for z in im.header.get_zooms()[:3]))
    for v, c in zip(*np.unique(arr, return_counts=True)):
        label_hist[int(v)] += int(c)
    fib_frac.append((arr == FIBROID_LABEL).sum() / arr.size)

print("label values found:", dict(sorted(label_hist.items())))
tot = sum(label_hist.values())
for v, c in sorted(label_hist.items()):
    print(f"  label {v}: {100*c/tot:6.3f}% of voxels")
print("\\nfibroid occupies %.3f%% of voxels on average" % (100*np.mean(fib_frac)))
print("cases with NO fibroid:", sum(1 for f in fib_frac if f == 0), "/", len(fib_frac))
print("\\nexample shapes:  ", shapes[:4])
print("example spacings:", spacings[:4])'''))

# ---------------------------------------------------------------- split
cells.append(md("""## 5 · Patient-level split

**This is the single most important cell for the validity of your results.**

The 2D models train on individual slices. If slices from the same patient land in
both the training and validation sets, the model has effectively seen the
validation data and the DSC will be inflated by a large margin. Splitting by
*patient* before building the slice datasets prevents that leak."""))

cells.append(code('''from sklearn.model_selection import train_test_split

train_ids, test_ids = train_test_split(case_ids, test_size=0.2, random_state=42)
print(f"train patients: {len(train_ids)}   held-out test patients: {len(test_ids)}")
print("no overlap:", set(train_ids).isdisjoint(test_ids))
print("\\nheld-out ids:", test_ids[:10], "...")'''))

cells.append(code('''from fibroid_seg.data import UMDDataset, RandomFlipRotate, class_distribution

train_ds = UMDDataset(IMAGE_DIR, LABEL_DIR, case_ids=train_ids, mode='slice',
                      transform=RandomFlipRotate(p_flip=0.5, seed=42))
test_ds  = UMDDataset(IMAGE_DIR, LABEL_DIR, case_ids=test_ids,  mode='slice')

print(f"train slices: {len(train_ds)}   test slices: {len(test_ds)}")
x, y = train_ds[0]
print("sample image tensor:", tuple(x.shape), x.dtype)
print("sample label tensor:", tuple(y.shape), y.dtype, "values:", y.unique().tolist())

counts = class_distribution(train_ds, max_items=200)
tot = sum(counts.values())
print("\\nclass balance over 200 slices:")
for c, n in counts.items():
    print(f"  {c}: {100*n/tot:6.2f}%")'''))

# ---------------------------------------------------------------- viz
cells.append(md("## 6 · Look at the data before training it"))
cells.append(code('''import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

cmap = ListedColormap(['#000000','#4488ff','#44bbaa','#ee4444','#ffaa22'])
fig, axes = plt.subplots(2, 4, figsize=(16, 8))
shown = 0
for i in range(len(test_ds)):
    x, y = test_ds[i]
    if (y == FIBROID_LABEL).sum() < 80:
        continue
    ax = axes[0, shown]; ax.imshow(x[0], cmap='gray'); ax.set_title(f'slice {i}'); ax.axis('off')
    ax = axes[1, shown]
    ax.imshow(x[0], cmap='gray')
    ax.imshow(np.ma.masked_where(y == 0, y), cmap=cmap, vmin=0, vmax=4, alpha=0.55)
    ax.set_title('expert annotation'); ax.axis('off')
    shown += 1
    if shown == 4:
        break
plt.suptitle('UMD T2W slices — red = fibroid', fontsize=14)
plt.tight_layout(); plt.show()'''))

# ---------------------------------------------------------------- training
cells.append(md("""## 7 · Train the 2D models

Same data, same seed, same epoch budget for both models, so the comparison is
fair. Each run writes `runs/<name>.json` (config + per-epoch history + final
metrics) and `runs/<name>.pt` (best weights by validation Dice).

Start with `EPOCHS = 30`. If the validation Dice is still climbing at the end,
raise it — on a T4 each epoch is roughly one to three minutes depending on how
many slices your copy of UMD yields."""))

cells.append(code('''from fibroid_seg.train import TrainConfig, train_one, results_table

EPOCHS = 30
records = []

for name in ['unet', 'attentionunet']:
    cfg = TrainConfig(
        model=name, dims=2, in_channels=1, n_classes=5,
        features=(32, 64, 128, 256),
        epochs=EPOCHS, batch_size=8, lr=1e-3, weight_decay=1e-5,
        amp=True,                       # mixed precision — ~2x faster on a T4
        seed=42, num_workers=2,
        eval_spacing=(1.0, 1.0),
        out_dir='runs', run_name=f'{name}_2d_umd', log_every=1,
    )
    records.append(train_one(cfg, train_ds, test_ds, class_counts=counts))

print()
print(results_table(records))'''))

cells.append(md("""## 8 · Train SwinUNETR (3D)

The transformer needs whole volumes rather than slices, and is much heavier.
If you hit a CUDA out-of-memory error, reduce `roi` to `(64, 64, 64)` or drop
`feature_size` to 12."""))

cells.append(code('''import torch
from torch.utils.data import DataLoader
from fibroid_seg.data import UMDDataset
from fibroid_seg.models import build_model, count_parameters
from fibroid_seg.losses import DiceCELoss, inverse_frequency_weights
from fibroid_seg.train import evaluate, set_seed

roi = (96, 96, 96)
set_seed(42)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

vol_train = UMDDataset(IMAGE_DIR, LABEL_DIR, case_ids=train_ids, mode='volume')
vol_test  = UMDDataset(IMAGE_DIR, LABEL_DIR, case_ids=test_ids,  mode='volume')

swin = build_model('swinunetr', in_channels=1, n_classes=5, dims=3, img_size=roi).to(device)
print(f'SwinUNETR: {count_parameters(swin):,} parameters')

# random-crop collate: sample one roi-sized patch per volume so batches are uniform
def crop_collate(batch):
    xs, ys = [], []
    for x, y in batch:
        pads = [(0, max(0, r - s)) for s, r in zip(x.shape[1:], roi)]
        if any(p[1] for p in pads):
            x = torch.nn.functional.pad(x, [v for p in reversed(pads) for v in p])
            y = torch.nn.functional.pad(y, [v for p in reversed(pads) for v in p])
        starts = [torch.randint(0, s - r + 1, (1,)).item() for s, r in zip(x.shape[1:], roi)]
        sl = tuple(slice(st, st + r) for st, r in zip(starts, roi))
        xs.append(x[(slice(None), *sl)]); ys.append(y[sl])
    return torch.stack(xs), torch.stack(ys)

tr_ld = DataLoader(vol_train, batch_size=1, shuffle=True, collate_fn=crop_collate)
te_ld = DataLoader(vol_test,  batch_size=1, shuffle=False, collate_fn=crop_collate)

ce_w = inverse_frequency_weights(counts, 5).to(device)
crit = DiceCELoss(5, include_background=False, ce_weight=ce_w)
opt = torch.optim.AdamW(swin.parameters(), lr=1e-4, weight_decay=1e-5)
scaler = torch.amp.GradScaler('cuda', enabled=torch.cuda.is_available())

SWIN_EPOCHS = 20
for ep in range(1, SWIN_EPOCHS + 1):
    swin.train(); tot = 0.0; nb = 0
    for x, y in tr_ld:
        x, y = x.to(device), y.to(device)
        opt.zero_grad(set_to_none=True)
        with torch.amp.autocast('cuda', enabled=torch.cuda.is_available()):
            loss = crit(swin(x), y)
        scaler.scale(loss).backward(); scaler.step(opt); scaler.update()
        tot += float(loss); nb += 1
    m = evaluate(swin, te_ld, device, n_classes=5, target_label=FIBROID_LABEL,
                 spacing=(1.0,1.0,1.0), per_class=False)
    print(f'ep {ep:2d}/{SWIN_EPOCHS}  loss {tot/max(nb,1):.4f}  '
          f'fibroid DSC {m["dice"]["mean"]:.4f}  hd95 {m.get("hd95",{}).get("mean",float("nan")):.2f}')

swin_metrics = evaluate(swin, te_ld, device, n_classes=5, target_label=FIBROID_LABEL,
                        spacing=(1.0,1.0,1.0), per_class=True)
print('\\nSwinUNETR final:', swin_metrics['dice'])'''))

# ---------------------------------------------------------------- CV
cells.append(md("""## 9 · 5-fold cross-validation

A single 80/20 split gives one number with no error bar. Five folds give a mean
and a standard deviation, which is what makes the result defensible.

Folds are built over **patients**, not slices, for the leakage reason above."""))

cells.append(code('''import numpy as np, json
from fibroid_seg.train import TrainConfig, train_one

N_FOLDS = 5
CV_EPOCHS = 20
ids = np.array(case_ids)
rng = np.random.default_rng(42); rng.shuffle(ids)
folds = np.array_split(ids, N_FOLDS)

cv_dice, cv_records = [], []
for k in range(N_FOLDS):
    va_ids = folds[k].tolist()
    tr_ids = np.concatenate([folds[j] for j in range(N_FOLDS) if j != k]).tolist()
    print(f'\\n--- fold {k+1}/{N_FOLDS}: {len(tr_ids)} train / {len(va_ids)} val patients ---')

    tr = UMDDataset(IMAGE_DIR, LABEL_DIR, case_ids=tr_ids, mode='slice',
                    transform=RandomFlipRotate(p_flip=0.5, seed=42))
    va = UMDDataset(IMAGE_DIR, LABEL_DIR, case_ids=va_ids, mode='slice')

    cfg = TrainConfig(model='unet', dims=2, in_channels=1, n_classes=5,
                      features=(32,64,128,256), epochs=CV_EPOCHS, batch_size=8,
                      lr=1e-3, amp=True, seed=42, eval_spacing=(1.0,1.0),
                      out_dir='runs', run_name=f'cv_fold{k+1}', log_every=5)
    rec = train_one(cfg, tr, va)
    cv_records.append(rec)
    cv_dice.append(rec['final_metrics']['dice']['mean'])

print('\\n' + '='*60)
print('per-fold fibroid DSC:', [round(d,4) for d in cv_dice])
print(f'5-fold DSC = {np.mean(cv_dice):.4f} +/- {np.std(cv_dice):.4f}')
print('='*60)

json.dump({'fold_dice': cv_dice, 'mean': float(np.mean(cv_dice)),
           'std': float(np.std(cv_dice))}, open('runs/cv_summary.json','w'), indent=2)'''))

# ---------------------------------------------------------------- ablation
cells.append(md("""## 10 · Ablation: the dual-channel contribution

This is the project's novel claim — that feeding **sagittal + axial** views
together beats a single orientation. An ablation is how you turn that claim
into evidence: train the identical model with one channel and with two, change
nothing else, and report the difference.

If UMD does not ship a second orientation for each patient, keep the
single-channel result and say plainly in the report that the dual-channel
experiment is pending the axial series — that is a legitimate finding, and it
is far better than a number you cannot back up."""))

cells.append(code('''from fibroid_seg.train import TrainConfig, train_one

AB_EPOCHS = 20
ablation = {}

for ch in (1, 2):
    # in_channels=2 requires a dataset yielding 2-channel inputs (sagittal+axial).
    # Wire that in once the axial series is available; until then this cell
    # documents the experiment and runs the single-channel arm.
    if ch == 2:
        print('dual-channel arm: needs paired axial volumes — skipping for now')
        continue
    cfg = TrainConfig(model='unet', dims=2, in_channels=ch, n_classes=5,
                      features=(32,64,128,256), epochs=AB_EPOCHS, batch_size=8,
                      lr=1e-3, amp=True, seed=42, eval_spacing=(1.0,1.0),
                      out_dir='runs', run_name=f'ablation_ch{ch}', log_every=5)
    rec = train_one(cfg, train_ds, test_ds, class_counts=counts)
    ablation[ch] = rec['final_metrics']['dice']['mean']

print('\\nablation:', {f'in_channels={k}': round(v,4) for k,v in ablation.items()})'''))

# ---------------------------------------------------------------- results
cells.append(md("""## 11 · Results table and qualitative figures

Everything below is generated from the runs above. The JSON that this cell
writes is the file to copy numbers from into the report and the slides."""))

cells.append(code('''import json, numpy as np
from fibroid_seg.train import results_table

print(results_table(records))

summary = {
    'dataset': {'n_patients': len(case_ids), 'n_train_patients': len(train_ids),
                'n_test_patients': len(test_ids),
                'train_slices': len(train_ds), 'test_slices': len(test_ds)},
    'models': {},
    'cross_validation': {'n_folds': N_FOLDS, 'fold_dice': cv_dice,
                         'mean': float(np.mean(cv_dice)), 'std': float(np.std(cv_dice))},
    'ablation': {f'in_channels_{k}': v for k, v in ablation.items()},
}
for r in records:
    m = r['final_metrics']
    summary['models'][r['config']['model']] = {
        'params': r['n_params'],
        'fibroid_dsc': m['dice']['mean'], 'fibroid_dsc_std': m['dice']['std'],
        'precision': m['precision']['mean'], 'recall': m['recall']['mean'],
        'hd95_mm': m.get('hd95', {}).get('mean'),
        'per_class_dice': m.get('per_class_dice'),
        'best_epoch': r['best_epoch'], 'epochs': r['config']['epochs'],
    }
try:
    summary['models']['swinunetr'] = {
        'fibroid_dsc': swin_metrics['dice']['mean'],
        'fibroid_dsc_std': swin_metrics['dice']['std'],
        'precision': swin_metrics['precision']['mean'],
        'recall': swin_metrics['recall']['mean'],
        'hd95_mm': swin_metrics.get('hd95', {}).get('mean'),
    }
except NameError:
    pass

json.dump(summary, open('runs/REPORT_NUMBERS.json','w'), indent=2, default=str)
print('\\n>> runs/REPORT_NUMBERS.json  <-- take the report numbers from here')
print(json.dumps(summary['models'], indent=2, default=str)[:1500])'''))

cells.append(code('''import matplotlib.pyplot as plt

fig, axes = plt.subplots(1, 2, figsize=(14, 5))
for r in records:
    h = r['history']
    axes[0].plot([e['epoch'] for e in h], [e['train_loss'] for e in h],
                 label=r['config']['model'])
    axes[1].plot([e['epoch'] for e in h], [e['val_dice'] for e in h],
                 label=r['config']['model'])
axes[0].set_title('Training loss'); axes[0].set_xlabel('epoch'); axes[0].legend(); axes[0].grid(alpha=.3)
axes[1].set_title('Validation Dice (fibroid)'); axes[1].set_xlabel('epoch')
axes[1].axhline(0.90, ls='--', c='r', label='0.90 target')
axes[1].legend(); axes[1].grid(alpha=.3)
plt.tight_layout(); plt.savefig('runs/training_curves.png', dpi=150); plt.show()'''))

cells.append(code('''import torch, numpy as np, matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from fibroid_seg.models import build_model
from fibroid_seg.train import pad_to_multiple

# reload the best U-Net and show predictions next to the expert annotation
model = build_model('unet', in_channels=1, n_classes=5, dims=2,
                    features=(32,64,128,256)).to(device)
model.load_state_dict(torch.load('runs/unet_2d_umd.pt', map_location=device))
model.eval()

cmap = ListedColormap(['#000000','#4488ff','#44bbaa','#ee4444','#ffaa22'])
picks = [i for i in range(len(test_ds)) if (test_ds[i][1] == FIBROID_LABEL).sum() > 120][:4]

fig, axes = plt.subplots(3, len(picks), figsize=(4*len(picks), 11))
for col, i in enumerate(picks):
    x, y = test_ds[i]
    with torch.no_grad():
        xp, crop = pad_to_multiple(x.unsqueeze(0).to(device), 16)
        pr = model(xp)[(slice(None), slice(None), *crop)].argmax(1)[0].cpu().numpy()
    from fibroid_seg.metrics import dice
    d = dice(pr, y.numpy(), label=FIBROID_LABEL)

    axes[0, col].imshow(x[0], cmap='gray'); axes[0, col].set_title('MRI'); axes[0, col].axis('off')
    axes[1, col].imshow(x[0], cmap='gray')
    axes[1, col].imshow(np.ma.masked_where(y==0, y), cmap=cmap, vmin=0, vmax=4, alpha=.55)
    axes[1, col].set_title('expert'); axes[1, col].axis('off')
    axes[2, col].imshow(x[0], cmap='gray')
    axes[2, col].imshow(np.ma.masked_where(pr==0, pr), cmap=cmap, vmin=0, vmax=4, alpha=.55)
    axes[2, col].set_title(f'predicted (DSC {d:.3f})'); axes[2, col].axis('off')
plt.suptitle('Prediction vs expert annotation — red = fibroid', fontsize=14)
plt.tight_layout(); plt.savefig('runs/qualitative_results.png', dpi=150); plt.show()'''))

cells.append(code('''# copy everything back to Drive so it survives the runtime being recycled
import shutil, os
dest = '/content/drive/MyDrive/Fibroid_Project/runs'
os.makedirs(dest, exist_ok=True)
for f in os.listdir('runs'):
    shutil.copy(os.path.join('runs', f), dest)
print('saved to', dest)
print(sorted(os.listdir(dest)))'''))

cells.append(md("""## 12 · What goes in the presentation

Take these straight from `runs/REPORT_NUMBERS.json`:

- **Dataset**: patient counts, slice counts, and the measured fibroid voxel
  fraction (the class-imbalance figure from section 4).
- **Results table**: DSC ± std, precision, recall, HD95 for each of the three
  models, with parameter counts.
- **Cross-validation**: the 5-fold mean ± std — this is your headline number.
- **Ablation**: whatever the dual-channel experiment actually showed, including
  "not yet run, pending the axial series" if that is the truth.
- **Figures**: `training_curves.png` and `qualitative_results.png`.

If a model underperforms, report it. A comparison where one architecture loses
is a real result; three architectures that all happen to hit 0.87 looks
invented, because it usually is."""))

# ---------------------------------------------------------------- write
nb = {
    "cells": cells,
    "metadata": {
        "accelerator": "GPU",
        "colab": {"provenance": [], "gpuType": "T4", "toc_visible": True},
        "kernelspec": {"display_name": "Python 3", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 0,
}

OUT.write_text(json.dumps(nb, indent=1))
n_code = sum(1 for c in cells if c["cell_type"] == "code")
print(f"wrote {OUT}  ({len(cells)} cells: {n_code} code, {len(cells)-n_code} markdown)")
