"""Carrusel "¿Qué dicen nuestros clientes?": cada captura de los mensajes va sobre el
fondo bordo de la marca, con borde blanco y sombra, el logo arriba y destellos.
Lámina 1: la portada (portada-clientes/portada-deslizar-post.png).
Láminas 2 a 17: las capturas de capturas/ en orden. Lámina 18: cierre con botón.
Uso: python3 carrusel-clientes/armar.py
"""
import glob
import os
import shutil
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-granate"))
sys.path.insert(0, os.path.join(AQUI, "..", "herramientas", "pieza-fondo-blanco", "scripts"))
import crear_granate as cg  # noqa: E402
import crear_pieza as cp  # noqa: E402

W, H = 1080, 1350
# medidas por formato: alto, y del logo, y del título, arriba y abajo de la captura, pie
FORMATOS = {"post": (1350, 42, 128, 290, 120, 70), "historia": (1920, 150, 290, 470, 520, 190)}
F = dict(zip(("alto", "logo", "titulo", "top", "bottom", "pie"), FORMATOS["post"]))


def usar_formato(nombre):
    global H, F
    F = dict(zip(("alto", "logo", "titulo", "top", "bottom", "pie"), FORMATOS[nombre]))
    H = F["alto"]
BORDE = 14
RADIO = 30


def marco(foto, max_w, max_h):
    """Captura con esquinas redondeadas, borde blanco y sombra suave."""
    k = min(max_w / foto.width, max_h / foto.height)
    foto = foto.resize((int(foto.width * k), int(foto.height * k)), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", foto.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, foto.width - 1, foto.height - 1), radius=RADIO - BORDE / 2, fill=255)
    foto.putalpha(m)
    pad = 60
    w, h = foto.width + 2 * BORDE, foto.height + 2 * BORDE
    out = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sombra = Image.new("L", out.size, 0)
    ImageDraw.Draw(sombra).rounded_rectangle((pad, pad + 14, pad + w, pad + h + 14), radius=RADIO, fill=150)
    out.putalpha(0)
    out.alpha_composite(Image.merge("RGBA", (*[Image.new("L", out.size, 0)] * 3, sombra.filter(ImageFilter.GaussianBlur(22)))))
    d = ImageDraw.Draw(out)
    d.rounded_rectangle((pad, pad, pad + w, pad + h), radius=RADIO, fill=(255, 255, 255, 255))
    out.alpha_composite(foto, (pad + BORDE, pad + BORDE))
    return out, pad


def base(semilla):
    img = cg.fondo_granate(W, H)
    logo = cp.logo_mascara("texto", 150)
    img.alpha_composite(cp.capa_color(logo, cg.CREMA), (int(W / 2 - logo.width / 2), F["logo"]))
    return img


def pie_texto(img, texto):
    d = ImageDraw.Draw(img)
    f = cp.fuente(21, "Medium")
    cg.espaciado(d, W / 2, H - F["pie"], texto, f, cg.ROSADO, 21 * 0.42)


def titulo_resenas(img):
    """Arriba de cada captura: EXCELENTES RESEÑAS / de nuestros servicios."""
    d = ImageDraw.Draw(img)
    ft = cg.cinzel(64)
    cp.txt(d, W / 2, F["titulo"], "EXCELENTES RESEÑAS", ft, cg.CREMA, esp=ft.size * 0.03)
    ff = ImageFont.truetype(os.path.join(cg.EXTRA, "PlayfairDisplay-Italic.ttf"), 44)
    ff.set_variation_by_name("Bold Italic")
    cp.txt(d, W / 2, F["titulo"] + cp.alto_linea(ft, 1.0), "de nuestros servicios", ff, cg.ROSADO)


def lamina_captura(ruta, n, total):
    img = base(n)
    titulo_resenas(img)
    top, bottom = F["top"], F["bottom"]
    ancho = W - (110 if H > 1500 else 170)
    caja, pad = marco(Image.open(ruta).convert("RGB"), ancho, H - top - bottom - 2 * BORDE)
    x = int(W / 2 - caja.width / 2)
    y = int(top + (H - top - bottom - (caja.height - 2 * pad)) / 2 - pad)
    img.alpha_composite(caja, (x, y))
    cg.brillos(img, [(20, 90, 90, 300, 2), (W - 90, 90, W - 20, 300, 2),
                     (20, H - 330, 80, H - 140, 1), (W - 80, H - 330, W - 20, H - 140, 1)], semilla=n * 7)
    if total:
        pie_texto(img, f"OPINIONES DE NUESTROS CLIENTES   ·   {n}/{total}")
    else:  # historia: botón y pie de contacto debajo de la captura
        yb = cg.boton_blanco(img, W / 2, H - 440, "Pedí el tuyo por WhatsApp", 38) + 50
        cg.pie(img, yb, 28)
        pie_texto(img, "OPINIONES DE NUESTROS CLIENTES")
    return img


def lamina_cierre():
    img = base(99)
    d = ImageDraw.Draw(img)
    cx = W / 2
    y = 300
    ft = cg.cinzel(96)
    for linea in ("GRACIAS POR", "ELEGIRNOS"):
        cp.txt(d, cx, y, linea, ft, cg.CREMA, esp=ft.size * 0.02)
        y += cp.alto_linea(ft, 1.0)
    ff = ImageFont.truetype(os.path.join(cg.EXTRA, "PlayfairDisplay-Italic.ttf"), 50)
    ff.set_variation_by_name("Bold Italic")
    y += 20
    for r in ("¿Querés ser el próximo", "en contarnos tu experiencia?"):
        cp.txt(d, cx, y, r, ff, cg.ROSADO)
        y += cp.alto_linea(ff) * 0.95
    y += 70
    y = cg.boton_blanco(img, cx, y, "Escribinos por WhatsApp", 38) + 60
    cg.pie(img, y, 28)
    f = cp.fuente(26, "Medium")
    cg.espaciado(d, cx, y + 140, "PERFUMES ORIGINALES · LARESE STORE", f, cg.ROSADO, 26 * 0.4)
    cg.brillos(img, [(40, 180, 200, 460, 3), (W - 200, 180, W - 40, 460, 3),
                     (40, 900, 160, 1250, 2), (W - 160, 900, W - 40, 1250, 2)], semilla=5)
    return img


def main():
    salida = os.path.join(AQUI, "laminas")
    os.makedirs(salida, exist_ok=True)
    capturas = sorted(glob.glob(os.path.join(AQUI, "capturas", "*.jpg")))
    total = len(capturas) + 2
    shutil.copy(os.path.join(AQUI, "..", "portada-clientes", "portada-deslizar-post.png"),
                os.path.join(salida, "01-portada.png"))
    for i, ruta in enumerate(capturas, start=2):
        lamina_captura(ruta, i, total).convert("RGB").save(os.path.join(salida, f"{i:02d}.png"))
    lamina_cierre().convert("RGB").save(os.path.join(salida, f"{total:02d}-cierre.png"))
    print(total, "láminas en", salida)
    # historias: una por opinión, 1080x1920, sin numeración de carrusel
    usar_formato("historia")
    salida_h = os.path.join(AQUI, "historias")
    os.makedirs(salida_h, exist_ok=True)
    for i, ruta in enumerate(capturas, start=1):
        lamina_captura(ruta, i, 0).convert("RGB").save(os.path.join(salida_h, f"historia-{i:02d}.png"))
    usar_formato("post")
    print(len(capturas), "historias en", salida_h)


if __name__ == "__main__":
    main()
