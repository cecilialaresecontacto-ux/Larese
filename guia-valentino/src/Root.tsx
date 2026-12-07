import { Composition } from "remotion";
import { DURACION_GUIA, GuiaValentino } from "./GuiaValentino";

export const RemotionRoot: React.FC = () => (
  <Composition id="GuiaValentino" component={GuiaValentino} durationInFrames={DURACION_GUIA} fps={30} width={1080} height={1920} />
);
