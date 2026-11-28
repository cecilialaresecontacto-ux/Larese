#!/usr/bin/env python3
"""
Historia "Black Friday extendido · nuestros favoritos" de LARESE STORE (1080x1920).

Estilo de la referencia que mandó la dueña (BLACK FRIDAY repetido de fondo, aros de
"ofertas", letra cursiva, frascos inclinados con etiquetas y monograma "la"), pero
con FONDO BLANCO y textos oscuros, como pide el CLAUDE.md del repo.

Uso: python3 crear_historia_favoritos.py salida.png
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = Path(__file__).resolve().parent
REPO = AQUI.parent
ASSETS = REPO / "herramientas/pieza-fondo-blanco/assets"

W, H = 1080, 1920
BLANCO = (255, 255, 255)
NEGRO = (22, 22, 22)
GRIS = (95, 95, 95)
FONDO_TXT = (241, 237, 232)       # "BLACK FRIDAY" de fondo, apenas visible
DORADO = (196, 164, 122)          # aros
DORADO_OSC = (150, 116, 70)       # cursiva y líneas de las etiquetas
TXT_ARO = (60, 44, 26)

PRODUCTOS = [
    # archivo, recorte horizontal (0-1), alto en px, centro x, base y, giro (grados), etiqueta
    ("historias-dulces/scandal.png", (308 / 540, 1.0), 560, 285, 1430, 9, "Scandal"),
    ("historias-dulces/lavie.jpg", (0.0, 260 / 540), 560, 800, 1440, -9, "La Vie Est Belle"),
    ("lanzamientos/ysl-libre-berry-crush-hd.png", (0.0, 1020 / 2200), 620, 545, 1290, 0, "Libre Berry Crush"),
]
ORDEN_DIBUJO = [2, 0, 1]   # el del centro atrás, los inclinados adelante


def fuente(nombre, tam):
    rutas = {
        "serif": AQUI / "fuentes/PlayfairDisplay-Regular.woff",
        "script": AQUI / "fuentes/PinyonScript-Regular.woff",
        "medium": ASSETS / "fonts/Poppins-Medium.ttf",
        "semibold": ASSETS / "fonts/Poppins-SemiBold.ttf",
        "bold": ASSETS / "fonts/Poppins-Bold.ttf",
    }
    return ImageFont.truetype(str(rutas[nombre]), tam)


def recortar(ruta, x0, x1, umbral=16):
    """Saca el fondo blanco con relleno desde los bordes y devuelve RGBA recortado."""
    im = Image.open(ruta).convert("RGB")
    w, h = im.size
    im = im.crop((int(w * x0), 0, int(w * x1), h))
    w, h = im.size
    trabajo = im.copy()
    marca = (255, 0, 255)
    paso = max(1, w // 80)
    semillas = ([(x, 0) for x in range(0, w, paso)] + [(x, h - 1) for x in range(0, w, paso)]
                + [(0, y) for y in range(0, h, paso)] + [(w - 1, y) for y in range(0, h, paso)])
    for s in semillas:
        if trabajo.getpixel(s) != marca and min(trabajo.getpixel(s)) > 225:
            ImageDraw.floodfill(trabajo, s, marca, thresh=umbral)
    a = np.asarray(trabajo)
    m = ~((a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255))
    mascara = Image.fromarray((m * 255).astype(np.uint8))
    mascara = mascara.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
    out = im.convert("RGBA")
    out.putalpha(mascara)
    return out.crop(mascara.point(lambda v: 255 if v > 40 else 0).getbbox())


def fondo_black_friday(img):
    d = ImageDraw.Draw(img)
    f = fuente("serif", 168)
    frase = "BLACK FRIDAY  " * 4
    ancho = d.textlength("BLACK FRIDAY  ", font=f)
    for i, y in enumerate(range(-40, 760, 150)):
        x = -ancho * (0.18 if i % 2 == 0 else 0.62)
        d.text((x, y), frase, font=f, fill=FONDO_TXT)


def aro(img, cx, cy, r, grosor, desde, hasta, texto="ofertas", sentido=1):
    """Banda dorada en arco con 'ofertas ·' escrito a lo largo (ángulos en grados, 0 = derecha).
    sentido=1 escribe en sentido horario; -1 en antihorario (para que se lea derecho arriba a la izquierda)."""
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa)
    caja = (cx - r, cy - r, cx + r, cy + r)
    d.arc(caja, desde, hasta, fill=DORADO + (255,), width=grosor)
    f = fuente("semibold", int(grosor * 0.56))
    rt = r - grosor / 2                      # radio del centro de la banda
    secuencia = (" · " + texto) * 40
    a0, a1 = math.radians(desde), math.radians(hasta)
    ang, fin = (a0 + 0.03, a1) if sentido == 1 else (a1 - 0.03, a0)
    i = 0
    while True:
        ch = secuencia[i % len(secuencia)]
        aw = d.textlength(ch, font=f) + grosor * 0.02
        medio = ang + sentido * (aw / 2) / rt
        if (medio - fin) * sentido > -0.02:
            break
        x = cx + rt * math.cos(medio)
        y = cy + rt * math.sin(medio)
        tam = int(grosor * 1.2)
        letra = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
        ImageDraw.Draw(letra).text((tam / 2, tam / 2), ch, font=f, fill=TXT_ARO + (255,), anchor="mm")
        letra = letra.rotate(-math.degrees(medio) - 90 * sentido, resample=Image.BICUBIC)
        capa.alpha_composite(letra, (int(x - tam / 2), int(y - tam / 2)))
        ang += sentido * aw / rt
        i += 1
    img.alpha_composite(capa)


def logo(img, nombre, ancho, cx, y, color=NEGRO):
    m = Image.open(ASSETS / f"{nombre}.png").convert("L")
    m = m.resize((ancho, int(m.height * ancho / m.width)), Image.LANCZOS)
    capa = Image.new("RGBA", m.size, color + (255,))
    capa.putalpha(m)
    img.alpha_composite(capa, (int(cx - ancho / 2), int(y)))
    return y + m.height


def sombra(img, cx, y, ancho, alto, opacidad=70):
    capa = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(capa).ellipse((cx - ancho / 2, y - alto / 2, cx + ancho / 2, y + alto / 2),
                                 fill=(0, 0, 0, opacidad))
    img.alpha_composite(capa.filter(ImageFilter.GaussianBlur(alto * 0.6)))


def producto(img, prod, alto, cx, base, giro):
    p = prod.resize((int(prod.width * alto / prod.height), alto), Image.LANCZOS)
    p = p.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    sombra(img, cx, base - 6, p.width * 1.05, 46)
    if giro:
        p = p.rotate(giro, resample=Image.BICUBIC, expand=True)
    img.alpha_composite(p, (int(cx - p.width / 2), int(base - p.height)))
    return int(base - p.height)          # tope del frasco


def etiqueta(img, texto, x, y_txt, y_linea_fin):
    """Esquina tipo corchete: línea vertical que baja hacia el frasco y texto al lado."""
    d = ImageDraw.Draw(img)
    f = fuente("medium", 40)
    alto = 52
    d.line((x, y_txt + 4, x, y_linea_fin), fill=DORADO_OSC, width=3)
    d.line((x, y_txt + 4, x + 26, y_txt + 4), fill=DORADO_OSC, width=3)
    d.text((x + 34, y_txt + alto / 2 - 2), texto, font=f, fill=NEGRO, anchor="lm")


def main(salida):
    img = Image.new("RGBA", (W, H), BLANCO + (255,))
    fondo_black_friday(img)

    # aros de "ofertas" en las esquinas
    aro(img, -10, -10, 330, 58, 0, 90, sentido=-1)
    aro(img, W + 25, H - 60, 330, 58, 180, 270)

    # cabecera
    y = logo(img, "logo_texto_mascara", 430, W / 2, 250)
    d = ImageDraw.Draw(img)
    d.text((W / 2, y + 85), "el Black Friday sigue", font=fuente("script", 104),
           fill=DORADO_OSC, anchor="mm")
    f = fuente("semibold", 40)
    t = "HASTA EL MARTES 01/12"
    esp = 6
    ancho = sum(d.textlength(c, font=f) + esp for c in t) - esp
    x = W / 2 - ancho / 2
    for c in t:
        d.text((x, y + 190), c, font=f, fill=NEGRO, anchor="lm")
        x += d.textlength(c, font=f) + esp

    # productos
    recortes = [recortar(REPO / r, *xs) for r, xs, *_ in PRODUCTOS]
    topes = {}
    for i in ORDEN_DIBUJO:
        _, _, alto, cx, base, giro, _ = PRODUCTOS[i]
        topes[i] = producto(img, recortes[i], alto, cx, base, giro)

    # etiquetas (texto arriba, línea que baja hasta cerca del frasco)
    etiqueta(img, "Libre Berry Crush", 560, 612, topes[2] + 18)
    etiqueta(img, "Scandal", 120, 790, topes[0] + 70)
    etiqueta(img, "La Vie Est Belle", 735, 775, topes[1] + 60)

    # pie: monograma y contacto
    yb = logo(img, "logo_monograma_mascara", 150, W / 2, 1530)
    fp = fuente("medium", 30)
    d.text((W / 2, yb + 50), "WhatsApp 0972 736 002", font=fp, fill=GRIS, anchor="mm")
    d.text((W / 2, yb + 92), "Envíos a todo Paraguay", font=fp, fill=GRIS, anchor="mm")

    img.convert("RGB").save(salida)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "bf-favoritos-historia.png")
