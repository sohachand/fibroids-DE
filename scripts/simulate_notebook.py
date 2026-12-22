"""
Execute the generated Colab notebook's code cells in this container, against a
synthetic UMD-shaped dataset, to prove the cells actually run in order.

Syntax checks only prove each cell parses. This catches the failures that
matter: a variable defined in one cell and misspelled in another, a stale
reference left behind by an edit, a shape that only breaks at runtime.

Cells needing Colab specifically (pip install, Drive mount, the Drive path
discovery) are replaced with local equivalents. Epoch counts are forced to 1
so the whole notebook runs in a couple of minutes on CPU.
"""

from __future__ import annotations

import json
import re
import sys
import traceback
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import nibabel as nib
import numpy as np

from fibroid_seg.data import make_phantom

NB = Path("Fibroid_Segmentation_UMD_Colab.ipynb")
WORK = Path("/tmp/nb_sim")


def build_fake_umd(root: Path, n_cases=8, depth=10, hw=(72, 64)):
    img_dir, lab_dir = root / "images", root / "labels"
    img_dir.mkdir(parents=True, exist_ok=True)
    lab_dir.mkdir(parents=True, exist_ok=True)
    ids = []
    for c in range(n_cases):
        vol = np.zeros((*hw, depth), dtype=np.float32)
        lab = np.zeros((*hw, depth), dtype=np.uint8)
        for z in range(1, depth):
            im, lb = make_phantom(hw, seed=c * 97 + z, n_fibroids=(1, 2))
            vol[:, :, z] = im
            lab[:, :, z] = lb
        aff = np.diag([0.6, 0.6, 5.0, 1.0])
        cid = f"case_{c:03d}"
        nib.save(nib.Nifti1Image(vol, aff), str(img_dir / f"{cid}.nii.gz"))
        nib.save(nib.Nifti1Image(lab, aff), str(lab_dir / f"{cid}.nii.gz"))
        ids.append(cid)
    return img_dir, lab_dir, ids


# --------------------------------------------------------------- shrink
SUBS = [
    (r"EPOCHS\s*=\s*30", "EPOCHS = 1"),
    (r"N_FOLDS,\s*CV_EPOCHS\s*=\s*5,\s*15", "N_FOLDS, CV_EPOCHS = 2, 1"),
    (r"epochs=5,", "epochs=1,"),
    (r"TARGET_HW\s*=\s*\(256,\s*256\)", "TARGET_HW = (64, 64)"),
    (r"CACHE_DIR\s*=\s*'/content/umd_cache'", f"CACHE_DIR = '{WORK}/cache'"),
    (r"batch_size=16", "batch_size=4"),
    (r"batch_size=8", "batch_size=4"),
    (r"num_workers=2", "num_workers=0"),
    (r"amp=True", "amp=False"),                 # no CUDA here
    (r"features=\(32, 64, 128, 256\)", "features=(8, 16)"),
    (r"features=\(32,64,128,256\)", "features=(8, 16)"),
    (r"features=\(16, 32, 64\)", "features=(8, 16)"),
    (r"n_probe = min\(len\(full\), 2000\)", "n_probe = min(len(full), 50)"),
    (r"max_items=400", "max_items=50"),
]

SKIP_IF_CONTAINS = [
    "pip\", \"install\"",     # environment setup
    "drive.mount",            # Colab Drive
    "ROOT = Path('/content",  # Drive path discovery
    "shutil.copy(os.path.join('runs'",  # copy results back to Drive
]


def should_skip(src: str) -> bool:
    if src.lstrip().startswith(("%", "!")):
        return True
    return any(tok in src for tok in SKIP_IF_CONTAINS)


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    img_dir, lab_dir, ids = build_fake_umd(WORK / "umd")
    print(f"fake UMD: {len(ids)} cases at {img_dir}\n")

    nb = json.loads(NB.read_text())
    code_cells = [(i, "".join(c["source"]))
                  for i, c in enumerate(nb["cells"]) if c["cell_type"] == "code"]

    # namespace seeded with what the skipped Colab-only cells would have defined
    ns: dict = {
        "__name__": "__main__",
        "IMAGE_DIR": img_dir,
        "LABEL_DIR": lab_dir,
        "case_ids": ids,
        "FIBROID_LABEL": 3,
        "ROOT": WORK / "umd",
    }
    exec("import collections, numpy as np, nibabel as nib\nfrom pathlib import Path", ns)

    ran = skipped = 0
    for idx, src in code_cells:
        if should_skip(src):
            skipped += 1
            continue
        for pat, rep in SUBS:
            src = re.sub(pat, rep, src)
        try:
            exec(compile(src, f"<cell {idx}>", "exec"), ns)
            ran += 1
        except Exception:
            print(f"\n{'='*70}\nFAILED at notebook cell {idx}\n{'='*70}")
            print(src[:900])
            print("-" * 70)
            traceback.print_exc()
            sys.exit(1)

    print(f"\n{'='*70}")
    print(f"ALL CELLS RAN — {ran} executed, {skipped} skipped (Colab-only)")
    print("=" * 70)

    for f in ["runs/quick_check.json", "runs/unet_2d_umd.json",
              "runs/cv_summary.json", "runs/stratified_by_size.json",
              "runs/REPORT_NUMBERS.json"]:
        print(f"  {'OK ' if Path(f).exists() else 'MISSING'} {f}")


if __name__ == "__main__":
    main()
