import React from "react";
import { Img, staticFile } from "remotion";
import { capa } from "./util";

type Ancla = { boca: number[]; boca_der: number[]; cabeza: number[]; cuello: number[] };

/** Boca de la mamá, dibujada en 2D sobre la cara del muñeco (la posición sale de Blender). */
export const BocaMama: React.FC<{ ancla: Ancla; apertura?: number; forma?: "sonrisa" | "neutra" | "o" | "grande" }> = ({ ancla, apertura = 0, forma = "sonrisa" }) => {
  const dx = ancla.boca_der[0] - ancla.boca[0], dy = ancla.boca_der[1] - ancla.boca[1];
  const u = Math.hypot(dx, dy); // 0,03 unidades de escena en píxeles
  const ang = (Math.atan2(dy, dx) * 180) / Math.PI;
  const w = u * 1.05; // media anchura
  const color = "#5A261C";
  let dibujo: React.ReactNode;
  if (apertura > 0.08) {
    const prof = w * (0.35 + apertura * 0.95);
    dibujo = (
      <>
        <path d={`M ${-w} 0 Q 0 ${-w * 0.12} ${w} 0 Q ${w * 0.9} ${prof} 0 ${prof} Q ${-w * 0.9} ${prof} ${-w} 0 Z`} fill={color} />
        {apertura > 0.35 ? <ellipse cx={0} cy={prof * 0.78} rx={w * 0.45} ry={prof * 0.2} fill="#D8776B" /> : null}
      </>
    );
  } else if (forma === "o") {
    dibujo = <ellipse cx={0} cy={w * 0.25} rx={w * 0.42} ry={w * 0.5} fill={color} />;
  } else if (forma === "grande") {
    dibujo = <path d={`M ${-w * 1.15} ${-w * 0.1} Q 0 ${w * 1.25} ${w * 1.15} ${-w * 0.1} Q 0 ${w * 0.2} ${-w * 1.15} ${-w * 0.1} Z`} fill={color} />;
  } else {
    const curva = forma === "sonrisa" ? w * 0.75 : w * 0.12;
    dibujo = <path d={`M ${-w} 0 Q 0 ${curva} ${w} 0`} fill="none" stroke={color} strokeWidth={u * 0.3} strokeLinecap="round" />;
  }
  return (
    <svg style={{ position: "absolute", left: ancla.boca[0], top: ancla.boca[1], overflow: "visible", transform: `rotate(${ang}deg)`, filter: "blur(0.4px)" }} width={1} height={1}>
      {dibujo}
    </svg>
  );
};

/** Capa de la mamá en una pose, con su boca, y un pequeño aplastamiento al cambiar de pose. */
export const Mama: React.FC<{ toma: string; pose: string; ancla: Ancla; apertura?: number; forma?: "sonrisa" | "neutra" | "o" | "grande"; golpe?: number; respira?: number }> = ({
  toma, pose, ancla, apertura, forma, golpe = 0, respira = 0,
}) => (
  <div style={{ position: "absolute", inset: 0, transformOrigin: `${ancla.cuello[0]}px 1750px`, transform: `scale(${1 - golpe * 0.012}, ${1 + golpe * 0.028 + respira})` }}>
    <Img src={staticFile(capa(`${toma}_mama_${pose}`))} style={{ position: "absolute", inset: 0, width: 1080, height: 1920 }} />
    <BocaMama ancla={ancla} apertura={apertura} forma={forma} />
  </div>
);

export const Capa: React.FC<{ nombre: string; style?: React.CSSProperties }> = ({ nombre, style }) => (
  <Img src={staticFile(capa(nombre))} style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, ...style }} />
);
