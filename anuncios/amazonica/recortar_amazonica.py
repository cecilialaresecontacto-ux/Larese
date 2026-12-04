#!/usr/bin/env python3
"""Rayhaan Amazonica: frasco cuadrado con tapa dorada, recortado con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "amazonica.jpg")).convert("RGB")
W, H = im.size
E = 3


def s(*v):
    return [x * E for x in v]


m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
d.rounded_rectangle(s(531, 129, 721, 356), radius=6 * E, fill=255)    # tapa
d.rounded_rectangle(s(366, 364, 886, 1002), radius=16 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
# un pétalo de magnolia tapa la esquina inferior izquierda: se espeja la esquina derecha
tira = im.crop((842, 850, 887, 1003)).transpose(Image.FLIP_LEFT_RIGHT)
im.paste(tira, (365, 850))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "amazonica-recorte.png"))
print(out.size)
