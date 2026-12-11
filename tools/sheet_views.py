"""Toy Catch — a friend's turnaround cut from the user's 6-way character sheet (front · left · right · back · top · bottom
with labels, like ~/Downloads/iguana.png, 2026-12-11): each view's figure box (sheet pixels, found as the big non-white
pieces) upscaled x4 (Real-ESRGAN, tools/sheet_front.py) and cut from the white -> design/turnaround/<kind>/{front,left,
right,back}.png (what tools/make_3d.py reads) + design/art/<kind>_front.png (the game picture, tools/import_art.py SRC).
'left' = the friend seen from its left = facing the viewer's left = the sheet's "우측 (RIGHT)" figure.

  ~/dev/tools/TripoSR/.venv/bin/python tools/sheet_views.py      (then import_art.py --friends --only iguana, make_3d.py --only iguana)
"""
import sys, pathlib
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = pathlib.Path('/Users/jini/Documents/Jini/2026/Phonics/Toy-Catch')
sys.path.insert(0, str(ROOT / 'tools'))
import sheet_front as sf
sf.GAP_MIN = 10 ** 9            # (the only enclosed whites on this sheet are the eyes: keep them)
SHEET = Image.open('/Users/jini/Downloads/iguana.png').convert('RGB')
# figure boxes on the 2336 x 1752 sheet (find_figs.py); left = the friend seen from its left (+x): faces the viewer's left
# = the sheet's "우측 (RIGHT)" figure; right = the sheet's "좌측 (LEFT)" figure
VIEWS = {'front': (216, 323, 727, 956), 'left': (1707, 323, 2207, 960), 'right': (912, 323, 1400, 959), 'back': (233, 1052, 710, 1630)}
M = 12
FIG_H, PAD = 1020, 80
out_dir = ROOT / 'design' / 'turnaround' / 'iguana'
for name, (x0, y0, x1, y1) in VIEWS.items():
    crop = SHEET.crop((x0 - M, y0 - M, x1 + M, y1 + M))
    up = sf.upscale(crop)
    # report enclosed white gaps before cut() paints them
    a = up.astype(np.float32); mn, mx = a.min(2), a.max(2)
    white = (mn >= 232) & ((mx - mn) <= 16)
    lab, _ = ndi.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    enc = white & ~np.isin(lab, list(border))
    l2, n2 = ndi.label(enc)
    gaps = [(int(s), ndi.center_of_mass(enc, l2, i + 1)) for i, s in enumerate(ndi.sum(enc, l2, range(1, n2 + 1))) if s >= 300]
    print(name, 'enclosed white >=300px (upscaled):', [(s, (round(c[1] / up.shape[1], 2), round(c[0] / up.shape[0], 2))) for s, c in gaps])
    im = sf.cut(up)
    if name == 'front':
        dst = ROOT / 'design' / 'art' / 'iguana_front.png'; im.save(dst); print('  ->', dst.name, im.size)
    k = FIG_H / im.height
    fig = im.resize((round(im.width * k), FIG_H), Image.LANCZOS)
    canvas = Image.new('RGBA', (fig.width + 2 * PAD, FIG_H + 2 * PAD), (0, 0, 0, 0))
    canvas.paste(fig, (PAD, PAD), fig)
    canvas.save(out_dir / f'{name}.png'); print('  ->', f'{name}.png', canvas.size)
