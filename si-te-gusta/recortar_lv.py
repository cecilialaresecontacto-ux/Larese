#!/usr/bin/env python3
"""Stellar Times: la foto (lv-stellar-times-2.png) se pasó por el quitafondos de Pletor
(lv-stellar-times-2-sinfondo.png). Ese recorte deja el vidrio semitransparente y un resto
de sombra abajo: acá el vidrio queda opaco y la sombra se va."""
import os

import numpy as np
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
p = Image.open(os.path.join(AQUI, "lv-stellar-times-2-sinfondo.png")).convert("RGBA")
a = np.array(p)
alfa = np.where(a[..., 3] > 110, 255, 0).astype("uint8")
m = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
p.putalpha(m)
p = p.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
p.save(os.path.join(AQUI, "lv-stellar-times-recorte.png"))
print(p.size)

# La sombra de la foto original apaga la parte de abajo del vidrio (queda grisácea).
# Se le devuelve el color durazno: más saturación (y un poco de brillo) a medida que baja.
hsv = np.array(p.convert("RGB").convert("HSV")).astype(float)
H = hsv.shape[0]
y = np.arange(H)[:, None]
t = np.clip((y - 0.58 * H) / (0.22 * H), 0, 1)                      # 0 arriba, 1 en la zona gris
t = t * (1 - 0.7 * np.clip((y - 0.90 * H) / (0.06 * H), 0, 1))      # la base ya tiene color: menos
hsv[..., 1] = np.clip(hsv[..., 1] * (1 + 1.3 * t), 0, 255)
hsv[..., 2] = np.clip(hsv[..., 2] * (1 + 0.07 * t), 0, 255)
rgb = Image.fromarray(hsv.astype("uint8"), "HSV").convert("RGB").convert("RGBA")
rgb.putalpha(p.getchannel("A"))
rgb.save(os.path.join(AQUI, "lv-stellar-times-recorte.png"))
