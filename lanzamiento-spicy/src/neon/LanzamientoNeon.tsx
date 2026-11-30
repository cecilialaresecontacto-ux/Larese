import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import "../fuentes";
import { Efecto, Sonido } from "../Sonido";
import { Patron, neon } from "./efectos";
import { Cierre, Corte, Subtitulos, Toma, TituloGrande } from "./piezas";

// Video del lanzamiento con el estilo de edición que eligió la dueña (ver CLAUDE.md):
// títulos enormes con brillo, estallidos de color, palabra repetida en neón, subtítulos palabra por palabra
// y cortes rápidos a los frascos. Todo va sincronizado con su voz (frame 0 = empieza a hablar).

export const DURACION_NEON = 690;

// [frame inicio, frame fin, renglón chico, palabra grande, tamaño]
const titulos = [
  { desde: 4, hasta: 66, chico: "nuevo lanzamiento", grande: "ODYSSEY", tam: 300, y: 640 },
  { desde: 186, hasta: 222, chico: "así hacés", grande: "TU PEDIDO", tam: 230, y: 700 },
  { desde: 228, hasta: 266, chico: "agregás", grande: "A LA BOLSA", tam: 220, y: 700 },
  { desde: 272, hasta: 312, chico: "colocás", grande: "TUS DATOS", tam: 230, y: 700 },
  { desde: 356, hasta: 398, chico: "luego, la", grande: "ENTREGA", tam: 260, y: 640 },
  { desde: 404, hasta: 452, chico: "método de", grande: "ENVÍO\nY PAGO", tam: 220, y: 560 },
  { desde: 470, hasta: 520, chico: "finalizá tu pedido", grande: "CLIC", tam: 420, y: 560 },
  { desde: 526, hasta: 572, chico: "me llega la", grande: "NOTIFICACIÓN", tam: 165, y: 700 },
  { desde: 578, hasta: 628, chico: "y yo me comunico", grande: "CONTIGO", tam: 270, y: 640 },
];

const estallidos = [
  [
    { color: neon.lima, x: 210, y: 560, tam: 320 },
    { color: neon.rojo, x: 890, y: 1080, tam: 250, giro: 20 },
    { color: neon.rosa, x: 150, y: 1220, tam: 190 },
  ],
  [{ color: neon.rojo, x: 160, y: 640, tam: 240 }],
  [{ color: neon.lima, x: 920, y: 640, tam: 260 }],
  [{ color: neon.rosa, x: 170, y: 650, tam: 230 }],
  [{ color: neon.naranja, x: 900, y: 620, tam: 250 }],
  [{ color: neon.lima, x: 170, y: 560, tam: 240 }],
  [
    { color: neon.lima, x: 200, y: 600, tam: 380 },
    { color: neon.rosa, x: 880, y: 1000, tam: 330, giro: 15 },
    { color: neon.rojo, x: 540, y: 520, tam: 220 },
  ],
  [{ color: neon.rosa, x: 900, y: 640, tam: 240 }],
  [
    { color: neon.lima, x: 180, y: 620, tam: 280 },
    { color: neon.naranja, x: 900, y: 1040, tam: 220 },
  ],
];

const cortes = [
  { desde: 76, hasta: 106, frasco: "recortes/bloody-hot.png", color: "#ff2e4d", oscuro: "#5a0012", nombre: "BLOODY HOT!", precio: "Gs. 236.800" },
  { desde: 106, hasta: 136, frasco: "recortes/ring-my-bell.png", color: "#36d13a", oscuro: "#0b4010", nombre: "RING MY BELL", precio: "Gs. 236.400" },
  { desde: 136, hasta: 166, frasco: "recortes/jalapeach-o.png", color: "#ff9a1f", oscuro: "#5a2a00", nombre: "JALAPEACH-O", precio: "Gs. 234.500" },
  { desde: 318, hasta: 342, frasco: "recortes/ring-my-bell.png", color: "#36d13a", oscuro: "#0b4010", nombre: "RING MY BELL", acercar: true },
];

const CIERRE = 640;

const efectos: Efecto[] = [
  { archivo: "pop", frame: 4, volumen: 0.3 },
  { archivo: "whoosh", frame: 73, volumen: 0.32 },
  { archivo: "whoosh", frame: 104, volumen: 0.28 },
  { archivo: "whoosh", frame: 134, volumen: 0.28 },
  ...titulos.slice(1).map((t) => ({ archivo: "pop", frame: t.desde, volumen: 0.25 })),
  { archivo: "whoosh", frame: 316, volumen: 0.28 },
  { archivo: "clic", frame: 476, volumen: 0.65 },
  { archivo: "campanita", frame: CIERRE + 2, volumen: 0.28 },
];

export const LanzamientoNeon: React.FC = () => {
  const frame = useCurrentFrame();
  // oscurece la toma mientras hay un título, con fundido; si dos títulos están pegados no se corta entre medio
  const tapa = Math.max(
    0,
    ...titulos.map((t) =>
      interpolate(frame, [t.desde - 8, t.desde, t.hasta + 4, t.hasta + 12], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }),
    ),
  );
  const oscuro = frame < 70 ? 0.5 : 0.35 * tapa;
  const patronPago = interpolate(frame, [345, 360, 455, 468], [0, 0.22, 0.22, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const patronInicio = interpolate(frame, [0, 8, 60, 70], [0, 0.3, 0.3, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#12051c" }}>
      <Sonido duracion={DURACION_NEON} efectos={efectos} />
      <Toma oscuro={oscuro} />
      <Patron palabra="SPICY" opacidad={patronInicio * 0.5} />
      <Patron palabra="PEDIDO" opacidad={patronPago * 0.6} />
      <Subtitulos ocultar={[...titulos.map((t) => [t.desde - 8, t.hasta + 12] as [number, number]), ...cortes.map((c) => [c.desde, c.hasta] as [number, number])]} />
      {titulos.map((t, i) => (
        <TituloGrande key={t.grande} {...t} estallidos={estallidos[i]} />
      ))}
      {cortes.map((c, i) => (
        <Corte key={i} {...c} />
      ))}
      <Cierre desde={CIERRE} frascos={["recortes/bloody-hot.png", "recortes/ring-my-bell.png", "recortes/jalapeach-o.png"]} />
    </AbsoluteFill>
  );
};
