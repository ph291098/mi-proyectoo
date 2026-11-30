import React from "react";
import { homografia } from "./util";

/** Dibuja contenido de 1080×1920 dentro de la pantalla de un teléfono del decorado (cuatro esquinas en píxeles). */
export const Pantalla: React.FC<{ esquinas: number[][]; children: React.ReactNode; brillo?: number; fondo?: string }> = ({ esquinas, children, brillo = 1, fondo = "#0E1014" }) => (
  <div style={{ position: "absolute", left: 0, top: 0, width: 1080, height: 1920, transformOrigin: "0 0", transform: homografia(1080, 1920, esquinas),
    overflow: "hidden", background: fondo, borderRadius: 70 }}>
    <div style={{ position: "absolute", inset: 0, opacity: brillo }}>{children}</div>
    {/* reflejo del cristal */}
    <div style={{ position: "absolute", inset: 0, background: "linear-gradient(125deg, rgba(255,255,255,0.16) 0%, rgba(255,255,255,0) 32%)" }} />
  </div>
);

/** Centro, ancho y alto aproximados de la pantalla. */
export const cajaPantalla = (q: number[][]) => {
  const xs = q.map((p) => p[0]), ys = q.map((p) => p[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  return { x0, x1, y0, y1, cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0 };
};
