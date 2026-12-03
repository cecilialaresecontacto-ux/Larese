#!/usr/bin/env python3
"""Bad Angel (foto con la caja al lado): se recorta la parte del frasco, que toca el borde derecho,
y se rellena el fondo blanco desde los puntos de borde que son fondo."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "bidaya-bad-angel-2.png")).convert("RGB").crop((228, 0, 400, 400))
base = im.copy()
W, H = base.size
marca = (1, 254, 3)
for x in range(0, W, 6):
    for y in (0, H - 1):
        px = base.getpixel((x, y))
        if px != marca and sum(px) > 690:
            ImageDraw.floodfill(base, (x, y), marca, thresh=30)
for y in range(0, H, 6):
    for x in (0, W - 1):
        px = base.getpixel((x, y))
        if px != marca and sum(px) > 690:
            ImageDraw.floodfill(base, (x, y), marca, thresh=30)
fondo = np.all(np.array(base) == marca, axis=-1)
alfa = Image.fromarray(np.where(fondo, 0, 255).astype("uint8"))
alfa = alfa.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(alfa)
out = out.crop(alfa.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "bidaya-bad-angel-recorte.png"))
print(out.size)
