#!/usr/bin/env python3
"""
Carrusel "Si te gusta ESTE / Amarás ESTE" para LARESE STORE, con fondo blanco.

Cada slide pone el perfume original a la izquierda y su dupe a la derecha,
con reflejo suave, línea divisoria, flecha al medio y abajo
"Disponible en" + logo larese STORE y el pie con WhatsApp.

Uso:
    python3 crear_comparacion.py spec.json carpeta_salida/

Spec (JSON):
{
  "pares": [
    {
      "original": {"nombre": "Erba Gold", "marca": "Xerjoff", "imagen": "xerjoff-erba-gold.jpg"},
      "dupe":     {"nombre": "Afeef", "marca": "Lattafa", "imagen": "lattafa-afeef.jpg"},
      "precio": 250000            # opcional, del dupe, en guaraníes
    }
  ]
}
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
from crear_pieza import (  # noqa: E402
    FONDO, GRIS, TEXTO, alto_linea, ancho_txt, capa_color, cargar_producto,
    fuente, guaranies, logo_mascara, txt,
)

W, H = 1080, 1350
PIE = "WhatsApp 0972 736 002  ·  Envíos a todo Paraguay"
LINEA = (226, 226, 226)

COL = (W * 0.25, W * 0.75)       # centro de cada columna
ARRIBA = 275                     # techo de los frascos
HORIZONTE = 880                  # base común de los frascos
ALTO_MAX = HORIZONTE - ARRIBA
ANCHO_MAX = W * 0.40


def frasco(img, prod, cx):
    """Frasco apoyado sobre el horizonte común, con reflejo y sombra de contacto."""
    esc = min(ALTO_MAX / prod.height, ANCHO_MAX / prod.width)
    p = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
    p = p.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    px, py = int(cx - p.width / 2), HORIZONTE - p.height

    ref = p.transpose(Image.FLIP_TOP_BOTTOM)
    ref = ref.crop((0, 0, ref.width, min(150, ref.height)))
    grad = Image.linear_gradient("L").resize(ref.size).point(lambda v: int((255 - v) * 0.20))
    ref.putalpha(Image.composite(grad, Image.new("L", ref.size, 0), ref.getchannel("A")))
    img.alpha_composite(ref.filter(ImageFilter.GaussianBlur(1.5)), (px, HORIZONTE + 4))

    sombra = Image.new("L", img.size, 0)
    sw = p.width * 0.85
    ImageDraw.Draw(sombra).ellipse((cx - sw / 2, HORIZONTE - 10, cx + sw / 2, HORIZONTE + 14), fill=140)
    img.alpha_composite(capa_color(sombra.filter(ImageFilter.GaussianBlur(12)), (0, 0, 0), 0.45))
    img.alpha_composite(p, (px, py))


PLAYFAIR = os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "assets", "fonts", "playfair",
                        "PlayfairDisplay.ttf")


def playfair(tam, peso):
    """Playfair Display (fuente variable) en el peso pedido: Regular, Medium, SemiBold, Bold..."""
    f = ImageFont.truetype(PLAYFAIR, int(tam))
    f.set_variation_by_name(peso)
    return f


def encabezado(d, cx, chico, y=104):
    f1 = playfair(40, "Regular")
    txt(d, cx, y, chico, f1, GRIS)
    f2 = playfair(62, "SemiBold")
    txt(d, cx, y + alto_linea(f1, 0.88), "ESTE", f2, TEXTO, esp=3)


def nombre(d, cx, y, p):
    f = fuente(40, "Bold")
    t = p["nombre"].upper()
    while ancho_txt(d, t, f, 4) > W * 0.44:
        f = fuente(f.size - 2, "Bold")
    txt(d, cx, y, t, f, TEXTO, esp=4)
    fm = fuente(24, "Medium")
    txt(d, cx, y + alto_linea(f, 0.98), p["marca"].upper(), fm, GRIS, esp=24 * 0.14)


def flecha(img, cx, cy, r=34):
    d = ImageDraw.Draw(img)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=TEXTO)
    s = r * 0.42
    d.line((cx - s, cy, cx + s * 0.9, cy), fill=FONDO, width=5)
    d.line((cx + s * 0.25, cy - s * 0.6, cx + s * 0.95, cy), fill=FONDO, width=5)
    d.line((cx + s * 0.25, cy + s * 0.6, cx + s * 0.95, cy), fill=FONDO, width=5)


def slide(par):
    img = Image.new("RGBA", (W, H), FONDO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2

    # marca de agua "la" muy suave detrás de los frascos
    m = logo_mascara("monograma", W * 0.95)
    img.alpha_composite(capa_color(m, TEXTO, 0.03),
                        (int(cx - m.width / 2), int((ARRIBA + HORIZONTE) / 2 - m.height / 2)))

    # horizonte y divisoria
    banda = Image.new("L", img.size, 0)
    ImageDraw.Draw(banda).rectangle((0, HORIZONTE - 1, W, HORIZONTE + 1), fill=255)
    img.alpha_composite(capa_color(banda.filter(ImageFilter.GaussianBlur(3)), (0, 0, 0), 0.10))
    d.line((cx, 90, cx, 1080), fill=LINEA, width=2)

    encabezado(d, COL[0], "Si te gusta")
    encabezado(d, COL[1], "Amarás")

    for lado, c in (("original", COL[0]), ("dupe", COL[1])):
        prod, ok = cargar_producto(par[lado]["imagen"])
        if not ok:
            raise SystemExit(f"No se pudo recortar la foto: {par[lado]['imagen']}")
        frasco(img, prod, c)

    flecha(img, cx, (ARRIBA + HORIZONTE) / 2 + 40)

    d = ImageDraw.Draw(img)
    nombre(d, COL[0], 1000, par["original"])
    nombre(d, COL[1], 1000, par["dupe"])

    # "Disponible en" + logo (y precio del dupe si viene)
    y = 1128
    fdisp = fuente(38, "Medium")
    logo = logo_mascara("texto", 260)
    gap = 24
    texto = "Disponible en"
    wt = ancho_txt(d, texto, fdisp)
    total = wt + gap + logo.width
    pr = guaranies(par.get("precio"))
    fpr = fuente(38, "Bold")
    if pr:
        total += 34 + ancho_txt(d, "· " + pr, fpr)
    xi = cx - total / 2
    a, _ = fdisp.getmetrics()
    ty = y + logo.height * 0.80 - a
    d.text((xi, ty), texto, font=fdisp, fill=TEXTO)
    img.alpha_composite(capa_color(logo, TEXTO), (int(xi + wt + gap), y))
    if pr:
        ImageDraw.Draw(img).text((xi + wt + gap + logo.width + 34, ty), "· " + pr, font=fpr, fill=TEXTO)

    d = ImageDraw.Draw(img)
    d.line((cx - 260, 1242, cx + 260, 1242), fill=LINEA, width=2)
    txt(d, cx, 1268, PIE, fuente(24, "Medium"), GRIS)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    ruta_spec = os.path.abspath(sys.argv[1])
    base = os.path.dirname(ruta_spec)
    with open(ruta_spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    os.makedirs(sys.argv[2], exist_ok=True)
    for i, par in enumerate(spec["pares"], 1):
        for lado in ("original", "dupe"):
            if not os.path.isabs(par[lado]["imagen"]):
                par[lado]["imagen"] = os.path.join(base, par[lado]["imagen"])
        ruta = os.path.join(sys.argv[2], f"slide_{i:02d}.png")
        slide(par).save(ruta, "PNG")
        print(ruta)
