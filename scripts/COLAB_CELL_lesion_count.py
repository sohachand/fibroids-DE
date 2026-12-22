# ═══════════════════════════════════════════════════════════════════════════
#  LESION COUNT — answers Ma'am's "single or multiple fibroid?" with a number
#  Paste this as ONE new cell at the END of fibroid_neww.ipynb and run it.
#  Needs only the label files, so it runs in about a minute. No GPU, no training.
# ═══════════════════════════════════════════════════════════════════════════
#
#  WHAT THIS DOES, in plain words
#  ------------------------------
#  Your label files mark every voxel that is fibroid with the number 3. But if a
#  patient has three separate fibroids, all three are marked 3 — nothing in the
#  file says "this is fibroid #1 and that is fibroid #2". They are just blobs of
#  3s sitting in different places.
#
#  "Connected components" finds those separate blobs. Two voxels belong to the
#  same fibroid if you can walk from one to the other through neighbouring
#  fibroid voxels. If you cannot walk between them, they are different fibroids.
#  Counting the blobs gives the count the dataset never recorded.
#
#  Then it joins that count against your test results, which answers the question
#  behind Ma'am's question: are the 11 patients that every model failed on the
#  ones with several small fibroids?

from pathlib import Path
import numpy as np, pandas as pd, nibabel as nib
from scipy import ndimage
import matplotlib.pyplot as plt

# ── settings ────────────────────────────────────────────────────────────────
LABEL_DIR = Path('/content/drive/MyDrive/Fibroid_Project/UMD_raw/labels')
OUT_DIR   = Path('/content/drive/MyDrive/Fibroid_Project/runs_final')
METRICS_XLSX = OUT_DIR / 'per_patient_test_metrics.xlsx'   # from your run
FIBROID_LABEL = 3
MIN_VOXELS = 50        # blobs smaller than this are annotation speckle, not lesions
STRUCTURE = ndimage.generate_binary_structure(3, 3)   # 26-connectivity (touching corners counts)

OUT_DIR.mkdir(parents=True, exist_ok=True)
label_files = sorted(LABEL_DIR.glob('*_seg.nii.gz'))
assert label_files, f'No label files found in {LABEL_DIR}'
print(f'Found {len(label_files)} label files. Counting lesions...\n')

# ── count the lesions in every patient ──────────────────────────────────────
rows = []
for n, lp in enumerate(label_files, 1):
    cid = lp.name[:-len('_seg.nii.gz')]
    img = nib.load(str(lp))
    lab = np.asarray(img.dataobj)
    mask = (lab == FIBROID_LABEL)

    if not mask.any():
        rows.append(dict(patient_id=cid, n_lesions=0, total_mm3=0.0,
                         largest_mm3=0.0, smallest_mm3=0.0))
        continue

    cc, n_raw = ndimage.label(mask, structure=STRUCTURE)
    sizes = ndimage.sum(mask, cc, index=range(1, n_raw + 1))
    kept = sorted([s for s in sizes if s >= MIN_VOXELS], reverse=True)

    vox_mm3 = float(np.prod(img.header.get_zooms()[:3]))
    vols = [s * vox_mm3 for s in kept]
    rows.append(dict(
        patient_id=cid,
        n_lesions=len(kept),
        total_mm3=round(sum(vols), 1),
        largest_mm3=round(vols[0], 1) if vols else 0.0,
        smallest_mm3=round(vols[-1], 1) if vols else 0.0,
    ))
    if n % 50 == 0:
        print(f'  ...{n}/{len(label_files)}')

L = pd.DataFrame(rows)
L.to_excel(OUT_DIR / 'lesion_counts.xlsx', index=False)

# ── the headline answer ─────────────────────────────────────────────────────
withf = L[L.n_lesions > 0]
single = int((L.n_lesions == 1).sum())
multi  = int((L.n_lesions >= 2).sum())
none   = int((L.n_lesions == 0).sum())

print('\n' + '=' * 72)
print('ANSWER TO "IS THE DATASET SINGLE OR MULTIPLE FIBROID?"')
print('=' * 72)
print(f'Patients analysed          : {len(L)}')
print(f'  with no fibroid labelled : {none}')
print(f'  with exactly 1 fibroid   : {single}  ({100*single/len(L):.1f}%)')
print(f'  with 2 or more fibroids  : {multi}  ({100*multi/len(L):.1f}%)')
print(f'Mean lesions per patient (of those with any) : {withf.n_lesions.mean():.2f}')
print(f'Median                                       : {withf.n_lesions.median():.0f}')
print(f'Maximum in one patient                       : {int(L.n_lesions.max())}')
print('\nDistribution:')
for k, v in L.n_lesions.value_counts().sort_index().items():
    print(f'  {k:2d} lesion(s): {v:3d} patients  {"█" * int(40*v/len(L))}')

# ── does lesion count explain the failures? ─────────────────────────────────
if METRICS_XLSX.exists():
    d = pd.read_excel(METRICS_XLSX)
    M = ['2D U-Net', '2D Attention U-Net', '2.5D U-Net', '3D U-Net', '3D SwinUNETR']
    P = pd.DataFrame({m: d[d.Model == m].sort_values('patient_id')
                      .set_index('patient_id')['dice'] for m in M})
    J = P.join(L.set_index('patient_id')[['n_lesions', 'largest_mm3', 'total_mm3']],
               how='inner')
    J['best_dice'] = J[M].max(axis=1)
    J['all_fail'] = (J[M] < 0.1).all(axis=1)

    fail = J[J.all_fail]
    ok   = J[~J.all_fail]

    print('\n' + '=' * 72)
    print('DOES LESION COUNT EXPLAIN THE UNIVERSAL FAILURES?')
    print('=' * 72)
    print(f'Test patients matched            : {len(J)}')
    print(f'Failed on all five models        : {len(fail)}')
    print(f'  their mean lesion count        : {fail.n_lesions.mean():.2f}')
    print(f'  their mean largest lesion      : {fail.largest_mm3.mean():.0f} mm3')
    print(f'Handled by at least one model    : {len(ok)}')
    print(f'  their mean lesion count        : {ok.n_lesions.mean():.2f}')
    print(f'  their mean largest lesion      : {ok.largest_mm3.mean():.0f} mm3')

    from scipy.stats import mannwhitneyu, spearmanr
    if len(fail) > 2 and len(ok) > 2:
        p_cnt = mannwhitneyu(fail.n_lesions, ok.n_lesions).pvalue
        p_siz = mannwhitneyu(fail.largest_mm3, ok.largest_mm3).pvalue
        print(f'\nLesion COUNT differs between the two groups : p = {p_cnt:.4f}')
        print(f'Lesion SIZE  differs between the two groups : p = {p_siz:.4f}')
        r_c, pc = spearmanr(J.n_lesions, J.best_dice)
        r_s, ps = spearmanr(J.largest_mm3, J.best_dice)
        print(f'Correlation, lesion count vs best Dice      : rho = {r_c:+.3f} (p = {pc:.4f})')
        print(f'Correlation, lesion size  vs best Dice      : rho = {r_s:+.3f} (p = {ps:.4f})')
        print('\n--- WHAT TO SAY, based on which p-value is small ---')
        if p_siz < 0.05 and p_cnt >= 0.05:
            print('SIZE explains the failures, not count. Say: "the universally failed')
            print('patients have significantly SMALLER fibroids, not more of them."')
        elif p_cnt < 0.05 and p_siz >= 0.05:
            print('COUNT explains the failures. Say: "the universally failed patients')
            print('carry significantly MORE fibroids, which supports the hypothesis')
            print('that merged per-patient Dice conceals missed lesions."')
        elif p_cnt < 0.05 and p_siz < 0.05:
            print('BOTH differ. Say: "failed patients have more, and smaller, fibroids."')
        else:
            print('NEITHER is significant. Say so plainly: "lesion count and size do not')
            print('explain the universal failures; the cause lies elsewhere, most likely')
            print('in image quality or unusual lesion location." That is a real finding')
            print('too, and it rules out our leading hypothesis.')

    J.to_excel(OUT_DIR / 'lesion_count_vs_dice.xlsx')

    # one figure for the deck and the report
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 4))
    a1.bar(L.n_lesions.value_counts().sort_index().index,
           L.n_lesions.value_counts().sort_index().values, color='#8B2238')
    a1.set_xlabel('Fibroids per patient'); a1.set_ylabel('Patients')
    a1.set_title('Lesion count across the UMD dataset')
    a2.scatter(J.n_lesions, J.best_dice, c=np.where(J.all_fail, '#8B2238', '#4A3A52'),
               s=34, alpha=.85)
    a2.set_xlabel('Fibroids in that patient'); a2.set_ylabel('Best Dice of the five models')
    a2.set_title('Does having more fibroids make a patient harder?')
    for ax in (a1, a2):
        ax.grid(alpha=.3); ax.set_axisbelow(True)
        for sp in ('top', 'right'): ax.spines[sp].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / 'fig_lesion_count.png', dpi=220, bbox_inches='tight',
                facecolor='white')
    plt.show()
else:
    print(f'\n(Skipped the failure analysis: {METRICS_XLSX} not found.)')

print(f'\nSaved to {OUT_DIR}:')
print('  lesion_counts.xlsx          - count and volumes per patient')
print('  lesion_count_vs_dice.xlsx   - joined against your test results')
print('  fig_lesion_count.png        - the figure, ready for the deck')
print('\nSend me the printed output and I will put the numbers into')
print('slide 4, Section 3.3.5 and Section 4.3.4.')
