import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Brillo, aparecer } from "../componentes/Brillo";
import { marca, textos } from "../datos";
import { poppins } from "../fuentes";

export const DURACION_INTRO = 75;

export const Intro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const entrada = spring({ frame, fps, config: { damping: 14, mass: 0.8 } });
  const salida = interpolate(frame, [58, 75], [1, 2.6], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const opacidadSalida = interpolate(frame, [62, 75], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "white" }}>
      <Brillo tam={interpolate(frame, [0, 40], [300, 900], { extrapolateRight: "clamp" })} intensidad={0.6 * aparecer(frame, 0, 20)} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: opacidadSalida }}>
        <Img
          src={staticFile(marca.isotipo)}
          style={{ width: 300, height: 300, scale: String(interpolate(entrada, [0, 1], [0.5, 1]) * salida), opacity: entrada }}
        />
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 600,
            fontSize: 44,
            letterSpacing: 10,
            textTransform: "uppercase",
            color: marca.negro,
            marginTop: 40,
            opacity: aparecer(frame, 22),
            translate: `0 ${interpolate(aparecer(frame, 22), [0, 1], [30, 0])}px`,
          }}
        >
          {textos.intro}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
