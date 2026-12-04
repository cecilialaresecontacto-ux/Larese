#!/usr/bin/env python3
"""Estuche My Euphoria: a la derecha de la caja (x >= 560) el fondo es blanco y se rellena solo;
la tapa (blanca sobre blanco) y la punta izquierda del frasco van con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "my-euphoria-set.jpg")).convert("RGB")
W, H = im.size
BORDE_CAJA = 560

base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (650, 0), (650, H - 1), (W - 1, 200)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=12)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")
auto[:, :BORDE_CAJA] = 0

E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rectangle(s(607, 252, 632, 322), fill=255)                                       # tapa
d.polygon(s(540, 359, 560, 343, 585, 330, 607, 322, 632, 322, 660, 329, 685, 344, 700, 359,
            690, 368, 660, 375, 620, 377, 580, 375, 556, 368), fill=255)           # frasco
mano = np.array(m.resize((W, H), Image.LANCZOS))
mano[:, 690:] = 0
alfa = np.maximum(auto, mano)
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.5))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "my-euphoria-recorte.png"))
print(out.size)
