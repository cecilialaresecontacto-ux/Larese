# Lanzamiento Spicy Collection

Video vertical (1080×1920, 23 s, 30 fps) para Reels y TikTok con los tres Armaf Odyssey
(Bloody Hot!, Ring My Bell y Jalapeach-O). Estilo: brillo de color detrás, celular en 3D que se agranda hasta
ocupar toda la pantalla con la grabación de la compra de corrido, textos y tarjetas encima, la voz de la dueña
y logo al final. Fondo blanco.

Hecho con [Remotion](https://www.remotion.dev).

```console
npm i
npm run dev                                                   # editor visual
npx remotion render Lanzamiento out/lanzamiento-spicy.mp4     # exporta el MP4
```

## Qué editar

- **Textos, precios y colores:** `src/datos.ts`.
- **Cuándo aparece cada texto, las tarjetas y el clic (sincronizado con la voz):** `src/Lanzamiento.tsx`. La grabación del celular corre a la par de la voz (`DESFASE_VOZ` en `src/datos.ts`).
- **Fotos de los perfumes:** `public/productos/`. Grabación: `public/compra.mp4`.
- **Celular y pantalla grande:** `src/escenas/Pantalla.tsx` (`ESCALA_PANTALLA`) y `src/componentes/Telefono.tsx` (`zoom`).
- **Voz:** `public/sonidos/voz.wav`, sacada de la grabación (limpia y con volumen normalizado). El tramo del pago de `public/compra.mp4` está desenfocado a propósito para que no se lean datos personales.
- **Sonido:** música en `public/sonidos/musica.mp3` (instrumental, generada para este video, libre de derechos). Efectos y momentos en `src/Sonido.tsx`; los efectos se regeneran con `python3 herramientas/crear_efectos.py`.

## Versión con el estilo de edición elegido (LanzamientoNeon)

`npx remotion render LanzamientoNeon out/lanzamiento-spicy-neon.mp4` → `lanzamiento-spicy-neon.mp4`.
Títulos grandes con figuras de colores, palabra repetida de fondo, subtítulos palabra por palabra y cortes
rápidos a cada frasco con su precio, todo sincronizado con la voz. Letras: Poppins fina (300) y semigruesa (600),
en blanco. Código en `src/neon/` (títulos y cortes en `LanzamientoNeon.tsx`, subtítulos en `subtitulos.ts`).
Los frascos recortados se regeneran con `python3 herramientas/recortar_frascos.py`.
