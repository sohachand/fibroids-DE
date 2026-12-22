« paste this as ONE cell, right after the nnUNet_raw / nnUNet_preprocessed setup cell »

import os, itertools
from pathlib import Path

DOWNLOAD = True                                   # set False once it is cached
DL = Path('/kaggle/working/umd_download')

# ── download UMD straight from figshare ────────────────────────────────────
if DOWNLOAD and not (DL / 'raw').exists():
    DL.mkdir(parents=True, exist_ok=True)
    url = 'https://figshare.com/ndownloader/articles/23541312/versions/3'
    print('Downloading UMD from figshare (several GB, 10-25 min)...')
    get_ipython().system(f'wget -q --show-progress -O {DL}/umd.zip "{url}"')
    print('\nUnzipping...')
    get_ipython().system(f'unzip -q -o {DL}/umd.zip -d {DL}/raw')
    for z in sorted(Path(f'{DL}/raw').rglob('*.zip')):          # nested archives
        print('  nested archive:', z.name)
        get_ipython().system(f'unzip -q -o "{z}" -d "{z.parent}"')
        get_ipython().system(f'rm -f "{z}"')
    get_ipython().system(f'rm -f {DL}/umd.zip')
    print('\nTop-level sizes:')
    get_ipython().system(f'du -sh {DL}/raw/* 2>/dev/null | head -20')
else:
    print('skipping download' if not DOWNLOAD else 'already downloaded')

# ── find the image and label folders ───────────────────────────────────────
INPUT = Path('/kaggle/input')
roots = [INPUT] + ([DL] if DL.exists() else [])

img_dir = lab_dir = None
print('\nFolders containing NIfTI files:')
for root, dirs, files in itertools.chain.from_iterable(os.walk(r) for r in roots):
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    nii = [f for f in files if f.endswith(('.nii', '.nii.gz'))]
    if not nii:
        continue
    n_t2  = sum(1 for f in nii if f.endswith('_t2.nii.gz'))
    n_seg = sum(1 for f in nii if f.endswith('_seg.nii.gz'))
    print(f'  {len(nii):5d} files  ({n_t2} _t2, {n_seg} _seg)  {root}')
    name = Path(root).name.lower()
    if lab_dir is None and (n_seg > 0 or any(k in name for k in
                            ('label', 'seg', 'mask', 'annotation'))):
        lab_dir = Path(root)
    if img_dir is None and (n_t2 > 0 or any(k in name for k in
                            ('image', 'img', 't2'))):
        img_dir = Path(root)

print(f'\nimages -> {img_dir}')
print(f'labels -> {lab_dir}')

# ── the metrics file with the original 54 test IDs ────────────────────────
xl = list(INPUT.rglob('per_patient_test_metrics.xlsx'))
METRICS = xl[0] if xl else None
print(f'metrics -> {METRICS}' if METRICS
      else 'metrics -> NOT FOUND (a fresh seed-42 split will be used)')

assert img_dir and lab_dir, (
    'Could not identify the folders. Pick them from the list above and set them '
    'by hand, e.g.  img_dir = Path("/kaggle/working/umd_download/raw/.../images")')
print('\nOK - run the conversion cell next.')
