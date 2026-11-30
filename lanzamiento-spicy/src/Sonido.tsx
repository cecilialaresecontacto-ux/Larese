import { Audio } from "@remotion/media";
import { interpolate, Sequence, staticFile, useVideoConfig } from "remotion";

// La voz de la dueña va de principio a fin; la música queda bajita debajo y sube cuando termina de hablar.
const FIN_VOZ = 645; // frame en que termina de hablar
// La música arranca con las tarjetas de los tres perfumes, así su final cae justo al final del video
const INICIO_MUSICA = 105;

// Momentos (en frames del video) en que suena cada efecto
export type Efecto = { archivo: string; frame: number; volumen: number };
const efectosLanzamiento: Efecto[] = [
  { archivo: "pop", frame: 2, volumen: 0.3 },
  { archivo: "whoosh", frame: 34, volumen: 0.3 },
  { archivo: "whoosh", frame: 54, volumen: 0.22 },
  { archivo: "pop", frame: 102, volumen: 0.28 },
  { archivo: "pop", frame: 109, volumen: 0.28 },
  { archivo: "pop", frame: 116, volumen: 0.28 },
  { archivo: "clic", frame: 488, volumen: 0.6 },
  { archivo: "campanita", frame: 527, volumen: 0.25 },
];

export const Sonido: React.FC<{ duracion: number; efectos?: Efecto[] }> = ({ duracion, efectos = efectosLanzamiento }) => {
  const { fps } = useVideoConfig();
  return (
    <>
      <Audio src={staticFile("sonidos/voz.wav")} volume={1} />
      <Audio
        src={staticFile("sonidos/musica.mp3")}
        from={INICIO_MUSICA}
        volume={(f) =>
          interpolate(f + INICIO_MUSICA, [INICIO_MUSICA, INICIO_MUSICA + 10, FIN_VOZ - 10, FIN_VOZ + 10, duracion - 6, duracion], [0, 0.2, 0.2, 0.55, 0.55, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        }
      />
      {efectos.map((e, i) => (
        <Sequence key={i} from={e.frame} durationInFrames={2 * fps} layout="none" name={`Efecto: ${e.archivo}`}>
          <Audio src={staticFile(`sonidos/${e.archivo}.wav`)} volume={e.volumen} />
        </Sequence>
      ))}
    </>
  );
};
