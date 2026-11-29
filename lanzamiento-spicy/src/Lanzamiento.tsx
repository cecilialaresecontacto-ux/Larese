import { linearTiming, TransitionSeries } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { EscenaTelefono } from "./escenas/EscenaTelefono";
import { Final } from "./escenas/Final";
import { Frase } from "./escenas/Frase";
import { Intro } from "./escenas/Intro";
import { Tarjetas } from "./escenas/Tarjetas";
import { Sonido } from "./Sonido";
import { textos, tramos } from "./datos";
import "./fuentes";

const T = 12; // duración de cada fundido
const escenas = { intro: 75, telefono1: 150, tarjetas: 150, telefono2: 130, frase: 90, final: 105 };
export const DURACION_TOTAL = Object.values(escenas).reduce((a, b) => a + b, 0) - T * (Object.keys(escenas).length - 1);

const fundido = () => <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: T })} />;

export const Lanzamiento: React.FC = () => (
  <>
  <Sonido duracion={DURACION_TOTAL} />
  <TransitionSeries>
    <TransitionSeries.Sequence name="Intro" durationInFrames={escenas.intro}>
      <Intro />
    </TransitionSeries.Sequence>
    {fundido()}
    <TransitionSeries.Sequence name="Celular: los tres en la web" durationInFrames={escenas.telefono1}>
      <EscenaTelefono eyebrow={textos.eyebrow} titulo={textos.titulo} desde={0.6} hasta={tramos.grilla.hasta + 0.4} lado={1} />
    </TransitionSeries.Sequence>
    {fundido()}
    <TransitionSeries.Sequence name="Tarjetas" durationInFrames={escenas.tarjetas}>
      <Tarjetas />
    </TransitionSeries.Sequence>
    {fundido()}
    <TransitionSeries.Sequence name="Celular: agregar a la bolsa" durationInFrames={escenas.telefono2}>
      <EscenaTelefono titulo={textos.web} desde={tramos.ficha.desde} hasta={tramos.ficha.hasta} velocidad={1.25} lado={-1} />
    </TransitionSeries.Sequence>
    {fundido()}
    <TransitionSeries.Sequence name="Frase" durationInFrames={escenas.frase}>
      <Frase />
    </TransitionSeries.Sequence>
    {fundido()}
    <TransitionSeries.Sequence name="Final" durationInFrames={escenas.final}>
      <Final />
    </TransitionSeries.Sequence>
  </TransitionSeries>
  </>
);
