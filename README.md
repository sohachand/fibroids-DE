# AI-Assisted Fibroid Mapping on MRI

Design Experience, Semester 5 · MPSTME, SVKM's NMIMS Mumbai
Soha Chand (I007) · Lavanyansh Kain (I029) · Swarangi Tillu (I062) · Mentor: Prof. Prateeksha Shanoj

Segmentation of uterine fibroids on T2 MRI using the public **UMD** dataset
(266 patients with image + label pairs; split by patient 172 / 40 / 54).

## Results on the 54 held-out test patients

| Model | Fibroid Dice (mean) |
|---|---|
| **nnU-Net 3d_fullres** (reference benchmark, 100 epochs, 1 fold) | **0.641** (median 0.767, SD 0.304) |
| 2.5D U-Net | 0.387 |
| 2D Attention U-Net | 0.383 |
| 3D U-Net | 0.361 |
| 2D U-Net | 0.339 |
| 3D SwinUNETR | 0.148 |

- nnU-Net **macro** Dice (wall, cavity, fibroid, cyst) is 0.725. Macro Dice is not a fibroid-only number.
- nnU-Net vs 2.5D U-Net: paired Wilcoxon p = 1.2e-8 (higher on 47 of 54 patients).
- Published nnU-Net result on UMD (Zhang 2025): 0.70 ± 0.27.
- Our five controlled models use one split, one seed (42), and 30 epochs. The nnU-Net run is one fold and 100 epochs.

## Layout

| Folder | What is in it |
|---|---|
| `notebooks/` | `fibroid_five_models.ipynb` (the five-model pipeline), `kaggle_nnunet_umd.ipynb` (clean nnU-Net notebook), `kaggle_nnunet_umd_executed_with_outputs.ipynb` (the finished Kaggle run, T4 x2), `fibroid_lesion_count.ipynb` (lesion counting; never run on the real data) |
| `scripts/` | Generators and helpers for the notebooks (`make_nnunet_nb.py`, `make_notebook.py`, `run_verification.py`, ...) |
| `results/` | Per-patient metrics for all six models, `results_nnunet.json`, and figures |
| `docs/` | Report (docx/pdf), presentation (pptx/pdf), speaker notes, plain-English results guide |
| `docs/build_scripts_may_be_outdated/` | Scripts that generate the report and deck. These copies predate the final nnU-Net edits; the docx/pdf/pptx in `docs/` are the final versions. |

## Reproducing the nnU-Net run

Open `notebooks/kaggle_nnunet_umd.ipynb` on Kaggle with a GPU (T4 x2), attach
`results/per_patient_test_metrics_five_models.xlsx` as a dataset so the same 54 test patients are used,
and run all cells (about 6.4 h). The notebook downloads UMD from figshare itself.

## Data

The UMD dataset is public and is not stored here. Do not commit NIfTI files.
