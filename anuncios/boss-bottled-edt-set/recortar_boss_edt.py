#!/usr/bin/env python3
"""Estuche Boss Bottled EDT: fuera de la caja (x >= 694 o y >= 515) el fondo es blanco y se rellena
solo; el frasco grande está delante de la caja gris y va con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "boss-bottled-edt-set.jpg")).convert("RGB")
W, H = im.size

base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (760, 0), (760, H - 1), (600, H - 1), (W - 1, 300)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=14)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")
caja = np.zeros_like(auto, dtype=bool)
caja[:515, :693] = True          # caja: ahí manda la máscara a mano
auto[caja] = 0
auto[:, :537] = 0
auto[:300, :700] = 0   # borde de la caja arriba del mini

E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(559, 253, 631, 332), radius=4 * E, fill=255)    # tapa
d.rounded_rectangle(s(533, 355, 665, 551), radius=8 * E, fill=255)    # frasco
d.polygon(s(533, 368, 537, 348, 548, 335, 563, 329, 628, 329, 644, 336, 656, 348, 665, 368), fill=255)  # hombros
d.rounded_rectangle(s(693, 299, 743, 548), radius=3 * E, fill=255)    # mini
mano = np.array(m.resize((W, H), Image.LANCZOS))
alfa = np.maximum(auto, mano)
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "boss-edt-recorte.png"))
print(out.size)
