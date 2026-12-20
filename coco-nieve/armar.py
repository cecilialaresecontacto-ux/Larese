"""Escena de nieve con Coco Mademoiselle (generada con IA a partir de la foto del frasco) + logo larese."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'herramientas', 'pieza-fondo-blanco', 'scripts'))
import crear_pieza as cp
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
esc = Image.open(os.path.join(D, 'escena.png')).convert('RGBA')

def armar(W, H, x0_rel, y_logo, ancho_logo, salida):
    s = max(W / esc.width, H / esc.height)
    im = esc.resize((round(esc.width * s), round(esc.height * s)), Image.LANCZOS)
    x0 = int(min(max(0, x0_rel * im.width), im.width - W))
    y0 = int((im.height - H) * 0.35)
    im = im.crop((x0, y0, x0 + W, y0 + H))
    m = cp.logo_mascara('texto', ancho_logo)
    im.alpha_composite(cp.capa_color(m, cp.GRANATE), (int(W / 2 - m.width / 2), y_logo))
    im.convert('RGB').save(os.path.join(D, salida), quality=95)

armar(1080, 1350, 0.0, 70, 330, 'coco-nieve-post.png')
armar(1080, 1920, 0.07, 230, 360, 'coco-nieve-historia.png')
