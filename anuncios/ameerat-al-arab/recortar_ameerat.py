#!/usr/bin/env python3
"""Ameerat Al Arab: el frasco está apoyado contra la caja, así que va con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "ameerat-al-arab.jpg")).convert("RGB")
W, H = im.size
E = 6
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.rounded_rectangle(s(361, 152, 421, 211), radius=4 * E, fill=255)   # tapa dorada
d.ellipse(s(364, 141, 418, 168), fill=255)                           # cúpula de la tapa
d.rectangle(s(368, 205, 414, 224), fill=255)                         # cuello
d.rounded_rectangle(s(315, 221, 465, 461), radius=6 * E, fill=255)   # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.5))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "ameerat-recorte.png"))
print(out.size)
