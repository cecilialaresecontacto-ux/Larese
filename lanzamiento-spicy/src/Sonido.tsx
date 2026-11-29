import { Audio } from "@remotion/media";
import { interpolate, Sequence, staticFile, useVideoConfig } from "remotion";

// Momentos (en frames del video completo) en que suena cada efecto.
// Las escenas empiezan en: intro 0 · celular 63 · tarjetas 201 · celular 339 · frase 457 · final 535
const efectos: { archivo: string; frame: number; volumen: number }[] = [
  { archivo: "pop", frame: 2, volumen: 0.5 },
  { archivo: "whoosh", frame: 60, volumen: 0.55 },
  { archivo: "pop", frame: 212, volumen: 0.45 },
  { archivo: "pop", frame: 221, volumen: 0.45 },
  { archivo: "pop", frame: 230, volumen: 0.45 },
  { archivo: "whoosh", frame: 336, volumen: 0.55 },
  { archivo: "clic", frame: 491, volumen: 0.7 },
  { archivo: "campanita", frame: 539, volumen: 0.35 },
];

export const VOLUMEN_MUSICA = 0.6;

export const Sonido: React.FC<{ duracion: number }> = ({ duracion }) => {
  const { fps } = useVideoConfig();
  return (
    <>
      <Audio
        src={staticFile("sonidos/musica.mp3")}
        volume={(f) =>
          VOLUMEN_MUSICA *
          interpolate(f, [0, 10, duracion - 20, duracion], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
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
