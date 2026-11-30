import React from "react";
import { AbsoluteFill, Easing, Img, staticFile, useCurrentFrame } from "remotion";
import { CasaQuieta } from "../Casa";
import { Criatura, parpadeo } from "../Criatura";
import { Garabato, Papel } from "../Garabatos";
import { BocaMama, Capa } from "../Mama";
import { Pantalla } from "../Pantalla";
import { colocar, h1m, k5 } from "../datos/capas";
import { FPS, T, capa, habla, lerp, rampa, rebote } from "../util";

/** Escena 5 · Su mundo, y viene a ti: por la mañana se asoma con un gorrito y una nota; la mamá abraza a su hijo en la puerta. */
export const E5: React.FC = () => {
  const tl = useCurrentFrame() / FPS;
  const t = tl + T.escenas.e5[0];
  return tl < 4.2 ? <Asoma tl={tl} t={t} /> : <Abrazo tl={tl - 4.2} t={t} />;
};

const Gorro: React.FC<{ giro: number }> = ({ giro }) => (
  <Img src={staticFile(capa("gorro"))} style={{ position: "absolute", width: 476, height: 612, left: -345, top: -640, transformOrigin: "50% 74%",
    transform: `rotate(${giro}deg)`, filter: "saturate(1.6) contrast(1.1)" }} />
);

const Nota: React.FC<{ giro: number }> = ({ giro }) => (
  <Papel ancho={230} alto={270} radio={12} style={{ left: -70, top: -250, transform: `rotate(${giro}deg)`, transformOrigin: "50% 100%" }}>
    <Garabato icono="cole" x={45} y={22} tam={140} grosor={5} />
    <Garabato icono="hoja" x={36} y={170} tam={70} grosor={6} />
    <Garabato icono="visto" x={124} y={176} tam={64} grosor={10} />
  </Papel>
);

const Asoma: React.FC<{ tl: number; t: number }> = ({ tl, t }) => {
  const d = h1m as any;
  const c = colocar(d.dentro.pie, d.dentro.alto1);
  const entra = rampa(tl, 0.3, 0.85, Easing.out(Easing.back(1.3)));
  const animo = rampa(t, 27.1, 27.3); // «You've got this»
  const salto = rampa(t, 27.15, 27.5, (v) => v);
  const x = lerp(c.x + 640, c.x + 112, entra);
  const s = 1.0 + 0.07 * rampa(tl, 0, 4.2, (v) => v);
  const cae = rebote(t, 27.5, 18, 8);
  return (
    <AbsoluteFill style={{ background: "#F8ECDD" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "56% 55%", transform: `scale(${s})` }}>
        <Capa nombre="h1m_fondo" />
        <div style={{ position: "absolute", inset: 0, clipPath: `polygon(${d.hueco.map((p: number[]) => `${p[0]}px ${p[1]}px`).join(",")})` }}>
          <Criatura x={x} y={c.y - Math.sin(salto * Math.PI) * 34} alto={c.alto * 1.06} giro={lerp(4, -7, entra) + 1.2 * Math.sin(t * 1.8)}
            sy={1 + 0.008 * Math.sin(t * 2.4) - 0.05 * cae} sx={1 + 0.035 * cae} saludo={-6 + 3 * Math.sin(t * 3.3) + 6 * animo}
            rizo={3 * Math.sin(t * 2) + 8 * rebote(tl, 0.85, 14, 6)} boca={habla("cri2", t) * 0.55 + (animo > 0.5 && habla("cri2", t) < 0.05 ? 0.3 : 0)} cejas={8 + 5 * animo}
            ojos={parpadeo(t, [25.0, 26.75])} felices={t > 27.95} enCabeza={<Gorro giro={-20 + 3 * Math.sin(t * 2.2) + 10 * rebote(tl, 0.85, 14, 6)} />}
            enMano={<Nota giro={6 + 3 * Math.sin(t * 3.3)} />} />
        </div>
        <Capa nombre="h1m_puerta_0" />
        {/* sol de la mañana entrando de lado */}
        <div style={{ position: "absolute", inset: 0, background: "linear-gradient(115deg, rgba(255,214,160,0) 45%, rgba(255,214,160,0.28) 100%)", mixBlendMode: "screen" }} />
      </div>
    </AbsoluteFill>
  );
};

const Abrazo: React.FC<{ tl: number; t: number }> = ({ tl, t }) => {
  const d = k5 as any;
  const pose = tl < 0.5 ? "a" : "b";
  const golpe = rebote(tl, 0.5, 20, 8);
  const s = 1.02 + 0.08 * rampa(tl, 0, 2.5, Easing.out(Easing.quad));
  const fin = rampa(tl, 2.15, 2.5);
  const ancla = d[`mama_${pose}`];
  return (
    <AbsoluteFill style={{ background: "#F8ECDD" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: `${ancla.cabeza[0]}px ${ancla.cabeza[1] + 200}px`, transform: `scale(${s})` }}>
        <div style={{ position: "absolute", inset: 0, transformOrigin: "60% 90%", transform: `scale(${1 - golpe * 0.006}, ${1 + golpe * 0.012})` }}>
          <Capa nombre={`k5_${pose}`} />
          <BocaMama ancla={ancla} forma={pose === "a" ? "sonrisa" : "grande"} />
        </div>
        <Pantalla esquinas={d.pantalla}><CasaQuieta tipo="h1m" t={t} saluda /></Pantalla>
      </div>
      <AbsoluteFill style={{ background: "#FFF6EA", opacity: fin }} />
    </AbsoluteFill>
  );
};
