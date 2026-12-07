import { Audio } from "@remotion/media";
import { AbsoluteFill, Sequence, Series, staticFile } from "remotion";
import { perfumes } from "./datos";
import { Cierre, EscenaPerfume, Intro, Separador } from "./escenas";
import "./fuentes";

// Duraciones (frames a 30 fps)
const INTRO = 90;
const SEPARADOR = 30;
const PERFUME = 165;
const CIERRE = 135;

const ella = perfumes.filter((p) => p.para === "Para ella");
const el = perfumes.filter((p) => p.para === "Para él");

export const DURACION_GUIA = INTRO + 2 * SEPARADOR + perfumes.length * PERFUME + CIERRE;

// frames en que arranca cada escena (para los efectos de sonido)
const inicios: number[] = [];
{
  let t = INTRO;
  inicios.push(t);
  t += SEPARADOR;
  for (let i = 0; i < ella.length; i++) {
    inicios.push(t);
    t += PERFUME;
  }
  inicios.push(t);
  t += SEPARADOR;
  for (let i = 0; i < el.length; i++) {
    inicios.push(t);
    t += PERFUME;
  }
  inicios.push(t);
}

const Sonido: React.FC = () => {
  const total = DURACION_GUIA;
  return (
    <>
      {/* sin música: la dueña no la quiso. Queda lugar para la voz de Brian (ver guion-voz.txt) */}
      {inicios.map((f, i) => (
        <Sequence key={i} from={f} durationInFrames={60} layout="none">
          <Audio src={staticFile("sonidos/whoosh.wav")} volume={0.3} />
        </Sequence>
      ))}
      <Sequence from={total - CIERRE + 2} durationInFrames={60} layout="none">
        <Audio src={staticFile("sonidos/campanita.wav")} volume={0.25} />
      </Sequence>
    </>
  );
};

export const GuiaValentino: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#111" }}>
    <Sonido />
    <Series>
      <Series.Sequence durationInFrames={INTRO} name="Intro">
        <Intro />
      </Series.Sequence>
      <Series.Sequence durationInFrames={SEPARADOR} name="Para ella">
        <Separador texto="Para ella" chico="las versiones" />
      </Series.Sequence>
      {ella.map((p) => (
        <Series.Sequence key={p.id} durationInFrames={PERFUME} name={p.nombre.join(" ")}>
          <EscenaPerfume perfume={p} duracion={PERFUME} />
        </Series.Sequence>
      ))}
      <Series.Sequence durationInFrames={SEPARADOR} name="Para él">
        <Separador texto="Para él" chico="las versiones" />
      </Series.Sequence>
      {el.map((p) => (
        <Series.Sequence key={p.id} durationInFrames={PERFUME} name={p.nombre.join(" ")}>
          <EscenaPerfume perfume={p} duracion={PERFUME} />
        </Series.Sequence>
      ))}
      <Series.Sequence durationInFrames={CIERRE} name="Cierre">
        <Cierre />
      </Series.Sequence>
    </Series>
  </AbsoluteFill>
);
