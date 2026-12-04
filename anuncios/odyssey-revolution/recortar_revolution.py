#!/usr/bin/env python3
"""Odyssey Revolution Ultra Edition: fondo blanco (relleno automático); a la izquierda el frasco
tapa la caja, así que ahí el borde va con un contorno a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "odyssey-revolution.jpg")).convert("RGB")
W, H = im.size
base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (400, 0), (400, H - 1), (550, 120)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=22)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")

E = 4
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([v * E for v in (
    312, 66, W, 0, W, H, 330, H, 300, 534, 286, 526, 278, 512, 277, 230, 279, 214,
    284, 200, 298, 186, 306, 176, 306, 150, 304, 80)], fill=255)
lado = np.asarray(m.resize((W, H), Image.LANCZOS))
alfa = np.minimum(auto, lado)
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "revolution-recorte.png"))
print(out.size)
