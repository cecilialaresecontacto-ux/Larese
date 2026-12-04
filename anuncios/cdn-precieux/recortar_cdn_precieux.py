#!/usr/bin/env python3
"""Club de Nuit Précieux I (Armaf): frasco negro rectangular, recortado con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "cdn-precieux.jpg")).convert("RGB")
W, H = im.size
E = 3


def s(*v):
    return [x * E for x in v]


m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
d.rounded_rectangle(s(447, 148, 675, 372), radius=10 * E, fill=255)    # tapa
d.rounded_rectangle(s(319, 349, 560, 420), radius=8 * E, fill=255)    # hombro izquierdo
d.rounded_rectangle(s(319, 366, 797, 1064), radius=10 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "cdn-precieux-recorte.png"))
print(out.size)
