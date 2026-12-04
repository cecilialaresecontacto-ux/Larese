#!/usr/bin/env python3
"""The One EDP (tester): foto ambientada, así que el frasco va con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "the-one-tester.jpg")).convert("RGB")
W, H = im.size
E = 3
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.polygon(s(284, 215, 290, 211, 723, 211, 724, 298, 383, 313, 285, 299), fill=255)   # tapa
d.rectangle(s(430, 305, 580, 352), fill=255)                                        # cuello
d.rounded_rectangle(s(417, 348, 596, 379), radius=6 * E, fill=255)                  # aro
d.polygon(s(250, 386, 256, 376, 420, 371, 600, 371, 752, 373, 758, 382, 757, 708, 750, 716,
            352, 750, 340, 747, 258, 717, 252, 707), fill=255)                      # frasco
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "the-one-tester-recorte.png"))
print(out.size)
