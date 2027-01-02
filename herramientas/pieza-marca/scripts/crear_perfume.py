#!/usr/bin/env python3
"""
Carrusel de un perfume de LARESE STORE, con fondo blanco y el estilo de marca
(logo bordó, línea en cursiva, título en Playfair, botón y pie bordó):

  1. portada: producto grande, precio y "¡Pedí el tuyo!" (crear_pieza.py)
  2. notas: producto a la izquierda y notas de salida / corazón / fondo a la derecha
     (en historia, las notas van en tres columnas debajo del producto)

Uso:
    python3 crear_perfume.py spec.json carpeta_salida/            # post 1080x1350
    python3 crear_perfume.py spec.json carpeta_salida/ historia   # historia 1080x1920

Genera <carpeta>/1-portada.png y <carpeta>/2-notas.png (o -historia.png), y además
<carpeta>/pieza-completa.png: una sola pieza con el producto, las notas al lado, el precio y el botón.

Spec (JSON):
{
  "titulo": "Paradoxe Intense",
  "marca": "Prada",
  "tipo": "Eau de Parfum",                 # va junto a la marca: "PRADA · EAU DE PARFUM"
  "para": "Para ella",                     # "Para ella" | "Para él" | "Unisex"
  "tester": false,                         # opcional: agrega "Tester" en la línea en cursiva
  "linea": "Set de regalo · Unisex",       # opcional: reemplaza la línea en cursiva
  "precio": 768000,
  "imagen": "foto.jpg",                    # ruta absoluta o relativa al spec
  "recorte": [x0, y0, x1, y1],             # opcional: parte de la foto a usar
  "notas": [["Salida", ["Neroli"]], ["Corazón", ["Jazmín", "Ámbar"]], ["Fondo", ["Musgo"]]]
}
"""
import json
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crear_pieza as cp  # noqa: E402
from crear_pieza import Image, ImageDraw, ImageOps  # noqa: E402

BLANCO_PURO = (255, 255, 255)
TAMANOS = {"post": (1080, 1350), "historia": (1080, 1920)}


def preparar_foto(spec, carpeta_tmp):
    """Recorta la parte pedida y la rodea de blanco, así el recorte del producto sale limpio.
    Si la foto ya viene recortada con fondo transparente (PNG), se usa tal cual."""
    original = ImageOps.exif_transpose(Image.open(spec["imagen"]))
    if original.mode in ("RGBA", "LA") or "transparency" in original.info:
        rgba = original.convert("RGBA")
        if rgba.getchannel("A").getextrema()[0] < 250:
            if spec.get("recorte"):
                rgba = rgba.crop(tuple(spec["recorte"]))
            ruta = os.path.join(carpeta_tmp, "producto.png")
            rgba.save(ruta)
            return ruta
    foto = original.convert("RGB")
    if spec.get("recorte"):
        foto = foto.crop(tuple(spec["recorte"]))
    m = max(40, int(max(foto.size) * 0.04))
    lienzo = Image.new("RGB", (foto.width + 2 * m, foto.height + 2 * m), BLANCO_PURO)
    lienzo.paste(foto, (m, m))
    ruta = os.path.join(carpeta_tmp, "producto.png")
    lienzo.save(ruta)
    return ruta


def linea_cursiva(spec):
    if spec.get("linea"):  # p. ej. "Set de regalo · Unisex"
        return spec["linea"]
    partes = ["Tester" if spec.get("tester") else "Perfume", spec.get("para")]
    return " · ".join(p for p in partes if p)


def subtitulo(spec):
    return " · ".join(p for p in (spec.get("marca"), spec.get("tipo")) if p)


def portada(spec, foto, formato):
    s = {
        "formato": formato,
        "fondo": "blanco",
        "etiqueta": linea_cursiva(spec),
        "titulo": spec["titulo"].upper(),
        "subtitulo": subtitulo(spec),
        "precio": spec.get("precio"),
        "imagen": foto,
        "cta": spec.get("cta", "¡Pedí el tuyo!"),
    }
    # como en el formato anterior: título en Poppins negrita y mayúsculas,
    # precio en Poppins fina (números parejos)
    previo = (cp.precio, cp.alto_precio, cp.fuente, cp.alto_linea)
    cp.precio, cp.alto_precio = precio_fino, alto_precio_fino
    cp.fuente, cp.alto_linea = fuente_con_titulo_poppins, alto_linea_titulo
    try:
        return cp.armar(s)
    finally:
        cp.precio, cp.alto_precio, cp.fuente, cp.alto_linea = previo


_fuente_marca = cp.fuente


def fuente_titulo(tam):
    # 0.8: Poppins en mayúsculas es más ancha que Playfair; así entra en una línea como antes
    f = cp.ImageFont.truetype(os.path.join(cp.FUENTES, "Poppins-Bold.ttf"), int(tam * 0.8))
    f.es_titulo = True
    return f


_alto_linea_marca = cp.alto_linea


def alto_linea_titulo(f, k=1.0):
    """Los renglones del título en Poppins van más juntos que los de Playfair."""
    if getattr(f, "es_titulo", False) and k == 0.98:
        k = 0.86
    return _alto_linea_marca(f, k)


def fuente_con_titulo_poppins(tam, peso=b"Bold"):
    """Igual que la de la marca, pero "Bold" (títulos) en Poppins negrita en vez de Playfair."""
    nombre = peso.decode() if isinstance(peso, bytes) else peso
    if nombre in ("Bold", "ExtraBold"):
        return fuente_titulo(tam)
    return _fuente_marca(tam, peso)


def fuente_precio(tam):
    return cp.ImageFont.truetype(os.path.join(cp.FUENTES, "Poppins-SemiBold.ttf"), int(tam * 0.9))


def fuente_nota(tam):
    """Notas (Rosa, Jazmín...) en Poppins fina."""
    return cp.ImageFont.truetype(os.path.join(cp.FUENTES, "Poppins-Light.ttf"), int(tam * 0.88))


def precio_fino(img, cx, y, spec, tam):
    actual = cp.guaranies(spec.get("precio"))
    if actual:
        f = fuente_precio(tam)
        cp.txt(ImageDraw.Draw(img), cx, y, actual, f, cp.TEXTO)
        y += cp.alto_linea(f, 1.05)
    return y


def alto_precio_fino(spec, tam):
    return cp.alto_linea(fuente_precio(tam), 1.05) if spec.get("precio") else 0


def etiqueta_espaciada(d, x, y, texto, f, color, centrado=False):
    t = texto.upper()
    esp = f.size * 0.12
    if centrado:
        x -= (sum(d.textlength(c, font=f) + esp for c in t) - esp) / 2
    for ch in t:
        d.text((x, y), ch, font=f, fill=color)
        x += d.textlength(ch, font=f) + esp


def notas(spec, foto, formato, completa=False):
    previo = (cp.FONDO, cp.TEXTO, cp.GRIS)
    cp.FONDO = BLANCO_PURO
    try:
        return _notas(spec, foto, formato, completa)
    finally:
        cp.FONDO, cp.TEXTO, cp.GRIS = previo


def pieza_completa(spec, foto, formato):
    """Una sola pieza: producto con las notas al lado, precio y botón."""
    return notas(spec, foto, formato, completa=True)


def _notas(spec, foto, formato, completa=False):
    W, H = TAMANOS[formato]
    M = cp.MEDIDAS[formato]
    img = cp.fondo(W, H, cp.FONDO)
    d = ImageDraw.Draw(img)
    cx = W / 2

    # --- arriba: logo, "Notas olfativas" en cursiva, título y marca ---
    logo = cp.logo_mascara("texto", M["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.BORDO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + M["eti"] * 1.3
    fe = cp.cursiva(M["eti"] * 1.7)
    cp.txt(d, cx, y, linea_cursiva(spec) if completa else "Notas olfativas", fe, cp.GRIS)
    y += cp.alto_linea(fe, 0.95)
    cp.fuente = fuente_con_titulo_poppins  # título en Poppins negrita, como en la portada
    try:
        ft, lt, _ = cp.ajustar(d, spec["titulo"].upper(), M["tit"][0], M["tit"][1], W - 130, 2, b"Bold", 0.0)
    finally:
        cp.fuente = _fuente_marca
    for l in lt:
        cp.txt(d, cx, y, l, ft, cp.TEXTO)
        y += alto_linea_titulo(ft, 0.98)
    fs, ls, _ = cp.ajustar(d, subtitulo(spec).upper(), M["sub"], M["sub"] * 0.7, W - 180, 2, b"Medium", 0.04)
    y += 6
    for l in ls:
        cp.txt(d, cx, y, l, fs, cp.GRIS, esp=M["sub"] * 0.04)
        y += cp.alto_linea(fs, 1.15)
    top = y + 30

    pie_y = H - M["pie_y"] - M["pie"] * 2.1
    bottom = pie_y - M["pie"] * 1.6
    if completa:  # lugar para el precio y el botón, como en la portada
        alto_cta = cp.alto_linea(cp.fuente(M["cta"], b"SemiBold")) + M["cta"] * 0.9
        y_cta = pie_y - M["pie"] * 1.2 - alto_cta
        y_precio = y_cta - M["cta"] * 0.45 - alto_precio_fino(spec, M["pre"])
        bottom = y_precio - M["pre"] * 0.2

    prod, recortado = cp.cargar_producto(foto)
    grupos = spec["notas"]
    fl_base = 26 if formato == "post" else 30

    if formato == "historia":
        # notas en tres columnas abajo, producto grande arriba
        n = len(grupos)
        ancho = (W - 80) / n
        for tam in range(46, 22, -1):
            fl, fn = cp.fuente(min(fl_base, tam * 0.62), b"SemiBold"), fuente_nota(tam)
            if all(d.textlength(x, font=fn) <= ancho - 70 for _, ns in grupos for x in ns):
                break
        alto_n = cp.alto_linea(fl, 1.4) + cp.alto_linea(fn, 1.08) * max(len(ns) for _, ns in grupos)
        y_notas = bottom - alto_n - 20
        caja = (W * 0.12, top, W * 0.88, y_notas - 60)
        cp.marca_de_agua(img, (caja[1] + caja[3]) / 2)
        cp.pegar_producto(img, prod, recortado, caja)
        d = ImageDraw.Draw(img)
        for i, (et, ns) in enumerate(grupos):
            ccx = 40 + ancho * (i + 0.5)
            etiqueta_espaciada(d, ccx, y_notas, et, fl, cp.GRIS, centrado=True)
            yy = y_notas + cp.alto_linea(fl, 1.4)
            for x in ns:
                cp.txt(d, ccx, yy, x, fn, cp.TEXTO)
                yy += cp.alto_linea(fn, 1.08)
            if i:
                lx = 40 + ancho * i
                d.line((lx, y_notas + 8, lx, y_notas + alto_n - 8), fill=(225, 214, 214), width=2)
    else:
        # producto a la izquierda, notas a la derecha
        x0, x1 = 600, 1030
        for tam in range(44, 22, -1):
            fl, fn = cp.fuente(min(fl_base, tam * 0.62), b"SemiBold"), fuente_nota(tam)
            sep = tam * 1.25
            if all(d.textlength(x, font=fn) <= x1 - x0 for _, ns in grupos for x in ns):
                alto = sum(cp.alto_linea(fl, 1.35) + cp.alto_linea(fn, 1.05) * len(ns) for _, ns in grupos) \
                    + (len(grupos) - 1) * sep
                if alto <= bottom - top:
                    break
        caja = (50, top, 560, bottom)
        cp.marca_de_agua(img, (top + bottom) / 2)
        cp.pegar_producto(img, prod, recortado, caja)
        d = ImageDraw.Draw(img)
        yy = (top + bottom) / 2 - alto / 2
        for i, (et, ns) in enumerate(grupos):
            etiqueta_espaciada(d, x0, yy, et, fl, cp.GRIS)
            yy += cp.alto_linea(fl, 1.35)
            for x in ns:
                d.text((x0, yy), x, font=fn, fill=cp.TEXTO)
                yy += cp.alto_linea(fn, 1.05)
            if i < len(grupos) - 1:
                yy += sep * 0.42
                d.line((x0, yy, x0 + 70, yy), fill=cp.BORDO, width=2)
                yy += sep * 0.58

    if completa:
        precio_fino(img, cx, y_precio, spec, M["pre"])
        cp.boton(img, cx, y_cta, spec.get("cta", "¡Pedí el tuyo!"), M["cta"], cp.BORDO)
    cp.pie(img, pie_y, M["pie"], cp.BORDO)
    return img.convert("RGB")


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] not in TAMANOS):
        print(__doc__)
        sys.exit(1)
    formato = sys.argv[3] if len(sys.argv) == 4 else "post"
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    if not os.path.isabs(spec["imagen"]):
        spec["imagen"] = os.path.join(os.path.dirname(os.path.abspath(sys.argv[1])), spec["imagen"])
    carpeta = sys.argv[2]
    os.makedirs(carpeta, exist_ok=True)
    sufijo = "" if formato == "post" else "-historia"
    with tempfile.TemporaryDirectory() as tmp:
        foto = preparar_foto(spec, tmp)
        for nombre, fn in (("1-portada", portada), ("2-notas", notas), ("pieza-completa", pieza_completa)):
            ruta = os.path.join(carpeta, f"{nombre}{sufijo}.png")
            fn(spec, foto, formato).save(ruta, "PNG")
            print(ruta)


if __name__ == "__main__":
    main()
