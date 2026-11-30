import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { Criatura, parpadeo } from "../Criatura";
import { Capa, Mama } from "../Mama";
import { colocar, h1, k2 } from "../datos/capas";
import { FPS, T, habla, lerp, rampa, rebote } from "../util";

/** Escena 2 · El encuentro: la criatura abre su puerta, sale, saluda y habla; la mamá sonríe. */
export const E2: React.FC = () => {
  const ini = T.escenas.e2[0];
  const tl = useCurrentFrame() / FPS;
  const t = tl + ini;
  if (tl >= 4.75) return <Reaccion tl={tl - 4.75} />;
  const d = h1 as any;
  const dentro = colocar(d.dentro.pie, d.dentro.alto1), fuera = colocar(d.fuera.pie, d.fuera.alto1);
  const abre = rampa(tl, 0.48, 0.98);
  const kPuerta = Math.round(abre * 5);
  const sal = rampa(tl, 0.95, 1.3);
  const x = lerp(dentro.x, fuera.x, sal), alto = lerp(dentro.alto, fuera.alto, sal);
  const salto2 = rampa(t, 9.5, 9.9, (v) => v);
  const y = lerp(dentro.y, fuera.y, sal) - Math.sin(sal * Math.PI) * 90 - Math.sin(salto2 * Math.PI) * 46;
  const cae = rebote(tl, 1.3, 18, 7) + rebote(t, 9.9, 18, 8) * 0.7;
  const respira = 0.008 * Math.sin(t * 2.4);
  const hola = rampa(t, 6.95, 7.1) * (1 - rampa(t, 7.95, 8.3));
  const saludo = hola * 12 * Math.sin((t - 7.0) * 16.5) + 1.5 * Math.sin(t * 2.1);
  const todo = rampa(t, 8.4, 8.6) * (1 - rampa(t, 9.1, 9.35)); // «everything»: cejas arriba y se inclina
  const criatura = (
    <Criatura x={x} y={y} alto={alto * (1 + 0.035 * todo)} sy={1 + respira - 0.07 * cae} sx={1 + 0.05 * cae} saludo={saludo} rizo={3 * Math.sin(t * 2) + 9 * cae}
      boca={habla("cri1", t)} cejas={12 * todo + 4 * hola} ojos={parpadeo(t, [6.32, 8.25, 10.05])} felices={t > 9.55 && t < 10.3}
      brillo={lerp(0.8, 1, sal)} sombra={sal > 0.5} />
  );
  const empuja = 1 + 0.06 * rampa(tl, 0, 4.75, (v) => v);
  return (
    <AbsoluteFill style={{ background: "#F6EEE2" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 58%", transform: `scale(${empuja})` }}>
        <Capa nombre="h1_fondo" />
        {sal < 0.45 ? (
          <div style={{ position: "absolute", inset: 0, clipPath: `polygon(${d.hueco.map((p: number[]) => `${p[0]}px ${p[1]}px`).join(",")})` }}>{criatura}</div>
        ) : null}
        <Capa nombre={`h1_puerta_${kPuerta}`} />
        {sal >= 0.45 ? criatura : null}
      </div>
    </AbsoluteFill>
  );
};

const Reaccion: React.FC<{ tl: number }> = ({ tl }) => {
  const d = k2 as any;
  const pose = tl < 0.22 ? "a" : tl < 0.5 ? "b" : "c";
  const golpe = rebote(tl, pose === "b" ? 0.22 : pose === "c" ? 0.5 : -9, 22, 9);
  const s = 1.02 + 0.05 * rampa(tl, 0, 1, Easing.out(Easing.quad));
  return (
    <AbsoluteFill style={{ background: "#F3ECE2" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 42%", transform: `scale(${s})` }}>
        <Capa nombre="k2_fondo" />
        <Mama toma="k2" pose={pose} ancla={d[`mama_${pose}`]} forma={pose === "a" ? "o" : pose === "b" ? "sonrisa" : "grande"} golpe={golpe} />
      </div>
    </AbsoluteFill>
  );
};
