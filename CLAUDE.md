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

- **Títulos grandes detrás de la persona** (recortada cuadro a cuadro): un renglón chico arriba y la palabra fuerte
  enorme debajo.
- **Letras: siempre Poppins, fina (300) para lo chico y semigruesa (600) para lo grande, en blanco con sombra suave.**
  La dueña NO quiere letras de colores neón ni tipografías angostas (tipo Anton) ni cursivas.
- **Sin estrellas ni figuras decorativas.** La dueña probó estrellas de colores y grises, y no le gustan.
- **Texto repetido** llenando el fondo (como "ReelsReelsReels"), en Poppins semigruesa blanca, transparente.
- **Subtítulos palabra por palabra**, en Poppins: la palabra que se dice en semigruesa, el resto en fina.
- **Cortes rápidos a tomas de detalle** cada 1 o 2 segundos (primer plano del frasco, del atomizador, de las manos,
  gotas de perfume), entre las partes en que habla.
- **Ritmo alto.** Sin tintes de color sobre la toma: se tiene que ver bien lo que se graba.
- **Si el video muestra la pantalla de la compu o el celular, tiene que verse:** nada de oscurecerla ni taparla.
  Los títulos van abajo (zona del teclado) y no encima de la web. Solo se desenfocan los datos personales
  (pago, nombre, dirección), lo justo para que no se lean.
- El fondo blanco de arriba es para las piezas gráficas (posts, historias, carruseles, portadas). En los videos
  donde ella habla, el fondo es su propia toma.

## Voz para narrar

Cuando un video no lleva la voz de la dueña, usá la voz **"Brian - Calm & Reflective Narrator"** (Pletor /
ElevenLabs, `voice_id` `PyiXdGfy8z7Qvqtx4ruL`), con `generate_speech` de Pletor. No uses música de fondo salvo que
la pida. Generá todo el guion en una sola llamada (frases separadas con "..."), transcribí el audio para saber
cuándo empieza cada frase y sincronizá las escenas con esos tiempos.
