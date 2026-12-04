#!/usr/bin/env python3
"""Berry on Top: a la derecha de la caja (x >= 885) el fondo es blanco y se rellena solo;
la mitad izquierda del cupcake está delante de la caja y va con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "berry-on-top.jpg")).convert("RGB")
W, H = im.size
CORTE = 885

base = im.copy()
marca = (1, 254, 3)
for p in [(W - 1, 0), (W - 1, H - 1), (W - 1, 300), (W - 1, 800), (1000, H - 1), (1000, 0)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=14)
fondo = np.all(np.array(base) == marca, axis=-1)
auto = np.where(fondo, 0, 255).astype("uint8")
auto[:, :CORTE + 10] = 0
auto[1500:, :] = 0          # reflejo en el piso
auto[:350, :] = 0            # borde de la caja arriba

E = 2
m = Image.new("L", (W * E, H * E), 0)
s = lambda *v: [x * E for x in v]
ImageDraw.Draw(m).polygon(s(
    CORTE + 10, 352, 870, 350, 830, 352, 805, 355, 793, 368, 790, 395, 767, 410, 760, 440,
    735, 460, 720, 480, 722, 500, 742, 520, 763, 555, 780, 578, 800, 592, 760, 602, 735, 625,
    725, 655, 727, 700, 712, 722, 690, 735, 670, 750, 650, 800, 632, 850, 622, 900, 620, 960, 625, 1000,
    600, 1010, 582, 1040, 577, 1080, 586, 1087, 612, 1091, 617, 1100, 628, 1150, 640, 1250, 652, 1350, 666, 1430, 676, 1460,
    692, 1490, 720, 1500, CORTE + 10, 1500), fill=255)
mano = np.array(m.resize((W, H), Image.LANCZOS))
mano[:, CORTE + 10:] = 0
alfa = np.maximum(auto, mano)
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "berry-recorte.png"))
print(out.size)
