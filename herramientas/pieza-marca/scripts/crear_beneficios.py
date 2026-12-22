#!/usr/bin/env python3
"""
Anuncio de producto con BENEFICIOS (fondo blanco, estilo de marca LARESE STORE).

Logo larese bordó, la marca del producto en serif, el nombre grande (Poppins negrita),
una píldora con la frase, el producto a la izquierda y la lista de beneficios con
íconos a la derecha; abajo el precio (si hay), botón y pie.

Uso:
    python3 crear_beneficios.py spec.json salida.png            # post 1080x1350
    python3 crear_beneficios.py spec.json salida.png historia   # historia 1080x1920

Spec (JSON):
{
  "marca": "Medicube",
  "titulo": "Ribbon Cherry",
  "subtitulo": "Glass Hair Brush",
  "frase": "Cabello más liso, brillante y saludable",
  "imagen": "../fotos/medicube-ribbon-cherry.png",
  "beneficios": [["brillo", "Efecto **glass hair** con más brillo"], ...],   # íconos: brillo, ondas, peine, gota, masaje
  "precio": 150000,                 # opcional
  "cta": "¡Pedí el tuyo!"
}
En los beneficios, lo que va entre ** sale en negrita.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crear_perfume as cpf  # noqa: E402
import crear_pieza as cp  # noqa: E402
from crear_pieza import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

BLANCO = (255, 255, 255)
ROSA_SUAVE = (248, 236, 238)
MEDIDAS = {
    "post": dict(size=(1080, 1350), logo_w=180, logo_y=44, marca=36, tit=92, sub=50, frase=28, ben=27,
                 icon=46, pre=64, cta=32, pie=22, pie_y=48),
    "historia": dict(size=(1080, 1920), logo_w=220, logo_y=170, marca=42, tit=104, sub=58, frase=32, ben=29,
                     icon=38, pre=78, cta=38, pie=28, pie_y=190),
}


def poppins(peso, tam):
    return ImageFont.truetype(os.path.join(cp.FUENTES, f"Poppins-{peso}.ttf"), int(tam))


def serif(tam):
    f = ImageFont.truetype(os.path.join(cp.FUENTES, "PlayfairDisplay.ttf"), int(tam))
    try:
        f.set_variation_by_axes([500])
    except Exception:
        pass
    return f


# ---------- íconos de línea, en bordó ----------

def icono(d, nombre, cx, cy, r, color):
    w = max(3, int(r * 0.09))
    if nombre == "brillo":
        def estrella(x, y, s):
            pts = []
            for i in range(8):
                rr = s if i % 2 == 0 else s * 0.28
                ang = i * 3.14159 / 4 - 3.14159 / 2
                import math
                pts.append((x + rr * math.cos(ang), y + rr * math.sin(ang)))
            d.line(pts + [pts[0]], fill=color, width=w, joint="curve")
        estrella(cx - r * 0.12, cy - r * 0.15, r * 0.42)
        estrella(cx + r * 0.38, cy + r * 0.32, r * 0.24)
        estrella(cx - r * 0.42, cy + r * 0.42, r * 0.16)
    elif nombre == "ondas":
        import math
        for k in (-0.32, 0, 0.32):
            pts = [(cx + r * k + r * 0.1 * math.sin(t / 6 * 2 * math.pi), cy - r * 0.5 + r * t / 6)
                   for t in range(0, 7)]
            d.line(pts, fill=color, width=w, joint="curve")
    elif nombre == "peine":
        x0, y0, x1, y1 = cx - r * 0.55, cy - r * 0.32, cx + r * 0.55, cy - r * 0.05
        d.rounded_rectangle((x0, y0, x1, y1), radius=r * 0.08, outline=color, width=w)
        n = 7
        for i in range(n):
            x = x0 + r * 0.1 + i * (x1 - x0 - r * 0.2) / (n - 1)
            d.line((x, y1, x, cy + r * 0.45), fill=color, width=w)
    elif nombre == "gota":
        import math
        pts = []
        for i in range(41):
            t = i / 40 * 2 * math.pi
            x = cx + r * 0.42 * math.sin(t) * (1 - math.cos(t)) / 2 * 1.6
            y = cy + r * 0.55 - r * 0.55 * (1 - math.cos(t)) / 2 * 1.9 * (0.5 + 0.5 * math.cos(t / 2) ** 0)
            pts.append((x, y))
        top = (cx, cy - r * 0.55)
        d.line([top, (cx - r * 0.36, cy + r * 0.1)], fill=color, width=w)
        d.line([top, (cx + r * 0.36, cy + r * 0.1)], fill=color, width=w)
        d.arc((cx - r * 0.38, cy - r * 0.12, cx + r * 0.38, cy + r * 0.58), 0, 180, fill=color, width=w)
        d.arc((cx - r * 0.38, cy - r * 0.12, cx + r * 0.38, cy + r * 0.58), 160, 200, fill=color, width=w)
        d.arc((cx - r * 0.38, cy - r * 0.12, cx + r * 0.38, cy + r * 0.58), -20, 20, fill=color, width=w)
    elif nombre == "masaje":
        d.arc((cx - r * 0.55, cy - r * 0.05, cx + r * 0.55, cy + r * 0.75), 180, 360, fill=color, width=w)
        d.line((cx, cy - r * 0.55, cx, cy + r * 0.3), fill=color, width=w)
        d.ellipse((cx - r * 0.1, cy + r * 0.22, cx + r * 0.1, cy + r * 0.42), outline=color, width=w)
        d.arc((cx - r * 0.25, cy - r * 0.6, cx + r * 0.05, cy - r * 0.1), 270, 90, fill=color, width=w)
    else:
        d.ellipse((cx - r * 0.2, cy - r * 0.2, cx + r * 0.2, cy + r * 0.2), fill=color)


def texto_mixto(d, x, y, texto, tam, ancho):
    """Escribe texto con partes **en negrita**, partiendo en líneas. Devuelve el alto usado."""
    fr, fb = poppins("Regular" if os.path.exists(os.path.join(cp.FUENTES, "Poppins-Regular.ttf")) else "Medium", tam), \
        poppins("Bold", tam)
    # cada palabra es una lista de trozos (texto, negrita); "**liviana**, no" deja la coma pegada
    palabras, pegar = [], False
    for i, trozo in enumerate(texto.split("**")):
        for j, p in enumerate(trozo.split()):
            if j == 0 and pegar and palabras and not trozo[:1].isspace():
                palabras[-1].append((p, i % 2 == 1))
            else:
                palabras.append([(p, i % 2 == 1)])
        pegar = bool(trozo) and not trozo[-1:].isspace()
    lineas, act, w = [], [], 0
    esp = d.textlength(" ", font=fr)
    for pal in palabras:
        pw = sum(d.textlength(p, font=fb if b else fr) for p, b in pal)
        if act and w + esp + pw > ancho:
            lineas.append(act)
            act, w = [], 0
        w += (esp if act else 0) + pw
        act.append(pal)
    if act:
        lineas.append(act)
    lh = cp.alto_linea(fr, 1.08)
    for k, ln in enumerate(lineas):
        xx = x
        for pal in ln:
            for p, b in pal:
                f = fb if b else fr
                d.text((xx, y + k * lh), p, font=f, fill=cp.TINTA if b else (90, 70, 70))
                xx += d.textlength(p, font=f)
            xx += esp
    return lh * len(lineas)


def armar(spec, base, formato="post"):
    M = MEDIDAS[formato]
    W, H = M["size"]
    img = Image.new("RGBA", (W, H), BLANCO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = cp.logo_mascara("texto", M["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.BORDO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + 22

    fm = serif(M["marca"])
    marca = spec.get("marca", "").upper()
    esp = M["marca"] * 0.16
    wm = sum(d.textlength(c, font=fm) + esp for c in marca) - esp
    xx = cx - wm / 2
    for c in marca:
        d.text((xx, y), c, font=fm, fill=cp.TINTA)
        xx += d.textlength(c, font=fm) + esp
    y += cp.alto_linea(fm, 1.05)

    for tam in range(M["tit"], 40, -2):
        ft = poppins("Bold", tam)
        if d.textlength(spec["titulo"], font=ft) <= W - 100:
            break
    cp.txt(d, cx, y, spec["titulo"], ft, cp.BORDO)
    y += cp.alto_linea(ft, 0.92)
    if spec.get("subtitulo"):
        fs = poppins("Medium", M["sub"])
        cp.txt(d, cx, y, spec["subtitulo"], fs, cp.TINTA)
        y += cp.alto_linea(fs, 1.05)
    if spec.get("frase"):
        ff = poppins("Medium", M["frase"])
        tw = d.textlength(spec["frase"], font=ff)
        hh = cp.alto_linea(ff)
        px, py = M["frase"] * 1.0, M["frase"] * 0.38
        y += 10
        d.rounded_rectangle((cx - tw / 2 - px, y, cx + tw / 2 + px, y + hh + 2 * py), radius=(hh + 2 * py) / 2,
                            fill=ROSA_SUAVE)
        cp.txt(d, cx, y + py - M["frase"] * 0.05, spec["frase"], ff, cp.TINTA)
        y += hh + 2 * py
    top = y + 34

    # abajo
    pie_y = H - M["pie_y"] - M["pie"] * 2.1
    fb = poppins("SemiBold", M["cta"])
    alto_btn = cp.alto_linea(fb) + M["cta"] * 0.9
    y_btn = pie_y - M["pie"] * 1.3 - alto_btn
    bottom = y_btn - 30
    if spec.get("precio"):
        fp = cpf.fuente_precio(M["pre"])
        y_pre = y_btn - M["cta"] * 0.5 - cp.alto_linea(fp, 1.0)
        bottom = y_pre - 24

    # beneficios a la derecha
    vertical = formato == "historia"
    col_x = W * 0.17 if vertical else W * 0.585
    r = M["icon"]
    ancho_txt = W - col_x - 2 * r - (110 if vertical else 50)
    items = spec.get("beneficios", [])
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    altos = [max(2 * r, texto_mixto(tmp, 0, 0, t, M["ben"], ancho_txt)) for _, t in items]
    gap = 12 if vertical else 22
    total = sum(altos) + (len(items) - 1) * gap
    if vertical:  # producto grande arriba, beneficios en una columna debajo
        yb = bottom - total
        bottom_prod = yb - 30
    else:
        yb = (top + bottom) / 2 - total / 2

    # producto a la izquierda
    ruta = spec["imagen"] if os.path.isabs(spec["imagen"]) else os.path.join(base, spec["imagen"])
    prod = Image.open(ruta).convert("RGBA")
    caja = (70, top, W - 70, bottom_prod) if vertical else (30, top, col_x - 20, bottom)
    esc = min((caja[2] - caja[0]) / prod.width, (caja[3] - caja[1]) / prod.height)
    p = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
    px = int((caja[0] + caja[2] - p.width) / 2)
    py = int((caja[1] + caja[3] - p.height) / 2)
    sombra = Image.new("L", img.size, 0)
    ImageDraw.Draw(sombra).ellipse((px + p.width * 0.1, py + p.height - 20, px + p.width * 0.8, py + p.height + 24), fill=130)
    img.alpha_composite(cp.capa_color(sombra.filter(ImageFilter.GaussianBlur(20)), (0, 0, 0), 0.45))
    img.alpha_composite(p, (px, py))

    d = ImageDraw.Draw(img)
    for (ic, txt_b), alto in zip(items, altos):
        icx, icy = col_x + r, yb + alto / 2
        d.ellipse((icx - r, icy - r, icx + r, icy + r), fill=ROSA_SUAVE)
        icono(d, ic, icx, icy, r * 0.82, cp.BORDO)
        # medir alto del texto para centrarlo
        tmp = Image.new("RGB", (10, 10))
        h_txt = texto_mixto(ImageDraw.Draw(tmp), 0, 0, txt_b, M["ben"], ancho_txt)
        texto_mixto(d, col_x + 2 * r + 22, icy - h_txt / 2, txt_b, M["ben"], ancho_txt)
        yb += alto + gap

    if spec.get("precio"):
        cp.txt(d, cx, y_pre, cp.guaranies(spec["precio"]), fp, cp.TINTA)
    cp.boton(img, cx, y_btn, spec.get("cta", "¡Pedí el tuyo!"), M["cta"], cp.BORDO)
    cp.pie(img, pie_y, M["pie"], cp.BORDO)
    return img.convert("RGB")


def main():
    if len(sys.argv) not in (3, 4) or (len(sys.argv) == 4 and sys.argv[3] not in MEDIDAS):
        print(__doc__)
        sys.exit(1)
    formato = sys.argv[3] if len(sys.argv) == 4 else "post"
    with open(sys.argv[1], encoding="utf-8") as fh:
        spec = json.load(fh)
    base = os.path.dirname(os.path.abspath(sys.argv[1]))
    os.makedirs(os.path.dirname(os.path.abspath(sys.argv[2])), exist_ok=True)
    armar(spec, base, formato).save(sys.argv[2], "PNG")
    print(sys.argv[2])


if __name__ == "__main__":
    main()
