import { Easing, interpolate } from "remotion";
import tiempos from "./datos/tiempos.json";
import voz from "./datos/voz.json";

export const FPS = tiempos.fps;
export const T = tiempos;
export const DUR_FRAMES = Math.round(tiempos.dur * FPS);

export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;
export const clamp = (v: number, a = 0, b = 1) => Math.max(a, Math.min(b, v));

/** 0→1 entre a y b (segundos), con suavizado. */
export const rampa = (t: number, a: number, b: number, ease: (n: number) => number = Easing.inOut(Easing.cubic)) =>
  interpolate(t, [a, b], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: ease });

export const sale = Easing.out(Easing.cubic);
export const entra = Easing.in(Easing.cubic);

/** Rebote amortiguado que arranca en t0 y vale 0 antes: para aplastar y estirar al aterrizar. */
export const rebote = (t: number, t0: number, freq = 16, caida = 7) =>
  t < t0 ? 0 : Math.exp(-caida * (t - t0)) * Math.cos(freq * (t - t0));

/** Pop: 0 antes de t0, sube a 1 pasándose un poco. */
export const pop = (t: number, t0: number, dur = 0.35) => {
  if (t < t0) return 0;
  const x = clamp((t - t0) / dur);
  return 1 - Math.exp(-6 * x) * Math.cos(9 * x) * (1 - x * 0.2);
};

type Linea = keyof typeof voz;
/** Apertura de boca (0..1) de una línea de voz en el instante absoluto t, a partir de su volumen. */
export const habla = (linea: Linea, t: number, desde = 0) => {
  const v = voz[linea];
  const local = t - (T.voz as Record<string, number>)[linea];
  if (local < desde || local > v.dur) return 0;
  const i = local * 30;
  const a = v.env[Math.floor(i)] ?? 0;
  const b = v.env[Math.floor(i) + 1] ?? a;
  const e = lerp(a, b, i - Math.floor(i));
  return clamp(Math.pow(e, 0.6) * 1.15);
};
export const hablando = (linea: Linea, t: number) => {
  const local = t - (T.voz as Record<string, number>)[linea];
  return local >= 0 && local <= voz[linea].dur;
};

/** matrix3d que lleva un rectángulo w×h (origen arriba-izquierda) a un cuadrilátero [ai, ad, bd, bi]. */
export const homografia = (w: number, h: number, q: number[][]) => {
  const [[x0, y0], [x1, y1], [x2, y2], [x3, y3]] = q;
  const dx1 = x1 - x2, dx2 = x3 - x2, sx = x0 - x1 + x2 - x3;
  const dy1 = y1 - y2, dy2 = y3 - y2, sy = y0 - y1 + y2 - y3;
  const den = dx1 * dy2 - dx2 * dy1;
  const g = (sx * dy2 - dx2 * sy) / den;
  const hh = (dx1 * sy - sx * dy1) / den;
  const a = x1 - x0 + g * x1, b = x3 - x0 + hh * x3, c = x0;
  const d = y1 - y0 + g * y1, e = y3 - y0 + hh * y3, f = y0;
  return `matrix3d(${a / w},${d / w},0,${g / w}, ${b / h},${e / h},0,${hh / h}, 0,0,1,0, ${c},${f},0,1)`;
};

export const capa = (nombre: string) => `capas/${nombre}.png`;
