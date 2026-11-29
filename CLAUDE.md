# LARESE STORE: reglas de diseño

## Fondo blanco SIEMPRE

Todas las piezas para redes (posts, historias, carruseles, portadas) van con **fondo blanco puro**, sin excepción. La dueña lo pidió así.

- No uses el script de la skill `larese-anuncios` tal cual: arma el fondo con el color del producto y el texto en blanco.
- Usá la versión de fondo blanco del repo, que tiene el mismo estilo pero con texto negro y grises:

  ```bash
  python3 herramientas/pieza-fondo-blanco/scripts/crear_pieza.py spec.json salida.png
  ```

  El spec es el mismo que el de la skill. Los campos `color` y `categoria` se ignoran, porque el fondo siempre es blanco.
- Si armás una pieza a mano o con otra herramienta, también va con fondo blanco y textos oscuros.

## Estilo de edición de videos (reels y TikTok)

La dueña eligió este estilo para editar sus videos. La referencia está en `referencias/estilo-edicion-videos.jpg`
(cuadros del "después" de una publicidad de edición de reels).

- **Títulos grandes detrás de la persona** (recortada cuadro a cuadro): un renglón chico en cursiva de color arriba
  y la palabra fuerte enorme debajo, en letra gruesa y angosta blanca con brillo.
- **Figuras de colores que entran de golpe** detrás de la persona: estrellas y rayos en verde lima, rojo y rosa.
- **Texto repetido en neón** llenando el fondo (como "ReelsReelsReels"), en rosa y violeta con brillo.
- **Subtítulos palabra por palabra**, en mayúsculas gruesas y angostas, chicos y centrados.
- **Cortes rápidos a tomas de detalle** cada 1 o 2 segundos (primer plano del frasco, del atomizador, de las manos,
  gotas de perfume), entre las partes en que habla.
- **Ritmo alto** y colores cálidos (violeta, magenta, naranja).
- El fondo blanco de arriba es para las piezas gráficas (posts, historias, carruseles, portadas). En los videos
  donde ella habla, el fondo es su propia toma.
