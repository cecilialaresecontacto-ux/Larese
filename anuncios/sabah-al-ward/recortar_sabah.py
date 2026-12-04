#!/usr/bin/env python3
"""Sabah Al Ward (Garden of Eden): fondo blanco, relleno desde los bordes; solo el frasco
(a la derecha de la caja). La tapa de cristal se fuerza con una máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "sabah-al-ward.jpg")).convert("RGB")
W, H = im.size
base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (600, 0), (600, H - 1)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=12)
fondo = np.all(np.array(base) == marca, axis=-1)
alfa = np.where(fondo, 0, 255).astype("uint8")
alfa[:, :590] = 0
E = 4
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([v * E for v in (
    710, 236, 735, 213, 760, 213, 790, 240, 797, 270, 785, 305, 765, 337, 725, 337,
    700, 305, 688, 270)], fill=255)   # tapa de cristal
alfa = np.maximum(alfa, np.asarray(m.resize((W, H), Image.LANCZOS)))
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "sabah-recorte.png"))
print(out.size)
