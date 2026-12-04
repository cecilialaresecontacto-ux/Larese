#!/usr/bin/env python3
"""Khamrah Mira (Lattafa): frasco en perspectiva sobre fondo rosado, recortado con un polígono."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "khamrah-mira.jpg")).convert("RGB")
W, H = im.size
E = 3
P = [(374, 512), (384, 500), (470, 476), (600, 440), (640, 430), (660, 432), (676, 446),
     (720, 515), (762, 582), (768, 600), (768, 790), (778, 810), (800, 840), (802, 1325),
     (790, 1336), (390, 1366), (372, 1360), (366, 1330), (366, 820), (370, 700), (372, 540)]
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([(x * E, y * E) for x, y in P], fill=255)
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "khamrah-mira-recorte.png"))
print(out.size)
