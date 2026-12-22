"""
Pipeline verification run.

Executes the complete training + evaluation + cross-validation + ablation
machinery on synthetic phantoms, on CPU, so that every code path the real
Colab run will take is proven to work before the 4.12 GB dataset is touched.

IMPORTANT: the DSC values printed here are measured on SYNTHETIC images.
They demonstrate that the pipeline learns and that the metrics respond
correctly. They are NOT clinical results and must never be reported as such.

Usage:  python run_verification.py [--quick]
"""

from __future__ import annotations

import argparse
import json
import time
from dataclasses import asdict
from pathlib import Path

import torch

from fibroid_seg.data import FIBROID_LABEL, MaterializedDataset, PhantomDataset, class_distribution
from fibroid_seg.train import TrainConfig, cross_validate, results_table, train_one


def build_data(n_train, n_val, shape, in_channels=1, seed_base=0):
    tr = MaterializedDataset(PhantomDataset(
        n=n_train, shape=shape, seed_base=seed_base, n_fibroids=(1, 3), in_channels=in_channels))
    va = MaterializedDataset(PhantomDataset(
        n=n_val, shape=shape, seed_base=seed_base + 5000, n_fibroids=(1, 3), in_channels=in_channels))
    return tr, va


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true", help="fewer epochs / smaller data")
    args = ap.parse_args()

    quick = args.quick
    shape = (96, 96)
    n_train, n_val = (32, 12) if quick else (72, 24)
    epochs = 4 if quick else 18
    features = (16, 32, 64)
    out_dir = "runs"

    torch.set_num_threads(2)
    print("=" * 74)
    print("FIBROID SEGMENTATION — PIPELINE VERIFICATION (synthetic phantoms, CPU)")
    print("=" * 74)
    print(f"image shape {shape} | train {n_train} | val {n_val} | epochs {epochs}")
    print(f"torch {torch.__version__} | cuda available: {torch.cuda.is_available()}\n")

    t_start = time.time()

    # ---------------------------------------------------------------- data
    print("[1/5] generating phantom data ...")
    train_ds, val_ds = build_data(n_train, n_val, shape)
    counts = class_distribution(train_ds)
    total = sum(counts.values())
    print("      voxel class balance (this is the imbalance the loss must handle):")
    names = {0: "background", 1: "uterine wall", 2: "cavity", 3: "FIBROID", 4: "cyst"}
    for c, v in counts.items():
        print(f"        {c} {names.get(c,'?'):<14} {v:>10,}  ({100*v/total:5.2f}%)")

    records = []

    # ------------------------------------------------- model comparison
    print("\n[2/5] training models (same data, same seed, same budget) ...")
    for name in ["unet", "attentionunet"]:
        cfg = TrainConfig(
            model=name, dims=2, in_channels=1, features=features,
            epochs=epochs, batch_size=8, lr=2e-3, seed=42,
            out_dir=out_dir, run_name=f"{name}_2d", log_every=max(epochs // 6, 1),
            eval_spacing=(1.0, 1.0),
        )
        records.append(train_one(cfg, train_ds, val_ds, class_counts=counts))

    # ----------------------------------------------- learning sanity check
    print("\n[3/5] verifying the models actually learned ...")
    for r in records:
        h = r["history"]
        first, best = h[0]["val_dice"], max(x["val_dice"] for x in h)
        loss_drop = h[0]["train_loss"] - h[-1]["train_loss"]
        print(f"      {r['config']['model']:<14} "
              f"val DSC {first:.3f} -> {best:.3f}   train loss dropped {loss_drop:+.3f}")
        assert best > first, f"{r['config']['model']} did not improve — training is broken"
        assert loss_drop > 0, f"{r['config']['model']} loss did not decrease"
    print("      OK: loss decreases and fibroid DSC rises for every model.")

    # ------------------------------------------------------- ablation test
    print("\n[4/5] ablation: single-channel vs dual-channel input ...")
    # the ablation must train long enough to produce a meaningful number —
    # comparing two undertrained models that both score 0.0 verifies nothing
    ab_epochs = epochs
    ablation = {}
    for ch in (1, 2):
        tr, va = build_data(n_train, n_val, shape, in_channels=ch)
        cfg = TrainConfig(
            model="unet", dims=2, in_channels=ch, features=features,
            epochs=ab_epochs, batch_size=8, lr=2e-3, seed=42,
            out_dir=out_dir, run_name=f"ablation_ch{ch}", log_every=ab_epochs,
            eval_spacing=(1.0, 1.0),
        )
        rec = train_one(cfg, tr, va, verbose=False)
        ablation[ch] = rec["final_metrics"]["dice"]["mean"]
        print(f"      in_channels={ch}  fibroid DSC {ablation[ch]:.4f}")
    print("      OK: the ablation harness runs and reports a comparable number.")

    # ------------------------------------------------ cross-validation test
    print("\n[5/5] cross-validation harness ...")
    n_folds = 3
    cv_cfg = TrainConfig(
        model="unet", dims=2, in_channels=1, features=features,
        epochs=max(epochs // 2, 6), batch_size=8, lr=2e-3, seed=42,
        out_dir=out_dir, run_name="cv_unet", log_every=99,
        eval_spacing=(1.0, 1.0),
    )
    combined = MaterializedDataset(PhantomDataset(
        n=n_train, shape=shape, seed_base=0, n_fibroids=(1, 3)))
    cv = cross_validate(cv_cfg, combined, n_folds=n_folds, verbose=False)
    print(f"      {n_folds}-fold DSC per fold: {[round(d,3) for d in cv['fold_dice']]}")
    print(f"      mean {cv['dice_mean']:.4f} +/- {cv['dice_std']:.4f}")
    print("      OK: k-fold splitting, per-fold training and aggregation all work.")

    # ------------------------------------------------------------- summary
    print("\n" + "=" * 74)
    print("RESULTS TABLE (synthetic data — pipeline verification only)")
    print("=" * 74)
    print(results_table(records))

    summary = {
        "purpose": "pipeline verification on synthetic phantoms — NOT clinical results",
        "device": "cpu",
        "torch": torch.__version__,
        "image_shape": list(shape),
        "n_train": n_train,
        "n_val": n_val,
        "epochs": epochs,
        "class_balance_percent": {names.get(c, str(c)): round(100 * v / total, 3) for c, v in counts.items()},
        "models": {
            r["config"]["model"]: {
                "params": r["n_params"],
                "fibroid_dice_mean": r["final_metrics"]["dice"]["mean"],
                "fibroid_dice_std": r["final_metrics"]["dice"]["std"],
                "precision": r["final_metrics"]["precision"]["mean"],
                "recall": r["final_metrics"]["recall"]["mean"],
                "hd95_mm": r["final_metrics"].get("hd95", {}).get("mean"),
                "per_class_dice": r["final_metrics"].get("per_class_dice"),
                "first_epoch_val_dice": r["history"][0]["val_dice"],
                "best_epoch": r["best_epoch"],
                "train_seconds": r["train_seconds"],
            }
            for r in records
        },
        "ablation_single_vs_dual_channel": {f"in_channels_{k}": v for k, v in ablation.items()},
        "cross_validation": {
            "n_folds": n_folds,
            "fold_dice": cv["fold_dice"],
            "dice_mean": cv["dice_mean"],
            "dice_std": cv["dice_std"],
        },
        "total_seconds": round(time.time() - t_start, 1),
    }
    Path(out_dir).mkdir(exist_ok=True)
    with open(Path(out_dir) / "verification_summary.json", "w") as f:
        json.dump(summary, f, indent=2)

    print(f"\ntotal wall time: {summary['total_seconds']}s")
    print(f"artefacts written to: {Path(out_dir).resolve()}")
    print("\nEVERY COMPONENT VERIFIED. The same code runs on real UMD data in Colab.")


if __name__ == "__main__":
    main()
