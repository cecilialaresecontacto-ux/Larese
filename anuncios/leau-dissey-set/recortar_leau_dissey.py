#!/usr/bin/env python3
"""Estuche L'Eau d'Issey: frasco esmerilado y crema blancos sobre blanco y delante de la caja,
así que todo va con máscara a mano."""
import os

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "leau-dissey-set.jpg")).convert("RGB")
W, H = im.size
E = 4
m = Image.new("L", (W * E, H * E), 0)
d = ImageDraw.Draw(m)
s = lambda *v: [x * E for x in v]
d.ellipse(s(141, 9, 191, 59), fill=255)                                    # bolita
d.polygon(s(146, 50, 187, 50, 214, 306, 105, 306), fill=255)               # cono plateado
d.polygon(s(103, 302, 213, 302, 220, 400, 228, 500, 237, 600, 247, 700, 253, 800, 257, 860, 253, 886, 240, 896, 80, 896, 64, 886, 60, 860),
          fill=255)                                                         # frasco
d.polygon(s(621, 317, 841, 317, 839, 385, 815, 768, 664, 768, 659, 700, 652, 600, 648, 500, 640, 400), fill=255)  # crema
d.rounded_rectangle(s(667, 758, 796, 882), radius=14 * E, fill=255)        # tapa crema
a = m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.6))
rgba = im.convert("RGBA")
rgba.putalpha(a)
frasco = rgba.crop((0, 0, 400, H))
crema = rgba.crop((560, 0, W, H))
frasco = frasco.crop(frasco.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox())
crema = crema.crop(crema.getchannel("A").point(lambda v: 255 if v > 30 else 0).getbbox())
SEP = 30
out = Image.new("RGBA", (frasco.width + SEP + crema.width, frasco.height), (0, 0, 0, 0))
out.alpha_composite(frasco, (0, 0))
out.alpha_composite(crema, (frasco.width + SEP, frasco.height - crema.height - 10))
out.save(os.path.join(AQUI, "leau-dissey-recorte.png"))
print(out.size)
