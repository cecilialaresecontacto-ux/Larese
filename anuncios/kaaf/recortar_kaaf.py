#!/usr/bin/env python3
"""Kaaf: tapa blanca y vidrio celeste sobre blanco, así que el frasco va con máscara a mano
(sin la caja de la izquierda)."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "kaaf.jpg")).convert("RGB")
W, H = im.size
E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(352, 71, 568, 91), radius=8 * E, fill=255)    # borde de la tapa
d.rectangle(s(373, 85, 543, 216), fill=255)                          # tapa
d.rectangle(s(378, 212, 542, 230), fill=255)                         # aro dorado
d.rounded_rectangle(s(372, 226, 544, 601), radius=16 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "kaaf-recorte.png"))
print(out.size)
