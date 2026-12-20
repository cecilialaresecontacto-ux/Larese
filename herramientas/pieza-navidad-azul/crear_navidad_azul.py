"""Pieza "Set de regalo · Navidad" con el fondo azul navideño de la dueña (1080x1350).

Uso:  python3 crear_navidad_azul.py spec.json salida.png

spec.json:
{
  "titulo": "212 VIP BLACK",
  "lineas": ["CAROLINA HERRERA POUR HOMME", "EDP 100 ML + GEL DE DUCHA 100 ML"],
  "precio": 590000,
  "imagen": "producto.png",      # recorte con fondo transparente (relativo al spec)
  "alto_producto": 560,          # opcional
  "formato": "post"              # "post" (1080x1350) o "historia" (1080x1920)
}
El fondo (logo, "SET DE REGALO · NAVIDAD", ramas, nieve, botón y pie) sale de fondo.png
o de fondo-historia.png (este se arma con armar_fondo_historia.py).
"""
import json, os, sys

# posiciones por formato: título, primera línea, base del producto, alto del producto, precio
MEDIDAS = {
    "post": dict(fondo="fondo.png", titulo=262, linea=338, base=985, alto=560, precio=1068),
    "historia": dict(fondo="fondo-historia.png", titulo=412, linea=488, base=1330, alto=700, precio=1425),
}
from PIL import Image, ImageDraw, ImageFont, ImageFilter

AQUI = os.path.dirname(os.path.abspath(__file__))
FUENTES = os.path.join(AQUI, "..", "pieza-fondo-blanco", "assets", "fonts")


def poppins(tam, peso="Bold"):
    return ImageFont.truetype(os.path.join(FUENTES, f"Poppins-{peso}.ttf"), int(tam))


def ancho(d, t, f, esp=0):
    return sum(d.textlength(c, font=f) for c in t) + esp * (len(t) - 1)


def texto_centro(d, cy, t, f, esp=0, color=(255, 255, 255), max_w=None):
    while max_w and ancho(d, t, f, esp) > max_w:
        f = poppins(f.size - 2, os.path.basename(f.path).split("-")[1].split(".")[0])
    w = ancho(d, t, f, esp)
    x = 540 - w / 2
    asc, desc = f.getmetrics()
    y = cy - (asc - desc * 0.2) / 2 - asc * 0.18
    for c in t:
        d.text((x, y), c, font=f, fill=color)
        x += d.textlength(c, font=f) + esp


def main(spec_path, salida):
    spec = json.load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    M = MEDIDAS[spec.get("formato", "post")]
    img = Image.open(os.path.join(AQUI, M["fondo"])).convert("RGBA")
    d = ImageDraw.Draw(img)

    # título y líneas
    texto_centro(d, M["titulo"], spec["titulo"].upper(), poppins(106, "Bold"), esp=1, max_w=900)
    for i, l in enumerate(spec.get("lineas", [])[:2]):
        texto_centro(d, M["linea"] + i * 46, l.upper(), poppins(29, "Medium"), esp=2, max_w=900)

    # producto con sombra suave
    prod = Image.open(os.path.join(base, spec["imagen"])).convert("RGBA")
    alto = spec.get("alto_producto", M["alto"])
    esc = min(alto / prod.height, 820 / prod.width)
    prod = prod.resize((int(prod.width * esc), int(prod.height * esc)), Image.LANCZOS)
    x = 540 - prod.width // 2
    y = M["base"] - prod.height
    sombra = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sombra).ellipse((x + 20, M["base"] - 20, x + prod.width - 20, M["base"] + 20), fill=(0, 10, 40, 120))
    img = Image.alpha_composite(img, sombra.filter(ImageFilter.GaussianBlur(14)))
    img.alpha_composite(prod, (x, y))

    # precio
    d = ImageDraw.Draw(img)
    precio = "Gs. " + f"{int(spec['precio']):,}".replace(",", ".")
    texto_centro(d, M["precio"], precio, poppins(84, "Bold"), esp=1)

    img.convert("RGB").save(salida)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
