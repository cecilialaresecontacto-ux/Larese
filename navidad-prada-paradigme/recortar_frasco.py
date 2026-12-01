#!/usr/bin/env python3
"""Recorta el frasco de Prada Paradigme (está pegado a la caja, a la derecha).
El frasco es simétrico: el borde izquierdo se detecta contra el blanco y el derecho se espeja."""
import sys
import numpy as np
from PIL import Image, ImageFilter

src = Image.open(sys.argv[1]).convert("RGB")
out = sys.argv[2]
ESC = 2
a = np.asarray(src).astype(int)
dif = np.abs(a - 255).sum(2)

# centro: la tapa (filas 190-260) se ve entera sobre blanco
xs = [np.where(dif[y, :360] > 40)[0] for y in range(190, 260)]
cx = np.mean([(f[0] + f[-1]) / 2 for f in xs])

y0, y1 = 170, 660
x0, x1 = 120, 380
mask = np.zeros(a.shape[:2], np.uint8)
for y in range(y0, y1):
    f = np.where(dif[y, :360] > 40)[0]
    if len(f) < 3:
        continue
    izq = f[0]
    der = min(2 * cx - izq, 370)
    mask[y, izq:int(round(der)) + 1] = 255

m = Image.fromarray(mask).crop((x0, y0, x1, y1))
im = src.crop((x0, y0, x1, y1))
W, H = im.size
im = im.resize((W * ESC, H * ESC), Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2, percent=70, threshold=2))
m = m.resize((W * ESC, H * ESC), Image.LANCZOS).filter(ImageFilter.GaussianBlur(1.2))
im.putalpha(m)
im = im.crop(im.getbbox())
im.save(out)
print("centro", cx, "tamaño", im.size)
