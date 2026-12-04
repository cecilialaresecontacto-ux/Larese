#!/usr/bin/env python3
"""Estuche The One for Men: el mini está sobre fondo blanco (relleno automático);
el frasco está delante de la caja y va con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "the-one-men-set.jpg")).convert("RGB")
W, H = im.size
CORTE = 1068  # a la derecha de esto solo está el mini

base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (CORTE + 5, 0), (CORTE + 5, H - 1), (W - 1, 400)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=14)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")
auto[:, :CORTE] = 0

E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(762, 663, 1048, 764), radius=4 * E, fill=255)   # tapa
d.rectangle(s(866, 760, 936, 790), fill=255)                         # cuello
d.rounded_rectangle(s(750, 782, 1061, 1168), radius=12 * E, fill=255)  # frasco
mano = np.array(m.resize((W, H), Image.LANCZOS))
mano[:, CORTE:] = 0
alfa = np.maximum(auto, mano)
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "the-one-men-recorte.png"))
print(out.size)
