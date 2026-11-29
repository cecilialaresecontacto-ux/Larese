import { AbsoluteFill, interpolate, Sequence, useCurrentFrame } from "remotion";
import { EscenaTelefono } from "./escenas/EscenaTelefono";
import { Final } from "./escenas/Final";
import { Frase } from "./escenas/Frase";
import { Intro } from "./escenas/Intro";
import { Tarjetas } from "./escenas/Tarjetas";
import { Sonido } from "./Sonido";
import { DESFASE_VOZ, textos } from "./datos";
import "./fuentes";

const FPS = 30;
const SOLAPE = 8; // cada escena entra con un fundido de 8 frames sobre la anterior

// Cuándo empieza cada escena (en frames), según lo que va diciendo la voz
export const escenas = {
  intro: 0, //        "Nuevo lanzamiento…"
  telefono1: 36, //   "…de Odyssey Armaf"
  tarjetas: 92, //    "ya tengo los tres disponibles"
  telefono2: 186, //  "vamos a ver cómo podés realizar tu pedido, agregás a la bolsa…"
  telefono3: 344, //  "…luego para la entrega, método de envío y de pago"
  frase: 476, //      "finalizar pedido"
  final: 524, //      "a mí me llega la notificación y yo me comunico con vos…"
};
export const DURACION_TOTAL = 690;

const orden = Object.entries(escenas);
const duracion = (nombre: keyof typeof escenas) => {
  const i = orden.findIndex(([n]) => n === nombre);
  const fin = i + 1 < orden.length ? orden[i + 1][1] + SOLAPE : DURACION_TOTAL;
  return fin - escenas[nombre];
};

// segundo de la grabación que corresponde al inicio de una escena (para que la imagen vaya con la voz)
const grabacion = (frame: number) => frame / FPS + DESFASE_VOZ;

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
    <Sequence name="Intro" from={escenas.intro} durationInFrames={duracion("intro")}>
      <Intro />
    </Sequence>
    <Sequence name="Celular: los tres en la web" from={escenas.telefono1} durationInFrames={duracion("telefono1")}>
      <Fundido>
        <EscenaTelefono
          eyebrow={textos.eyebrow}
          titulos={[{ frame: 0, texto: textos.titulo }]}
          desde={grabacion(escenas.telefono1)}
          hasta={grabacion(escenas.tarjetas + SOLAPE)}
          lado={1}
        />
      </Fundido>
    </Sequence>
    <Sequence name="Tarjetas" from={escenas.tarjetas} durationInFrames={duracion("tarjetas")}>
      <Fundido>
        <Tarjetas />
      </Fundido>
    </Sequence>
    <Sequence name="Celular: agregar a la bolsa" from={escenas.telefono2} durationInFrames={duracion("telefono2")}>
      <Fundido>
        <EscenaTelefono
          titulos={[
            { frame: 0, texto: textos.pedido },
            { frame: 36, texto: textos.bolsa },
            { frame: 82, texto: textos.datos },
          ]}
          desde={grabacion(escenas.telefono2)}
          hasta={grabacion(escenas.telefono3 + SOLAPE)}
          lado={-1}
        />
      </Fundido>
    </Sequence>
    <Sequence name="Celular: entrega y pago" from={escenas.telefono3} durationInFrames={duracion("telefono3")}>
      <Fundido>
        <EscenaTelefono
          titulos={[
            { frame: 0, texto: textos.entrega },
            { frame: 56, texto: textos.pago },
          ]}
          desde={grabacion(escenas.telefono3)}
          hasta={grabacion(escenas.frase + SOLAPE)}
          lado={1}
        />
      </Fundido>
    </Sequence>
    <Sequence name="Finalizá tu pedido" from={escenas.frase} durationInFrames={duracion("frase")}>
      <Fundido>
        <Frase />
      </Fundido>
    </Sequence>
    <Sequence name="Final" from={escenas.final} durationInFrames={duracion("final")}>
      <Fundido>
        <Final />
      </Fundido>
    </Sequence>
  </AbsoluteFill>
);
