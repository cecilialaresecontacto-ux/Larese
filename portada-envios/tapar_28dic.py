"""Fotos de envíos del 28/12 con los datos tapados con vidrio esmerilado (transparente).
Coordenadas en la escala de la foto tal como llegó (las dos verticales en 900x1600,
la de los tickets en la vista 2000x1125)."""
from PIL import Image, ImageDraw, ImageFilter, ImageOps

U = "/root/.claude/uploads/05f8f5ec-5d2d-5c1a-97c7-00278e307e3c/"


def vidrio(im, caja, k=1.0):
    x0, y0, x1, y1 = [int(v * k) for v in caja]
    zona = im.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(max(14, (x1 - x0) // 14)))
    zona = Image.blend(zona, Image.new("RGB", zona.size, (246, 243, 239)), 0.42)
    m = Image.new("L", zona.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, zona.width - 1, zona.height - 1), radius=int(16 * k), fill=255)
    im.paste(zona, (x0, y0), m)


# 1) boleta Monday (foto de costado): remitente, destinatario, teléfono y número
im = ImageOps.exif_transpose(Image.open(U + "859cb777-image.jpg")).convert("RGB").rotate(90, expand=True)
for c in [(395, 195, 660, 330), (790, 205, 1095, 352), (1115, 140, 1255, 200)]:  # ya derecha (1600x900)
    vidrio(im, c)
im.save("foto-28dic-boleta.jpg", quality=93)

# 2) paquete: nombre, cédula, teléfono y dirección (y la hoja de atrás)
im = ImageOps.exif_transpose(Image.open(U + "1afba063-image.jpg")).convert("RGB")
for c in [(275, 525, 712, 872), (0, 690, 205, 905)]:
    vidrio(im, c)
im.save("foto-28dic-paquete.jpg", quality=93)

# 3) tickets del proveedor (nombre, RUC y precios de costo) y la boleta
im = ImageOps.exif_transpose(Image.open(U + "35013e80-image.jpg")).convert("RGB")
k = im.width / 2000
for c in [(212, 500, 545, 768), (628, 488, 980, 775), (1045, 465, 1295, 540),
          (1355, 450, 1645, 565), (1735, 390, 1885, 430)]:
    vidrio(im, c, k)
im.save("foto-28dic-tickets.jpg", quality=93)
