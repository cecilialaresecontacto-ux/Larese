#!/usr/bin/env python3
"""
Post de perfume "con notas" para LARESE STORE, con fondo blanco.

Logo arriba, etiqueta en cursiva ("Perfume · Para él"), nombre grande, marca y tamaño,
producto a la izquierda y las notas (salida, corazón y fondo) a la derecha, precio,
botón y pie con WhatsApp y envíos. Todo en un color de acento que combina con el producto.

Uso:
    python3 crear_notas.py spec.json salida.png               # post 1080x1350
    python3 crear_notas.py spec.json historia salida.png      # historia 1080x1920

Spec (JSON):
{
  "etiqueta": "Perfume · Para él",              # en cursiva
  "titulo": "Versace Eros",                      # grande, en mayúsculas
  "subtitulo": "Versace · Eau de Toilette 100 ml",
  "notas": {"salida": ["Menta", "Manzana verde"],
            "corazon": ["Haba tonka", "Geranio"],
            "fondo": ["Vainilla", "Cedro"]},
  "secciones": [["INCLUYE", ["True Oud", "Gold Incense"]], ...],   # opcional: en vez de "notas",
                                                 # hasta 3 bloques con rótulo propio (estuches con varios perfumes)
  "precio": 435000,
  "precio_antes": 480000,                        # opcional: precio anterior, dorado y tachado
  "color_antes": "#B08A3E",                      # opcional: color del precio anterior
  "precio_nota": "Por unidad: Gs. 140.800",      # opcional: línea chica debajo del precio
  "imagen": "foto.png",                          # ideal: fondo blanco o PNG recortado
  "color": "#123A44",                            # acento: logo, título, botón y pie
  "cta": "¡Pedí el tuyo!",
  "marca": {"logo": "logo.png", "monograma": "mono.png",   # opcional: pieza para OTRA tienda
            "whatsapp": "0981 000 000"}                     # (cambia logo, marca de agua y número)
}
Las rutas de "imagen" y de "marca" son relativas al spec.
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

# posiciones por formato (la historia deja libres arriba y abajo las zonas que tapa la app)
MEDIDAS = {
    "post": dict(size=(1080, 1350), agua=760, logo=56, etiqueta=136, titulo=212, sub=312,
                 prod=(40, 400, 560, 1000), notas=392, rot=26, nota=42, paso=60, precio=1028,
                 boton=1136, pie=1264),
    "historia": dict(size=(1080, 1920), agua=960, logo=190, etiqueta=272, titulo=352, sub=456,
                     prod=(40, 560, 560, 1280), notas=560, rot=28, nota=46, paso=68, precio=1300,
                     boton=1418, pie=1556),
}
W = 1080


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


def armar(spec, formato="post"):
    M = MEDIDAS[formato]
    H = M["size"][1]
    acento = hex_a_rgb(spec.get("color", "#2A1418"))
    suave = mezclar(acento, 255, 0.42)  # para etiquetas y subtítulo
    img = Image.new("RGBA", (W, H), (255, 255, 255, 255))
    cx = W / 2

    # marca de agua "larese" detrás del producto y las notas
    otra = spec.get("marca")  # para otra tienda: {"logo", "monograma", "whatsapp"} (ver arriba)
    if otra and otra.get("monograma"):
        mono = Image.open(otra["monograma"]).convert("RGBA")
        k = 760 / mono.height
        mono = mono.resize((int(mono.width * k), 760), Image.LANCZOS)
        img.alpha_composite(capa_color(mono.getchannel("A"), (0, 0, 0), 0.035),
                            (int(W / 2 - mono.width / 2), int(M["agua"] - 380)))
    elif not otra:
        marca_de_agua(img, M["agua"])

    # logo
    if otra and otra.get("logo"):
        # logo propio con sus colores, apoyado justo arriba de la etiqueta
        logo = Image.open(otra["logo"]).convert("RGBA")
        alto = 96 if formato == "historia" else 76
        logo = logo.resize((int(logo.width * alto / logo.height), alto), Image.LANCZOS)
        img.alpha_composite(logo, (int(cx - logo.width / 2), M["etiqueta"] - alto - 30))
    else:
        logo = logo_mascara("texto", 212)
        img.alpha_composite(capa_color(logo, acento), (int(cx - logo.width / 2), M["logo"]))
    d = ImageDraw.Draw(img)

    # etiqueta en cursiva
    y = M["etiqueta"]
    fc = cursiva(58)
    txt(d, cx, y, spec.get("etiqueta", "Perfume"), fc, suave)

    # título
    y = M["titulo"]
    titulo = spec["titulo"].upper()
    ft = poppins(84, "Bold")
    while ancho_txt(d, titulo, ft) > W - 90:
        ft = poppins(ft.size - 2, "Bold")
    txt(d, cx, y + (84 - ft.size) * 0.6, titulo, ft, acento)

    # subtítulo
    fs = poppins(26, "Medium")
    txt(d, cx, M["sub"], spec.get("subtitulo", "").upper(), fs, suave, esp=26 * 0.08)

    # producto a la izquierda
    prod, ok = cargar_producto(spec.get("imagen"))
    if prod is not None:
        pegar_producto(img, prod, ok, M["prod"])

    # notas a la derecha
    d = ImageDraw.Draw(img)
    x = 600
    fl = poppins(M["rot"], "SemiBold")
    fn = playfair(M["nota"], "Regular")
    if spec.get("secciones"):  # rótulos propios: [[rótulo, [nota, ...]], ...]
        notas = {str(i): lista for i, (_, lista) in enumerate(spec["secciones"][:3])}
        secciones = [(r.upper(), str(i)) for i, (r, _) in enumerate(spec["secciones"][:3])]
    else:
        secciones = [("SALIDA", "salida"), ("CORAZÓN", "corazon"), ("FONDO", "fondo")]
        notas = spec.get("notas", {})
    # con menos de 2 notas por sección la columna es más corta: se centra con el frasco
    def alto_bloque(cuantas):
        hs = [M["rot"] * 1.77 + M["paso"] * c for c in cuantas if c]
        return sum(hs) + 48 * (len(hs) - 1)
    reales = [min(2, len(notas.get(k) or [])) for _, k in secciones]
    y = M["notas"] + (alto_bloque([2] * len(secciones)) - alto_bloque(reales)) / 2
    for i, (rotulo, clave) in enumerate(secciones):
        lista = notas.get(clave) or []
        if not lista:
            continue
        xx = x
        for ch in rotulo:  # rótulo con letras separadas
            d.text((xx, y), ch, font=fl, fill=suave)
            xx += d.textlength(ch, font=fl) + 26 * 0.16
        y += M["rot"] * 1.77
        for n in lista[:2]:
            while ancho_txt(d, n, fn) > W - x - 40 and fn.size > 30:
                fn = playfair(fn.size - 2, "Regular")
            d.text((x, y), n, font=fn, fill=acento)
            y += M["paso"]
        if i < len(secciones) - 1:
            y += 14
            d.line((x, y, x + 70, y), fill=acento, width=2)
            y += 34

    # con "precio_nota" se hace lugar para una línea chica debajo del precio
    if spec.get("precio_nota"):
        M = dict(M, precio=M["precio"] - 14, boton=M["boton"] + 14, pie=M["pie"] + 8)
    # precio (con "precio_antes" se muestra a la izquierda, más chico, dorado y tachado)
    fp = poppins(72, "Regular")
    precio = guaranies(spec.get("precio")) or ""
    antes = guaranies(spec.get("precio_antes"))
    if antes:
        fa = poppins(40, "Regular")
        dorado = hex_a_rgb(spec.get("color_antes", "#B08A3E"))
        wa, wp, gap = d.textlength(antes, font=fa), d.textlength(precio, font=fp), 30
        x0 = cx - (wa + gap + wp) / 2
        base = M["precio"] + fp.getmetrics()[0]            # línea de base común
        ya = base - fa.getmetrics()[0]
        d.text((x0, ya), antes, font=fa, fill=dorado)
        t = fa.getbbox("0")
        ymid = ya + (t[1] + t[3]) / 2
        d.line((x0 - 4, ymid, x0 + wa + 4, ymid), fill=dorado, width=3)
        d.text((x0 + wa + gap, M["precio"]), precio, font=fp, fill=acento)
    else:
        txt(d, cx, M["precio"], precio, fp, acento)

    if spec.get("precio_nota"):
        fnota = poppins(28, "Medium")
        txt(d, cx, M["precio"] + 90, spec["precio_nota"], fnota, suave)

    # botón
    cta = spec.get("cta", "¡Pedí el tuyo!")
    fb = poppins(32, "SemiBold")
    bw = d.textlength(cta, font=fb) + 80
    by0, by1 = M["boton"], M["boton"] + 76
    d.rounded_rectangle((cx - bw / 2, by0, cx + bw / 2, by1), radius=(by1 - by0) / 2, fill=acento)
    a, b = fb.getmetrics()
    txt(d, cx, (by0 + by1) / 2 - (a + b) / 2, cta, fb, BLANCO)

    # pie con íconos
    fpie = poppins(26, "Medium")
    r = 26
    items = [(icono_chat, (otra or {}).get("whatsapp", WHATSAPP)), (icono_camion, ENVIOS)]
    sep = 48
    anchos = [2 * r + 16 + d.textlength(t, font=fpie) for _, t in items]
    xx = cx - (sum(anchos) + sep) / 2
    cy = M["pie"]
    for (ic, t), aw in zip(items, anchos):
        d.ellipse((xx, cy - r, xx + 2 * r, cy + r), fill=acento)
        ic(d, xx + r, cy, r * 0.82)
        a, b = fpie.getmetrics()
        d.text((xx + 2 * r + 16, cy - (a + b) / 2), t, font=fpie, fill=acento)
        xx += aw + sep
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[2] not in MEDIDAS):
        print(__doc__)
        sys.exit(1)
    ruta = os.path.abspath(sys.argv[1])
    with open(ruta, encoding="utf-8") as fh:
        spec = json.load(fh)
    if spec.get("imagen") and not os.path.isabs(spec["imagen"]):
        spec["imagen"] = os.path.join(os.path.dirname(ruta), spec["imagen"])
    for k in ("logo", "monograma"):
        m = spec.get("marca") or {}
        if m.get(k) and not os.path.isabs(m[k]):
            m[k] = os.path.join(os.path.dirname(ruta), m[k])
    formato, salida = (sys.argv[2], sys.argv[3]) if len(sys.argv) == 4 else ("post", sys.argv[2])
    armar(spec, formato).save(salida, "PNG")
    print(salida)
