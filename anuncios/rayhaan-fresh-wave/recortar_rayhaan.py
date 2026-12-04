#!/usr/bin/env python3
"""Rayhaan Fresh Wave: fondo blanco, relleno desde los bordes (el frasco toca el borde de arriba)."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "rayhaan-fresh-wave.jpg")).convert("RGB")
W, H = im.size
base = im.copy()
marca = (1, 254, 3)
for p in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (0, H // 2), (W - 1, H // 2), (W // 2, H - 1)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=18)
fondo = np.all(np.array(base) == marca, axis=-1)
a = Image.fromarray(np.where(fondo, 0, 255).astype("uint8"))
a = a.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "rayhaan-recorte.png"))
print(im.size, out.size)
