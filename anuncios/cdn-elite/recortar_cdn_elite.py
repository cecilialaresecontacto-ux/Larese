#!/usr/bin/env python3
"""Club de Nuit Elite: la foto tiene fondo de jardín, así que el frasco va con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "cdn-elite.jpg")).convert("RGB")
W, H = im.size
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(520, 189, 731, 343), radius=8 * E, fill=255)   # tapa
d.rectangle(s(547, 340, 700, 358), fill=255)                         # cuello
d.rounded_rectangle(s(522, 354, 727, 388), radius=10 * E, fill=255)  # aro
d.rounded_rectangle(s(415, 385, 838, 918), radius=24 * E, fill=255)  # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "cdn-elite-recorte.png"))
print(out.size)
