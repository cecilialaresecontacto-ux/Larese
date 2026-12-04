#!/usr/bin/env python3
"""Qaed Al Fursan: solo está la caja (en la mano), se recorta la caja con un polígono."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "qaed-al-fursan.jpg")).convert("RGB")
W, H = im.size
E = 3
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([v * E for v in (159, 417, 658, 428, 652, 1098, 165, 1098)], fill=255)
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "qaed-recorte.png"))
print(out.size)
