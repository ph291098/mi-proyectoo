import React from "react";
import { AbsoluteFill, Easing, useCurrentFrame } from "remotion";
import { CasaQuieta } from "../Casa";
import { Capa, Mama } from "../Mama";
import { Pantalla, cajaPantalla } from "../Pantalla";
import { k1 } from "../datos/capas";
import { FPS, T, habla, lerp, rampa, rebote } from "../util";

/** Escena 1 · Cabeza llena: la mamá con las manos ocupadas, el teléfono vibra, suspira y la pantalla se enciende. */
export const E1: React.FC = () => {
  const t = useCurrentFrame() / FPS + T.escenas.e1[0];
  const d = k1 as any;
  const pose = t < 1.15 ? "a" : t < 1.8 ? "b" : "c";
  const golpe = rebote(t, pose === "b" ? 1.15 : pose === "c" ? 1.8 : -9, 22, 9);
  const apertura = habla("mama1", t, 0.55);
  const suspira = t > 1.8 && t < 2.3;
  const caja = cajaPantalla(d.pantalla);
  // cámara: acercamiento lento y, al final, zambullida en la pantalla
  const lento = rampa(t, 0, 5.0, (x) => x);
  const zoom = rampa(t, 4.95, 5.6, Easing.in(Easing.poly(4)));
  const s0 = 1 + 0.1 * lento;
  const s1 = 1920 / caja.h;
  const s = lerp(s0, s1, zoom);
  const tx = lerp(620 * (1 - s0), 540 - caja.cx * s1, zoom);
  const ty = lerp(1080 * (1 - s0), 960 - caja.cy * s1, zoom);
  // el teléfono vibra dos veces
  const vibra = (t > 0.5 && t < 0.82) || (t > 0.98 && t < 1.3) ? 1 : 0;
  const tiembla = vibra * Math.sin(t * 190) * 2.6;
  const aviso = rampa(t, 0.45, 0.55) * (1 - rampa(t, 1.75, 2.3));
  const casa = rampa(t, 4.3, 4.85);
  return (
    <AbsoluteFill style={{ background: "#F3ECE2" }}>
      <div style={{ position: "absolute", inset: 0, transformOrigin: "0 0", transform: `translate(${tx}px, ${ty}px) scale(${s})` }}>
        <Capa nombre="k1_fondo" style={{ filter: zoom > 0.02 ? `blur(${zoom * 5}px)` : undefined }} />
        <Mama toma="k1" pose={pose} ancla={d[`mama_${pose}`]} apertura={apertura} forma={suspira ? "o" : "neutra"} golpe={golpe}
          respira={0.004 * Math.sin(t * 2.6)} />
        <div style={{ position: "absolute", inset: 0, transformOrigin: `${caja.cx}px ${caja.y1}px`, transform: `translateX(${tiembla}px) rotate(${tiembla * 0.14}deg)` }}>
          <Capa nombre="k1_primer_plano" />
          <Pantalla esquinas={d.pantalla}>
            {/* avisos que se amontonan */}
            <div style={{ position: "absolute", inset: 0, opacity: aviso, background: "linear-gradient(180deg, #3A4658 0%, #232B38 100%)" }}>
              {[0, 1, 2, 3].map((i) => {
                const p = rampa(t, 0.5 + i * 0.16, 0.72 + i * 0.16, Easing.out(Easing.back(1.6)));
                return <div key={i} style={{ position: "absolute", left: 90, top: 420 + i * 250, width: 900, height: 200, borderRadius: 56,
                  background: "rgba(255,255,255,0.9)", opacity: p, transform: `translateY(${(1 - p) * 120}px)` }}>
                  <div style={{ position: "absolute", left: 50, top: 50, width: 100, height: 100, borderRadius: 30, background: ["#F29C9C", "#8FB7D9", "#F1D88A", "#A9D3B5"][i] }} />
                  <div style={{ position: "absolute", left: 190, top: 58, width: 520 - i * 60, height: 30, borderRadius: 15, background: "#8791A0" }} />
                  <div style={{ position: "absolute", left: 190, top: 116, width: 360, height: 26, borderRadius: 13, background: "#C2C9D2" }} />
                </div>;
              })}
            </div>
            {/* al final se enciende con la casita */}
            <div style={{ position: "absolute", inset: 0, opacity: casa }}>
              <CasaQuieta tipo="h1" t={t} puertaCerrada />
            </div>
          </Pantalla>
        </div>
        {/* resplandor cálido del teléfono */}
        <div style={{ position: "absolute", left: caja.cx - 620, top: caja.cy - 620, width: 1240, height: 1240, borderRadius: "50%", mixBlendMode: "screen",
          background: "radial-gradient(closest-side, rgba(255,176,110,0.75), rgba(255,176,110,0))", opacity: casa * (0.55 + 0.1 * Math.sin(t * 6)) * (1 - zoom) }} />
      </div>
    </AbsoluteFill>
  );
};
