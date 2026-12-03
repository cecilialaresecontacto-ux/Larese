#!/usr/bin/env python3
"""Logo BauLen Beauty: viene sobre fondo negro. Se pasa a PNG transparente (se "despega" del negro)
y se separa en el nombre (BauLen BEAUTY, para arriba) y el monograma BL (para la marca de agua)."""
import os

import numpy as np
from PIL import Image

AQUI = os.path.dirname(os.path.abspath(__file__))
a = np.array(Image.open(os.path.join(AQUI, "baulen-logo-original.jpg")).convert("RGB")).astype(float)
alfa = np.clip((a.max(2) - 8) / 66, 0, 1)                  # el bordó tiene máximo ~74
color = np.clip(a / np.maximum(alfa, 1e-3)[..., None], 0, 255)
rgba = np.dstack([color, alfa * 255]).astype("uint8")
im = Image.fromarray(rgba, "RGBA")
im.crop((150, 745, 1102, 1082)).save(os.path.join(AQUI, "baulen-nombre.png"))
im.crop((340, 195, 915, 686)).save(os.path.join(AQUI, "baulen-monograma.png"))
im.crop(im.getbbox()).save(os.path.join(AQUI, "baulen-logo.png"))
