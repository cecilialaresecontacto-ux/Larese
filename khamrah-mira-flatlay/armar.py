#!/usr/bin/env python3
"""Khamrah Mira en flat lay (frasco acostado entre sus notas) con el logo de LARESE STORE.

El fondo con los ingredientes (grosella roja, jazmín, castañas, vainilla, tonka, canela, cacao y
mandarina, las notas reales del perfume) se generó con IA dejando el centro libre. Encima se pega la
foto real del frasco, así la etiqueta sale exacta, con una sombra suave hacia abajo a la derecha.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
import crear_pieza as cp  # noqa: E402

GRANATE = (66, 10, 16)
frasco, ok = cp.cargar_producto(os.path.join(AQUI, "frasco.webp"))
assert ok


def armar(fondo, tam, alto_frasco, centro, logo_ancho, logo_y, salida, placa=False):
    img = Image.open(os.path.join(AQUI, fondo)).convert("RGB").resize(tam, Image.LANCZOS).convert("RGBA")
    f = frasco.resize((round(frasco.width * alto_frasco / frasco.height), alto_frasco), Image.LANCZOS)
    x, y = round(centro[0] - f.width / 2), round(centro[1] - f.height / 2)
    # sombra: la luz viene de arriba a la izquierda
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    negra = Image.new("RGBA", f.size, (60, 30, 10, 0))
    negra.putalpha(f.getchannel("A").point(lambda v: int(v * 0.55)))
    sombra.alpha_composite(negra, (x + 26, y + 30))
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(22)))
    img.alpha_composite(f, (x, y))
    logo = cp.logo_mascara("texto", logo_ancho)
    if placa:  # placa crema debajo del logo cuando los ingredientes llegan arriba
        lx = tam[0] / 2
        capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
        caja = (lx - logo.width / 2 - 34, logo_y - 18, lx + logo.width / 2 + 34, logo_y + logo.height + 18)
        sombra_p = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sombra_p).rounded_rectangle(tuple(v + o for v, o in zip(caja, (4, 8, 4, 8))), radius=999, fill=(60, 30, 10, 90))
        img.alpha_composite(sombra_p.filter(ImageFilter.GaussianBlur(10)))
        ImageDraw.Draw(capa).rounded_rectangle(caja, radius=999, fill=(250, 242, 234, 245))
        img.alpha_composite(capa)
    img.alpha_composite(cp.capa_color(logo, GRANATE), (round(tam[0] / 2 - logo.width / 2), logo_y))
    img.convert("RGB").save(os.path.join(AQUI, salida))


armar("fondo-post.png", (1080, 1350), 760, (565, 700), 190, 40, "khamrah-mira-post.png", placa=True)
armar("fondo-historia.png", (1080, 1920), 860, (560, 990), 230, 190, "khamrah-mira-historia.png")
print("listo")
