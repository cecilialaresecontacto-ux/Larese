#!/usr/bin/env python3
"""Recorta los tres frascos (sin fondo, sin caja y sin reflejo) para el video estilo neón.
Uso: python3 herramientas/recortar_frascos.py  -> public/recortes/*.png"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ.parent / "black-friday-extendido"))
from crear_historia_favoritos import recortar  # noqa: E402

# archivo, recorte horizontal (0-1), alto máximo en px del recorte (para sacar el reflejo)
FRASCOS = {
    "bloody-hot": ("armaf-odyssey-bloody-hot.jpg", 0.0, 0.405, 790),
    "ring-my-bell": ("armaf-odyssey-ring-my-bell.jpg", 0.0, 0.44, None),
    "jalapeach-o": ("armaf-odyssey-jalapeach-o.jpg", 0.0, 1.0, 430),
}
for nombre, (archivo, x0, x1, alto) in FRASCOS.items():
    r = recortar(RAIZ / "public/productos" / archivo, x0, x1, umbral=12)
    if alto:
        r = r.crop((0, 0, r.width, alto))
        r = r.crop(r.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox())
    r.save(RAIZ / "public/recortes" / f"{nombre}.png")
    print(nombre, r.size)
