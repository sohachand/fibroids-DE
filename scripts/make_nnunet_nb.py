"""Build the Kaggle nnU-Net notebook for UMD."""
import json, pathlib

def _src(text):
    lines = text.split("\n")
    return [l + "\n" for l in lines[:-1]] + [lines[-1]]

def md(t):   return {"cell_type": "markdown", "metadata": {}, "source": _src(t)}
def code(t): return {"cell_type": "code", "execution_count": None, "metadata": {},
                     "outputs": [], "source": _src(t)}

c = []

c.append(md(r"""# nnU-Net on UMD — fibroid segmentation

**Design Experience, Semester 5** · Soha Chand (I007) · Lavanyansh Kain (I029) · Swarangi Tillu (I062)

Target: beat our current best of **0.387** fibroid Dice. Zhang et al. report
**0.70 ± 0.27** with nnU-Netv2 on this same dataset, so that is the realistic ceiling.

---

## Before you start — Kaggle settings

1. **Settings → Accelerator → GPU P100** (or T4 ×2)
2. **Settings → Internet → ON** (needed to pip install nnunetv2)
3. **Settings → Persistence → Files and Variables**

## What you must upload as Kaggle Datasets

| Upload | What it is |
|---|---|
| `umd-raw` | The UMD dataset — folders `images/` and `labels/` with the `.nii.gz` files |
| `fibroid-metrics` | Your `per_patient_test_metrics.xlsx` — this is how we recover the original 54 test patients |

The second one matters: it lets us test on **exactly the same 54 patients** as before,
so the new number is directly comparable to 0.387. Without it we would be using a
different split and the comparison would be meaningless.

## Time budget

| Step | Time |
|---|---|
| Install nnU-Net | 3–5 min |
| Convert dataset | 5–10 min |
| Preprocess (266 cases) | 20–40 min |
| **Train fold 0, 100 epochs** | **2.5–4 h** |
| Train fold 0, 250 epochs | 6–9 h |
| Predict 54 test cases | 10–20 min |
| Evaluate | 1 min |

**Session 1 at 100 epochs fits in roughly 4–5 hours** — comfortably inside Kaggle's
per-session limit, and you get a real number the same day. Extend to 250 epochs in a
second session if the 100-epoch result looks promising.

Kaggle gives a weekly GPU quota (historically around 30 hours, check your own quota page)
and caps each session at around 12 hours, so plan for 2 sessions rather than one long run."""))

# ── 1 setup
c.append(md("## 1 · Check the GPU and install nnU-Net"))
c.append(code("""!nvidia-smi --query-gpu=name,memory.total --format=csv
import torch
print('torch', torch.__version__, '| CUDA', torch.cuda.is_available())"""))

c.append(code("""!pip install -q nnunetv2 nibabel SimpleITK openpyxl
print('installed')"""))

c.append(md(r"""## 2 · Set up the nnU-Net folders

nnU-Net reads three environment variables. We put everything under `/kaggle/working`
so it survives as notebook output and can be re-attached as an input dataset for the
next session."""))

c.append(code("""import os
from pathlib import Path

BASE = Path('/kaggle/working/nnunet')
RAW  = BASE / 'nnUNet_raw'
PRE  = BASE / 'nnUNet_preprocessed'
RES  = BASE / 'nnUNet_results'
for p in (RAW, PRE, RES):
    p.mkdir(parents=True, exist_ok=True)

os.environ['nnUNet_raw']          = str(RAW)
os.environ['nnUNet_preprocessed'] = str(PRE)
os.environ['nnUNet_results']      = str(RES)

# if you are resuming from a previous session, point these at the attached output
RESUME_FROM = None     # e.g. Path('/kaggle/input/nnunet-session1/nnunet')
if RESUME_FROM is not None:
    import shutil
    for name in ('nnUNet_preprocessed', 'nnUNet_results'):
        src = RESUME_FROM / name
        if src.exists():
            shutil.copytree(src, BASE / name, dirs_exist_ok=True)
            print(f'restored {name}')

print('nnUNet_raw          =', os.environ['nnUNet_raw'])
print('nnUNet_preprocessed =', os.environ['nnUNet_preprocessed'])
print('nnUNet_results      =', os.environ['nnUNet_results'])"""))

# ── 3 find data
c.append(md(r"""## 3 · Find the uploaded data

Prints what is attached so you can confirm the paths before converting anything."""))

c.append(code("""INPUT = Path('/kaggle/input')
print('Attached datasets:')
for d in sorted(INPUT.iterdir()):
    print(f'  {d.name}')

# find the image and label folders wherever they ended up
img_dir = lab_dir = None
for root, dirs, files in os.walk(INPUT):
    nii = [f for f in files if f.endswith(('.nii', '.nii.gz'))]
    if not nii:
        continue
    name = Path(root).name.lower()
    if lab_dir is None and any(k in name for k in ('label', 'seg', 'mask', 'annotation')):
        lab_dir = Path(root)
    elif img_dir is None and any(k in name for k in ('image', 'img', 't2', 'raw')):
        img_dir = Path(root)
    print(f'  {len(nii):4d} NIfTI in {root}')

print(f'\\nimages -> {img_dir}')
print(f'labels -> {lab_dir}')
assert img_dir and lab_dir, 'Set img_dir and lab_dir manually from the list above'

# find the metrics file that holds the original 54 test IDs
xl = list(INPUT.rglob('per_patient_test_metrics.xlsx'))
assert xl, 'Upload per_patient_test_metrics.xlsx - needed to reproduce the split'
METRICS = xl[0]
print(f'metrics -> {METRICS}')"""))

# ── 4 convert
c.append(md(r"""## 4 · Convert UMD into nnU-Net format

nnU-Net expects a specific layout:

```
Dataset001_UMD/
    imagesTr/  CASE_0000.nii.gz      <- _0000 means "channel 0"
    labelsTr/  CASE.nii.gz
    imagesTs/  CASE_0000.nii.gz
    dataset.json
```

The important part is the split. The **54 patients from your original test set** go into
`imagesTs` and are never trained on. Everything else goes into `imagesTr`, and nnU-Net
runs its own 5-fold cross-validation inside that. So the final test number is measured on
exactly the same patients as your 0.387."""))

c.append(code("""import pandas as pd, shutil, nibabel as nib, numpy as np

DS = RAW / 'Dataset001_UMD'
for sub in ('imagesTr', 'labelsTr', 'imagesTs', 'labelsTs'):
    (DS / sub).mkdir(parents=True, exist_ok=True)

# the original 54 held-out patients
test_ids = sorted(pd.read_excel(METRICS).patient_id.unique().tolist())
print(f'{len(test_ids)} test patients recovered from your previous run')
print(f'   e.g. {test_ids[:3]}')

def case_id(p):
    s = p.name.replace('.nii.gz', '').replace('.nii', '')
    for suf in ('_t2', '_seg', '_label', '_mask', '_gt', '_image', '_img'):
        if s.endswith(suf):
            return s[:-len(suf)]
    return s

images = {case_id(p): p for p in img_dir.iterdir()
          if p.name.endswith(('.nii', '.nii.gz'))}
labels = {case_id(p): p for p in lab_dir.iterdir()
          if p.name.endswith(('.nii', '.nii.gz'))}
paired = sorted(set(images) & set(labels))

print(f'\\nimages: {len(images)} | labels: {len(labels)} | paired: {len(paired)}')
print(f'unpaired images (excluded): {len(set(images) - set(labels))}')

n_tr = n_ts = 0
for cid in paired:
    is_test = cid in test_ids
    dst_img = DS / ('imagesTs' if is_test else 'imagesTr') / f'{cid}_0000.nii.gz'
    dst_lab = DS / ('labelsTs' if is_test else 'labelsTr') / f'{cid}.nii.gz'
    shutil.copy(images[cid], dst_img)
    shutil.copy(labels[cid], dst_lab)
    n_ts += is_test
    n_tr += not is_test

print(f'\\nimagesTr: {n_tr}   imagesTs: {n_ts}')
missing = sorted(set(test_ids) - set(paired))
if missing:
    print(f'WARNING: {len(missing)} test IDs not found in the dataset: {missing[:5]}')"""))

c.append(code("""# check the label values before telling nnU-Net what they are
vals = set()
for p in sorted((DS / 'labelsTr').iterdir())[:20]:
    vals |= set(np.unique(np.asarray(nib.load(str(p)).dataobj)).astype(int).tolist())
print('label values found:', sorted(vals))

dataset_json = {
    "channel_names": {"0": "T2"},
    "labels": {
        "background":      0,
        "uterine_wall":    1,
        "uterine_cavity":  2,
        "fibroid":         3,
        "nabothian_cyst":  4,
    },
    "numTraining": n_tr,
    "file_ending": ".nii.gz",
    "overwrite_image_reader_writer": "SimpleITKIO",
}
# drop any class that is not actually present
dataset_json['labels'] = {k: v for k, v in dataset_json['labels'].items() if v in vals}

import json as _json
(DS / 'dataset.json').write_text(_json.dumps(dataset_json, indent=2))
print(_json.dumps(dataset_json, indent=2))"""))

# ── 5 preprocess
c.append(md(r"""## 5 · Plan and preprocess  *(20–40 min)*

This is where nnU-Net earns its reputation. It measures your data — voxel spacing, shapes,
intensity distribution — and derives its own patch size, batch size, normalisation and
network depth from it.

Watch the printed plan. Given this dataset's 13:1 anisotropy it should pick an
**anisotropic patch**, something like 40 × 224 × 224 rather than a cube. That is the same
reasoning we applied by hand with our 2.5D model and anisotropic strides — nnU-Net
arrives at it automatically."""))

c.append(code("""!nnUNetv2_plan_and_preprocess -d 1 --verify_dataset_integrity -c 3d_fullres"""))

c.append(code("""plan = _json.loads((PRE / 'Dataset001_UMD' / 'nnUNetPlans.json').read_text())
cfg = plan['configurations']['3d_fullres']
print('patch size     :', cfg['patch_size'])
print('batch size     :', cfg['batch_size'])
print('spacing        :', [round(s, 3) for s in cfg['spacing']])
print('normalisation  :', cfg['normalization_schemes'])
print('n stages       :', cfg['architecture']['arch_kwargs']['n_stages'])
print('strides        :', cfg['architecture']['arch_kwargs']['strides'])"""))

# ── 6 train
c.append(md(r"""## 6 · Train  *(2.5–4 h at 100 epochs)*

nnU-Net's default is **1000 epochs**, which would take 25–40 hours on a Kaggle GPU — far
beyond one session. We use a shortened trainer instead.

- `nnUNetTrainer_100epochs` → about 2.5–4 h, gives a usable result in one session
- `nnUNetTrainer_250epochs` → about 6–9 h, closer to full performance

Start with 100. If it clearly beats 0.387, re-run at 250 in a second session.

**`--npz` saves the softmax outputs**, which you need later if you want to ensemble folds.

If the session dies partway, re-run this cell with `--c` appended to continue from the
last checkpoint."""))

c.append(code("""TRAINER = 'nnUNetTrainer_100epochs'   # or nnUNetTrainer_250epochs
FOLD    = 0

!nnUNetv2_train 1 3d_fullres {FOLD} -tr {TRAINER} --npz"""))

c.append(code("""# training curve
import matplotlib.pyplot as plt
log = sorted((RES / 'Dataset001_UMD').rglob('progress.png'))
if log:
    from IPython.display import Image, display
    display(Image(str(log[-1])))
else:
    print('no progress.png yet')"""))

# ── 7 predict
c.append(md(r"""## 7 · Predict on the 54 held-out patients  *(10–20 min)*

These are the same 54 patients that produced your 0.387, and the model has never seen
them."""))

c.append(code("""PRED = Path('/kaggle/working/predictions')
PRED.mkdir(exist_ok=True)

!nnUNetv2_predict -i {DS}/imagesTs -o {PRED} -d 1 -c 3d_fullres -f {FOLD} \\
    -tr {TRAINER} --save_probabilities

print(f'\\n{len(list(PRED.glob("*.nii.gz")))} predictions written')"""))

# ── 8 evaluate
c.append(md(r"""## 8 · Score it the same way as before

This computes **fibroid-only Dice, per patient, in each scan's original voxel grid** —
identical to how 0.387 was produced. Anything else would not be a fair comparison."""))

c.append(code("""from scipy.ndimage import distance_transform_edt

FIBROID = 3

def dice(a, b):
    s = a.sum() + b.sum()
    return 1.0 if s == 0 else 2.0 * (a & b).sum() / s

def hd95(pred, gt, spacing):
    if not pred.any() or not gt.any():
        return float('nan')
    def surf_dist(x, y):
        d = distance_transform_edt(~y, sampling=spacing)
        border = x & ~_erode(x)
        return d[border]
    def _erode(m):
        from scipy.ndimage import binary_erosion
        return binary_erosion(m)
    d1 = surf_dist(pred, gt)
    d2 = surf_dist(gt, pred)
    both = np.concatenate([d1, d2])
    return float(np.percentile(both, 95)) if both.size else float('nan')

rows = []
for pp in sorted(PRED.glob('*.nii.gz')):
    cid = pp.name.replace('.nii.gz', '')
    gp = DS / 'labelsTs' / f'{cid}.nii.gz'
    if not gp.exists():
        continue
    pn, gn = nib.load(str(pp)), nib.load(str(gp))
    p = np.asarray(pn.dataobj) == FIBROID
    g = np.asarray(gn.dataobj) == FIBROID
    sp = gn.header.get_zooms()[:3]
    tp = (p & g).sum()
    rows.append(dict(
        patient_id = cid,
        dice       = dice(p, g),
        precision  = tp / p.sum() if p.sum() else 0.0,
        recall     = tp / g.sum() if g.sum() else 0.0,
        hd95       = hd95(p, g, sp),
    ))

R = pd.DataFrame(rows)
R.to_csv('/kaggle/working/nnunet_per_patient.csv', index=False)

print('=' * 60)
print(f'nnU-Net ({TRAINER}, fold {FOLD}) on {len(R)} held-out patients')
print('=' * 60)
print(f'Dice   mean   : {R.dice.mean():.4f}')
print(f'Dice   std    : {R.dice.std():.4f}')
print(f'Dice   median : {R.dice.median():.4f}')
print(f'HD95   mean   : {R.hd95.mean():.1f} mm')
print(f'Precision     : {R.precision.mean():.4f}')
print(f'Recall        : {R.recall.mean():.4f}')
print()
print(f'Patients below 0.1 : {(R.dice < 0.1).sum()} of {len(R)}')
print(f'Patients above 0.5 : {(R.dice > 0.5).sum()} of {len(R)}')
print()
print('--- comparison ---')
print(f'  our 2.5D U-Net    : 0.3870')
print(f'  nnU-Net here      : {R.dice.mean():.4f}')
print(f'  Zhang et al. 2025 : 0.70 +- 0.27')
d = R.dice.mean() - 0.387
print(f'\\nchange vs our best: {d:+.4f}')"""))

c.append(code("""# is the improvement statistically real? paired test on the same patients
from scipy.stats import wilcoxon

old = pd.read_excel(METRICS)
old = old[old.Model == '2.5D U-Net'].set_index('patient_id')['dice']
j = R.set_index('patient_id')['dice'].to_frame('nnunet').join(old.to_frame('ours'),
                                                              how='inner')
print(f'paired on {len(j)} patients')
if len(j) > 5:
    st = wilcoxon(j.nnunet, j.ours)
    print(f'nnU-Net mean {j.nnunet.mean():.4f} vs ours {j.ours.mean():.4f}')
    print(f'Wilcoxon p = {st.pvalue:.6f}')
    print('REAL improvement' if st.pvalue < 0.05 and j.nnunet.mean() > j.ours.mean()
          else 'not a significant improvement')
    better = (j.nnunet > j.ours).sum()
    print(f'nnU-Net better on {better} of {len(j)} patients')"""))

c.append(md(r"""## 9 · Before you close the session

**Save Version → Save & Run All.** The contents of `/kaggle/working` become the notebook's
output, which you can attach as an input dataset next session to continue training.

To continue in session 2:
1. Attach this notebook's output as an input dataset
2. Set `RESUME_FROM = Path('/kaggle/input/<that output>/nnunet')` in cell 2
3. Either re-run training with `-tr nnUNetTrainer_250epochs`, or train another fold
   (`FOLD = 1`) and ensemble

**If you train more folds**, ensemble them with:

```
!nnUNetv2_find_best_configuration 1 -c 3d_fullres -f 0 1 2 3 4
```

**What to report.** Whatever number comes out, report it alongside the training budget —
"nnU-Net, 100 epochs, single fold" is not the same as Zhang's full 1000-epoch 5-fold
result, and the gap between your number and 0.70 is partly schedule rather than method.
Say which, the same way the report already handles the SwinUNETR result."""))

nb = {"cells": c,
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python",
                                  "name": "python3"},
                   "language_info": {"name": "python", "version": "3.11"},
                   "accelerator": "GPU"},
      "nbformat": 4, "nbformat_minor": 5}

out = pathlib.Path("/home/claude/fib/kaggle_nnunet_umd.ipynb")
out.write_text(json.dumps(nb, indent=1))
print("saved", out)
print("cells:", len(c), "| code:", sum(1 for x in c if x["cell_type"] == "code"))
