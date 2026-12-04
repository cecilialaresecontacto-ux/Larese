#!/usr/bin/env python3
"""Nautica Voyage Sport: caja en la mano, se recorta la caja con un polígono (sin el pulgar)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "nautica-voyage-sport.jpg")).convert("RGB")
W, H = im.size
E = 4
P = [(250, 695), (700, 498), (712, 512), (746, 618), (793, 700),
     (853, 800), (956, 1000), (944, 1040), (936, 1058), (596, 1300), (580, 1293),
     (560, 1262), (522, 1185), (492, 1110), (472, 1060), (445, 995), (415, 945), (395, 930),
     (350, 932), (305, 862), (265, 765)]
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([(x * E, y * E) for x, y in P], fill=255)
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "nautica-voyage-sport-recorte.png"))
print(out.size)
