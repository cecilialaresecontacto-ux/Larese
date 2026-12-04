#!/usr/bin/env python3
"""Estuche Boss Bottled: fondo gris liso con la caja a la izquierda. Se dejan solo los productos
(perfume, gel y desodorante): el fondo gris se rellena con umbral bajo, la caja se descarta y el
frasco negro, que está delante de la caja, se recorta con una máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "boss-bottled-set.jpg")).convert("RGB")
W, H = im.size
base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (W - 1, H // 2), (W // 2, H - 1), (W - 30, H - 1)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=14)
fondo = np.all(np.array(base) == marca, axis=-1)
alfa = np.where(fondo, 0, 255).astype("uint8")
alfa[:692, :762] = 0                                   # la caja (detrás del frasco)
alfa[:, :645] = 0                                      # borde de abajo de la caja
alfa[:270, :] = 0

E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(690, 344, 786, 364), radius=6 * E, fill=255)   # tapa
d.rectangle(s(700, 360, 776, 455), fill=255)                         # cuello
d.rounded_rectangle(s(657, 450, 816, 640), radius=65 * E, fill=255)  # hombros
d.rounded_rectangle(s(657, 560, 816, 738), radius=14 * E, fill=255)  # base
frasco = np.array(m.resize((W, H), Image.LANCZOS))
alfa = np.maximum(alfa, frasco)

a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "boss-bottled-recorte.png"))
print(out.size)
