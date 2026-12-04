#!/usr/bin/env python3
"""Coco Mademoiselle: foto ambientada, frasco con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "coco-mademoiselle.jpg")).convert("RGB")
W, H = im.size
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.polygon(s(760, 296, 985, 296, 1014, 330, 1014, 368, 990, 400, 755, 400, 730, 368, 730, 330),
          fill=255)                                                    # tapa de cristal
d.rounded_rectangle(s(777, 398, 958, 455), radius=20 * E, fill=255)    # collar
d.rectangle(s(795, 450, 936, 504), fill=255)                           # aro dorado
d.rounded_rectangle(s(646, 500, 1083, 1043), radius=16 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "coco-recorte.png"))
print(out.size)
