#!/usr/bin/env python3
"""Haramain Amber Oud Dubai Night (Al Haramain): caja en la mano, recortada con un polígono."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "amber-oud-dubai-night.jpg")).convert("RGB")
W, H = im.size
E = 4
P = [(143, 492), (658, 501), (651, 1171), (148, 1188)]
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([(x * E, y * E) for x, y in P], fill=255)
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "amber-oud-dubai-night-recorte.png"))
print(out.size)
