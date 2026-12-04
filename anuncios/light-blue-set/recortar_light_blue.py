#!/usr/bin/env python3
"""Estuche Light Blue Pour Homme: los productos están delante de la caja, así que se recortan
con máscaras a mano (frasco, crema y mini)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "dg-light-blue-set.jpg")).convert("RGBA")
W, H = im.size
E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
# frasco
d.rounded_rectangle(s(536, 546, 644, 656), radius=4 * E, fill=255)    # tapa
d.rectangle(s(548, 654, 631, 670), fill=255)                          # anillo
d.rounded_rectangle(s(472, 667, 707, 860), radius=66 * E, fill=255)   # hombros
d.rounded_rectangle(s(472, 760, 707, 975), radius=10 * E, fill=255)   # base
# crema
d.polygon(s(741, 566, 884, 566, 875, 700, 858, 918, 766, 918, 753, 760, 750, 700, 746, 640), fill=255)
d.rounded_rectangle(s(777, 915, 842, 974), radius=3 * E, fill=255)
# mini
d.rounded_rectangle(s(910, 502, 974, 975), radius=4 * E, fill=255)
m = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
im.putalpha(m)
im = im.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
im.save(os.path.join(AQUI, "light-blue-recorte.png"))
print(im.size)
