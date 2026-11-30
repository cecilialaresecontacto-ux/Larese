// Lo que dice la dueña, por frases, con el segundo del video en que empieza y termina cada una.
// Los subtítulos van con voseo y las palabras se reparten dentro de cada frase según su largo.
const frases: { ini: number; fin: number; texto: string }[] = [
  { ini: 0.09, fin: 2.27, texto: "Nuevo lanzamiento de Odyssey Armaf," },
  { ini: 2.58, fin: 4.3, texto: "ya tengo los tres disponibles." },
  { ini: 4.3, fin: 5.85, texto: "Vamos a ver cómo podés" },
  { ini: 6.15, fin: 7.02, texto: "realizar tu pedido:" },
  { ini: 7.59, fin: 9.0, texto: "agregás a la bolsa," },
  { ini: 9.0, fin: 11.12, texto: "colocás tus datos para la facturación," },
  { ini: 11.84, fin: 13.2, texto: "luego para la entrega," },
  { ini: 13.2, fin: 15.0, texto: "método de envío y de pago," },
  { ini: 15.89, fin: 16.83, texto: "finalizar pedido." },
  { ini: 17.45, fin: 19.25, texto: "A mí me llega la notificación" },
  { ini: 19.25, fin: 20.6, texto: "y yo me comunico contigo" },
  { ini: 20.6, fin: 21.6, texto: "para seguir con la compra." },
];

export type Palabra = { ini: number; fin: number; texto: string; frase: number };

export const palabras: Palabra[] = frases.flatMap((f, i) => {
  const ws = f.texto.split(" ");
  const total = ws.reduce((a, w) => a + w.length + 1, 0);
  let t = f.ini;
  return ws.map((w) => {
    const dur = ((w.length + 1) / total) * (f.fin - f.ini);
    const p = { ini: t, fin: t + dur, texto: w, frase: i };
    t += dur;
    return p;
  });
});
