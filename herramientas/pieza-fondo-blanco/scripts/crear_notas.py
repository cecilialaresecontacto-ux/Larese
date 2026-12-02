#!/usr/bin/env python3
"""
Post de perfume "con notas" para LARESE STORE, con fondo blanco.

Logo arriba, etiqueta en cursiva ("Perfume · Para él"), nombre grande, marca y tamaño,
producto a la izquierda y las notas (salida, corazón y fondo) a la derecha, precio,
botón y pie con WhatsApp y envíos. Todo en un color de acento que combina con el producto.

Uso:
    python3 crear_notas.py spec.json salida.png

Spec (JSON):
{
  "etiqueta": "Perfume · Para él",              # en cursiva
  "titulo": "Versace Eros",                      # grande, en mayúsculas
  "subtitulo": "Versace · Eau de Toilette 100 ml",
  "notas": {"salida": ["Menta", "Manzana verde"],
            "corazon": ["Haba tonka", "Geranio"],
            "fondo": ["Vainilla", "Cedro"]},
  "precio": 435000,
  "imagen": "foto.png",                          # ideal: fondo blanco o PNG recortado
  "color": "#123A44",                            # acento: logo, título, botón y pie
  "cta": "¡Pedí el tuyo!"
}
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from crear_pieza import (  # noqa: E402
    BLANCO, FUENTES, alto_linea, ancho_txt, capa_color, cargar_producto, fuente, guaranies,
    hex_a_rgb, icono_camion, icono_chat, logo_mascara, marca_de_agua, pegar_producto, txt,
    ENVIOS, WHATSAPP,
)

W, H = 1080, 1350


def playfair(tam, peso="Regular"):
    f = ImageFont.truetype(os.path.join(FUENTES, "playfair", "PlayfairDisplay.ttf"), int(tam))
    f.set_variation_by_name(peso)
    return f


def cursiva(tam):
    return ImageFont.truetype(os.path.join(FUENTES, "pinyon", "PinyonScript-Regular.ttf"), int(tam))


def poppins(tam, peso):
    return ImageFont.truetype(os.path.join(FUENTES, f"Poppins-{peso}.ttf"), int(tam))


def mezclar(c, blanco, k):
    """Aclara el color c hacia el blanco (k=0 igual, k=1 blanco)."""
    return tuple(int(v + (blanco - v) * k) for v in c)


def armar(spec):
    acento = hex_a_rgb(spec.get("color", "#2A1418"))
    suave = mezclar(acento, 255, 0.42)  # para etiquetas y subtítulo
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    cx = W / 2

    # marca de agua "larese" detrás del producto y las notas
    marca_de_agua(img, 760)

    # logo
    logo = logo_mascara("texto", 212)
    img.alpha_composite(capa_color(logo, acento), (int(cx - logo.width / 2), 56))
    d = ImageDraw.Draw(img)

    # etiqueta en cursiva
    y = 136
    fc = cursiva(58)
    txt(d, cx, y, spec.get("etiqueta", "Perfume"), fc, suave)

    # título
    y = 212
    titulo = spec["titulo"].upper()
    ft = poppins(84, "Bold")
    while ancho_txt(d, titulo, ft) > W - 90:
        ft = poppins(ft.size - 2, "Bold")
    txt(d, cx, y + (84 - ft.size) * 0.6, titulo, ft, acento)

    # subtítulo
    fs = poppins(26, "Medium")
    txt(d, cx, 312, spec.get("subtitulo", "").upper(), fs, suave, esp=26 * 0.08)

    # producto a la izquierda
    prod, ok = cargar_producto(spec.get("imagen"))
    if prod is not None:
        pegar_producto(img, prod, ok, (40, 400, 560, 1000))

    # notas a la derecha
    d = ImageDraw.Draw(img)
    x = 600
    y = 392
    fl = poppins(26, "SemiBold")
    fn = playfair(42, "Regular")
    secciones = [("SALIDA", "salida"), ("CORAZÓN", "corazon"), ("FONDO", "fondo")]
    notas = spec.get("notas", {})
    for i, (rotulo, clave) in enumerate(secciones):
        lista = notas.get(clave) or []
        if not lista:
            continue
        xx = x
        for ch in rotulo:  # rótulo con letras separadas
            d.text((xx, y), ch, font=fl, fill=suave)
            xx += d.textlength(ch, font=fl) + 26 * 0.16
        y += 46
        for n in lista[:2]:
            while ancho_txt(d, n, fn) > W - x - 40 and fn.size > 30:
                fn = playfair(fn.size - 2, "Regular")
            d.text((x, y), n, font=fn, fill=acento)
            y += 60
        if i < len(secciones) - 1:
            y += 14
            d.line((x, y, x + 70, y), fill=acento, width=2)
            y += 34

    # precio
    fp = poppins(72, "Regular")
    txt(d, cx, 1028, guaranies(spec.get("precio")) or "", fp, acento)

    # botón
    cta = spec.get("cta", "¡Pedí el tuyo!")
    fb = poppins(32, "SemiBold")
    bw = d.textlength(cta, font=fb) + 80
    by0, by1 = 1136, 1212
    d.rounded_rectangle((cx - bw / 2, by0, cx + bw / 2, by1), radius=(by1 - by0) / 2, fill=acento)
    a, b = fb.getmetrics()
    txt(d, cx, (by0 + by1) / 2 - (a + b) / 2, cta, fb, BLANCO)

    # pie con íconos
    fpie = poppins(26, "Medium")
    r = 26
    items = [(icono_chat, WHATSAPP), (icono_camion, ENVIOS)]
    sep = 48
    anchos = [2 * r + 16 + d.textlength(t, font=fpie) for _, t in items]
    xx = cx - (sum(anchos) + sep) / 2
    cy = 1264
    for (ic, t), aw in zip(items, anchos):
        d.ellipse((xx, cy - r, xx + 2 * r, cy + r), fill=acento)
        ic(d, xx + r, cy, r * 0.82)
        a, b = fpie.getmetrics()
        d.text((xx + 2 * r + 16, cy - (a + b) / 2), t, font=fpie, fill=acento)
        xx += aw + sep
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    ruta = os.path.abspath(sys.argv[1])
    with open(ruta, encoding="utf-8") as fh:
        spec = json.load(fh)
    if spec.get("imagen") and not os.path.isabs(spec["imagen"]):
        spec["imagen"] = os.path.join(os.path.dirname(ruta), spec["imagen"])
    armar(spec).save(sys.argv[2], "PNG")
    print(sys.argv[2])
