#!/usr/bin/env python3
"""Rayhaan Ocean Rush: fondo blanco (relleno automático) + la tapa blanca forzada a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "rayhaan-ocean-rush.jpg")).convert("RGB")
W, H = im.size
base = im.copy()
marca = (1, 254, 3)
for p in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=10)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")
E = 3
m = Image.new("L", (W * E, H * E), 0)
s = lambda *v: [x * E for x in v]
ImageDraw.Draw(m).rounded_rectangle(s(503, 58, 752, 312), radius=8 * E, fill=255)   # tapa blanca
alfa = np.maximum(auto, np.array(m.resize((W, H), Image.LANCZOS)))
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "ocean-rush-recorte.png"))
print(out.size)
