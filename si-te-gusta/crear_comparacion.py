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
  ],
  "portada": {"etiqueta": "...", "titulo": ["línea 1", "línea 2"], "bajada": "...", "boton": "Deslizá"},
  "cierre":  {"titulo": ["línea 1", "línea 2"], "bajada": "...", "boton": "Pedí el tuyo por WhatsApp"},
  "destacados": ["Afeef", "Musamam"]   # opcional: dupes que van en fila en portada y cierre (si no, todos)
}

"portada" y "cierre" son opcionales (tienen textos por defecto). Salen siempre como primera
y última slide, con los dupes en fila.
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
ANCHO_MAX = W * 0.36


def escalar(prod, alto_max, ancho_max):
    esc = min(alto_max / prod.height, ancho_max / prod.width)
    p = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
    return p.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))


def apoyar(img, p, cx, horizonte, reflejo=150):
    """Pone el frasco ya escalado sobre el horizonte, con reflejo y sombra de contacto."""
    px, py = int(cx - p.width / 2), horizonte - p.height
    ref = p.transpose(Image.FLIP_TOP_BOTTOM)
    ref = ref.crop((0, 0, ref.width, min(reflejo, ref.height)))
    grad = Image.linear_gradient("L").resize(ref.size).point(lambda v: int((255 - v) * 0.20))
    ref.putalpha(Image.composite(grad, Image.new("L", ref.size, 0), ref.getchannel("A")))
    img.alpha_composite(ref.filter(ImageFilter.GaussianBlur(1.5)), (px, horizonte + 4))

    sombra = Image.new("L", img.size, 0)
    sw = p.width * 0.85
    ImageDraw.Draw(sombra).ellipse((cx - sw / 2, horizonte - 10, cx + sw / 2, horizonte + 14), fill=140)
    img.alpha_composite(capa_color(sombra.filter(ImageFilter.GaussianBlur(12)), (0, 0, 0), 0.45))
    img.alpha_composite(p, (px, py))


def frasco(img, prod, cx):
    """Frasco de una comparación, apoyado sobre el horizonte común."""
    apoyar(img, escalar(prod, ALTO_MAX, ANCHO_MAX), cx, HORIZONTE)


def fila_frascos(img, prods, horizonte, alto, ancho_total, cx=W / 2, gap=26):
    """Varios frascos en fila, todos de la misma altura (o más bajos si no entran a lo ancho)."""
    ps = [escalar(p, alto, alto * 0.95) for p in prods]
    total = sum(p.width for p in ps) + gap * (len(ps) - 1)
    if total > ancho_total:
        k = (ancho_total - gap * (len(ps) - 1)) / sum(p.width for p in ps)
        ps = [p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS) for p in ps]
        total = sum(p.width for p in ps) + gap * (len(ps) - 1)
    x = cx - total / 2
    for p in ps:
        apoyar(img, p, x + p.width / 2, horizonte, reflejo=110)
        x += p.width + gap


def horizonte_suave(img, y):
    banda = Image.new("L", img.size, 0)
    ImageDraw.Draw(banda).rectangle((0, y - 1, W, y + 1), fill=255)
    img.alpha_composite(capa_color(banda.filter(ImageFilter.GaussianBlur(3)), (0, 0, 0), 0.10))


def marca_agua(img, cy):
    m = logo_mascara("monograma", W * 0.95)
    img.alpha_composite(capa_color(m, TEXTO, 0.03), (int(W / 2 - m.width / 2), int(cy - m.height / 2)))


def logo_arriba(img, y=70, ancho=210):
    logo = logo_mascara("texto", ancho)
    img.alpha_composite(capa_color(logo, TEXTO), (int(W / 2 - logo.width / 2), y))
    return y + logo.height


def pie_linea(img, y=1268):
    d = ImageDraw.Draw(img)
    d.line((W / 2 - 260, y - 26, W / 2 + 260, y - 26), fill=LINEA, width=2)
    txt(d, W / 2, y, PIE, fuente(24, "Medium"), GRIS)


def pildora(img, cy, texto, tam=34, flecha_dcha=False):
    """Botón negro redondeado con texto blanco, centrado en x, con su centro vertical en cy."""
    d = ImageDraw.Draw(img)
    f = fuente(tam, "SemiBold")
    w = d.textlength(texto, font=f) + (tam * 1.3 if flecha_dcha else 0)
    alto = tam * 2.2
    x0, x1 = W / 2 - w / 2 - tam * 1.2, W / 2 + w / 2 + tam * 1.2
    d.rounded_rectangle((x0, cy - alto / 2, x1, cy + alto / 2), radius=alto / 2, fill=TEXTO)
    a, b = f.getmetrics()
    tx = x0 + tam * 1.2
    d.text((tx, cy - (a + b) / 2 - tam * 0.05), texto, font=f, fill=FONDO)
    if flecha_dcha:
        ax = tx + d.textlength(texto, font=f) + tam * 0.5
        s = tam * 0.38
        d.line((ax, cy, ax + s * 2, cy), fill=FONDO, width=4)
        d.line((ax + s * 1.3, cy - s * 0.7, ax + s * 2, cy), fill=FONDO, width=4)
        d.line((ax + s * 1.3, cy + s * 0.7, ax + s * 2, cy), fill=FONDO, width=4)
    return cy + alto / 2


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
    base = fuente(40, "Bold")
    f = base
    t = p["nombre"].upper()
    while ancho_txt(d, t, f, 4) > W * 0.44:
        f = fuente(f.size - 2, "Bold")
    # si el nombre se achica, se baja para que apoye en la misma línea que el del otro lado
    txt(d, cx, y + (base.getmetrics()[0] - f.getmetrics()[0]), t, f, TEXTO, esp=4)
    fm = fuente(24, "Medium")
    txt(d, cx, y + alto_linea(base, 0.98), p["marca"].upper(), fm, GRIS, esp=24 * 0.14)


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


def slide_historia(par):
    """La misma comparación en formato historia (1080x1920): logo arriba y la slide debajo,
    dejando libres las zonas que tapa la app."""
    img = Image.new("RGBA", (W, 1920), FONDO + (255,))
    logo = logo_mascara("texto", 212)
    img.alpha_composite(capa_color(logo, TEXTO), (int(W / 2 - logo.width / 2), 180))
    img.alpha_composite(slide(par).convert("RGBA"), (0, 290))
    return img.convert("RGB")


def dupes(spec):
    """Los dupes que van en fila en portada y cierre: los de "destacados" (nombres de los dupes)
    o, si no hay, todos."""
    pares = spec["pares"]
    if spec.get("destacados"):
        por_nombre = {p["dupe"]["nombre"].lower(): p for p in pares}
        pares = [por_nombre[n.lower()] for n in spec["destacados"]]
    out = []
    for par in pares:
        prod, ok = cargar_producto(par["dupe"]["imagen"])
        if ok:
            out.append(prod)
    return out


def portada(spec):
    """Gancho: título grande en Playfair y los dupes en fila."""
    c = spec.get("portada", {})
    img = Image.new("RGBA", (W, H), FONDO + (255,))
    y = logo_arriba(img) + 58
    d = ImageDraw.Draw(img)
    fe = fuente(26, "SemiBold")
    txt(d, W / 2, y, c.get("etiqueta", "DUPES QUE VAS A AMAR"), fe, GRIS, esp=26 * 0.2)
    y += alto_linea(fe) + 16
    ft = playfair(86, "SemiBold")
    for linea in c.get("titulo", ["Tu próximo", "perfume favorito"]):
        txt(d, W / 2, y, linea, ft, TEXTO)
        y += alto_linea(ft, 0.92)
    fb = playfair(44, "Regular")
    txt(d, W / 2, y + 4, c.get("bajada", "está en este carrusel"), fb, GRIS)

    horizonte = 1030
    marca_agua(img, (y + horizonte) / 2 + 60)
    horizonte_suave(img, horizonte)
    fila_frascos(img, dupes(spec), horizonte, 430, W - 100, gap=12)
    pildora(img, 1145, c.get("boton", "Deslizá"), tam=30, flecha_dcha=True)
    pie_linea(img)
    return img.convert("RGB")


def cierre(spec):
    """Llamado a la acción: pregunta, los dupes en fila y el WhatsApp grande."""
    c = spec.get("cierre", {})
    img = Image.new("RGBA", (W, H), FONDO + (255,))
    y = logo_arriba(img) + 70
    d = ImageDraw.Draw(img)
    ft = playfair(80, "SemiBold")
    for linea in c.get("titulo", ["¿Con cuál", "te quedás?"]):
        txt(d, W / 2, y, linea, ft, TEXTO)
        y += alto_linea(ft, 0.92)
    fb = playfair(40, "Regular")
    txt(d, W / 2, y + 4, c.get("bajada", "Escribinos y te ayudamos a elegir"), fb, GRIS)

    horizonte = 900
    marca_agua(img, (y + horizonte) / 2 + 50)
    horizonte_suave(img, horizonte)
    fila_frascos(img, dupes(spec), horizonte, 340, W - 110, gap=10)

    yb = pildora(img, 1060, c.get("boton", "Pedí el tuyo por WhatsApp"), tam=34)
    d = ImageDraw.Draw(img)
    fn = fuente(58, "Bold")
    txt(d, W / 2, yb + 34, "0972 736 002", fn, TEXTO, esp=3)
    fe = fuente(26, "Medium")
    txt(d, W / 2, yb + 34 + alto_linea(fn, 0.95), "ENVÍOS A TODO PARAGUAY", fe, GRIS, esp=26 * 0.16)
    return img.convert("RGB")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    ruta_spec = os.path.abspath(sys.argv[1])
    base = os.path.dirname(ruta_spec)
    with open(ruta_spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    for par in spec["pares"]:
        for lado in ("original", "dupe"):
            if not os.path.isabs(par[lado]["imagen"]):
                par[lado]["imagen"] = os.path.join(base, par[lado]["imagen"])
    salida = sys.argv[2]
    os.makedirs(salida, exist_ok=True)
    for viejo in os.listdir(salida):  # se renumera todo en cada corrida
        if viejo.startswith("slide_") and viejo.endswith(".png"):
            os.remove(os.path.join(salida, viejo))
    piezas = [portada(spec)] + [slide(par) for par in spec["pares"]] + [cierre(spec)]
    for i, im in enumerate(piezas, 1):
        ruta = os.path.join(salida, f"slide_{i:02d}.png")
        im.save(ruta, "PNG")
        print(ruta)
