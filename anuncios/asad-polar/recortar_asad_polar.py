#!/usr/bin/env python3
"""Asad Polar (Lattafa): frasco blanco entre nieve, recortado con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "asad-polar.jpg")).convert("RGB")
W, H = im.size
E = 3


def s(*v):
    return [x * E for x in v]


m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
d.rounded_rectangle(s(389, 512, 749, 742), radius=10 * E, fill=255)    # tapa
d.rounded_rectangle(s(393, 735, 752, 1400), radius=36 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "asad-polar-recorte.png"))
print(out.size)
