# LARESE STORE: reglas de diseño

## Tipografía de la marca SIEMPRE

Todas las piezas usan esta tipografía. La dueña la eligió y pidió que se use siempre. El modelo es su pieza de **Fresh Wave (Rayhaan)**:

- **Línea en cursiva** (Pinyon Script) arriba del título, en gris rosado y sin mayúsculas: "Perfume · Para él", "Perfume · Para ella" o la marca.
- **Título en Poppins negrita y MAYÚSCULAS**, en marrón muy oscuro: "FRESH WAVE", "MANDARIN SKY".
- **Detalle debajo** en Poppins Medium, mayúsculas y gris rosado: "RAYHAAN · EAU DE PARFUM 100 ML".
- **Notas:** etiquetas "SALIDA / CORAZÓN / FONDO" en Poppins SemiBold gris rosado con letras separadas, y una nota por renglón en Poppins Light. En las piezas con foto, **las notas van en tres columnas arriba de la foto** (la dueña lo pidió así), con líneas finas entre columnas.
- **Precio en Poppins SemiBold**, grande y oscuro: "Gs. 140.000".
- **Granate `#420A10`** para el logo larese, el botón "¡Pedí el tuyo!", los sellos y los círculos del pie; marrón muy oscuro `#341816` para títulos y textos; gris rosado para la cursiva, el detalle y las etiquetas.

Con el script de fondo blanco sale así solo: `etiqueta` es la línea en cursiva, `titulo` el nombre, `subtitulo` el detalle y `notas` va como `[["Salida", ["Mandarina", "Naranja"]], ["Corazón", [...]], ["Fondo", [...]]]`. Ejemplo completo en `mandarin-sky/post.json`.

**Excepción, foto completa:** las piezas con la foto de fondo completa (como "Combo limitado / Trío de lujo") usan el título y el precio en serif (Playfair Display) y la línea de acento en cursiva granate, porque así es la pieza de referencia de la dueña.

Las fuentes están en `herramientas/fuentes-extra/` y `herramientas/pieza-fondo-blanco/assets/fonts/` (licencia OFL). En los scripts se piden con `fuente(tam, "Bold")`, `fuente(tam, "Light")`, `fuente(tam, "Cursiva")` o `fuente(tam, "Serif")` de `crear_pieza.py`. Si armás una pieza a mano o con otra herramienta, usá las mismas fuentes y colores.

## Fondo blanco SIEMPRE

Todas las piezas para redes (posts, historias, carruseles, portadas) van con **fondo blanco puro**. La dueña lo pidió así.

- No uses el script de la skill `larese-anuncios` tal cual: arma el fondo con el color del producto, el texto en blanco y otra tipografía.
- Usá la versión de fondo blanco del repo, que tiene el mismo armado con la tipografía de la marca y textos oscuros:

  ```bash
  python3 herramientas/pieza-fondo-blanco/scripts/crear_pieza.py spec.json salida.png
  ```

  El spec es el mismo que el de la skill. Los campos `color` y `categoria` se ignoran, porque el fondo siempre es blanco. La `etiqueta` sale en cursiva ("Perfume · Para él").
- Si armás una pieza a mano o con otra herramienta, también va con fondo blanco y textos oscuros.

### Excepción: foto completa

Cuando la usuaria manda su propia foto y pide la pieza "completa", con la foto de fondo (como "Combo limitado / Trío de lujo"), usá:

```bash
python3 herramientas/pieza-foto-completa/crear_pieza_foto.py spec.json historia salida.png
python3 herramientas/pieza-foto-completa/crear_pieza_foto.py spec.json post salida.png
```

La foto ocupa toda la pieza con los productos abajo y el texto arriba. Si falta lugar arriba, el script estira la tela o la pared de la foto, sin usar IA. El formato del spec está explicado al principio del script.

### Excepción: estilo granate ("Sumate a nuestra comunidad")

Cuando la dueña pide una pieza o un carrusel "con este estilo" mandando su post granate de la comunidad, va con fondo granate, título en serif romana (Cinzel) en mayúsculas color crema, frascos con borde blanco tipo sticker, píldoras crema con el nombre y píldora blanca "Link en la bio…":

```bash
python3 herramientas/pieza-granate/crear_granate.py spec.json carpeta_salida/
```

Ejemplo completo: `carrusel-momentos/carrusel.json` (perfumes para cada momento, con precios de la tienda).

## Dos precios: blanco y bordo

Cuando la dueña pasa dos precios para un producto, se hacen dos piezas (post e historia cada una):

- **Fondo bordo = el precio más alto** (unitario, "el mejor costo" para la tienda): `herramientas/pieza-granate/crear_granate.py`, con "Marca · Para él/ella" y el botón "Pedí el tuyo por WhatsApp".
- **Fondo blanco = el precio más bajo** (mayorista): `crear_pieza.py`, con "Precio mayorista" y el botón "¡Consultá por WhatsApp!".

Si ella indica otra cosa para un producto, se hace como dice.

## Escena con las notas (cada perfume nuevo)

Cuando la dueña manda un perfume, además de las piezas de siempre (blanco / bordo con su precio), se arma **una escena con los ingredientes de sus notas**, como sus referencias de `herramientas/escena-notas/referencias/`:

- `ref-flotando.jpg`: el frasco flotando en diagonal sobre fondo liso cálido (degradé del color del perfume), rodeado de sus notas (vainilla, flores, tabaco, madera, especias) que vuelan alrededor, con luz de estudio.
- `ref-cenital.jpg`: vista desde arriba sobre fondo crema, el frasco apoyado sobre sus notas (rodaja de naranja, canela) con luz de sol y sombras largas en diagonal.

Cómo se hace:
- Notas reales (Shopify primero, después búsqueda). Se eligen 3 a 5 ingredientes que se vean bien (frutas, flores, especias, maderas, vainilla, café…).
- Se genera con Pletor (`generate_image`, 4:5 o 9:16) usando la foto del perfume como referencia, para que el frasco salga igual. Sin texto en la imagen. Cuesta unos 6 créditos.
- Encima van el logo larese, el nombre del perfume y **su precio**, en blanco o granate según el fondo, en una zona libre de la escena.
- Con dos precios se hacen dos escenas: una con el precio unitario (el más alto, "¡Pedí el tuyo!") y otra con "Precio mayorista" y el más bajo ("¡Consultá por WhatsApp!").
- **Sin fondo:** a la escena se le saca el fondo con rembg (quedan el frasco y sus ingredientes, transparente) y ese recorte va en las piezas: en la blanca como `imagen`, en la bordo con `"sin_borde": true` (sin borde blanco tipo sticker).
- Avisar que es IA y pedir que revise que el frasco salió igual.
