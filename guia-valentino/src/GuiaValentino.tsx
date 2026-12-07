import { Audio } from "@remotion/media";
import { AbsoluteFill, Sequence, Series, staticFile } from "remotion";
import { perfumes } from "./datos";
import { Cierre, EscenaPerfume, Intro, Separador } from "./escenas";
import "./fuentes";

// Voz de Brian (Pletor / ElevenLabs). Cada escena empieza cuando la voz empieza a hablar de ella.
// Segundos de la voz en que arranca cada parte (sacados de la transcripción de voz-brian.mp3):
const VOZ_DESDE = 0.2; // la voz entra 0,2 s después del primer cuadro
const cortes = {
  intro: 0,
  ella: 4.0,
  donna: 5.1,
  "green-stravaganza": 11.45,
  el: 17.3,
  intense: 18.25,
  "uomo-edt": 24.35,
  "yellow-dream": 29.75,
  cierre: 34.05,
  fin: 39.2,
};
const FPS = 30;
const orden = Object.keys(cortes) as (keyof typeof cortes)[];
const dur = (k: keyof typeof cortes) => {
  const i = orden.indexOf(k);
  const desde = k === "intro" ? 0 : cortes[k] + VOZ_DESDE;
  const sig = orden[i + 1];
  const hasta = sig === "fin" ? cortes.fin : cortes[sig] + VOZ_DESDE;
  return Math.round(hasta * FPS) - Math.round(desde * FPS);
};
const inicio = (k: keyof typeof cortes) => (k === "intro" ? 0 : Math.round((cortes[k] + VOZ_DESDE) * FPS));

export const DURACION_GUIA = Math.round(cortes.fin * FPS);

const ella = perfumes.filter((p) => p.para === "Para ella");
const el = perfumes.filter((p) => p.para === "Para él");

const Sonido: React.FC = () => (
  <>
    <Sequence from={Math.round(VOZ_DESDE * FPS)} layout="none" name="Voz de Brian">
      <Audio src={staticFile("sonidos/voz-brian.mp3")} volume={1} />
    </Sequence>
    {(["ella", "donna", "green-stravaganza", "el", "intense", "uomo-edt", "yellow-dream", "cierre"] as const).map((k) => (
      <Sequence key={k} from={inicio(k) - 2} durationInFrames={60} layout="none">
        <Audio src={staticFile("sonidos/whoosh.wav")} volume={0.18} />
      </Sequence>
    ))}
    <Sequence from={inicio("cierre") + 2} durationInFrames={60} layout="none">
      <Audio src={staticFile("sonidos/campanita.wav")} volume={0.18} />
    </Sequence>
  </>
);

export const GuiaValentino: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#111" }}>
    <Sonido />
    <Series>
      <Series.Sequence durationInFrames={dur("intro")} name="Intro">
        <Intro />
      </Series.Sequence>
      <Series.Sequence durationInFrames={dur("ella")} name="Para ella">
        <Separador texto="Para ella" chico="las versiones" />
      </Series.Sequence>
      {ella.map((p) => (
        <Series.Sequence key={p.id} durationInFrames={dur(p.id as keyof typeof cortes)} name={p.nombre.join(" ")}>
          <EscenaPerfume perfume={p} duracion={dur(p.id as keyof typeof cortes)} />
        </Series.Sequence>
      ))}
      <Series.Sequence durationInFrames={dur("el")} name="Para él">
        <Separador texto="Para él" chico="las versiones" />
      </Series.Sequence>
      {el.map((p) => (
        <Series.Sequence key={p.id} durationInFrames={dur(p.id as keyof typeof cortes)} name={p.nombre.join(" ")}>
          <EscenaPerfume perfume={p} duracion={dur(p.id as keyof typeof cortes)} />
        </Series.Sequence>
      ))}
      <Series.Sequence durationInFrames={dur("cierre")} name="Cierre">
        <Cierre />
      </Series.Sequence>
    </Series>
  </AbsoluteFill>
);
