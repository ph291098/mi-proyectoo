import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { CasaQuieta } from "../Casa";
import { ALTO_RIG, Criatura, parpadeo } from "../Criatura";
import { Destello, Garabato, Goma, Lapiz, Papel, Raya } from "../Garabatos";
import { Capa, Mama } from "../Mama";
import { Pantalla } from "../Pantalla";
import { colocar, h3, k4 } from "../datos/capas";
import rig from "../datos/rig.json";
import { FPS, T, habla, pop, rampa, rebote } from "../util";

/** Escena 4 · Nunca olvida: ella dicta la compra, la criatura lo apunta todo, lo enseña orgullosa y corrige la leche. */
export const E4: React.FC = () => {
  const tl = useCurrentFrame() / FPS;
  const t = tl + T.escenas.e4[0];
  if (tl < 1.7) return <Compra tl={tl} t={t} />;
  if (t < 20.45) return <Apunta t={t} />;
  if (t < 22.35) return <Orgullosa t={t} />;
  return <Apunta t={t} corrige />;
};

const Compra: React.FC<{ tl: number; t: number }> = ({ tl, t }) => {
  const d = k4 as any;
  const pose = tl < 0.9 ? "a" : "b";
  const s = 1.03 + 0.03 * rampa(tl, 0, 1.7, (v) => v);
  return (
    <AbsoluteFill style={{ background: "#F3ECE2" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "45% 55%", transform: `scale(${s})` }}>
        <Capa nombre="k4_fondo" />
        <Mama toma="k4" pose={pose} ancla={d[`mama_${pose}`]} apertura={habla("mama3", t)} forma="sonrisa" golpe={rebote(tl, 0.9, 22, 9)} />
        <Capa nombre="k4_primer_plano" />
        <Pantalla esquinas={d.pantalla}><CasaQuieta tipo="h3" t={t} /></Pantalla>
      </div>
    </AbsoluteFill>
  );
};

const PASO = 158; // separación entre apuntes en la tira
const LISTA = ["huevo", "tortilla", "manzana", "cilantro"];

/** Leche con su ingrediente al lado (almendra o avena). */
const Leche: React.FC<{ extra: "almendra" | "avena"; p: number; tam: number; opacidad?: number }> = ({ extra, p, tam, opacidad = 1 }) => (
  <div style={{ position: "absolute", left: 0, top: 0, opacity: opacidad }}>
    <Garabato icono="leche" p={p * 1.6} tam={tam} />
    <Garabato icono={extra} p={p * 1.6 - 0.6} x={tam * 0.78} y={tam * 0.3} tam={tam * 0.62} />
  </div>
);

/** La criatura apunta en una tira de papel que baja como un rollo: lo último queda a la altura de su mano
 * y lo anterior va bajando hacia la mesa. Con `corrige`, borra la leche de almendra y dibuja la de avena. */
const Apunta: React.FC<{ t: number; corrige?: boolean }> = ({ t, corrige = false }) => {
  const d = h3 as any;
  const c = colocar(d.pie, d.alto1);
  const cx = c.x - 215;
  const k = c.alto / ALTO_RIG;
  const mano = { x: cx + (rig.mano[0] - rig.pies[0]) * k, y: c.y + (rig.mano[1] - rig.pies[1]) * k };
  const punta = { x: mano.x + 120 * k, y: mano.y + 96 * k };
  const dib = [[0, 0], [0, 0], [17.9, 18.5], [18.75, 19.3], [19.6, 20.25]];
  const corre = (i: number) => rampa(t, dib[i][1] + 0.02, dib[i][1] + 0.22);
  const S = corrige ? 4 : 2 + corre(2) + corre(3); // cuántos apuntes han bajado ya
  const escribiendo = corrige ? (t > 23.0 && t < 23.6) : dib.some(([a, b]) => t > a && t < b);
  const borrando = corrige && t > 22.42 && t < 22.98;
  const tiembla = escribiendo ? 2.4 * Math.sin(t * 38) + 1.6 * Math.sin(t * 23) : borrando ? 5 * Math.sin(t * 30) : 0;
  const listo = corrige ? pop(t, 23.65, 0.4) : 0;
  const orgullo = !corrige && t > 20.3;
  const salto = rampa(t, 23.65, 24.0, (v) => v);
  const tam = 122;
  const xTira = punta.x - 78;
  const yApunte = (i: number) => punta.y - 66 + (S - i) * PASO;
  const sCam = 1.05 + 0.05 * rampa(t, corrige ? 22.35 : 18.1, corrige ? 24.3 : 20.45, (v) => v);
  return (
    <AbsoluteFill style={{ background: "#F6EADD" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "66% 46%", transform: `scale(${sCam})` }}>
        <Capa nombre="h3_fondo" />
        {/* el rollo de papel baja desde arriba, por detrás de la mano */}
        <Papel ancho={270} alto={1700} radio={8} style={{ left: xTira, top: -120 }} />
        {LISTA.map((ic, i) => (
          <div key={ic} style={{ position: "absolute", left: xTira + 96, top: yApunte(i) }}>
            <Garabato icono={ic} p={i < 2 ? 1 : rampa(t, dib[i][0], dib[i][1], (v) => v)} tam={tam} />
          </div>
        ))}
        <div style={{ position: "absolute", left: xTira + 70, top: yApunte(4) }}>
          {corrige ? (
            <>
              <Leche extra="almendra" p={1} tam={tam} opacidad={1 - rampa(t, 22.5, 22.95, (v) => v)} />
              <div style={{ position: "absolute", left: -10, top: 6, width: 210, height: 116, borderRadius: 40, background: "rgba(140,130,120,0.18)", filter: "blur(10px)",
                opacity: rampa(t, 22.5, 22.8) * (1 - rampa(t, 22.95, 23.3)) }} />
              <Leche extra="avena" p={rampa(t, 23.0, 23.6, (v) => v)} tam={tam} />
            </>
          ) : <Leche extra="almendra" p={rampa(t, dib[4][0], dib[4][1], (v) => v)} tam={tam} />}
        </div>
        <Criatura x={cx} y={c.y - Math.sin(salto * Math.PI) * 60} alto={c.alto} sy={1 + 0.008 * Math.sin(t * 2.4) - 0.06 * rebote(t, 24.0, 18, 8)}
          sx={1 + 0.04 * rebote(t, 24.0, 18, 8)} saludo={tiembla} rizo={3 * Math.sin(t * 2) + (escribiendo || borrando ? 2 * Math.sin(t * 30) : 0)}
          cejas={corrige ? (t < 22.6 ? 12 : listo > 0 ? 6 : -4) : escribiendo ? -5 : 4} ojos={parpadeo(t, [19.45, 22.4])} felices={orgullo || listo > 0.2}
          boca={orgullo || listo > 0.2 ? 0.6 : 0}
          enMano={<div style={{ position: "absolute", left: 120, top: 96 }}>{borrando || (corrige && t < 22.42) ? <Goma giro={-140} /> : <Lapiz giro={-136} largo={250} />}</div>} />
        <Capa nombre="h3_primer_plano" />
        {corrige ? (
          <div style={{ position: "absolute", left: xTira + 52, top: yApunte(4) - 232, width: 210, height: 210, transform: `scale(${listo}) rotate(${-8 + 6 * listo}deg)`, transformOrigin: "50% 80%" }}>
            <div style={{ position: "absolute", inset: 0, borderRadius: "50%", background: "#FFFBF2", boxShadow: "0 8px 18px rgba(90,60,40,0.22)" }} />
            <Garabato icono="pulgar" p={1} x={34} y={30} tam={140} grosor={6} />
          </div>
        ) : null}
        <Destello x={xTira + 250} y={yApunte(4) - 240} tam={90} p={rampa(t, 23.7, 24.2, (v) => v)} />
      </div>
    </AbsoluteFill>
  );
};

const Orgullosa: React.FC<{ t: number }> = ({ t }) => {
  const d = h3 as any;
  const c = colocar(d.pie, d.alto1);
  const sale = pop(t, 20.5, 0.45);
  const oye = t > 21.95; // «oat milk, not almond»
  const duda = rampa(t, 22.0, 22.2);
  const ancho = 1010, tam = 132;
  return (
    <AbsoluteFill style={{ background: "#F6EADD" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "50% 50%", transform: `scale(${1.06 + 0.04 * rampa(t, 20.45, 22.35, (v) => v)})` }}>
        <Capa nombre="h3_fondo" />
        <Criatura x={c.x} y={c.y - 40 * Math.sin(rampa(t, 20.48, 20.8, (v) => v) * Math.PI)} alto={c.alto} sy={1 + 0.008 * Math.sin(t * 2.4) - 0.06 * rebote(t, 20.8, 18, 8)}
          sx={1 + 0.04 * rebote(t, 20.8, 18, 8)} saludo={oye ? -4 : 8 * Math.sin(t * 9) * (1 - rampa(t, 21.2, 21.6))} rizo={3 * Math.sin(t * 2)}
          felices={!oye} boca={oye ? 0.35 * duda : 0.75} cejas={oye ? 14 : 5} ojos={parpadeo(t, [22.15])} />
        <Capa nombre="h3_primer_plano" />
        {/* la lista entera, que sujeta delante */}
        <div style={{ position: "absolute", left: 540 - ancho / 2, top: 1130, width: ancho, height: 300, transformOrigin: "50% 50%",
          transform: `scale(${sale}) rotate(${-2 + 1.2 * Math.sin(t * 3)}deg)` }}>
          <Papel ancho={ancho} alto={300} radio={18} />
          {LISTA.map((ic, i) => (
            <React.Fragment key={ic}>
              <Garabato icono={ic} x={36 + i * 192} y={50} tam={tam} grosor={5.5} />
              <Raya x={46 + i * 192} y={222} ancho={110} />
            </React.Fragment>
          ))}
          <div style={{ position: "absolute", left: 36 + 4 * 192, top: 50, transform: `rotate(${oye ? 5 * Math.sin(t * 34) * (1 - rampa(t, 22.1, 22.35)) : 0}deg)`, transformOrigin: "80px 70px" }}>
            <Leche extra="almendra" p={1} tam={tam} />
          </div>
          <Raya x={46 + 4 * 192} y={222} ancho={150} />
        </div>
        <Destello x={150} y={1090} tam={110} p={rampa(t, 20.55, 21.1, (v) => v)} />
        <Destello x={950} y={1120} tam={80} p={rampa(t, 20.7, 21.25, (v) => v)} />
        <Destello x={880} y={1470} tam={70} p={rampa(t, 20.85, 21.4, (v) => v)} />
      </div>
    </AbsoluteFill>
  );
};
