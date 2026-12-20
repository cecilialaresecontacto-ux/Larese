"""Reel Black Opium Over Red: video IA (Pletor) + logo larese arriba + placa final con logo."""
import sys, os, subprocess
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'herramientas', 'pieza-fondo-blanco', 'scripts'))
import crear_pieza as cp
from PIL import Image, ImageDraw, ImageFilter

D = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
CREMA = (245, 231, 215)

# logo para encima del video
m = cp.logo_mascara('texto', 300)
capa = Image.new('RGBA', (W, H), (0, 0, 0, 0))
sombra = Image.new('RGBA', (W, H), (0, 0, 0, 0))
x, y = int(W / 2 - m.width / 2), 140
sombra.alpha_composite(cp.capa_color(m, (0, 0, 0), 0.55), (x, y + 3))
sombra = sombra.filter(ImageFilter.GaussianBlur(8))
capa.alpha_composite(sombra)
capa.alpha_composite(cp.capa_color(m, CREMA), (x, y))
capa.save(os.path.join(D, '_logo.png'))
print('logo alto', m.height)

# placa final: último cuadro oscurecido y desenfocado + logo y texto
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-sseof', '-0.1', '-i', os.path.join(D, 'video-ia.mp4'),
                '-frames:v', '1', os.path.join(D, '_ultimo.png')], check=True)
fondo = Image.open(os.path.join(D, '_ultimo.png')).convert('RGB').resize((W, H), Image.LANCZOS)
fondo = fondo.filter(ImageFilter.GaussianBlur(28))
placa = Image.blend(fondo, Image.new('RGB', (W, H), (20, 4, 8)), 0.62).convert('RGBA')
d = ImageDraw.Draw(placa)
lg = cp.logo_mascara('texto', 520)
placa.alpha_composite(cp.capa_color(lg, CREMA), (int(W / 2 - lg.width / 2), 640))
def centro(texto, f, yy, color, esp=0):
    if esp:
        ancho = sum(d.textlength(c, font=f) for c in texto) + esp * (len(texto) - 1)
        xx = W / 2 - ancho / 2
        for c in texto:
            d.text((xx, yy), c, font=f, fill=color); xx += d.textlength(c, font=f) + esp
    else:
        d.text((W / 2, yy), texto, font=f, fill=color, anchor='mt')
centro('Black Opium Over Red', cp.fuente(64, 'Cursiva'), 860, CREMA)
centro('YVES SAINT LAURENT', cp.fuente(30, 'Medium'), 975, (215, 180, 170), 6)
centro('Pedí el tuyo por WhatsApp', cp.fuente(40, 'SemiBold'), 1110, CREMA)
centro('0972 736 002', cp.fuente(40, 'SemiBold'), 1165, CREMA)
centro('Envíos a todo Paraguay', cp.fuente(32, 'Light'), 1240, (215, 180, 170))
placa.convert('RGB').save(os.path.join(D, '_placa.png'))

DUR_V, DUR_P, FADE = 8.064, 2.5, 0.5
filtro = (
    f"[0:v]scale={W}:{H}:flags=lanczos,setsar=1,fps=30,format=yuv420p[v0];"
    f"[1:v]format=rgba,fade=in:st=0.3:d=0.6:alpha=1,fade=out:st={DUR_V-FADE-0.1}:d=0.4:alpha=1[lg];"
    f"[v0][lg]overlay=0:0:shortest=1[v1];"
    f"[2:v]scale={W}:{H},setsar=1,fps=30,format=yuv420p[p];"
    f"[v1][p]xfade=transition=fade:duration={FADE}:offset={DUR_V-FADE}[v]"
)
subprocess.run(['ffmpeg', '-v', 'error', '-y',
                '-i', os.path.join(D, 'video-ia.mp4'),
                '-loop', '1', '-t', str(DUR_V), '-i', os.path.join(D, '_logo.png'),
                '-loop', '1', '-t', str(DUR_P + FADE), '-i', os.path.join(D, '_placa.png'),
                '-filter_complex', filtro, '-map', '[v]', '-map', '0:a?',
                '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p',
                '-c:a', 'aac', '-b:a', '192k', '-af', f'apad,afade=out:st={DUR_V+DUR_P-1.5}:d=1.5',
                '-t', str(DUR_V + DUR_P), '-movflags', '+faststart',
                os.path.join(D, 'black-opium-over-red-reel.mp4')], check=True)
