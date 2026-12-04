#!/usr/bin/env python3
"""Angham (Lattafa): solo está la caja en la mano, se recorta la caja con un polígono."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "angham.jpg")).convert("RGB")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([v * E for v in (92, 224, 305, 227, 305, 543, 93, 545)], fill=255)
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.4))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "angham-recorte.png"))
print(out.size)
