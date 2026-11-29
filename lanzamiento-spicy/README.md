# Lanzamiento Spicy Collection

Video vertical (1080×1920, 21 s, 30 fps) para Reels y TikTok con los tres Armaf Odyssey
(Bloody Hot!, Ring My Bell y Jalapeach-O). Estilo: brillo de color detrás, celular en 3D con la
grabación de la compra en la web, tarjetas flotantes, texto animado y logo al final. Fondo blanco.

Hecho con [Remotion](https://www.remotion.dev).

```console
npm i
npm run dev                                                   # editor visual
npx remotion render Lanzamiento out/lanzamiento-spicy.mp4     # exporta el MP4
```

## Qué editar

- **Textos, precios y colores:** `src/datos.ts`.
- **Tramos de la grabación que se ven en el celular:** `tramos` en `src/datos.ts`.
- **Duración de cada escena:** `escenas` en `src/Lanzamiento.tsx`.
- **Fotos de los perfumes:** `public/productos/`. Grabación: `public/compra.mp4`.
- **Tamaño del celular y zoom a la pantalla:** `ancho` y `zoom` en `src/componentes/Telefono.tsx`.
- **Sonido:** música en `public/sonidos/musica.mp3` (instrumental, generada para este video, libre de derechos). Efectos y momentos en `src/Sonido.tsx`; los efectos se regeneran con `python3 herramientas/crear_efectos.py`.
