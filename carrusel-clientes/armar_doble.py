"""Dos opiniones juntas en una sola pieza (historia y post), mismo estilo bordo:
EXCELENTES RESEÑAS arriba, las dos capturas con borde blanco una debajo de la otra,
y abajo el botón y el pie de contacto.
Uso: python3 carrusel-clientes/armar_doble.py captura1.jpg captura2.jpg salida_prefijo
"""
import sys

from PIL import Image

import armar as A


def doble(rutas, formato):
    A.usar_formato(formato)
    W, H = A.W, A.H
    img = A.base(3)
    A.titulo_resenas(img)
    historia = formato == "historia"
    top = A.F["top"] - (20 if historia else 40)
    bottom = A.F["bottom"] if historia else 130
    hueco = 46
    fotos = [Image.open(r).convert("RGB") for r in rutas]
    ancho = W - (110 if historia else 190)
    # alto disponible repartido según la proporción de cada captura
    alto_total = H - top - bottom - hueco - 4 * A.BORDE
    altos = [ancho * f.height / f.width for f in fotos]
    k = min(1.0, alto_total / sum(altos))
    cajas = [A.marco(f, ancho * k, altos[i] * k) for i, f in enumerate(fotos)]
    usado = sum(c.height - 2 * p for c, p in cajas) + hueco
    y = top + (H - top - bottom - usado) / 2
    for c, p in cajas:
        img.alpha_composite(c, (int(W / 2 - c.width / 2), int(y - p)))
        y += c.height - 2 * p + hueco
    A.cg.brillos(img, [(20, 90, 90, 300, 2), (W - 90, 90, W - 20, 300, 2),
                       (20, H - 330, 80, H - 140, 1), (W - 80, H - 330, W - 20, H - 140, 1)], semilla=11)
    if historia:
        yb = A.cg.boton_blanco(img, W / 2, H - 440, "Pedí el tuyo por WhatsApp", 38) + 50
        A.cg.pie(img, yb, 28)
    A.pie_texto(img, "OPINIONES DE NUESTROS CLIENTES")
    A.usar_formato("post")
    return img


if __name__ == "__main__":
    a, b, pref = sys.argv[1:4]
    for fmt in ("post", "historia"):
        doble([a, b], fmt).convert("RGB").save(f"{pref}-{fmt}.png")
