"""Report figures. Print-oriented: white background, the report's maroon/gold/plum."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mp
import pandas as pd, numpy as np

MAROON = "#8B2238"; GOLD = "#C98A24"; PLUM = "#4A3A52"
GREEN = "#6E8F72"; GREY = "#6E6560"; INK = "#1F1A1A"; LINE = "#DCD6CE"
plt.rcParams.update({"font.family": "serif", "font.size": 9,
                     "axes.edgecolor": LINE, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": GREY, "ytick.color": GREY})
OUT = "/home/claude/fib/figs/"
import os; os.makedirs(OUT, exist_ok=True)

# ── Fig 3.1 pipeline block diagram ──────────────────────────────────
fig, ax = plt.subplots(figsize=(9.2, 3.5))
ax.set_xlim(0, 100); ax.set_ylim(0, 40); ax.axis("off")

def box(x, y, w, h, title, body, fc="white", ec=MAROON, tc=MAROON):
    ax.add_patch(mp.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4",
                 fc=fc, ec=ec, lw=1.1))
    ax.text(x + w/2, y + h - 2.6, title, ha="center", va="top",
            fontsize=9, fontweight="bold", color=tc)
    ax.text(x + w/2, y + h - 6.2, body, ha="center", va="top",
            fontsize=7.4, color=GREY, linespacing=1.45)

def arrow(x1, y, x2):
    ax.annotate("", xy=(x2, y), xytext=(x1, y),
                arrowprops=dict(arrowstyle="-|>", color=GREY, lw=1.0))

box(1, 22, 20, 15, "1. Data preparation",
    "317 T2 files scanned\n266 image–label pairs\nShape / finite-value checks\nPatient-level split 172/40/54")
arrow(21, 29.5, 26)
box(26, 22, 20, 15, "2. Preprocessing",
    "In-plane resample to 1.0 mm\nSlice thickness unchanged\nLabel: nearest-neighbour\nPer-volume z-score (non-zero)")
arrow(46, 29.5, 51)
box(51, 22, 20, 15, "3. Caching",
    "Memory-mapped .npz\nfloat16 image, uint8 label\nSlice index built once\n(105x faster loading)")
arrow(71, 29.5, 76)
box(76, 22, 23, 15, "4. Training",
    "30 epochs, AdamW, cosine\nMixed precision, seed 42\nLoss = 0.5 CE + 0.5 Dice\nBest-val-Dice checkpoint")

# model row
ax.text(50, 18.5, "Five models trained on identical data", ha="center",
        fontsize=8.5, fontweight="bold", color=INK)
models = [("2D U-Net", "1 slice", GREY), ("2D Attention U-Net", "1 slice + gates", GOLD),
          ("2.5D U-Net", "3 slices", MAROON), ("3D U-Net", "128x128x32", PLUM),
          ("3D SwinUNETR", "128x128x32", PLUM)]
for i, (n, sub, c) in enumerate(models):
    x = 1 + i * 19.8
    ax.add_patch(mp.FancyBboxPatch((x, 5.5), 18, 10, boxstyle="round,pad=0.35",
                 fc="white", ec=c, lw=1.1))
    ax.text(x + 9, 12.6, n, ha="center", fontsize=7.8, fontweight="bold", color=c)
    ax.text(x + 9, 9.2, sub, ha="center", fontsize=7, color=GREY)
    ax.annotate("", xy=(x + 9, 15.5), xytext=(x + 9, 20.5),
                arrowprops=dict(arrowstyle="-|>", color=LINE, lw=0.9))
ax.text(50, 2.2, "Evaluation: sliding-window inference, per-patient Dice / HD95 / ASSD / precision / recall "
        "in the original voxel grid; 54 held-out patients opened once",
        ha="center", fontsize=7.4, color=GREY, style="italic")
fig.tight_layout(pad=0.2); fig.savefig(OUT + "fig3_1_pipeline.png", dpi=220,
                                       bbox_inches="tight", facecolor="white"); plt.close(fig)

# ── Fig 3.2 project plan (Gantt) ────────────────────────────────────
tasks = [
    ("Topic finalisation and literature review", 1, 3, GREY),
    ("Dataset acquisition and audit (UMD)", 2, 3, GREY),
    ("Preprocessing and caching pipeline", 4, 3, MAROON),
    ("2D U-Net baseline", 6, 2, MAROON),
    ("2D Attention U-Net", 7, 2, GOLD),
    ("2.5D U-Net", 8, 2, MAROON),
    ("3D U-Net and SwinUNETR", 9, 3, PLUM),
    ("Held-out test evaluation and statistics", 11, 2, PLUM),
    ("Mid-term presentation and review", 12, 1, GREEN),
    ("Report writing and portfolio review", 12, 2, GREEN),
    ("Final evaluation / TEE", 15, 1, GREEN),
]
fig, ax = plt.subplots(figsize=(8.6, 3.6))
for i, (name, start, dur, c) in enumerate(tasks):
    y = len(tasks) - i - 1
    ax.barh(y, dur, left=start, height=0.55, color=c, alpha=0.92)
    ax.text(start + dur + 0.2, y, f"W{start}–{start+dur-1}", va="center",
            fontsize=7, color=GREY)
ax.set_yticks(range(len(tasks)))
ax.set_yticklabels([t[0] for t in reversed(tasks)], fontsize=8)
ax.set_xlim(0.5, 18.5); ax.set_xticks(range(1, 16, 2))
ax.set_xlabel("Semester week", fontsize=8.5)
ax.grid(axis="x", color=LINE, lw=0.6, alpha=0.8); ax.set_axisbelow(True)
for sp in ("top", "right", "left"): ax.spines[sp].set_visible(False)
fig.tight_layout(pad=0.3); fig.savefig(OUT + "fig3_2_plan.png", dpi=220,
                                       bbox_inches="tight", facecolor="white"); plt.close(fig)

# ── Fig 4.3 per-patient winners + all-fail/all-good ─────────────────
A = "/mnt/user-data/attachments/453efc91-e36c-53e9-9a7f-3556439baa79/"
d = pd.read_excel(A + "e370ef51-per_patient_test_metrics.xlsx")
M = ["2D U-Net", "2D Attention U-Net", "2.5D U-Net", "3D U-Net", "3D SwinUNETR"]
P = pd.DataFrame({m: d[d.Model == m].sort_values("patient_id").set_index("patient_id")["dice"] for m in M})
wins = (P.idxmax(axis=1).value_counts().reindex(M).fillna(0).astype(int))

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.0, 3.2),
                               gridspec_kw={"width_ratios": [1.25, 1]})
cols = [GREY, GOLD, MAROON, PLUM, "#BBB2AC"]
order = wins.sort_values(ascending=True)
ax1.barh(range(len(order)), order.values,
         color=[cols[M.index(i)] for i in order.index], height=0.6)
ax1.set_yticks(range(len(order))); ax1.set_yticklabels(order.index, fontsize=8)
for i, v in enumerate(order.values):
    ax1.text(v + 0.4, i, str(v), va="center", fontsize=8, color=GREY)
ax1.set_xlabel("Patients on which the model scored highest (of 54)", fontsize=8)
ax1.set_xlim(0, 24); ax1.grid(axis="x", color=LINE, lw=0.6); ax1.set_axisbelow(True)
for sp in ("top", "right", "left"): ax1.spines[sp].set_visible(False)

nmodels_good = (P > 0.5).sum(axis=1)
counts = [int((nmodels_good == k).sum()) for k in range(6)]
ax2.bar(range(6), counts, color=[MAROON if k == 0 else (GREEN if k == 5 else GREY) for k in range(6)],
        width=0.62)
for k, v in enumerate(counts):
    if v: ax2.text(k, v + 0.4, str(v), ha="center", fontsize=8, color=GREY)
ax2.set_xticks(range(6)); ax2.set_xticklabels([str(k) for k in range(6)], fontsize=8)
ax2.set_xlabel("Number of models reaching Dice > 0.5 on that patient", fontsize=8)
ax2.set_ylabel("Patients", fontsize=8); ax2.set_ylim(0, max(counts) + 3)
ax2.grid(axis="y", color=LINE, lw=0.6); ax2.set_axisbelow(True)
for sp in ("top", "right"): ax2.spines[sp].set_visible(False)
fig.tight_layout(pad=0.5); fig.savefig(OUT + "fig4_3_patients.png", dpi=220,
                                       bbox_inches="tight", facecolor="white"); plt.close(fig)

print("figures:", sorted(os.listdir(OUT)))
print("wins:", dict(wins), "| good-count distribution:", counts)
