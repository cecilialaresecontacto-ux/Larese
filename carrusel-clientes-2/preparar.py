"""Recorta las capturas (sin barra de estado ni franja negra) y tapa datos personales
con un vidrio esmerilado. Coordenadas en la escala 923x2000 de la vista del celular."""
import sys
from PIL import Image, ImageDraw, ImageFilter

U = "/root/.claude/uploads/05f8f5ec-5d2d-5c1a-97c7-00278e307e3c/"
K = 1179 / 923
ORDEN = [  # (archivo, recorte_y0, recorte_y1, tapas)
    ("4c74074f-image.jpg", 140, 1775, []),
    ("f9070e41-image.png", 140, 1775, []),
    ("01f5893f-image.png", 140, 1775, []),
    ("511aa55c-image.png", 140, 1775, []),
    ("96aeefd5-image.png", 140, 1735, [(20, 145, 480, 210)]),
    ("66a10813-image.png", 140, 1775, []),
    ("744e94b0-image.png", 140, 1775, []),
    ("d02f81c1-image.png", 140, 1775, []),
    ("e9310f89-image.png", 140, 1400, [(55, 455, 405, 510), (55, 795, 405, 850)]),
    ("75a6fca4-image.png", 140, 1775, []),
    ("28039b2c-image.png", 140, 1775, [(150, 140, 640, 180), (370, 690, 740, 740)]),
    ("9e93cd6b-image.png", 140, 1775, []),
    ("3f264df8-image.png", 140, 1775, []),
    ("80838da9-image.png", 140, 1775, []),
    ("9c293b4f-image.png", 140, 1775, []),
    ("defce32a-image.png", 140, 1590, []),
    ("9d87b87f-image.png", 140, 1500, [(20, 140, 445, 420), (240, 1205, 400, 1250)]),
    ("69eb8dbe-image.png", 140, 1560, []),
    ("acbd06ba-image.png", 140, 1775, []),
    ("adc81d76-image.png", 140, 1560, [(422, 522, 548, 560), (558, 736, 668, 782)]),
    ("86f950a1-image.png", 140, 1560, [(395, 592, 512, 624), (512, 818, 610, 850)]),
    ("d10a35fa-image.png", 140, 1560, []),
    ("2c9d30f9-image.png", 140, 1560, []),
    ("45c06dfd-image.png", 140, 1515, []),
    ("ef42e500-image.png", 140, 1775, []),
    ("22e83626-image.png", 140, 1775, []),
]


def vidrio(im, caja):
    x0, y0, x1, y1 = [int(v * K) for v in caja]
    zona = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(26))
    blanco = Image.new("RGB", zona.size, (245, 242, 238))
    zona = Image.blend(zona, blanco, 0.45)
    m = Image.new("L", zona.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, zona.width - 1, zona.height - 1), radius=18, fill=255)
    im.paste(zona, (x0, y0), m)


for i, (f, a, b, tapas) in enumerate(ORDEN, start=1):
    im = Image.open(U + f).convert("RGB")
    for t in tapas:
        vidrio(im, t)
    im = im.crop((0, int(a * K), im.width, int(b * K)))
    im.save(f"capturas/{i:02d}.jpg", quality=92)
print(len(ORDEN))
