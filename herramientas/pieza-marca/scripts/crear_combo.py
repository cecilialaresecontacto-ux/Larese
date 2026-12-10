#!/usr/bin/env python3
"""
Anuncio de COMBO de perfumes de LARESE STORE (fondo blanco, estilo de marca).

Logo larese bordó, línea en cursiva, título en Poppins negrita, los perfumes que
trae, los productos juntos en el centro, "Todo por" + precio en Poppins semi gruesa,
botón bordó y pie.

Uso:
    python3 crear_combo.py spec.json salida.png            # post 1080x1350
    python3 crear_combo.py spec.json salida.png historia   # historia 1080x1920

Spec (JSON):
{
  "linea": "Combo · 8 perfumes",
  "titulo": "Combo Afnan 9",
  "detalle": "2 de cada uno",
  "productos": [{"nombre": "9 AM Dive", "imagen": "fotos/9am-dive.png"}, ...],
  "precio": 872300,
  "precio_texto": "Todo por",
  "sello": "x2",                       # opcional: círculo bordó arriba a la derecha de los productos
  "cta": "¡Pedí tu combo por WhatsApp!"
}
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crear_perfume as cpf  # noqa: E402
import crear_pieza as cp  # noqa: E402
from crear_pieza import Image, ImageDraw, ImageFilter, ImageFont  # noqa: E402

BLANCO = (255, 255, 255)
MEDIDAS = {
    "post": dict(size=(1080, 1350), logo_w=190, logo_y=46, cur=50, tit=86, det=24, pre=78, cta=32, pie=22, pie_y=48),
    "historia": dict(size=(1080, 1920), logo_w=230, logo_y=170, cur=58, tit=100, det=28, pre=92, cta=38, pie=28, pie_y=190),
}


def poppins(peso, tam):
    return ImageFont.truetype(os.path.join(cp.FUENTES, f"Poppins-{peso}.ttf"), int(tam))


def grupo_dos_filas(prods, ancho, alto):
    """4 productos: los del medio atrás y arriba, los de las puntas adelante y abajo."""
    atras, adelante = [prods[1], prods[2]], [prods[0], prods[3]]
    k_atras, solape_v = 0.9, 0.3
    h = alto / (k_atras + 1 - solape_v * k_atras)
    while True:
        wa = [p.width * h * k_atras / p.height for p in atras]
        wf = [p.width * h / p.height for p in adelante]
        if sum(wa) * 0.94 <= ancho * 0.9 and sum(wf) <= ancho * 0.98 or h < 50:
            break
        h *= 0.97
    ha = h * k_atras
    lienzo = Image.new("RGBA", (int(ancho), int(alto)), (0, 0, 0, 0))
    y_atras = int(alto - h - ha * (1 - solape_v))
    xa = (ancho - sum(wa) * 0.94) / 2
    for p, w in zip(atras, wa):
        lienzo.alpha_composite(p.resize((int(w), int(ha)), Image.LANCZOS), (int(xa), y_atras))
        xa += w * 0.94
    sombra = Image.new("L", lienzo.size, 0)
    ImageDraw.Draw(sombra).ellipse((30, alto - 34, ancho - 30, alto + 18), fill=150)
    lienzo.alpha_composite(cp.capa_color(sombra.filter(ImageFilter.GaussianBlur(22)), (0, 0, 0), 0.5))
    y_f = int(alto - h)
    lienzo.alpha_composite(adelante[0].resize((int(wf[0]), int(h)), Image.LANCZOS), (0, y_f))
    lienzo.alpha_composite(adelante[1].resize((int(wf[1]), int(h)), Image.LANCZOS), (int(ancho - wf[1]), y_f))
    return lienzo


def grupo_productos(prods, ancho, alto):
    """Los productos en fila, un poco superpuestos; los del medio, más grandes y adelante."""
    n = len(prods)
    if n == 4:
        return grupo_dos_filas(prods, ancho, alto)
    escalas = [1.0 if 0 < i < n - 1 else 0.88 for i in range(n)] if n > 2 else [1.0] * n
    solape = 0.16
    # alto base que hace entrar todo en el ancho
    base = alto
    while True:
        tam = [(p.width * base * e / p.height, base * e) for p, e in zip(prods, escalas)]
        total = sum(w for w, _ in tam) - solape * sum(w for w, _ in tam[1:])
        if total <= ancho or base < 50:
            break
        base *= 0.97
    lienzo = Image.new("RGBA", (int(ancho), int(alto)), (0, 0, 0, 0))
    x = (ancho - total) / 2
    pos = []
    for (p, (w, h)) in zip(prods, tam):
        r = p.resize((max(1, int(w)), max(1, int(h))), Image.LANCZOS)
        pos.append((r, int(x), int(alto - h)))
        x += w * (1 - solape)
    # sombra de piso
    sombra = Image.new("L", lienzo.size, 0)
    ImageDraw.Draw(sombra).ellipse(((ancho - total) / 2 + 20, alto - 34, (ancho + total) / 2 - 20, alto + 18), fill=150)
    lienzo.alpha_composite(cp.capa_color(sombra.filter(ImageFilter.GaussianBlur(22)), (0, 0, 0), 0.5))
    # orden de dibujo: extremos atrás, centro adelante
    orden = sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2))
    for i in orden:
        r, px, py = pos[i]
        lienzo.alpha_composite(r, (px, py))
    return lienzo


def armar(spec, base_dir, formato="post"):
    M = MEDIDAS[formato]
    W, H = M["size"]
    img = Image.new("RGBA", (W, H), BLANCO + (255,))
    d = ImageDraw.Draw(img)
    cx = W / 2

    logo = cp.logo_mascara("texto", M["logo_w"])
    img.alpha_composite(cp.capa_color(logo, cp.BORDO), (int(cx - logo.width / 2), M["logo_y"]))
    y = M["logo_y"] + logo.height + 20
    fc = cp.cursiva(M["cur"])
    cp.txt(d, cx, y, spec.get("linea", "Combo"), fc, cp.MALVA)
    y += cp.alto_linea(fc, 0.95)

    for tam in range(M["tit"], 40, -2):
        ft = poppins("Bold", tam)
        lt = cp.envolver(d, spec["titulo"].upper(), ft, W - 100)
        if len(lt) <= 2:
            break
    for l in lt:
        cp.txt(d, cx, y, l, ft, cp.TINTA)
        y += cp.alto_linea(ft, 0.88)

    nombres = " · ".join(p["nombre"] for p in spec["productos"]).upper()
    if spec.get("detalle"):
        nombres = f'{spec["detalle"].upper()}: {nombres}'
    fd, ld, _ = cp.ajustar(d, nombres, M["det"], M["det"] * 0.75, W - 120, 2, b"Medium", 0.04)
    y += 6
    for l in ld:
        cp.txt(d, cx, y, l, fd, cp.MALVA, esp=M["det"] * 0.04)
        y += cp.alto_linea(fd, 1.2)
    top = y + 20

    # abajo: "Todo por", precio, botón, pie
    pie_y = H - M["pie_y"] - M["pie"] * 2.1
    fb = poppins("SemiBold", M["cta"])
    alto_btn = cp.alto_linea(fb) + M["cta"] * 0.9
    y_btn = pie_y - M["pie"] * 1.3 - alto_btn
    fp = cpf.fuente_precio(M["pre"])
    y_pre = y_btn - M["cta"] * 0.5 - cp.alto_linea(fp, 1.0)
    fpt = poppins("Medium", M["det"] * 1.15)
    y_pt = y_pre - cp.alto_linea(fpt, 1.0) + 4
    bottom = y_pt - 26

    prods = []
    for p in spec["productos"]:
        ruta = p["imagen"] if os.path.isabs(p["imagen"]) else os.path.join(base_dir, p["imagen"])
        im, _ = cp.cargar_producto(ruta)
        prods.append(im)
    grupo = grupo_productos(prods, W - 70, bottom - top)
    cp.marca_de_agua(img, (top + bottom) / 2)
    img.alpha_composite(grupo, (35, int(top)))

    if spec.get("sello"):
        r = W * (0.075 if len(spec["sello"]) <= 4 else 0.1)
        cp.sello(img, W - r - 50, top + r + 10, spec["sello"], r, BLANCO)

    d = ImageDraw.Draw(img)
    cp.txt(d, cx, y_pt, spec.get("precio_texto", "Todo por"), fpt, cp.MALVA)
    cp.txt(d, cx, y_pre, cp.guaranies(spec["precio"]), fp, cp.TINTA)
    cp.boton(img, cx, y_btn, spec.get("cta", "¡Pedí tu combo!"), M["cta"], cp.BORDO)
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
