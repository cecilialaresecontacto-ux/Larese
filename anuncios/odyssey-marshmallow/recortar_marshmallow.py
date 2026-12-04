#!/usr/bin/env python3
"""Odyssey Marshmallow: fondo rosa. Se quita el rosa (por color, rellenando desde afuera) dentro
de un contorno a mano del frasco, así no entran los marshmallows."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "odyssey-marshmallow.jpg")).convert("RGB")
W, H = im.size
E = 4
m = Image.new("L", (W * E, H * E), 0)
ImageDraw.Draw(m).polygon([v * E for v in (
    186, 86, 330, 86, 332, 98, 345, 100, 345, 147, 335, 152, 330, 162, 322, 168, 329, 170,
    332, 352, 160, 352, 157, 210, 158, 171, 172, 167, 182, 150, 186, 140)], fill=255)
contorno = np.asarray(m.resize((W, H), Image.LANCZOS)) > 128

rgb = np.asarray(im).astype(int)
rosa = (rgb[..., 0] - rgb[..., 1] > 26) & (rgb[..., 0] - rgb[..., 2] > 0)
cand = Image.fromarray(np.where(rosa | ~contorno, 255, 0).astype("uint8")).copy()
ImageDraw.floodfill(cand, (0, 0), 128)
alfa = np.where((np.asarray(cand) == 128) | ~contorno, 0, 255).astype("uint8")
a = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3))
a = a.filter(ImageFilter.GaussianBlur(0.6))
out = im.convert("RGBA")
out.putalpha(a)
out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
out.save(os.path.join(AQUI, "marshmallow-recorte.png"))
print(out.size)
