#!/usr/bin/env python3
"""Creed Absolu Aventus: foto sobre blanco, se quita el blanco conectado al borde."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "creed-absolu-aventus.jpg")).convert("RGB")
W, H = im.size
g = np.asarray(im.convert("L"))
cand = Image.fromarray(((g < 240) * 255).astype(np.uint8)).convert("RGB").copy()
for p in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
    if cand.getpixel(p) == (0, 0, 0):
        ImageDraw.floodfill(cand, p, (1, 254, 3), thresh=10)
fondo = np.all(np.asarray(cand) == (1, 254, 3), axis=-1)
m = Image.fromarray(((~fondo) * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(3))
m = m.filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(m)
out = out.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "creed-absolu-aventus-recorte.png"))
print(out.size)
