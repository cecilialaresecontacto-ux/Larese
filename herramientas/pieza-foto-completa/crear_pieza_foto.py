#!/usr/bin/env python3
"""
Pieza de LARESE STORE con la foto de fondo completa (estilo "Combo limitado").

La foto ocupa toda la pieza con los productos abajo; arriba, sobre la pared o la tela,
van el logo granate, una píldora granate, una línea en cursiva, el título en serif
(Playfair Display), el detalle, el precio, el botón y el pie con WhatsApp y envíos.
Si a la foto le falta lugar arriba para el texto, se extiende con un espejo suave de
su propia parte de arriba (sin IA).

Uso:
    python3 crear_pieza_foto.py spec.json post salida.png
    python3 crear_pieza_foto.py spec.json historia salida.png

Spec (JSON):
{
  "foto": "foto.jpg",
  "recorte_x": [0, 1717],            # opcional: columnas de la foto a usar
  "base_y": {"post": 2230, "historia": 2300},   # fila de la foto que queda en el borde de abajo
  "pildora": "Precio especial",
  "cursiva": "Victoria's Secret",
  "titulo": "Body Splash",
  "detalle": "Pure Seduction · Coconut Passion · Love Spell",
  "productos": [                     # opcional: hasta 3 columnas debajo del título
    {"medida": "5 ml", "marca": "Versace", "nombre": "Bright Crystal", "momento": "La oficina y el día a día"}
  ],
  "precio_anterior": 135000,
  "precio": 97000,
  "cta": "¡Pedí el tuyo!"
}
"""
import json
import os
import sys

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "pieza-fondo-blanco", "scripts"))
from crear_pieza import (  # noqa: E402
    ENVIOS, WHATSAPP, alto_linea, ancho_txt, capa_color, envolver, fuente, guaranies,
    icono_camion, icono_chat, logo_mascara, txt,
)

EXTRA = os.path.join(AQUI, "..", "fuentes-extra")
GRANATE = (66, 10, 16)
MARRON = (52, 24, 22)
GRIS_ROSADO = (125, 92, 92)
BLANCO = (255, 255, 255)

TAM = {"post": (1080, 1350), "historia": (1080, 1920)}
MEDIDAS = {
    "post": dict(inicio=34, logo_w=170, pildora=27, cursiva=42, titulo=84, detalle=19, anterior=28,
                 precio=70, cta=26, pie=0, precio_en_linea=True, prod=19),
    "historia": dict(inicio=160, logo_w=250, pildora=46, cursiva=66, titulo=124, detalle=28,
                     anterior=40, precio=112, cta=40, pie=29, prod=27),
}


def serif(tam, peso="Medium"):
    f = ImageFont.truetype(os.path.join(EXTRA, "PlayfairDisplay.ttf"), int(tam))
    f.set_variation_by_name(peso)
    return f


def cursiva(tam):
    return ImageFont.truetype(os.path.join(EXTRA, "PinyonScript-Regular.ttf"), int(tam))


def fondo_foto(ruta, W, H, recorte_x, base_y):
    im = ImageOps.exif_transpose(Image.open(ruta)).convert("RGB")
    x0, x1 = recorte_x or (0, im.width)
    im = im.crop((x0, 0, x1, min(im.height, base_y)))
    s = W / im.width
    im = im.resize((W, int(im.height * s)), Image.LANCZOS)
    arriba = H - im.height  # lugar que falta arriba
    lienzo = Image.new("RGB", (W, H))
    if arriba > 0:
        # se estira hacia arriba el color de la primera franja de la foto (las cortinas y la luz
        # siguen verticales) y se le suma la textura de la tela, para que no se note la unión
        franja = im.crop((0, 0, W, 24)).resize((W, 1), Image.BOX)
        ext = franja.resize((W, arriba), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
        tela = im.crop((int(W * 0.55), 0, int(W * 0.85), min(im.height, 260)))
        detalle = ImageChops.subtract(tela, tela.filter(ImageFilter.GaussianBlur(4)), 1, 128)
        textura = Image.new("RGB", (W, arriba), (128, 128, 128))
        for ty in range(0, arriba, detalle.height):
            for tx in range(0, W, detalle.width):
                textura.paste(detalle, (tx, ty))
        ext = ImageChops.add(ext, textura, 1, -128)
        lienzo.paste(ext, (0, 0))
        lienzo.paste(im, (0, arriba))
        # funde la unión
        m = Image.new("L", (W, H), 0)
        ImageDraw.Draw(m).rectangle((0, arriba - 30, W, arriba + 30), fill=255)
        lienzo = Image.composite(lienzo.filter(ImageFilter.GaussianBlur(3)), lienzo, m.filter(ImageFilter.GaussianBlur(14)))
    else:
        lienzo.paste(im, (0, arriba))
    return lienzo.convert("RGBA")


def velo(img, hasta_y):
    """Velo claro arriba para que el texto se lea, que se desvanece hacia los productos."""
    W, H = img.size
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    for y in range(int(hasta_y)):
        t = y / hasta_y
        d.line((0, y, W, y), fill=int(110 * (1 - t ** 2)))
    img.alpha_composite(capa_color(m, (246, 240, 232)))


def pildora(img, cx, y, texto, f, relleno, color_txt, esp=0, px=1.0, py=0.42):
    d = ImageDraw.Draw(img)
    tam = f.size
    w = ancho_txt(d, texto, f, esp)
    a, b = f.getmetrics()
    h = a + b
    caja = (cx - w / 2 - tam * px, y, cx + w / 2 + tam * px, y + h + 2 * tam * py)
    d.rounded_rectangle(caja, radius=(caja[3] - caja[1]) / 2, fill=relleno)
    txt(d, cx, y + tam * py - tam * 0.06, texto, f, color_txt, esp=esp)
    return caja[3]


def medir_productos(d, productos, W, tam):
    """Columnas con píldora de medida, marca, nombre y para qué momento es. Devuelve el alto."""
    n = len(productos)
    ancho = (W - 120) / n - tam * 1.2
    fm, fn, fo = fuente(tam * 0.95, "SemiBold"), fuente(tam * 1.25, "SemiBold"), fuente(tam, "Medium")
    cols = []
    for p in productos:
        nombre = envolver(d, p["nombre"], fn, ancho, 0)
        momento = envolver(d, p.get("momento", ""), fo, ancho, 0) if p.get("momento") else []
        alto = (alto_linea(fm) + 2 * fm.size * 0.42 + tam * 0.55 + alto_linea(fm) * 1.1
                + alto_linea(fn, 1.1) * len(nombre) + tam * 0.35 + alto_linea(fo, 1.25) * len(momento))
        cols.append((p, nombre, momento, alto))
    return (fm, fn, fo), cols, max(c[3] for c in cols)


def dibujar_productos(img, y, W, fuentes, cols, alto, tam):
    d = ImageDraw.Draw(img)
    fm, fn, fo = fuentes
    n = len(cols)
    paso = (W - 120) / n
    for i, (p, nombre, momento, _) in enumerate(cols):
        cx = 60 + paso * (i + 0.5)
        if i:
            d.line((60 + paso * i, y + tam * 0.4, 60 + paso * i, y + alto - tam * 0.2), fill=(*GRIS_ROSADO, 140), width=2)
        yy = pildora(img, cx, y, p["medida"].upper(), fm, GRANATE, BLANCO, esp=fm.size * 0.08, px=0.9, py=0.35)
        yy += tam * 0.55
        if p.get("marca"):
            txt(d, cx, yy, p["marca"].upper(), fm, GRANATE, esp=fm.size * 0.04)
            yy += alto_linea(fm) * 1.1
        for l in nombre:
            txt(d, cx, yy, l, fn, MARRON)
            yy += alto_linea(fn, 1.1)
        yy += tam * 0.35
        for l in momento:
            txt(d, cx, yy, l, fo, MARRON)
            yy += alto_linea(fo, 1.25)


def pie(img, y, tam):
    w = img.size[0]
    d = ImageDraw.Draw(img)
    f = fuente(tam, "Medium")
    r = tam * 1.05
    items = [(icono_chat, WHATSAPP), (icono_camion, ENVIOS)]
    sep = tam * 2.0
    anchos = [2 * r + tam * 0.6 + d.textlength(t, font=f) for _, t in items]
    x = w / 2 - (sum(anchos) + sep) / 2
    cy = y + r
    for (icono, t), aw in zip(items, anchos):
        d.ellipse((x, cy - r, x + 2 * r, cy + r), fill=GRANATE)
        icono(d, x + r, cy, r * 0.82)
        d.text((x + 2 * r + tam * 0.6, cy - alto_linea(f) / 2 - tam * 0.05), t, font=f, fill=MARRON)
        x += aw + sep
    return y + 2 * r


def armar(spec, formato, base_dir):
    W, H = TAM[formato]
    M = MEDIDAS[formato]
    img = fondo_foto(os.path.join(base_dir, spec["foto"]), W, H, spec.get("recorte_x"), spec["base_y"][formato])
    cx = W / 2

    # primero se mide todo para saber hasta dónde llega el texto y poner el velo justo
    capas = []
    y = M["inicio"]
    logo = logo_mascara("texto", M["logo_w"])
    capas.append(("logo", y, logo))
    y += logo.height + M["pildora"] * 0.7
    if spec.get("pildora"):
        f = fuente(M["pildora"], "SemiBold")
        capas.append(("pildora", y, f))
        y += alto_linea(f) + 2 * M["pildora"] * 0.42 + M["cursiva"] * 0.35
    if spec.get("cursiva"):
        f = cursiva(M["cursiva"])
        capas.append(("cursiva", y, f))
        y += alto_linea(f) * 0.95
    ft = serif(M["titulo"])
    capas.append(("titulo", y, ft))
    y += alto_linea(ft) * 0.95
    if spec.get("detalle"):
        f = fuente(M["detalle"], "Medium")
        lineas = envolver(ImageDraw.Draw(img), spec["detalle"].upper(), f, W - 150, M["detalle"] * 0.06)
        capas.append(("detalle", y, (f, lineas)))
        y += alto_linea(f, 1.25) * len(lineas) + M["anterior"] * 0.6
    if spec.get("productos"):
        y += M["prod"] * 0.4
        fuentes, cols, alto = medir_productos(ImageDraw.Draw(img), spec["productos"], W, M["prod"])
        capas.append(("productos", y, (fuentes, cols, alto)))
        y += alto + M["anterior"] * 0.9
    en_linea = M.get("precio_en_linea")  # precio anterior al lado del nuevo (piezas más bajas)
    if spec.get("precio_anterior") and not en_linea:
        f = fuente(M["anterior"], "Medium")
        capas.append(("anterior", y, f))
        y += alto_linea(f) * 0.95
    if spec.get("precio"):  # opcional: sin precio la pieza pasa directo al botón
        fp = serif(M["precio"])
        capas.append(("precio", y, fp))
        y += alto_linea(fp) * (1.08 if en_linea else 1.0)
    if spec.get("cta"):
        f = fuente(M["cta"], "SemiBold")
        capas.append(("cta", y, f))
        y += alto_linea(f) + 2 * M["cta"] * 0.42 + M["cta"] * 0.9
    if M["pie"]:
        capas.append(("pie", y, None))
        y += M["pie"] * 2.1
    print(f"{formato}: el texto termina en y={int(y)}", file=sys.stderr)

    velo(img, y + 60)
    d = ImageDraw.Draw(img)
    for tipo, yy, dato in capas:
        if tipo == "logo":
            img.alpha_composite(capa_color(dato, GRANATE), (int(cx - dato.width / 2), int(yy)))
        elif tipo == "pildora":
            pildora(img, cx, yy, spec["pildora"].upper(), dato, GRANATE, BLANCO, esp=dato.size * 0.08, px=1.1)
        elif tipo == "cursiva":
            txt(d, cx, yy, spec["cursiva"], dato, GRANATE)
        elif tipo == "titulo":
            txt(d, cx, yy, spec["titulo"], dato, MARRON)
        elif tipo == "detalle":
            f, lineas = dato
            for l in lineas:
                txt(d, cx, yy, l, f, MARRON, esp=f.size * 0.06)
                yy += alto_linea(f, 1.25)
        elif tipo == "productos":
            fuentes, cols, alto = dato
            dibujar_productos(img, yy, W, fuentes, cols, alto, M["prod"])
            d = ImageDraw.Draw(img)
        elif tipo == "anterior":
            t = guaranies(spec["precio_anterior"])
            w = d.textlength(t, font=dato)
            d.text((cx - w / 2, yy), t, font=dato, fill=GRIS_ROSADO)
            a, _ = dato.getmetrics()
            d.line((cx - w / 2 - 4, yy + a * 0.62, cx + w / 2 + 4, yy + a * 0.62), fill=GRIS_ROSADO, width=3)
        elif tipo == "precio":
            nuevo = guaranies(spec["precio"])
            if M.get("precio_en_linea") and spec.get("precio_anterior"):
                fa = fuente(M["anterior"], "Medium")
                viejo = guaranies(spec["precio_anterior"])
                wa, wn, sep = d.textlength(viejo, font=fa), d.textlength(nuevo, font=dato), M["anterior"]
                x = cx - (wa + sep + wn) / 2
                an, dn = dato.getmetrics()
                aa, da = fa.getmetrics()
                ya = yy + an * 0.62 - aa * 0.62  # alineado a media altura del precio nuevo
                d.text((x, ya), viejo, font=fa, fill=GRIS_ROSADO)
                d.line((x - 4, ya + aa * 0.62, x + wa + 4, ya + aa * 0.62), fill=GRIS_ROSADO, width=3)
                d.text((x + wa + sep, yy), nuevo, font=dato, fill=MARRON)
            else:
                txt(d, cx, yy, nuevo, dato, MARRON)
        elif tipo == "cta":
            pildora(img, cx, yy, spec["cta"], dato, GRANATE, BLANCO)
        elif tipo == "pie":
            pie(img, yy, M["pie"])
    return img.convert("RGB")


def main():
    if len(sys.argv) != 4 or sys.argv[2] not in TAM:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    armar(spec, sys.argv[2], base).save(sys.argv[3], "PNG")
    print(sys.argv[3])


if __name__ == "__main__":
    main()
