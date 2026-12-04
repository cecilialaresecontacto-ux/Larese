#!/usr/bin/env python3
"""Shiyaaka Snow: foto ambientada (playa, hielo, limas), frasco con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "shiyaaka-snow.jpg")).convert("RGB")
W, H = im.size
# el hielo tapa la base del frasco: se completa con una franja limpia del mismo vidrio
franja = im.crop((300, 972, 835, 986))
for y0 in range(1022, 1046, franja.height):
    im.paste(franja, (300, y0))
for x0, x1 in ((300, 482), (658, 835)):   # a los costados de KHADLAJ el hielo sube más
    for y0 in range(1003, 1022, franja.height):
        im.paste(franja.crop((x0 - 300, 0, x1 - 300, franja.height)).crop((0, 0, x1 - x0, min(franja.height, 1022 - y0))), (x0, y0))
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.polygon(s(315, 330, 330, 318, 400, 309, 560, 305, 700, 309, 800, 318, 818, 330), fill=255)  # tapa (arriba)
d.rounded_rectangle(s(314, 322, 819, 502), radius=10 * E, fill=255)   # tapa
d.rounded_rectangle(s(313, 496, 819, 1040), radius=14 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
# el azul del mar que queda en los bordes se quita (azulado y conectado con el exterior)
rgb = np.asarray(im).astype(int)
azul = rgb[..., 2] - rgb[..., 0] > 50
alfa = np.asarray(a).copy()
fuera = alfa < 128
cand = Image.fromarray(np.where(azul | fuera, 255, 0).astype("uint8")).copy()
ImageDraw.floodfill(cand, (0, 0), 128)
quitar = Image.fromarray(np.where((np.asarray(cand) == 128) & ~fuera, 255, 0).astype("uint8"))
alfa[np.asarray(quitar.filter(ImageFilter.MaxFilter(3))) > 0] = 0
a = Image.fromarray(alfa).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "shiyaaka-snow-recorte.png"))
print(out.size)
