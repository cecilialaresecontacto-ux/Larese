import { Composition } from "remotion";
import { DURACION_TOTAL, Lanzamiento } from "./Lanzamiento";

export const RemotionRoot: React.FC = () => {
  return <Composition id="Lanzamiento" component={Lanzamiento} durationInFrames={DURACION_TOTAL} fps={30} width={1080} height={1920} />;
};
