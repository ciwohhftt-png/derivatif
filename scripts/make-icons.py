#!/usr/bin/env python3
"""Generate launcher icons (legacy, round, adaptive foreground) into android/app/src/main/res.
Run:  python3 scripts/make-icons.py      (needs: pip install pillow)"""
import os
from PIL import Image, ImageDraw

BG = (13, 17, 23, 255)
TEAL, RED, GOLD = (38, 166, 154, 255), (239, 83, 80, 255), (240, 185, 11, 255)
RES = os.path.join(os.path.dirname(__file__), '..', 'android', 'app', 'src', 'main', 'res')
SS = 8  # supersampling

# candles in a 108x108 adaptive-icon grid (kept inside the 66px safe zone): x, wick(top,bot), body(top,bot), colour
CANDLES = [(35, (47, 77), (53, 71), RED), (54, (31, 69), (39, 62), TEAL), (73, (21, 55), (27, 48), GOLD)]
BODY_W = 12

def draw_candles(size, scale_to=108):
    img = Image.new('RGBA', (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    k = size * SS / scale_to
    for x, (wt, wb), (bt, bb), col in CANDLES:
        d.rectangle([(x - 1) * k, wt * k, (x + 1) * k, wb * k], fill=col)
        d.rounded_rectangle([(x - BODY_W / 2) * k, bt * k, (x + BODY_W / 2) * k, bb * k], radius=1.5 * k, fill=col)
    return img

def down(img, size):
    return img.resize((size, size), Image.LANCZOS)

def foreground(size):
    return down(draw_candles(size), size)

def legacy(size, round_=False):
    base = Image.new('RGBA', (size * SS, size * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)
    if round_:
        d.ellipse([0, 0, size * SS - 1, size * SS - 1], fill=BG)
    else:
        d.rounded_rectangle([0, 0, size * SS - 1, size * SS - 1], radius=size * SS * 0.22, fill=BG)
    # the adaptive grid is 108 with 66 safe; for legacy icons scale the glyph up a bit
    fg = draw_candles(size, scale_to=80)
    off = int(-14 * size * SS / 80)
    base.alpha_composite(fg, (off, off))
    return down(base, size)

DENS = {'mdpi': 1, 'hdpi': 1.5, 'xhdpi': 2, 'xxhdpi': 3, 'xxxhdpi': 4}
for name, m in DENS.items():
    out = os.path.join(RES, 'mipmap-' + name)
    os.makedirs(out, exist_ok=True)
    foreground(int(108 * m)).save(os.path.join(out, 'ic_launcher_foreground.png'))
    legacy(int(48 * m)).save(os.path.join(out, 'ic_launcher.png'))
    legacy(int(48 * m), True).save(os.path.join(out, 'ic_launcher_round.png'))

os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'resources'), exist_ok=True)
legacy(1024).save(os.path.join(os.path.dirname(__file__), '..', 'resources', 'icon.png'))
print('icons written')
