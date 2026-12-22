import os, collections
from pathlib import Path

ROOTS = ['/content/drive', '/content']
INTERESTING = ('.nii', '.nii.gz', '.npz', '.npy', '.zip', '.tar', '.gz',
               '.dcm', '.mha', '.nrrd', '.pt', '.pth', '.xlsx')

print('=' * 78)
print('1 · WHAT IS MOUNTED')
print('=' * 78)
for r in ROOTS:
    p = Path(r)
    print(f'\n{r}  ->  {"EXISTS" if p.exists() else "MISSING"}')
    if p.exists():
        for child in sorted(p.iterdir())[:25]:
            kind = 'dir ' if child.is_dir() else 'file'
            print(f'    [{kind}] {child.name}')

print('\n' + '=' * 78)
print('2 · TOP LEVEL OF MyDrive')
print('=' * 78)
md = Path('/content/drive/MyDrive')
if md.exists():
    for child in sorted(md.iterdir())[:40]:
        print(f'    [{"dir " if child.is_dir() else "file"}] {child.name}')
else:
    print('    MyDrive not found - Drive did not mount. Re-run cell 1.')

print('\n' + '=' * 78)
print('3 · EVERY FILE EXTENSION FOUND (whole Drive)')
print('=' * 78)
ext = collections.Counter()
big = []          # (size_MB, path) for anything over 20 MB
visited = 0
for root, dirs, files in os.walk('/content/drive'):
    visited += 1
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    for f in files:
        e = ''.join(Path(f).suffixes[-2:]) if f.endswith('.gz') else Path(f).suffix
        ext[e.lower()] += 1
        if e.lower() in INTERESTING:
            try:
                mb = os.path.getsize(os.path.join(root, f)) / 1e6
                if mb > 20:
                    big.append((mb, os.path.join(root, f)))
            except OSError:
                pass
    if visited > 6000:
        print('    (stopped after 6000 folders)')
        break

print(f'    walked {visited} folders\n')
for e, n in ext.most_common(25):
    mark = '  <-- look here' if e in INTERESTING else ''
    print(f'    {n:6d}  {e or "(no extension)"}{mark}')

print('\n' + '=' * 78)
print('4 · LARGE FILES (over 20 MB) - the dataset is probably one of these')
print('=' * 78)
if big:
    for mb, p in sorted(big, reverse=True)[:20]:
        print(f'    {mb:9.1f} MB  {p}')
else:
    print('    none found')

print('\n' + '=' * 78)
print('5 · FOLDERS WHOSE NAME LOOKS RELEVANT')
print('=' * 78)
KEY = ('umd', 'fibroid', 'myoma', 'label', 'seg', 'mask', 'raw',
       'image', 'data', 'nifti', 'cache')
hits = []
visited = 0
for root, dirs, files in os.walk('/content/drive'):
    visited += 1
    dirs[:] = [d for d in dirs if not d.startswith('.')]
    if any(k in Path(root).name.lower() for k in KEY):
        hits.append((root, len(files)))
    if visited > 6000:
        break
if hits:
    for h, n in hits[:30]:
        print(f'    {n:5d} files   {h}')
else:
    print('    none found')

print('\n' + '=' * 78)
print('WHAT TO DO NEXT')
print('=' * 78)
print("""
Look at section 3 and 4.

  * If you see .zip or .tar files -> the dataset is still archived. Unzip it first:
        !unzip -q "/content/drive/MyDrive/<path>/UMD_raw.zip" -d /content/umd
    then set  LABEL_DIR = Path('/content/umd/labels')

  * If you see .npz / .npy -> you only kept the PREPROCESSED cache, not the raw
    NIfTI. Tell me and I will rewrite the counting to read the cache instead.

  * If section 1 shows a 'Shareddrives' or 'Othercomputers' folder -> the data is
    outside MyDrive. Point LABEL_DIR there.

  * If MyDrive looks almost empty -> you are signed into a different Google account
    than the one holding the data.

Paste this whole output back and I will tell you exactly what to change.
""")
