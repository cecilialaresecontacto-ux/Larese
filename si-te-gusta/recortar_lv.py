#!/usr/bin/env python3
"""Stellar Times: la foto de fondo blanco (lv-stellar-times-1.png) se pasó por el quitafondos de Pletor
(lv-stellar-times-1-sinfondo.png). Ese recorte deja el vidrio semitransparente y un brillo abajo:
acá el vidrio queda opaco y lo demás se va."""
import os

import numpy as np
from PIL import Image, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
p = Image.open(os.path.join(AQUI, "lv-stellar-times-1-sinfondo.png")).convert("RGBA")
a = np.array(p)
alfa = np.where(a[..., 3] > 110, 255, 0).astype("uint8")
m = Image.fromarray(alfa).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1.2))
p.putalpha(m)
p = p.crop(m.point(lambda v: 255 if v > 30 else 0).getbbox())
p.save(os.path.join(AQUI, "lv-stellar-times-recorte.png"))
print(p.size)
