#!/usr/bin/env python3
"""
Tabla comparativa de una familia de perfumes (estilo "best of 5"), con fondo blanco.

Arriba logo larese STORE, marca y título; en el medio una grilla con las notas de
salida, corazón y fondo de cada perfume; abajo los frascos alineados con su nombre
y el pie con WhatsApp y envíos.

Uso:
    python3 crear_tabla.py spec.json post salida.png
    python3 crear_tabla.py spec.json historia salida.png
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "herramientas", "pieza-fondo-blanco", "scripts"))
from crear_pieza import (  # noqa: E402
    ACENTO, FONDO, GRIS, TEXTO, alto_linea, ancho_txt, capa_color, envolver, fuente,
    logo_mascara, pie, txt,
)

LINEA = (222, 222, 222)
GRIS_CLARO = (150, 150, 150)

MEDIDAS = {
    "post": dict(size=(1080, 1350), logo_w=190, logo_y=48, marca=24, titulo=96, pildora=23,
                 grilla_y=366, fila_h=130, cab=16, nota=22, frascos=(772, 1112), nombre=23,
                 pie=22, pie_y=1268, margen=36),
    "historia": dict(size=(1080, 1920), logo_w=250, logo_y=176, marca=30, titulo=128, pildora=30,
                     grilla_y=606, fila_h=176, cab=20, nota=27, frascos=(1160, 1546), nombre=27,
                     pie=28, pie_y=1690, margen=30),
}


def pildora(img, cx, y, texto, tam):
    """Botón tipo píldora con borde fino negro y texto negro (no relleno, más liviano)."""
    d = ImageDraw.Draw(img)
    f = fuente(tam, "SemiBold")
    esp = tam * 0.16
    w = ancho_txt(d, texto, f, esp)
    h = alto_linea(f)
    px, py = tam * 1.3, tam * 0.5
    caja = (cx - w / 2 - px, y, cx + w / 2 + px, y + h + 2 * py)
    d.rounded_rectangle(caja, radius=(h + 2 * py) / 2, outline=TEXTO, width=3)
    txt(d, cx, y + py - tam * 0.08, texto, f, TEXTO, esp=esp)
    return caja[3]


def cabecera_fila(img, x0, x1, y, texto, tam):
    """Línea fina a lo ancho con el nombre de la fila en el centro: ——  SALIDA  ——"""
    d = ImageDraw.Draw(img)
    f = fuente(tam, "SemiBold")
    esp = tam * 0.35
    w = ancho_txt(d, texto, f, esp)
    cx = (x0 + x1) / 2
    cy = y + alto_linea(f) / 2
    hueco = w / 2 + tam * 1.2
    d.line((x0, cy, cx - hueco, cy), fill=LINEA, width=2)
    d.line((cx + hueco, cy, x1, cy), fill=LINEA, width=2)
    txt(d, cx, y - tam * 0.05, texto, f, GRIS_CLARO, esp=esp)


def frasco(img, ruta, cx, base_y, alto, ancho_max):
    p = Image.open(ruta).convert("RGBA")
    esc = min(alto / p.height, ancho_max / p.width)
    p = p.resize((int(p.width * esc), int(p.height * esc)), Image.LANCZOS)
    x, y = int(cx - p.width / 2), int(base_y - p.height)
    # sombra suave en el piso
    s = Image.new("L", img.size, 0)
    sw = p.width * 0.9
    ImageDraw.Draw(s).ellipse((cx - sw / 2, base_y - 10, cx + sw / 2, base_y + 12), fill=160)
    img.alpha_composite(capa_color(s.filter(ImageFilter.GaussianBlur(10)), (0, 0, 0), 0.35))
    img.alpha_composite(p, (x, y))


def armar(spec, formato, base_dir):
    M = MEDIDAS[formato]
    W, H = M["size"]
    img = Image.new("RGBA", (W, H), FONDO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2

    # --- encabezado ---
    logo = logo_mascara("texto", M["logo_w"])
    img.alpha_composite(capa_color(logo, TEXTO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + M["marca"] * 1.5
    fm = fuente(M["marca"], "SemiBold")
    txt(d, cx, y, spec["marca"].upper(), fm, GRIS, esp=M["marca"] * 0.42)
    y += alto_linea(fm) * 1.0
    ft = fuente(M["titulo"], "Bold")
    txt(d, cx, y, spec["titulo"].upper(), ft, TEXTO, esp=M["titulo"] * 0.01)
    y += alto_linea(ft) * 0.92
    pildora(img, cx, y, spec["pildora"].upper(), M["pildora"])

    # --- grilla ---
    perfumes = spec["perfumes"]
    n = len(perfumes)
    x0, x1 = M["margen"], W - M["margen"]
    col = (x1 - x0) / n
    centros = [x0 + col * (i + 0.5) for i in range(n)]
    top = M["grilla_y"]
    fin_nombres = M["frascos"][1] + M["nombre"] * 4.4

    # separadores verticales finos
    for i in range(1, n):
        xs = x0 + col * i
        d.line((xs, top + M["cab"] * 2.4, xs, fin_nombres), fill=LINEA, width=2)

    fn = fuente(M["nota"], "Medium")
    filas = [("SALIDA", "salida"), ("CORAZÓN", "corazon"), ("FONDO", "fondo")]
    for k, (titulo_fila, clave) in enumerate(filas):
        yf = top + k * M["fila_h"]
        cabecera_fila(img, x0, x1, yf, titulo_fila, M["cab"])
        yt = yf + M["cab"] * 2.7
        for c, p in zip(centros, perfumes):
            # "\n" en el spec fuerza el corte de línea; si no, se envuelve solo
            lineas = [l for parte in p[clave].split("\n") for l in envolver(d, parte, fn, col - 22)]
            # centrado vertical en el espacio de dos líneas
            alto = alto_linea(fn, 1.08)
            yy = yt + (2 - len(lineas)) * alto / 2
            for l in lineas:
                txt(d, c, yy, l, fn, TEXTO)
                yy += alto

    # --- frascos ---
    fy0, fy1 = M["frascos"]
    for c, p in zip(centros, perfumes):
        frasco(img, os.path.join(base_dir, p["imagen"]), c, fy1, (fy1 - fy0) * p.get("escala", 1.0), col * 1.12)

    # --- nombres ---
    fnom = fuente(M["nombre"], "Bold")
    for c, p in zip(centros, perfumes):
        yy = fy1 + M["nombre"] * 1.0
        for l in p["nombre"].upper().split("\n"):
            txt(d, c, yy, l, fnom, TEXTO, esp=M["nombre"] * 0.03)
            yy += alto_linea(fnom, 0.98)

    # --- pie ---
    pie(img, M["pie_y"], M["pie"], ACENTO)
    return img.convert("RGB")


def main():
    if len(sys.argv) != 4 or sys.argv[2] not in MEDIDAS:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    armar(spec, sys.argv[2], base).save(sys.argv[3], "PNG")
    print(sys.argv[3])


if __name__ == "__main__":
    main()
