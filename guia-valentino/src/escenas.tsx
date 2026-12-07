import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { Perfume, marca, perfumes } from "./datos";
import { Logo, Patron, SOMBRA, ent } from "./efectos";
import { poppins } from "./fuentes";

const Fondo: React.FC<{ color: string; oscuro: string; palabra: string }> = ({ color, oscuro, palabra }) => (
  <AbsoluteFill style={{ background: `radial-gradient(circle at 70% 52%, ${color} 0%, ${oscuro} 62%, #050505 100%)` }}>
    <Patron palabra={palabra} />
  </AbsoluteFill>
);

// Logo chico arriba, en todas las escenas de perfume
const LogoArriba: React.FC = () => (
  <AbsoluteFill style={{ alignItems: "center", top: 80 }}>
    <Logo ancho={260} logo={staticFile(marca.logo)} proporcion={marca.logoProporcion} />
  </AbsoluteFill>
);

export const Intro: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: frame - 6, fps, config: { damping: 12, mass: 0.7 } });
  return (
    <AbsoluteFill>
      <Fondo color="#5a5a5a" oscuro="#151515" palabra="VALENTINO" />
      <AbsoluteFill style={{ alignItems: "center", top: 470 }}>
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 64, color: "white", textShadow: SOMBRA, opacity: ent(frame, 4, 8) }}>
          ¿cuál es para vos?
        </div>
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 600,
            fontSize: 172,
            letterSpacing: -4,
            lineHeight: 1,
            color: "white",
            textShadow: SOMBRA,
            opacity: e,
            scale: String(interpolate(e, [0, 1], [1.5, 1])),
          }}
        >
          VALENTINO
        </div>
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 52, color: "white", textShadow: SOMBRA, marginTop: 10, opacity: ent(frame, 16, 8) }}>
          todas sus versiones
        </div>
      </AbsoluteFill>
      {/* los cinco frascos en abanico */}
      <AbsoluteFill style={{ flexDirection: "row", justifyContent: "center", alignItems: "flex-end", paddingBottom: 230, gap: 0 }}>
        {perfumes.map((p, i) => {
          const s = spring({ frame: frame - 14 - i * 4, fps, config: { damping: 12 } });
          return (
            <Img
              key={p.id}
              src={staticFile(p.frasco)}
              style={{
                height: 520,
                width: 196,
                objectFit: "contain",
                objectPosition: "center bottom",
                margin: "0 -4px",
                filter: "drop-shadow(0 30px 40px rgba(0,0,0,0.6))",
                translate: `0 ${interpolate(s, [0, 1], [700, (Math.abs(i - 2) * 40)])}px`,
                rotate: `${(i - 2) * 6}deg`,
              }}
            />
          );
        })}
      </AbsoluteFill>
      <LogoArriba />
    </AbsoluteFill>
  );
};

export const Separador: React.FC<{ texto: string; chico: string }> = ({ texto, chico }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 11, mass: 0.6 } });
  return (
    <AbsoluteFill>
      <Fondo color="#4a4a4a" oscuro="#121212" palabra={texto.toUpperCase()} />
      <AbsoluteFill style={{ alignItems: "center", justifyContent: "center" }}>
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 60, color: "white", textShadow: SOMBRA, opacity: ent(frame, 0, 6) }}>{chico}</div>
        <div
          style={{
            fontFamily: poppins,
            fontWeight: 600,
            fontSize: 190,
            letterSpacing: -5,
            lineHeight: 1,
            color: "white",
            textShadow: SOMBRA,
            opacity: e,
            scale: String(interpolate(e, [0, 1], [1.6, 1])),
          }}
        >
          {texto}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Fila: React.FC<{ etiqueta: string; texto: string; desde: number; grande?: boolean; nota?: string }> = ({ etiqueta, texto, desde, grande, nota }) => {
  const frame = useCurrentFrame();
  const a = ent(frame, desde, 10);
  return (
    <div style={{ opacity: a, translate: `${interpolate(a, [0, 1], [-50, 0])}px 0`, marginTop: 44 }}>
      <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 40, color: "white", textShadow: SOMBRA, letterSpacing: 1 }}>{etiqueta}</div>
      <div
        style={{
          fontFamily: poppins,
          fontWeight: 600,
          fontSize: grande ? 76 : 48,
          lineHeight: 1.18,
          color: "white",
          textShadow: SOMBRA,
          letterSpacing: grande ? -1 : 0,
        }}
      >
        {texto}
      </div>
      {nota ? <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 36, color: "white", textShadow: SOMBRA, marginTop: 2 }}>{nota}</div> : null}
    </div>
  );
};

export const EscenaPerfume: React.FC<{ perfume: Perfume; duracion: number }> = ({ perfume: p, duracion }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame, fps, config: { damping: 14, mass: 0.8 } });
  const t = spring({ frame: frame - 3, fps, config: { damping: 12, mass: 0.7 } });
  return (
    <AbsoluteFill>
      <Fondo color={p.color} oscuro={p.oscuro} palabra={p.nombre[p.nombre.length - 1].toUpperCase()} />
      {/* frasco grande saliendo por la derecha */}
      <Img
        src={staticFile(p.frasco)}
        style={{
          position: "absolute",
          right: -40,
          top: 520,
          height: 980,
          width: 540,
          objectFit: "contain",
          objectPosition: "right center",
          filter: "drop-shadow(0 50px 60px rgba(0,0,0,0.55))",
          translate: `${interpolate(e, [0, 1], [500, 0])}px 0`,
          scale: String(interpolate(frame, [0, duracion], [1.0, 1.08])),
          transformOrigin: "100% 50%",
        }}
      />
      {/* texto a la izquierda */}
      <AbsoluteFill style={{ left: 64, top: 280, width: 470 }}>
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 52, color: "white", textShadow: SOMBRA, opacity: ent(frame, 0, 6) }}>
          {p.para}
        </div>
        <div
          style={{
            opacity: t,
            translate: `${interpolate(t, [0, 1], [-80, 0])}px 0`,
          }}
        >
          {p.nombre.map((r, i) => (
            <div
              key={r}
              style={{
                fontFamily: poppins,
                fontWeight: i === p.nombre.length - 1 ? 600 : 300,
                fontSize: i === p.nombre.length - 1 ? (r.length > 12 ? 70 : 92) : 56,
                lineHeight: 1.05,
                letterSpacing: i === p.nombre.length - 1 ? -2 : 0,
                color: "white",
                textShadow: SOMBRA,
              }}
            >
              {r}
            </div>
          ))}
        </div>
        <Fila etiqueta="HUELE A" texto={p.huele} desde={Math.round(p.tHuele * fps) - 4} />
        <Fila etiqueta="USALO" texto={p.usalo} desde={Math.round(p.tUsalo * fps) - 4} />
        <Fila etiqueta={p.precioNota.toUpperCase()} texto={p.precio} desde={Math.round((p.tUsalo + 0.9) * fps)} grande />
      </AbsoluteFill>
      <LogoArriba />
    </AbsoluteFill>
  );
};

export const Cierre: React.FC = () => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const e = spring({ frame: frame - 2, fps, config: { damping: 13 } });
  return (
    <AbsoluteFill>
      <Fondo color="#5a5a5a" oscuro="#141414" palabra="LARESE" />
      <AbsoluteFill style={{ alignItems: "center", top: 300 }}>
        <Logo
          ancho={680}
          logo={staticFile(marca.logo)}
          proporcion={marca.logoProporcion}
          style={{ opacity: e, scale: String(interpolate(e, [0, 1], [0.6, 1])) }}
        />
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 54, color: "white", textShadow: SOMBRA, marginTop: 60, opacity: ent(frame, 10, 8) }}>
          ¿no sabés cuál elegir?
        </div>
        <div style={{ fontFamily: poppins, fontWeight: 600, fontSize: 64, color: "white", textShadow: SOMBRA, opacity: ent(frame, 16, 8) }}>
          Escribinos y te ayudamos
        </div>
        <div style={{ fontFamily: poppins, fontWeight: 600, fontSize: 50, color: "white", textShadow: SOMBRA, marginTop: 40, opacity: ent(frame, 22, 8) }}>
          {marca.web}
        </div>
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 44, color: "white", textShadow: SOMBRA, opacity: ent(frame, 26, 8) }}>
          {marca.whatsapp}
        </div>
        <div style={{ fontFamily: poppins, fontWeight: 300, fontSize: 36, color: "white", textShadow: SOMBRA, marginTop: 14, opacity: ent(frame, 30, 8) }}>
          {marca.pie}
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ flexDirection: "row", justifyContent: "center", alignItems: "flex-end", paddingBottom: 190 }}>
        {perfumes.map((p, i) => {
          const s = spring({ frame: frame - 8 - i * 4, fps, config: { damping: 11 } });
          return (
            <Img
              key={p.id}
              src={staticFile(p.frasco)}
              style={{
                height: 400,
                width: 190,
                objectFit: "contain",
                objectPosition: "center bottom",
                filter: "drop-shadow(0 26px 34px rgba(0,0,0,0.6))",
                translate: `0 ${interpolate(s, [0, 1], [600, Math.abs(i - 2) * 30])}px`,
                rotate: `${(i - 2) * 5}deg`,
              }}
            />
          );
        })}
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
