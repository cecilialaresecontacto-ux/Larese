#!/usr/bin/env python3
"""Mediterráneo (Antonio Banderas) tester: solo el frasco, recortado con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "mediterraneo-tester.jpg")).convert("RGB")
W, H = im.size
E = 3
FRASCO = [(622, 715), (628, 690), (642, 672), (668, 659), (720, 651), (770, 648), (940, 648), (1010, 652),
          (1050, 660), (1072, 673), (1084, 692), (1088, 712), (1088, 740), (1080, 800), (1071, 900), (1058, 1000), (1049, 1100),
          (1041, 1150), (1032, 1200), (1010, 1230), (950, 1252), (850, 1268), (750, 1258),
          (680, 1235), (640, 1212), (620, 1190)]
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
d.polygon([(x * E, y * E) for x, y in FRASCO], fill=255)
d.rounded_rectangle([767 * E, 456 * E, 954 * E, 660 * E], radius=14 * E, fill=255)  # tapa
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.7))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "mediterraneo-tester-recorte.png"))
print(out.size)
