#!/usr/bin/env python3
"""Ghost Spectre: el frasco toca el borde de abajo de la foto, así que el recorte automático no corre.
Se rellena el fondo blanco desde las esquinas de arriba y los costados, y se guarda como PNG transparente."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "ghost-spectre.jpg")).convert("RGBA")
base = im.convert("RGB").copy()
W, H = base.size
marca = (1, 254, 3)
for p in [(0, 0), (W - 1, 0), (0, H - 1), (W - 1, H - 1), (W // 2, 0), (0, H // 2), (W - 1, H // 2)]:
    if base.getpixel(p) != marca:
        ImageDraw.floodfill(base, p, marca, thresh=34)
fondo = np.all(np.array(base) == marca, axis=-1)
# la tapa toca el borde de arriba y su brillo blanco se pierde con el relleno: se marca entera como frasco
fondo[2:178, 207:376] = False
alfa = Image.fromarray(np.where(fondo, 0, 255).astype("uint8"))
alfa = alfa.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.0))
im.putalpha(alfa)
im = im.crop(alfa.point(lambda v: 255 if v > 30 else 0).getbbox())
im.save(os.path.join(AQUI, "ghost-spectre-recorte.png"))
print(im.size)
