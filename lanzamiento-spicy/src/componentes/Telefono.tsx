import { Video } from "@remotion/media";
import { staticFile, useVideoConfig } from "remotion";

// Celular con la grabación de la compra adentro
export const Telefono: React.FC<{ desde: number; hasta: number; velocidad?: number; ancho?: number; style?: React.CSSProperties }> = ({
  desde,
  hasta,
  velocidad = 1,
  ancho = 560,
  style,
}) => {
  const { fps } = useVideoConfig();
  const borde = 18;
  const alto = (ancho - borde * 2) * (16 / 9) + borde * 2;
  return (
    <div
      style={{
        width: ancho,
        height: alto,
        borderRadius: 78,
        background: "#111",
        padding: borde,
        boxShadow: "0 60px 120px rgba(0,0,0,0.28), 0 0 0 3px #2a2a2a inset",
        ...style,
      }}
    >
      <div style={{ width: "100%", height: "100%", borderRadius: 62, overflow: "hidden", position: "relative", background: "#000" }}>
        <Video
          src={staticFile("compra.mp4")}
          trimBefore={Math.round(desde * fps)}
          trimAfter={Math.round(hasta * fps)}
          muted
          playbackRate={velocidad}
          style={{ width: "100%", height: "100%", objectFit: "cover" }}
        />
        {/* isla del celular */}
        <div style={{ position: "absolute", top: 18, left: "50%", translate: "-50% 0", width: 150, height: 40, borderRadius: 20, background: "#000" }} />
      </div>
    </div>
  );
};
