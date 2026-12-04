#!/usr/bin/env python3
"""Taif (Riffs): foto ambientada bajo el agua, frasco con máscara a mano."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(AQUI, "taif.jpg")).convert("RGB")
W, H = im.size
E = 3
FORMAS = [
    ("ellipse", (713, 331, 882, 487)),                                   # esfera
    ("polygon", (705, 492, 740, 485, 790, 488, 845, 485, 888, 487, 885, 505, 860, 525,
                 820, 545, 760, 545, 725, 525)),                         # collar dorado
    ("polygon", (700, 538, 880, 538, 915, 545, 930, 560, 942, 580, 954, 620, 962, 665,
                 962, 705, 953, 725, 942, 745, 936, 765, 936, 965, 928, 995, 900, 1003,
                 700, 1003, 664, 995, 653, 965, 651, 765, 636, 745, 630, 700, 633, 625,
                 645, 588, 660, 566, 680, 552)),  # frasco
]


def mascara():
    m = Image.new("L", (W * E, H * E), 0)
    d = ImageDraw.Draw(m)
    for tipo, pts in FORMAS:
        getattr(d, tipo)([v * E for v in pts], fill=255)
    return m.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8))


if __name__ == "__main__":
    a = mascara()
    # el fondo azul que queda en los bordes (hombros y costados) se quita: píxeles azulados
    # conectados con el exterior de la máscara (relleno desde la esquina)
    rgb = np.asarray(im).astype(int)
    oscuro = (rgb.max(axis=-1) < 125) & (rgb[..., 2] >= rgb[..., 0] - 10)
    azul = ((rgb[..., 2] > rgb[..., 0] + 10) & (rgb[..., 2] > rgb[..., 1] - 25)) | oscuro
    alfa = np.asarray(a).copy()
    fuera = alfa < 128
    cand = Image.fromarray(np.where(azul | fuera, 255, 0).astype("uint8")).copy()
    ImageDraw.floodfill(cand, (0, 0), 128)
    quitar = (np.asarray(cand) == 128) & ~fuera
    q = Image.fromarray(np.where(quitar, 255, 0).astype("uint8")).filter(ImageFilter.MaxFilter(3))
    alfa[np.asarray(q) > 0] = 0
    a = Image.fromarray(alfa).filter(ImageFilter.GaussianBlur(0.7))
    out = im.convert("RGBA")
    out.putalpha(a)
    out = out.crop(a.point(lambda v: 255 if v > 30 else 0).getbbox())
    out.save(os.path.join(AQUI, "taif-recorte.png"))
    print(out.size)
