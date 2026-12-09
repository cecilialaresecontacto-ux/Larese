"""Pasa el fondo gris claro de la foto a blanco puro (sin recortar) y guarda un PNG con
transparencia suave, para que la foto se funda con el fondo blanco de la pieza."""
import sys
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ent, sal = sys.argv[1], sys.argv[2]
im = Image.open(ent).convert("RGB")
a = np.asarray(im).astype(float)
# fondo estimado: máximo local grande y suavizado (sigue la luz del fondo)
lum = a.max(axis=2)
r = max(a.shape[:2]) // 12
fondo = ndimage.maximum_filter(lum, size=r)
fondo = ndimage.gaussian_filter(fondo, r / 2)
fondo = np.maximum(fondo, 200)
out = np.clip(a * 255.0 / fondo[..., None], 0, 255)
# alfa: lo casi blanco se vuelve transparente, con borde suave
dif = 255 - out.min(axis=2)
alfa = np.clip((dif - 4) / 18, 0, 1)
# bordes de la foto: se desvanecen para que no quede ninguna línea recta
H, W = alfa.shape
m = int(min(H, W) * 0.14)
yy = np.minimum(np.arange(H), np.arange(H)[::-1])[:, None]
xx = np.minimum(np.arange(W), np.arange(W)[::-1])[None, :]
borde = np.clip(np.minimum(yy, xx) / m, 0, 1) ** 1.5
alfa = alfa * borde * 255
rgba = np.dstack([out, alfa]).astype("uint8")
Image.fromarray(rgba, "RGBA").save(sal)
