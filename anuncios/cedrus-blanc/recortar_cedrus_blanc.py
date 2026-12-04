#!/usr/bin/env python3
"""Cedrus Blanc (Rayhaan): solo está la caja en la mano, se recorta la caja con un polígono."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "cedrus-blanc.jpg")).convert("RGB")
W, H = im.size
E = 4
P = [(181, 397), (680, 396), (674, 600), (667, 800), (663, 1000), (661, 1121), (188, 1119),
     (188, 800), (185, 600)]
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([(x * E, y * E) for x, y in P], fill=255)
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "cedrus-blanc-recorte.png"))
print(out.size)
