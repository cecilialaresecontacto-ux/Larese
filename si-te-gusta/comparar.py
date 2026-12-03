#!/usr/bin/env python3
"""
Una comparación suelta "Si te gusta ESTE / Amarás ESTE": sale siempre el post y la historia.

Uso:
    python3 si-te-gusta/comparar.py par.json salida
        -> salida.png (post 1080x1350) y salida-historia.png (1080x1920)

par.json:
{
  "original": {"nombre": "Torino21", "marca": "Xerjoff", "imagen": "xerjoff-torino21.jpg"},
  "dupe":     {"nombre": "Hawas Verde", "marca": "Rasasi", "imagen": "hawas-verde-recorte.png"},
  "precio": 185600
}
Las imágenes se buscan al lado del par.json.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crear_comparacion import slide, slide_historia  # noqa: E402

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    ruta = os.path.abspath(sys.argv[1])
    with open(ruta, encoding="utf-8") as fh:
        par = json.load(fh)
    for lado in ("original", "dupe"):
        if not os.path.isabs(par[lado]["imagen"]):
            par[lado]["imagen"] = os.path.join(os.path.dirname(ruta), par[lado]["imagen"])
    salida = sys.argv[2][:-4] if sys.argv[2].endswith(".png") else sys.argv[2]
    slide(par).save(salida + ".png", "PNG")
    slide_historia(par).save(salida + "-historia.png", "PNG")
    print(salida + ".png")
    print(salida + "-historia.png")
