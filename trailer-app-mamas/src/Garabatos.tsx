import React from "react";

/** Iconos dibujados a lápiz (sin texto): la lista de la compra, el paso de la receta, la nota del cole.
 * Cada uno cabe en una caja de 100×100 y se dibuja de 0 a 1 con `p`. */
const TRAZO = "#4A3B36";
const estilo = (p: number, grosor = 5, color = TRAZO): React.SVGProps<SVGPathElement> => ({
  fill: "none", stroke: color, strokeWidth: grosor, strokeLinecap: "round", strokeLinejoin: "round", pathLength: 1,
  strokeDasharray: 1, strokeDashoffset: 1 - Math.max(0, Math.min(1, p)),
});
const parte = (p: number, i: number, n: number) => Math.max(0, Math.min(1, p * n - i));

export const ICONOS: Record<string, { trazos: string[]; relleno?: string; color?: string }> = {
  huevo: { trazos: ["M50 12 C28 12 16 48 16 64 C16 82 32 92 50 92 C68 92 84 82 84 64 C84 48 72 12 50 12 Z", "M38 40 Q34 52 36 62"], relleno: "#FFF6E3" },
  tortilla: { trazos: ["M14 60 C14 40 86 40 86 60 C86 80 14 80 14 60 Z", "M14 50 C14 30 86 30 86 50", "M14 40 C14 20 86 20 86 40", "M40 62 l6 4 M58 58 l5 5"], relleno: "#F4DDAE" },
  manzana: { trazos: ["M50 30 C30 16 10 34 14 58 C18 82 36 94 50 86 C64 94 82 82 86 58 C90 34 70 16 50 30 Z", "M50 30 Q50 16 58 8", "M58 14 Q72 6 78 16 Q66 22 58 14 Z"], relleno: "#F2A593" },
  cilantro: { trazos: ["M50 94 Q48 60 50 40", "M50 40 C34 44 22 32 30 20 C38 10 50 22 50 40 Z", "M50 40 C66 44 78 32 70 20 C62 10 50 22 50 40 Z", "M49 66 C36 68 26 60 30 50 C40 46 48 56 49 66 Z", "M51 66 C64 68 74 60 70 50 C60 46 52 56 51 66 Z"], relleno: "#BFDDB0" },
  leche: { trazos: ["M28 34 L28 92 L72 92 L72 34 Z", "M28 34 L40 14 L60 14 L72 34", "M40 14 L40 6 L60 6 L60 14"], relleno: "#FFFFFF" },
  almendra: { trazos: ["M50 10 C74 26 80 62 50 92 C20 62 26 26 50 10 Z", "M50 28 L50 74"], relleno: "#E3C29A" },
  avena: { trazos: ["M50 96 L50 20", "M50 30 C40 26 36 14 44 8 C52 14 54 24 50 30 Z", "M50 46 C38 44 30 34 36 26 C46 28 50 38 50 46 Z", "M50 46 C62 44 70 34 64 26 C54 28 50 38 50 46 Z", "M50 64 C38 62 30 52 36 44 C46 46 50 56 50 64 Z", "M50 64 C62 62 70 52 64 44 C54 46 50 56 50 64 Z"], relleno: "#F1DFA2" },
  pulgar: { trazos: ["M30 46 L30 88 L14 88 L14 46 Z", "M30 50 C40 44 44 30 44 16 C44 8 58 8 58 20 L56 40 L80 40 C90 40 90 54 82 54 C90 56 88 68 80 68 C86 70 84 82 76 82 L50 84 C40 84 36 82 30 80"], relleno: "#FFE7B8" },
  olla: { trazos: ["M18 46 L22 86 Q50 96 78 86 L82 46 Z", "M12 46 L88 46", "M6 54 L18 54 M82 54 L94 54", "M36 30 q-8 -8 0 -16 M52 32 q-8 -8 0 -18 M68 30 q-8 -8 0 -16"], relleno: "#E6EAEE" },
  esfera: { trazos: ["M50 8 A42 42 0 1 1 49.9 8 Z", "M50 50 L50 20", "M50 50 L72 62"], relleno: "#FFFFFF" },
  cole: { trazos: ["M14 92 L14 46 L50 22 L86 46 L86 92 Z", "M42 92 L42 68 L58 68 L58 92", "M50 22 L50 6 L66 10 L50 14", "M24 56 L36 56 L36 68 L24 68 Z M64 56 L76 56 L76 68 L64 68 Z"], relleno: "#FBE3C6" },
  hoja: { trazos: ["M22 8 L78 8 L78 92 L22 92 Z", "M32 28 L68 28 M32 44 L68 44 M32 60 L56 60"], relleno: "#FFFFFF" },
  visto: { trazos: ["M14 54 L40 80 L88 22"], color: "#3FA88C" },
  estrella: { trazos: ["M50 6 L62 38 L96 40 L70 60 L80 94 L50 74 L20 94 L30 60 L4 40 L38 38 Z"], relleno: "#FFD766", color: "#D9A62E" },
};

export const Garabato: React.FC<{ icono: keyof typeof ICONOS | string; p?: number; x?: number; y?: number; tam?: number; grosor?: number; giro?: number; opacidad?: number }> = ({
  icono, p = 1, x = 0, y = 0, tam = 100, grosor = 5, giro = 0, opacidad = 1,
}) => {
  const ic = ICONOS[icono];
  const n = ic.trazos.length;
  return (
    <svg viewBox="0 0 100 100" width={tam} height={tam} style={{ position: "absolute", left: x, top: y, overflow: "visible", transform: `rotate(${giro}deg)`, opacity: opacidad }}>
      {ic.relleno ? <path d={ic.trazos[0]} fill={ic.relleno} opacity={Math.max(0, Math.min(1, p * 2.2 - 0.9))} /> : null}
      {ic.trazos.map((d, i) => <path key={i} d={d} {...estilo(parte(p, i, n), grosor, ic.color ?? TRAZO)} />)}
    </svg>
  );
};

/** Raya ondulada, como una palabra garabateada. */
export const Raya: React.FC<{ x: number; y: number; ancho: number; p?: number; grosor?: number }> = ({ x, y, ancho, p = 1, grosor = 5 }) => {
  const n = Math.max(2, Math.round(ancho / 22));
  let d = "M0 0";
  for (let i = 0; i < n; i++) d += ` q ${ancho / n / 2} ${i % 2 === 0 ? -9 : 9} ${ancho / n} 0`;
  return (
    <svg width={ancho} height={20} style={{ position: "absolute", left: x, top: y, overflow: "visible" }}>
      <path d={d} {...estilo(p, grosor)} />
    </svg>
  );
};

/** Lápiz con la punta en el origen, apuntando hacia abajo a la izquierda. */
export const Lapiz: React.FC<{ largo?: number; giro?: number }> = ({ largo = 230, giro = 0 }) => (
  <svg width={largo} height={40} style={{ position: "absolute", left: 0, top: -20, overflow: "visible", transformOrigin: "0px 20px", transform: `rotate(${giro}deg)` }}>
    <path d={`M0 20 L34 6 L34 34 Z`} fill="#F1D3A8" />
    <path d={`M0 20 L11 15.5 L11 24.5 Z`} fill="#4A3B36" />
    <rect x={34} y={6} width={largo - 70} height={28} fill="#FFC94D" />
    <rect x={34} y={15} width={largo - 70} height={7} fill="#FFDB7E" />
    <rect x={largo - 36} y={6} width={12} height={28} fill="#C9CED2" />
    <rect x={largo - 24} y={6} width={24} height={28} rx={7} fill="#F29C9C" />
  </svg>
);

export const Goma: React.FC<{ giro?: number }> = ({ giro = 0 }) => (
  <svg width={110} height={60} style={{ position: "absolute", left: -20, top: -30, overflow: "visible", transformOrigin: "20px 30px", transform: `rotate(${giro}deg)` }}>
    <rect x={0} y={4} width={110} height={52} rx={12} fill="#F6A8A8" />
    <rect x={44} y={4} width={66} height={52} rx={10} fill="#8FB7D9" />
    <rect x={0} y={4} width={110} height={16} rx={10} fill="rgba(255,255,255,0.25)" />
  </svg>
);

/** Papel con sombra suave. */
export const Papel: React.FC<{ ancho: number; alto: number; children?: React.ReactNode; color?: string; radio?: number; style?: React.CSSProperties }> = ({
  ancho, alto, children, color = "#FFFBF2", radio = 14, style,
}) => (
  <div style={{ position: "absolute", width: ancho, height: alto, borderRadius: radio, background: `linear-gradient(160deg, ${color} 0%, #F4EBDA 100%)`,
    boxShadow: "0 10px 24px rgba(90,60,40,0.22), inset 0 0 0 2px rgba(120,90,60,0.10)", ...style }}>
    {children}
  </div>
);

export const Destello: React.FC<{ x: number; y: number; tam: number; p: number; color?: string }> = ({ x, y, tam, p, color = "#FFE08A" }) => {
  if (p <= 0 || p >= 1) return null;
  const e = Math.sin(p * Math.PI);
  return (
    <svg width={tam} height={tam} viewBox="-50 -50 100 100" style={{ position: "absolute", left: x - tam / 2, top: y - tam / 2, transform: `scale(${e}) rotate(${p * 90}deg)`, opacity: e }}>
      <path d="M0 -48 Q6 -6 48 0 Q6 6 0 48 Q-6 6 -48 0 Q-6 -6 0 -48 Z" fill={color} />
    </svg>
  );
};
