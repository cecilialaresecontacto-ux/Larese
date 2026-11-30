import { Composition } from "remotion";
import { DURACION_TOTAL, Lanzamiento } from "./Lanzamiento";
import { DURACION_NEON, LanzamientoNeon } from "./neon/LanzamientoNeon";

export const RemotionRoot: React.FC = () => {
  return (
    <>
      <Composition id="LanzamientoNeon" component={LanzamientoNeon} durationInFrames={DURACION_NEON} fps={30} width={1080} height={1920} />
      <Composition id="Lanzamiento" component={Lanzamiento} durationInFrames={DURACION_TOTAL} fps={30} width={1080} height={1920} />
    </>
  );
};
