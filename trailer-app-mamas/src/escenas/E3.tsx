import React from "react";
import { AbsoluteFill, Easing, Img, staticFile, useCurrentFrame } from "remotion";
import { CasaQuieta } from "../Casa";
import { Criatura, parpadeo } from "../Criatura";
import { Garabato, Papel } from "../Garabatos";
import { Capa, Mama } from "../Mama";
import { Pantalla } from "../Pantalla";
import { colocar, h2, k3 } from "../datos/capas";
import { FPS, T, capa, habla, lerp, pop, rampa, rebote } from "../util";

/** Escena 3 · Manos libres: ella remueve la olla y pide doce minutos; la criatura da la vuelta al reloj y enseña el siguiente paso. */
export const E3: React.FC = () => {
  const tl = useCurrentFrame() / FPS;
  const t = tl + T.escenas.e3[0];
  return tl < 1.8 ? <Olla tl={tl} t={t} /> : <SuCocina tb={tl - 1.8} t={t} />;
};

const Olla: React.FC<{ tl: number; t: number }> = ({ tl, t }) => {
  const d = k3 as any;
  const pose = "abc"[Math.floor((tl * FPS) / 4) % 3];
  const s = 1.03 + 0.03 * rampa(tl, 0, 1.8, (v) => v);
  return (
    <AbsoluteFill style={{ background: "#F3ECE2" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 60%", transform: `scale(${s})` }}>
        <Capa nombre="k3_fondo" />
        <Mama toma="k3" pose={pose} ancla={d[`mama_${pose}`]} apertura={habla("mama2", t)} forma="sonrisa" />
        <Capa nombre="k3_primer_plano" />
        <Pantalla esquinas={d.pantalla}><CasaQuieta tipo="h2" t={t} /></Pantalla>
        {/* vapor */}
        {[0, 1, 2, 3].map((i) => {
          const p = ((tl * 0.7 + i * 0.27) % 1);
          return <div key={i} style={{ position: "absolute", left: d.olla[0] - 70 + Math.sin(i * 2.1 + p * 4) * 45, top: d.olla[1] - 60 - p * 300, width: 140, height: 140,
            borderRadius: "50%", background: "radial-gradient(closest-side, rgba(255,255,255,0.75), rgba(255,255,255,0))", opacity: Math.sin(p * Math.PI) * 0.75,
            transform: `scale(${0.7 + p * 0.9})`, filter: "blur(6px)" }} />;
        })}
      </div>
    </AbsoluteFill>
  );
};

/** Tarjeta con el siguiente paso: la olla y doce minutos en el reloj (sin texto). */
const Tarjeta: React.FC<{ giro: number }> = ({ giro }) => (
  <Papel ancho={430} alto={510} radio={30} style={{ left: -215, top: -470, transform: `rotate(${giro}deg)`, transformOrigin: "50% 100%" }}>
    <Garabato icono="olla" x={110} y={30} tam={210} grosor={5} />
    <svg viewBox="0 0 100 100" width={170} height={170} style={{ position: "absolute", left: 130, top: 262, overflow: "visible" }}>
      <path d="M50 50 L50 8 A42 42 0 0 1 89.9 37 Z" fill="#FF9F5A" />
    </svg>
    <Garabato icono="esfera" x={130} y={262} tam={170} grosor={5} />
    {[0, 1, 2].map((i) => <div key={i} style={{ position: "absolute", left: 162 + i * 42, top: 454, width: 22, height: 22, borderRadius: 11,
      background: i < 2 ? "#FF9F5A" : "rgba(120,90,60,0.25)" }} />)}
  </Papel>
);

const SuCocina: React.FC<{ tb: number; t: number }> = ({ tb, t }) => {
  const d = h2 as any;
  const c = colocar(d.pie, d.alto1);
  const ppu = d.mesa1[0] - d.mesa[0];
  // reloj de arena: salta de la mesa, da vuelta y media y cae
  const u = rampa(tb, 0.32, 0.92, (v) => v);
  const sube = 430 * 4 * u * (1 - u);
  const vuelta = 540 * rampa(tb, 0.32, 0.9, Easing.out(Easing.quad));
  const cae = rebote(tb, 0.92, 26, 9);
  const rx = d.mesa[0] + 0.5 * ppu, ry = d.mesa[1];
  const kR = 0.62;
  // criatura: toma impulso, salta con el reloj, luego se agacha y vuelve con la tarjeta
  const impulso = rampa(tb, 0.12, 0.3) * (1 - rampa(tb, 0.3, 0.4));
  const salto = rampa(tb, 0.3, 0.72, (v) => v);
  const tc = tb - 1.65;
  const abajo = rampa(tc, 0, 0.18, Easing.in(Easing.quad)) - rampa(tc, 0.3, 0.6, Easing.out(Easing.back(1.5)));
  const conTarjeta = tc > 0.24;
  const y = c.y - Math.sin(salto * Math.PI) * 70 + abajo * 640;
  const aterriza = rebote(tb, 0.72, 18, 8) + rebote(tc, 0.6, 18, 8) * 0.6;
  const brazo = lerp(0, -12, rampa(tb, 0.12, 0.3)) + 26 * rampa(tb, 0.3, 0.42) - 14 * rampa(tb, 0.5, 0.9) + (conTarjeta ? 3 * Math.sin(tc * 5) : 0);
  const mira = rampa(tb, 0.35, 0.5) * (1 - rampa(tb, 0.95, 1.15));
  const s = 1.0 + 0.05 * rampa(tb, 0, 3.3, (v) => v);
  const arena = tb > 0.98;
  return (
    <AbsoluteFill style={{ background: "#F6EADD" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 55%", transform: `scale(${s})` }}>
        <Capa nombre="h2_fondo" />
        {/* recortada por abajo: al agacharse no debe asomar por debajo del mostrador */}
        <div style={{ position: "absolute", inset: 0, clipPath: "inset(0px 0px 96px 0px)" }}>
        <Criatura x={c.x - 40} y={y} alto={c.alto} sy={1 + 0.008 * Math.sin(t * 2.4) - 0.07 * impulso - 0.06 * aterriza} sx={1 + 0.045 * impulso + 0.04 * aterriza}
          saludo={brazo} rizo={3 * Math.sin(t * 2) + 10 * aterriza} cejas={12 * mira + (conTarjeta ? 6 : 0)} ojos={parpadeo(tb, [1.25, 2.75])}
          felices={tc > 1.0} boca={conTarjeta ? 0.55 * pop(tc, 0.5, 0.3) : 0.5 * mira}
          enMano={conTarjeta ? <Tarjeta giro={-5 + 3 * Math.sin(tc * 5)} /> : undefined} />
        </div>
        <Capa nombre="h2_primer_plano" />
        {/* el reloj de arena */}
        <div style={{ position: "absolute", left: rx, top: ry - 113 - sube, width: 0, height: 0, transform: `rotate(${vuelta}deg) scale(${1 + 0.06 * cae}, ${1 - 0.1 * cae})` }}>
          <Img src={staticFile(capa("reloj"))} style={{ position: "absolute", width: 700 * kR, height: 900 * kR, left: -350 * kR, top: -450 * kR, filter: "saturate(1.25) contrast(1.06)" }} />
          {arena ? <div style={{ position: "absolute", left: -1.5, top: -10, width: 3, height: 86, background: "#E2B565", borderRadius: 2, opacity: 0.9 }} /> : null}
        </div>
        <div style={{ position: "absolute", left: rx - 80, top: ry - 14, width: 160, height: 26, borderRadius: "50%", opacity: 0.5 * (1 - Math.min(1, sube / 200)),
          background: "radial-gradient(closest-side, rgba(92,58,40,0.5), rgba(92,58,40,0))" }} />
      </div>
    </AbsoluteFill>
  );
};
