#!/usr/bin/env python3
"""Estuche Chloé (caja con flor): los productos están delante de la caja blanca,
así que van con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "chloe-set-flor.jpg")).convert("RGB")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(308, 205, 387, 290), radius=4 * E, fill=255)   # frasco
d.rounded_rectangle(s(323, 172, 377, 192), radius=3 * E, fill=255)   # tapa
d.polygon(s(288, 193, 300, 187, 322, 188, 345, 191, 370, 188, 392, 186, 410, 191,
            409, 199, 390, 202, 360, 204, 330, 205, 300, 203, 289, 200), fill=255)  # moño
d.rounded_rectangle(s(395, 213, 477, 291), radius=5 * E, fill=255)   # loción
d.rounded_rectangle(s(411, 189, 466, 216), radius=3 * E, fill=255)   # tapa loción
d.rounded_rectangle(s(482, 128, 500, 291), radius=3 * E, fill=255)   # mini
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "chloe-flor-recorte.png"))
print(out.size)
