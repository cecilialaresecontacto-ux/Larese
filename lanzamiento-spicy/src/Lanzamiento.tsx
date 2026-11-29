import { AbsoluteFill, interpolate, Sequence, useCurrentFrame } from "remotion";
import { Final } from "./escenas/Final";
import { Intro } from "./escenas/Intro";
import { Pantalla } from "./escenas/Pantalla";
import { Sonido } from "./Sonido";
import { DESFASE_VOZ, textos } from "./datos";
import "./fuentes";

const FPS = 30;
const SOLAPE = 8; // cada escena entra con un fundido de 8 frames sobre la anterior

// Frames del video (la voz arranca en el frame 0)
export const INICIO_PANTALLA = 36; //  "…de Odyssey Armaf": entra el celular y se agranda
export const INICIO_FINAL = 524; //    "a mí me llega la notificación y yo me comunico con vos…"
export const DURACION_TOTAL = 690;

// Textos que aparecen sobre la grabación, en el frame del video en que los dice la voz
const titulos = [
  { frame: 60, texto: textos.titulo }, //    "nuevo lanzamiento de Odyssey Armaf"
  { frame: 92, texto: textos.tarjetas }, //  "ya tengo los tres disponibles"
  { frame: 186, texto: textos.pedido }, //   "vamos a ver cómo podés realizar tu pedido"
  { frame: 222, texto: textos.bolsa }, //    "agregás a la bolsa"
  { frame: 268, texto: textos.datos }, //    "colocás tus datos para la facturación"
  { frame: 344, texto: textos.entrega }, //  "luego para la entrega"
  { frame: 400, texto: textos.pago }, //     "método de envío y de pago"
];
const TARJETAS = { desde: 100, hasta: 186 };
const CLIC = 476; //                          "finalizar pedido"

const local = (f: number) => f - INICIO_PANTALLA;

const Fundido: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill style={{ opacity: interpolate(frame, [0, SOLAPE], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>
      {children}
    </AbsoluteFill>
  );
};

export const Lanzamiento: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "white" }}>
    <Sonido duracion={DURACION_TOTAL} />
    <Sequence name="Intro" durationInFrames={INICIO_PANTALLA + SOLAPE}>
      <Intro />
    </Sequence>
    <Sequence name="Celular → pantalla grande" from={INICIO_PANTALLA} durationInFrames={INICIO_FINAL + SOLAPE - INICIO_PANTALLA}>
      <Fundido>
        <Pantalla
          desde={INICIO_PANTALLA / FPS + DESFASE_VOZ}
          hasta={(INICIO_FINAL + SOLAPE) / FPS + DESFASE_VOZ}
          duracion={INICIO_FINAL + SOLAPE - INICIO_PANTALLA}
          titulos={[...titulos.map((t) => ({ frame: local(t.frame), texto: t.texto })), { frame: local(CLIC), texto: "" }]}
          tarjetas={{ desde: local(TARJETAS.desde), hasta: local(TARJETAS.hasta) }}
          clic={{ desde: local(CLIC), linea1: textos.frase1, linea2: textos.frase2, destacado: textos.frase2Destacado }}
        />
      </Fundido>
    </Sequence>
    <Sequence name="Final" from={INICIO_FINAL} durationInFrames={DURACION_TOTAL - INICIO_FINAL}>
      <Fundido>
        <Final />
      </Fundido>
    </Sequence>
  </AbsoluteFill>
);
