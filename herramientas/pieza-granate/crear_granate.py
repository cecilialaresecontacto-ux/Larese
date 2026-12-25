#!/usr/bin/env python3
"""
Piezas de LARESE STORE con el estilo granate de "Sumate a nuestra comunidad".

Fondo granate con degradé, logo larese en crema, línea chica con letras separadas,
título en serif romana (Cinzel) en mayúsculas, frascos recortados con borde blanco
tipo sticker, píldoras crema con el nombre, píldora blanca con la llamada y el pie
con WhatsApp y envíos en círculos blancos.

Uso:
    python3 herramientas/pieza-granate/crear_granate.py spec.json carpeta_salida/

Spec (JSON):
{
  "formato": "post",                       # post (1080x1350) o historia (1080x1920)
  "slides": [
    {
      "linea": "PERFUMES PARA ELLA",       # línea chica de arriba
      "titulo": ["PARA EL", "DÍA A DÍA"],  # renglones del título
      "bajada": "FRESCOS Y LUMINOSOS",     # línea chica debajo del título
      "productos": [
        {"foto": "recortes/x.png", "nombre": "Bright Crystal", "detalle": "Versace · 90 ml",
         "precio": 416000, "escala": 1.0}   # "sin_borde": true = sin borde blanco tipo sticker   # "precio_antes": 500000 muestra "Antes Gs. ... · Hoy" sin tachar
      ],
      "pildoras": [{"texto": "DÍA A DÍA", "x": 0.2, "y": 0.5, "giro": 4}],   # opcionales, sueltas
      "notas": [["Salida", ["Limón"]], ["Corazón", ["Azahar"]], ["Fondo", ["Vainilla"]]],  # opcional
      "acordes": [["cálido especiado", "#C8452E", 100], ["cítrico", "#F3F58A", 80]],  # opcional, con 1 producto:
                                           # el frasco va a la izquierda y las barras a la derecha
      "brillos": true,                     # opcional: destellos crema (Navidad, fiestas)
      "tam_titulo": 1.7,                   # opcional: agranda el título
      "frase": "Regalá esta Navidad",      # opcional: frase en negrita cursiva debajo del título
      "precio_total": 99000,               # opcional: un solo precio grande para todo el combo
      "precio_total_texto": "Los 3 por",   # opcional: línea chica arriba de ese precio
      "cta": "Link en la bio para comprar"
    }
  ]
}
Las fotos se recortan solas si no vienen en PNG transparente.
"""
import json
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "pieza-fondo-blanco", "scripts"))
import crear_pieza as cp  # noqa: E402

EXTRA = os.path.join(AQUI, "..", "fuentes-extra")
CREMA = (247, 236, 228)
ROSADO = (231, 196, 180)
PILDORA = (244, 228, 217)
GRANATE = (66, 10, 16)
TAM = {"post": (1080, 1350), "historia": (1080, 1920)}


def cinzel(tam, peso="Regular"):
    f = ImageFont.truetype(os.path.join(EXTRA, "Cinzel.ttf"), int(tam))
    f.set_variation_by_name(peso)
    return f


def fondo_granate(w, h):
    yy, xx = np.mgrid[0:h, 0:w]
    dist = np.sqrt(((xx - w * 0.5) / (w * 0.72)) ** 2 + ((yy - h * 0.48) / (h * 0.62)) ** 2)
    t = np.clip(dist, 0, 1)[..., None] ** 1.3
    centro, borde = np.array((86, 16, 27)), np.array((36, 5, 10))
    arr = centro * (1 - t) + borde * t
    img = Image.fromarray(arr.astype("uint8"), "RGB")
    ruido = Image.effect_noise((w, h), 14).convert("RGB")
    return Image.blend(img, ruido, 0.025).convert("RGBA")


def espaciado(d, cx, y, texto, f, color, esp):
    cp.txt(d, cx, y, texto, f, color, esp=esp)


def sombra_suave(prod):
    """Producto recortado sin borde blanco, solo con una sombra suave (para escenas con notas)."""
    pad = 30
    out = Image.new("RGBA", (prod.width + 2 * pad, prod.height + 2 * pad), (0, 0, 0, 0))
    m = Image.new("L", out.size, 0)
    m.paste(prod.split()[3], (pad, pad))
    sombra = Image.new("RGBA", out.size, (0, 0, 0, 0))
    sombra.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.45)))
    out.alpha_composite(sombra, (0, 10))
    out.alpha_composite(prod, (pad, pad))
    return out


def sticker(prod, borde):
    """Frasco con borde blanco alrededor (como un sticker) y sombra suave."""
    pad = borde * 3
    lienzo = Image.new("RGBA", (prod.width + 2 * pad, prod.height + 2 * pad), (0, 0, 0, 0))
    lienzo.alpha_composite(prod, (pad, pad))
    a = np.array(lienzo.split()[3]) > 90
    a = ndimage.binary_fill_holes(a)
    yy, xx = np.ogrid[-borde:borde + 1, -borde:borde + 1]
    disco = xx ** 2 + yy ** 2 <= borde ** 2
    contorno = ndimage.binary_dilation(a, structure=disco)
    m = Image.fromarray((contorno * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(1.2))
    blanco = Image.new("RGBA", lienzo.size, (255, 255, 255, 0))
    blanco.putalpha(m)
    sombra = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    sombra.putalpha(m.filter(ImageFilter.GaussianBlur(borde * 1.6)).point(lambda v: int(v * 0.55)))
    out = Image.new("RGBA", lienzo.size, (0, 0, 0, 0))
    out.alpha_composite(sombra, (0, int(borde * 0.8)))
    out.alpha_composite(blanco)
    out.alpha_composite(lienzo)
    return out


def pildora(img, cx, cy, texto, tam, giro=0, fondo=PILDORA, color=GRANATE, ancho_max=None):
    f = cinzel(tam, "Bold")
    esp = tam * 0.16
    d0 = ImageDraw.Draw(img)
    w = cp.ancho_txt(d0, texto, f, esp)
    while ancho_max and w + tam * 2 > ancho_max and tam > 14:
        tam -= 1
        f = cinzel(tam, "Bold")
        esp = tam * 0.16
        w = cp.ancho_txt(d0, texto, f, esp)
    h = cp.alto_linea(f)
    px, py = tam * 1.0, tam * 0.5
    W, H = int(w + 2 * px + 40), int(h + 2 * py + 40)
    capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    caja = (20, 20, W - 20, H - 20)
    d.rounded_rectangle(caja, radius=(caja[3] - caja[1]) / 2, fill=fondo + (255,))
    cp.txt(d, W / 2, 20 + py - tam * 0.02, texto, f, color, esp=esp)
    capa = capa.rotate(giro, resample=Image.BICUBIC, expand=True)
    s = Image.new("RGBA", capa.size, (0, 0, 0, 0))
    s.putalpha(capa.split()[3].filter(ImageFilter.GaussianBlur(8)).point(lambda v: int(v * 0.45)))
    img.alpha_composite(s, (int(cx - capa.width / 2), int(cy - capa.height / 2 + 6)))
    img.alpha_composite(capa, (int(cx - capa.width / 2), int(cy - capa.height / 2)))


def boton_blanco(img, cx, y, texto, tam):
    f = cp.fuente(tam, "Medium")
    d = ImageDraw.Draw(img)
    w = d.textlength(texto, font=f)
    h = cp.alto_linea(f)
    px, py = tam * 1.1, tam * 0.5
    caja = (cx - w / 2 - px, y, cx + w / 2 + px, y + h + 2 * py)
    d.rounded_rectangle(caja, radius=(caja[3] - caja[1]) / 2, fill=(255, 255, 255))
    cp.txt(d, cx, y + py - tam * 0.06, texto, f, (40, 12, 14))
    return caja[3]


def icono(img, x, cy, r, dibujo):
    """Círculo blanco con el ícono en granate."""
    d = ImageDraw.Draw(img)
    d.ellipse((x - r, cy - r, x + r, cy + r), fill=(255, 255, 255))
    m = Image.new("RGB", img.size, (0, 0, 0))
    dibujo(ImageDraw.Draw(m), x, cy, r * 0.82)
    img.alpha_composite(cp.capa_color(m.convert("L"), GRANATE))


def pie(img, y, tam):
    w = img.size[0]
    d = ImageDraw.Draw(img)
    f = cp.fuente(tam, "Medium")
    r = tam * 1.0
    items = [(cp.icono_chat, cp.WHATSAPP), (cp.icono_camion, cp.ENVIOS)]
    sep = tam * 2.2
    anchos = [2 * r + tam * 0.6 + d.textlength(t, font=f) for _, t in items]
    x = w / 2 - (sum(anchos) + sep) / 2
    cy = y + r
    for (dib, t), aw in zip(items, anchos):
        icono(img, x + r, cy, r, dib)
        ImageDraw.Draw(img).text((x + 2 * r + tam * 0.6, cy - cp.alto_linea(f) / 2 - tam * 0.05), t, font=f, fill=CREMA)
        x += aw + sep


def cargar(ruta):
    p, ok = cp.cargar_producto(ruta)
    if p is None:
        raise SystemExit(f"No encuentro la foto {ruta}")
    return p


M = {
    "post": dict(logo_w=180, logo_y=54, linea=21, titulo=88, bajada=20, zona=(0, 0), nombre=21, detalle=16,
                 precio=29, cta=27, pie=21, pie_y=1268, cta_y=1170, borde=9),
    "historia": dict(logo_w=230, logo_y=190, linea=26, titulo=104, bajada=24, zona=(0, 0), nombre=25, detalle=19,
                     precio=36, cta=32, pie=26, pie_y=1690, cta_y=1570, borde=11),
}


def brillos(img, zonas, semilla=7):
    """Destellos de cuatro puntas, crema y suaves, en lugares fijos (no tapan el texto)."""
    rng = np.random.default_rng(semilla)
    capa = Image.new("L", img.size, 0)
    d = ImageDraw.Draw(capa)
    for (x0, y0, x1, y1, n) in zonas:
        for _ in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            r = rng.uniform(7, 17)
            a = int(rng.uniform(120, 230))
            d.polygon([(x, y - r), (x + r * 0.22, y - r * 0.22), (x + r, y), (x + r * 0.22, y + r * 0.22),
                       (x, y + r), (x - r * 0.22, y + r * 0.22), (x - r, y), (x - r * 0.22, y - r * 0.22)], fill=a)
            for _ in range(2):
                px, py = x + rng.uniform(-60, 60), y + rng.uniform(-60, 60)
                rr = rng.uniform(1.5, 3.2)
                d.ellipse((px - rr, py - rr, px + rr, py + rr), fill=int(a * 0.8))
    halo = capa.filter(ImageFilter.GaussianBlur(6))
    img.alpha_composite(cp.capa_color(halo, (240, 205, 160), 0.7))
    img.alpha_composite(cp.capa_color(capa, (252, 236, 210)))


def notas(img, y, lista, m):
    """SALIDA / CORAZÓN / FONDO en tres columnas, crema, con líneas finas entre columnas."""
    W = img.size[0]
    d = ImageDraw.Draw(img)
    fl, fn = cp.fuente(m["bajada"] * 0.85, "SemiBold"), cp.fuente(m["bajada"] * 1.2, "Light")
    filas = max(len(t) for _, t in lista)
    alto = cp.alto_linea(fl, 1.45) + cp.alto_linea(fn, 1.1) * filas
    x0, x1 = W * 0.1, W * 0.9
    col = (x1 - x0) / len(lista)
    for i, (et, items) in enumerate(lista):
        c = x0 + col * (i + 0.5)
        if i:
            d.line((x0 + col * i, y + 4, x0 + col * i, y + alto - 4), fill=(140, 70, 76), width=2)
        cp.txt(d, c, y, et.upper(), fl, ROSADO, esp=fl.size * 0.22)
        yy = y + cp.alto_linea(fl, 1.45)
        for n in items:
            cp.txt(d, c, yy, n, fn, CREMA)
            yy += cp.alto_linea(fn, 1.1)
    return y + alto


def acordes_barras(img, caja, acordes, tam):
    """ACORDES PRINCIPALES en barras de colores (como en las piezas blancas), sobre el granate."""
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = caja
    fh = cp.fuente(tam * 0.72, "SemiBold")
    n = len(acordes)
    bh = min(tam * 2.05, (y1 - y0 - cp.alto_linea(fh, 2.0)) / max(n, 1))
    fb = cp.fuente(bh * 0.44, "Medium")
    total = cp.alto_linea(fh, 1.9) + bh * n
    y = y0 + (y1 - y0 - total) / 2
    aw = x1 - x0
    espaciado(d, x0 + aw / 2, y, "ACORDES PRINCIPALES", fh, ROSADO, fh.size * 0.16)
    y += cp.alto_linea(fh, 1.9)
    for nombre, color, ancho in acordes:
        rgb = cp.hex_a_rgb(color) if isinstance(color, str) else tuple(color)
        bw = aw * max(0.3, min(1.0, ancho / 100))
        r = int(bh * 0.28)
        d.rounded_rectangle((x0, y, x0 + bw, y + bh - 1), radius=r, fill=rgb)
        d.rectangle((x0, y, x0 + r + 1, y + bh - 1), fill=rgb)
        color_t = cp.TEXTO if cp.luminancia(rgb) > 0.32 else (255, 255, 255)
        bb = fb.getbbox(nombre)
        cp.txt(d, x0 + bw / 2, y + (bh - (bb[3] - bb[1])) / 2 - bb[1], nombre, fb, color_t)
        y += bh


def slide(s, formato, base):
    W, H = TAM[formato]
    m = M[formato]
    img = fondo_granate(W, H)
    if s.get("brillos"):  # a los costados, lejos del texto y de los frascos
        brillos(img, [(30, H * 0.08, W * 0.16, H * 0.22, 3), (W * 0.84, H * 0.08, W - 30, H * 0.22, 3),
                      (25, H * 0.45, W * 0.12, H * 0.75, 2), (W * 0.88, H * 0.45, W - 25, H * 0.75, 2)])
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = cp.logo_mascara("texto", m["logo_w"])
    img.alpha_composite(cp.capa_color(logo, CREMA), (int(cx - logo.width / 2), m["logo_y"]))
    y = m["logo_y"] + logo.height + m["linea"] * 1.9
    if s.get("linea"):
        f = cp.fuente(m["linea"], "Medium")
        espaciado(d, cx, y, s["linea"].upper(), f, ROSADO, m["linea"] * 0.38)
        y += cp.alto_linea(f) + m["titulo"] * 0.3
    tt = m["titulo"] * s.get("tam_titulo", 1.0)  # "tam_titulo": 1.7 para un título bien grande (NAVIDAD)
    ft = cinzel(tt)
    for l in s["titulo"]:
        l = l.upper()
        w = cp.ancho_txt(d, l, ft, tt * 0.02)
        f2 = ft
        if w > W - 110:  # renglón largo: se achica para que entre
            f2 = cinzel(tt * (W - 110) / w)
        cp.txt(d, cx, y, l, f2, CREMA, esp=f2.size * 0.02)
        y += cp.alto_linea(f2, 1.02)
    if s.get("frase"):  # frase en cursiva debajo del título ("Regalá esta Navidad o autoregalate")
        ff = ImageFont.truetype(os.path.join(EXTRA, "PlayfairDisplay-Italic.ttf"), int(m["titulo"] * 0.46))
        ff.set_variation_by_name("Bold Italic")  # negrita cursiva
        y -= m["titulo"] * 0.05
        for renglon in s["frase"].split("\n"):  # "\n" en la frase = otro renglón
            cp.txt(d, cx, y, renglon, ff, ROSADO)
            y += cp.alto_linea(ff) * 0.9
        y += cp.alto_linea(ff) * 0.08
    if s.get("bajada"):
        y += m["bajada"] * 0.7
        f = cp.fuente(m["bajada"], "Medium")
        espaciado(d, cx, y, s["bajada"].upper(), f, CREMA, m["bajada"] * 0.34)
        y += cp.alto_linea(f)
    if s.get("notas"):
        y = notas(img, y + m["bajada"] * 1.6, s["notas"], m) - m["titulo"] * 0.2

    # --- productos ---
    prods = s.get("productos") or []
    fn = cp.fuente(m["detalle"], "Medium")
    fp = cp.fuente(m["precio"] * (1.75 if len(prods) == 1 else 1.0), "SemiBold")  # un solo producto: precio grande
    con_texto = any(p.get("precio") or p.get("detalle") for p in prods)
    abajo_txt = (m["nombre"] * 1.2 + cp.alto_linea(fn) * 1.3 + cp.alto_linea(fp) * 1.1) if con_texto else 0
    ft = cp.fuente(m["precio"] * 1.9, "SemiBold")
    alto_total = 0
    if s.get("precio_total"):  # precio único del combo, grande y centrado debajo de los frascos
        alto_total = cp.alto_linea(ft) * 1.1 + (cp.alto_linea(fn) * 1.3 if s.get("precio_total_texto") else 0)
        if not con_texto:
            abajo_txt = m["nombre"] * 1.2
        abajo_txt += alto_total
    con_acordes = bool(s.get("acordes")) and len(prods) == 1
    acordes_abajo = con_acordes and (formato == "historia" or bool(s.get("acordes_abajo")))
    tam_ac = m["nombre"] * 1.15 * s.get("tam_acordes", 1.0)
    alto_ac = (cp.alto_linea(cp.fuente(tam_ac * 0.72, "SemiBold"), 1.9) + tam_ac * 1.45 * len(s.get("acordes") or [])
               + m["nombre"] * 1.2) if acordes_abajo else 0
    abajo_txt += alto_ac
    top = y + m["titulo"] * 0.55
    base_y = m["cta_y"] - m["cta"] * 1.1 - abajo_txt - m["nombre"] * 1.2
    n = max(1, len(prods))
    margen = 44
    col = (W - 2 * margen) / n
    if con_acordes and not acordes_abajo:  # post: frasco a la izquierda, barras a la derecha
        col = W * 0.46
        margen = W * 0.27 - col / 2
    alto_max = base_y - top
    stickers = []
    for p in prods:
        im = cargar(os.path.join(base, p["foto"]))
        e = p.get("escala", 1.0)
        esc = min(alto_max * e / im.height, (col - 18) * (e if p.get("sin_borde") else min(e, 1.0)) / im.width)
        im = im.resize((max(1, int(im.width * esc)), max(1, int(im.height * esc))), Image.LANCZOS)
        stickers.append(sombra_suave(im) if p.get("sin_borde") else sticker(im, m["borde"]))
    # el bloque de frascos + textos queda centrado entre el título y el botón
    if stickers:
        pad = m["borde"] * 3
        hmax = max(st.height - 2 * pad for st in stickers)
        bloque = hmax + m["nombre"] * 1.2 + abajo_txt
        libre = (m["cta_y"] - m["cta"] * 0.9) - top
        base_y = top + max(0, (libre - bloque) / 2) + hmax
    for i, (p, st) in enumerate(zip(prods, stickers)):
        pcx = margen + col * (i + 0.5) + p.get("dx", 0)
        pad = m["borde"] * 3
        img.alpha_composite(st, (int(pcx - st.width / 2), int(base_y - st.height + pad)))
    giros = [-4, 3, -2, 4]
    for i, p in enumerate(prods):
        pcx = margen + col * (i + 0.5) + p.get("dx", 0)
        if p.get("nombre"):
            pildora(img, pcx, base_y + m["nombre"] * 0.4, p["nombre"].upper(), m["nombre"], giros[i % 4],
                    ancho_max=col + 10)
        yy = base_y + m["nombre"] * 2.0
        d = ImageDraw.Draw(img)
        if p.get("detalle"):
            espaciado(d, pcx, yy, p["detalle"].upper(), fn, ROSADO, m["detalle"] * 0.2)
            yy += cp.alto_linea(fn) * 1.3
        if p.get("precio_antes"):  # precio anterior, sin tachar, más chico y en rosado
            fa = cp.fuente(fp.size * 0.5, "Medium")
            cp.txt(d, cx if con_acordes else pcx, yy, "Antes " + cp.guaranies(p["precio_antes"]) + " · Hoy", fa, ROSADO)
            yy += cp.alto_linea(fa) * 1.05
        if p.get("precio"):
            cp.txt(d, cx if con_acordes else pcx, yy, cp.guaranies(p["precio"]), fp, CREMA)
            yy += cp.alto_linea(fp) * 1.1
        if acordes_abajo:
            acordes_barras(img, (W * 0.16, yy + m["nombre"] * 0.4, W * 0.84, yy + alto_ac - m["nombre"] * 0.4),
                           s["acordes"], tam_ac)
    if con_acordes and not acordes_abajo and stickers:
        acordes_barras(img, (W * 0.53, base_y - hmax, W - 52, base_y), s["acordes"], m["nombre"] * 1.15)
    if s.get("precio_total") and stickers:
        d = ImageDraw.Draw(img)
        yy = base_y + m["nombre"] * 2.0
        if any(p.get("detalle") for p in prods):
            yy += cp.alto_linea(fn) * 1.3
        if any(p.get("precio") for p in prods):
            yy += cp.alto_linea(fp) * 1.1
        yy += m["nombre"] * 0.3
        if s.get("precio_total_texto"):
            espaciado(d, cx, yy, s["precio_total_texto"].upper(), fn, ROSADO, m["detalle"] * 0.2)
            yy += cp.alto_linea(fn) * 1.3
        cp.txt(d, cx, yy, cp.guaranies(s["precio_total"]), ft, CREMA)
    for pl in s.get("pildoras") or []:
        pildora(img, W * pl["x"], H * pl["y"], pl["texto"].upper(), pl.get("tam", m["nombre"] * 1.15), pl.get("giro", 0))

    if s.get("cta"):
        boton_blanco(img, cx, m["cta_y"], s["cta"], m["cta"])
    pie(img, m["pie_y"], m["pie"])
    return img.convert("RGB")


def main():
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(1)
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    os.makedirs(sys.argv[2], exist_ok=True)
    formato = spec.get("formato", "post")
    for i, s in enumerate(spec["slides"], 1):
        ruta = os.path.join(sys.argv[2], f"{formato}-{i:02d}.png")
        slide(s, formato, base).save(ruta)
        print(ruta)


if __name__ == "__main__":
    main()
