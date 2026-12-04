#!/usr/bin/env python3
"""Estuche Chloé: a la derecha de la caja (x >= 570) el fondo es blanco y se rellena solo;
a la izquierda, el frasco y el moño están delante de la caja y van con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "chloe-set.jpg")).convert("RGB")
W, H = im.size
BORDE_CAJA = 570

base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (700, 0), (700, H - 1), (W - 1, 300)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=12)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")
auto[:, :BORDE_CAJA] = 0
auto[:330, :] = np.where(np.arange(W) > 740, auto[:330, :], 0)   # arriba solo el mini

E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(477, 389, 605, 523), radius=6 * E, fill=255)   # frasco
d.rectangle(s(517, 362, 564, 392), fill=255)                         # cuello
d.rounded_rectangle(s(492, 337, 588, 366), radius=6 * E, fill=255)   # tapa
d.rectangle(s(494, 362, 592, 395), fill=255)                         # nudo del moño
d.polygon(s(496, 366, 474, 361, 452, 365, 434, 376, 428, 391, 441, 396, 470, 395, 496, 392), fill=255)  # moño
mano = np.array(m.resize((W, H), Image.LANCZOS))
mano[:, BORDE_CAJA + 36:] = 0
alfa = np.maximum(auto, mano)
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "chloe-recorte.png"))
print(out.size)
