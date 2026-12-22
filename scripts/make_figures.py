"""
Figures for the Semester 5 progress deck.

Every value is transcribed from the run of 30 September 2026
(newnew_fib_after_attenunet.pdf, Section 16-18). Two models completed the
full 30-epoch schedule. Nothing here is modelled, smoothed or invented.
"""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# validated dark palette (dataviz skill, checked with validate_palette.js)
SURFACE = "#1E1E1E"
BLUE = "#3987e5"       # 2D U-Net
ORANGE = "#d95926"     # 2D Attention U-Net
TEXT = "#FFFFFF"
MUTED = "#A8A8A8"
GRID = "#3A3A3A"
RED = "#CC2222"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE,
    "savefig.facecolor": SURFACE, "text.color": TEXT,
    "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
    "axes.edgecolor": GRID,
})

ep = np.arange(1, 31)

# ---- 2D U-Net (best 0.3613 at epoch 25) ---------------------------------
unet_loss = np.array([0.7156,0.5643,0.5297,0.5103,0.4895,0.4748,0.4632,0.4524,
                      0.4368,0.4241,0.4116,0.3957,0.3857,0.3765,0.3678,0.3568,
                      0.3502,0.3417,0.3347,0.3285,0.3232,0.3178,0.3130,0.3091,
                      0.3057,0.3032,0.3009,0.2999,0.2985,0.2982])
unet_dice = np.array([0.1536,0.1042,0.1306,0.2072,0.2049,0.2211,0.2671,0.2434,
                      0.2854,0.2755,0.2830,0.3257,0.3026,0.3299,0.3530,0.3294,
                      0.3242,0.3213,0.3498,0.3372,0.3350,0.3490,0.3457,0.3485,
                      0.3613,0.3517,0.3550,0.3604,0.3607,0.3612])
unet_hd = np.array([114.81,97.48,125.40,79.56,98.36,102.84,98.84,119.17,84.18,
                    88.60,98.61,66.71,88.56,57.08,53.25,80.84,66.74,71.08,62.17,
                    67.99,93.66,63.53,75.82,72.07,74.82,68.35,70.91,67.79,70.99,67.44])
unet_tr = np.array([101.7,99.3,101.5,98.7,100.2,99.1,99.2,97.7,99.4,98.0,99.1,
                    97.2,102.0,98.7,99.5,98.2,101.5,99.2,98.7,97.7,98.7,98.7,
                    98.9,98.4,99.5,99.5,99.7,99.0,98.6,98.6])
unet_va = np.array([135.4,125.6,129.9,124.9,122.0,124.1,125.3,119.9,122.2,120.6,
                    121.4,119.6,122.8,119.3,117.9,119.9,122.2,122.5,120.6,121.5,
                    119.3,120.9,117.2,120.6,118.8,119.9,120.2,119.3,120.7,119.4])

# ---- 2D Attention U-Net (best 0.3569 at epoch 30) -----------------------
attn_loss = np.array([0.8624,0.5874,0.5351,0.5020,0.4851,0.4669,0.4448,0.4295,
                      0.4188,0.4030,0.3908,0.3818,0.3754,0.3664,0.3589,0.3488,
                      0.3459,0.3368,0.3319,0.3260,0.3203,0.3168,0.3138,0.3097,
                      0.3074,0.3050,0.3036,0.3022,0.3006,0.3016])
attn_dice = np.array([0.0873,0.1560,0.1588,0.1656,0.2047,0.2348,0.2447,0.2468,
                      0.2493,0.2492,0.2575,0.2744,0.2686,0.2781,0.3135,0.3179,
                      0.2935,0.2949,0.3201,0.3161,0.3240,0.3306,0.3504,0.3467,
                      0.3531,0.3493,0.3541,0.3514,0.3568,0.3569])
attn_hd = np.array([110.48,90.39,100.93,94.10,96.74,80.00,74.99,83.46,101.65,
                    90.55,83.78,92.23,86.61,89.70,91.22,103.18,88.58,90.55,75.29,
                    81.18,108.26,83.49,79.04,92.04,75.80,77.69,101.90,104.51,102.16,99.41])
attn_tr = np.array([107.6,108.9,106.9,109.1,107.5,106.0,107.2,107.6,107.9,108.9,
                    107.4,108.5,109.1,107.9,110.9,108.4,109.9,108.0,111.0,110.6,
                    110.8,109.8,109.8,108.7,110.1,107.9,108.8,109.9,109.2,111.6])
attn_va = np.array([123.1,125.0,123.5,123.8,121.7,121.7,117.5,121.3,123.4,123.0,
                    127.2,120.7,121.4,123.5,120.6,122.7,123.3,130.4,123.4,121.4,
                    120.9,122.4,119.9,120.5,122.0,121.9,120.9,120.8,121.4,121.7])


def style(ax, title, xlabel, ylabel):
    ax.set_title(title, color=TEXT, fontsize=12.5, fontweight="bold", pad=10, loc="left")
    ax.set_xlabel(xlabel, fontsize=9.5)
    ax.set_ylabel(ylabel, fontsize=9.5)
    ax.grid(True, color=GRID, linewidth=0.7, alpha=0.7)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(labelsize=8.5)
    ax.set_xticks([1, 5, 10, 15, 20, 25, 30])


def line(ax, y, color, label):
    ax.plot(ep, y, color=color, linewidth=1.9, marker="o", markersize=3.4,
            markerfacecolor=color, markeredgecolor=SURFACE,
            markeredgewidth=0.7, label=label)


# ==========================================================================
# FIGURE 1 — three panels: loss, Dice, HD95
# ==========================================================================
fig, (a1, a2, a3) = plt.subplots(1, 3, figsize=(13.0, 3.9))

line(a1, unet_loss, BLUE, "2D U-Net")
line(a1, attn_loss, ORANGE, "2D Attention U-Net")
style(a1, "Loss — both converge", "epoch", "Dice + weighted CE")
a1.set_ylim(0.22, 0.92)
a1.legend(frameon=False, fontsize=9, labelcolor=TEXT, loc="upper right")

line(a2, unet_dice, BLUE, "2D U-Net")
line(a2, attn_dice, ORANGE, "2D Attention U-Net")
style(a2, "Validation Dice — plateau near 0.36", "epoch", "fibroid Dice")
a2.set_ylim(0, 0.78)
a2.axhline(0.70, color=RED, linestyle="--", linewidth=1.4, alpha=0.9)
a2.annotate("published baseline 0.70", (1.4, 0.715), color=RED,
            fontsize=8.5, fontweight="bold")
a2.annotate(f"{unet_dice.max():.4f}", (25, unet_dice[24]), textcoords="offset points",
            xytext=(-16, 11), color=BLUE, fontsize=9.5, fontweight="bold")
a2.annotate(f"{attn_dice.max():.4f}", (30, attn_dice[29]), textcoords="offset points",
            xytext=(-30, -20), color=ORANGE, fontsize=9.5, fontweight="bold")
a2.legend(frameon=False, fontsize=9, labelcolor=TEXT, loc="lower right")

line(a3, unet_hd, BLUE, "2D U-Net")
line(a3, attn_hd, ORANGE, "2D Attention U-Net")
style(a3, "HD95 — where they diverge", "epoch", "boundary error (mm)")
a3.set_ylim(40, 140)
a3.annotate(f"{unet_hd[-1]:.0f} mm", (30, unet_hd[-1]), textcoords="offset points",
            xytext=(-42, -16), color=BLUE, fontsize=9.5, fontweight="bold")
a3.annotate(f"{attn_hd[-1]:.0f} mm", (30, attn_hd[-1]), textcoords="offset points",
            xytext=(-42, 9), color=ORANGE, fontsize=9.5, fontweight="bold")
a3.legend(frameon=False, fontsize=9, labelcolor=TEXT, loc="upper right")

plt.tight_layout(pad=1.5)
plt.savefig("/home/claude/fibroid_sem5/fig_training.png", dpi=200)
plt.close()

# ==========================================================================
# FIGURE 2 — where the epoch time goes, corrected
# ==========================================================================
tr = np.concatenate([unet_tr, attn_tr]).mean()
va = np.concatenate([unet_va, attn_va]).mean()

fig, (b1, b2) = plt.subplots(1, 2, figsize=(12.4, 3.4),
                             gridspec_kw={"width_ratios": [1, 1.12]})

bars = b1.barh(["training", "validation"], [tr, va], color=[BLUE, ORANGE], height=0.5)
style(b1, f"Validation still costs {va/tr:.1f}x training", "seconds per epoch", "")
b1.grid(axis="y", visible=False)
b1.set_xlim(0, va * 1.42)
for bar, v in zip(bars, [tr, va]):
    b1.annotate(f"{v:.0f}s   ({v/(tr+va)*100:.0f}% of epoch)",
                (v, bar.get_y() + bar.get_height() / 2),
                textcoords="offset points", xytext=(8, -4),
                color=TEXT, fontsize=10, fontweight="bold")

now_h = (tr + va) * 30 * 5 / 3600
fix_h = (tr * 30 + va * 6) * 5 / 3600
bars2 = b2.barh(["current\n(validate every epoch)", "proposed\n(validate every 5th)"],
                [now_h, fix_h], color=[ORANGE, BLUE], height=0.5)
style(b2, "Projected for all 5 models, 30 epochs", "hours", "")
b2.grid(axis="y", visible=False)
b2.set_xlim(0, now_h * 1.34)
for bar, v in zip(bars2, [now_h, fix_h]):
    b2.annotate(f"{v:.1f} h", (v, bar.get_y() + bar.get_height() / 2),
                textcoords="offset points", xytext=(8, -4),
                color=TEXT, fontsize=11.5, fontweight="bold")
b2.annotate(f"saves {now_h-fix_h:.1f} h, same final metrics",
            (fix_h, bars2[1].get_y() - 0.32), textcoords="offset points",
            xytext=(8, 0), color=MUTED, fontsize=9.5)

plt.tight_layout(pad=1.5)
plt.savefig("/home/claude/fibroid_sem5/fig_bottleneck.png", dpi=200)
plt.close()

print("figures written")
print(f"  U-Net      best {unet_dice.max():.4f} @ ep {unet_dice.argmax()+1} | "
      f"final HD95 {unet_hd[-1]:.2f} | loss {unet_loss[0]:.4f}->{unet_loss[-1]:.4f}")
print(f"  Attention  best {attn_dice.max():.4f} @ ep {attn_dice.argmax()+1} | "
      f"final HD95 {attn_hd[-1]:.2f} | loss {attn_loss[0]:.4f}->{attn_loss[-1]:.4f}")
print(f"  gap: U-Net leads by {unet_dice.max()-attn_dice.max():+.4f} Dice, "
      f"{attn_hd[-1]-unet_hd[-1]:+.1f} mm better HD95")
print(f"  mean train {tr:.1f}s | mean val {va:.1f}s | val = {va/(tr+va)*100:.0f}% of epoch")
print(f"  projected {now_h:.1f} h -> {fix_h:.1f} h")
print(f"  U-Net last-6 Dice spread: {unet_dice[-6:].std():.4f} (converged)")
print(f"  Attn  last-6 Dice spread: {attn_dice[-6:].std():.4f}")
