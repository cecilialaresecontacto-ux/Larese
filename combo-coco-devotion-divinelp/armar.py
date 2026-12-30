"""Combo de 3 decants (Coco Mademoiselle Intense 5 ml, Devotion EDP 10 ml y Divine Le Parfum 5 ml) con el diseño de "El trío de lujo".

Uso: python3 combo-coco-devotion-divinelp/armar.py   (desde la raíz del repo)
Sale en post (1080x1350) e historia (1080x1920).
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas/pieza-fondo-blanco/scripts"))
import crear_pieza as cp  # noqa: E402

AQUI = os.path.join(RAIZ, "combo-coco-devotion-divinelp")
NOMBRE = "combo-coco-devotion-divinelp"

PRODUCTOS = [  # foto, renglón de la tabla
    ("coco.png", "Chanel Coco Mademoiselle Intense", "5 ML"),
    ("devotion.png", "Dolce & Gabbana Devotion Eau de Parfum", "10 ML"),
    ("divine-lp.png", "Jean Paul Gaultier Divine Le Parfum", "5 ML"),
]
LINEA = "COMBO · 3 DECANTS"
TITULO = "El trío divino"
PRECIO = 180000
ANTES = 270000  # suma en la tienda: Coco Intense 5 ml 95.000 + Devotion 10 ml 110.000 + Divine Le Parfum 5 ml 65.000
BOTON = "PEDILO EN LARESEPARFUMS.COM.PY"
PIE = "100% ORIGINAL  ·  ENVÍOS A TODO PARAGUAY  ·  WHATSAPP 0972 736 002"
NEGRO = (26, 20, 20)


def gs(v):
    return "Gs. " + f"{v:,}".replace(",", ".")


def armar(fmt):
    h = 1920 if fmt == "historia" else 1350
    w = 1080
    tienda = fmt == "tienda"  # para la web: sin botón ni pie, frascos grandes y poco margen
    dy = 205 if fmt == "historia" else (-20 if tienda else 0)
    img = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    cx = w / 2
    d = ImageDraw.Draw(img)

    logo = cp.logo_mascara("texto", 260)
    img.alpha_composite(cp.capa_color(logo, NEGRO), (int(cx - logo.width / 2), 60 + dy))
    y = 60 + dy + logo.height + 30
    fl = cp.fuente(24, "Medium")
    cp.txt(d, cx, y, LINEA, fl, cp.GRIS, esp=24 * 0.32)
    y += cp.alto_linea(fl, 1.0) + 18
    ft = cp.fuente(118, "Serif")
    cp.txt(d, cx, y, TITULO, ft, NEGRO)
    y += cp.alto_linea(ft, 1.0) + 20

    # frascos uno al lado del otro, misma altura, con sombra
    alto = 540 if fmt == "historia" else (565 if tienda else 385)
    prods = []
    for foto, _, _ in PRODUCTOS:
        p = Image.open(os.path.join(AQUI, foto)).convert("RGBA")
        p = p.resize((int(p.width * alto / p.height), alto), Image.LANCZOS)
        prods.append(p)
    gap = 18
    total = sum(p.width for p in prods) + gap * (len(prods) - 1)
    lim = 0.96 if tienda else 0.84
    if total > w * lim:
        f = w * lim / total
        prods = [p.resize((int(p.width * f), int(p.height * f)), Image.LANCZOS) for p in prods]
        total = sum(p.width for p in prods) + gap * (len(prods) - 1)
    base = y + max(p.height for p in prods)
    x = cx - total / 2
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ds = ImageDraw.Draw(sombra)
    for p in prods:
        ds.ellipse((x + p.width * 0.08, base - 10, x + p.width * 0.92, base + 14), fill=(52, 24, 22, 55))
        x += p.width + gap
    img.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(9)))
    x = cx - total / 2
    for p in prods:
        img.alpha_composite(p, (int(x), int(base - p.height)))
        x += p.width + gap
    d = ImageDraw.Draw(img)

    # tabla: nombre a la izquierda, 5 ML a la derecha, líneas finas
    x0, x1 = (50, w - 50) if tienda else (90, w - 90)
    y = base + (35 if tienda else 50)
    fr = cp.fuente(28, "Light")
    fm = cp.fuente(24, "Medium")
    fila = 62
    d.line((x0, y, x1, y), fill=(222, 214, 212), width=2)
    for _, nombre, ml in PRODUCTOS:
        yc = y + fila / 2
        d.text((x0, yc), nombre, font=fr, fill=NEGRO, anchor="lm")
        d.text((x1, yc), ml, font=fm, fill=NEGRO, anchor="rm")
        y += fila
        d.line((x0, y, x1, y), fill=(222, 214, 212), width=2)

    # precios: por separado (sin tachar), precio del combo y el ahorro en un recuadro
    y += 40
    fa_l = cp.fuente(16, "Medium")
    fa = cp.fuente(26, "Medium")
    fp = cp.fuente(70, "SemiBold")
    fb = cp.fuente(19, "Medium")
    yc = y + 42
    d.text((x0, yc - 16), "POR SEPARADO", font=fa_l, fill=cp.GRIS, anchor="lm")
    d.text((x0, yc + 14), gs(ANTES), font=fa, fill=cp.GRIS, anchor="lm")
    xa = x0 + max(d.textlength("POR SEPARADO", font=fa_l), d.textlength(gs(ANTES), font=fa)) + 26
    d.text((xa, yc), gs(PRECIO), font=fp, fill=NEGRO, anchor="lm")
    ahorro = "AHORRÁS " + gs(ANTES - PRECIO).upper()
    esp = 19 * 0.14
    bw = cp.ancho_txt(d, ahorro, fb, esp) + 40
    d.rectangle((x1 - bw, yc - 24, x1, yc + 24), outline=NEGRO, width=2)
    cp.txt(d, x1 - bw / 2, yc - cp.alto_linea(fb, 1.0) / 2 + 2, ahorro, fb, NEGRO, esp=esp)
    y = yc + 70

    if tienda:
        salida = os.path.join(AQUI, f"{NOMBRE}-{fmt}.png")
        img.convert("RGB").save(salida)
        print(salida, "fin en", int(y))
        return
    # botón negro de ancho completo
    fbt = cp.fuente(24, "Medium")
    d.rectangle((x0, y, x1, y + 80), fill=NEGRO)
    cp.txt(d, cx, y + 40 - cp.alto_linea(fbt, 1.0) / 2 + 2, BOTON, fbt, (255, 255, 255), esp=24 * 0.18)
    y += 80 + 50
    fpie = cp.fuente(16, "Medium")
    cp.txt(d, cx, y, PIE, fpie, cp.GRIS, esp=16 * 0.18)

    salida = os.path.join(AQUI, f"{NOMBRE}-{fmt}.png")
    img.convert("RGB").save(salida)
    print(salida, "pie en", int(y))


if __name__ == "__main__":
    for f in ("post", "historia", "tienda"):
        armar(f)
