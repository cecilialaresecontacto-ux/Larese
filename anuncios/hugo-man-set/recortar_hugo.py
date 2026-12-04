#!/usr/bin/env python3
"""Estuche Hugo Man: fuera de la caja roja el fondo es blanco y se rellena solo;
el frasco (que tapa la caja a la izquierda) va con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "hugo-man-set.jpg")).convert("RGB")
W, H = im.size

base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (350, 0), (350, H - 1), (250, H - 1), (W - 1, 150)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=16)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")
auto[:296, :280] = 0       # caja
auto[:, :226] = 0

E = 6
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(254, 162, 291, 199), radius=3 * E, fill=255)   # tapa
d.polygon(s(232, 234, 237, 214, 248, 203, 260, 199, 287, 198, 300, 202, 310, 213, 314, 232),
          fill=255)                                                   # hombros
d.rounded_rectangle(s(231, 228, 314, 316), radius=10 * E, fill=255)  # frasco
mano = np.array(m.resize((W, H), Image.LANCZOS))
alfa = np.maximum(auto, mano)
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.5))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "hugo-recorte.png"))
print(out.size)
