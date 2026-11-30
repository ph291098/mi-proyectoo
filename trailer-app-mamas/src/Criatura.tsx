import React from "react";
import { Img, staticFile } from "remotion";
import rig from "./datos/rig.json";

/** La criatura como marioneta: las capas salen de la imagen de referencia (scripts/prepara_criatura.py),
 * así que su diseño y sus colores son exactamente los del original en todos los planos. */
export type PropsCriatura = {
  x: number; // píxel donde apoya los pies
  y: number;
  alto: number; // altura en pantalla, de los pies a la punta del rizo
  saludo?: number; // giro del brazo levantado (grados; + hacia fuera)
  rizo?: number; // giro del rizo
  boca?: number; // 0 cerrada (sonrisa) … 1 abierta
  ojos?: number; // 0 abiertos … 1 cerrados (parpadeo)
  felices?: boolean; // ojos sonrientes ∩
  cejas?: number; // píxeles hacia arriba
  sx?: number;
  sy?: number;
  giro?: number; // inclinación de todo el cuerpo alrededor de los pies
  brillo?: number;
  sombra?: boolean;
  enMano?: React.ReactNode; // algo sujeto en la mano levantada (se mueve con el brazo)
  enCabeza?: React.ReactNode;
  detrasDeMano?: React.ReactNode; // sujeto por la mano pero dibujado detrás de ella
};

export const ALTO_RIG = rig.pies[1] - 30;
const src = (n: string) => staticFile(`criatura/${n}.png`);
const lleno: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: rig.ancho, height: rig.alto };

export const Criatura: React.FC<PropsCriatura> = ({
  x, y, alto, saludo = 0, rizo = 0, boca = 0, ojos = 0, felices = false, cejas = 0, sx = 1, sy = 1, giro = 0, brillo = 1,
  sombra = false, enMano, enCabeza, detrasDeMano,
}) => {
  const k = alto / ALTO_RIG;
  const ojoArriba = rig.ojos[0][1] - 37;
  const brazo: React.CSSProperties = { ...lleno, transformOrigin: `${rig.hombro[0]}px ${rig.hombro[1]}px`, transform: `rotate(${saludo}deg)` };
  return (
    <div style={{ position: "absolute", left: x - rig.pies[0] * k, top: y - rig.pies[1] * k, width: rig.ancho * k, height: rig.alto * k }}>
      {sombra ? (
        <div style={{ position: "absolute", left: rig.pies[0] * k - alto * 0.3, top: rig.pies[1] * k - alto * 0.045, width: alto * 0.6, height: alto * 0.075,
          borderRadius: "50%", background: "radial-gradient(closest-side, rgba(92,58,40,0.42), rgba(92,58,40,0))" }} />
      ) : null}
      <div style={{ position: "absolute", inset: 0, transformOrigin: `${rig.pies[0] * k}px ${rig.pies[1] * k}px`,
        transform: `rotate(${giro}deg) scale(${sx}, ${sy})`, filter: brillo === 1 ? undefined : `brightness(${brillo})` }}>
        <div style={{ ...lleno, transform: `scale(${k})`, transformOrigin: "0 0" }}>
          <Img src={src("rizo")} style={{ ...lleno, transformOrigin: `${rig.rizo[0]}px ${rig.rizo[1]}px`, transform: `rotate(${rizo}deg)` }} />
          {detrasDeMano ? <div style={brazo}><div style={{ position: "absolute", left: rig.mano[0], top: rig.mano[1] }}>{detrasDeMano}</div></div> : null}
          <Img src={src("cuerpo")} style={lleno} />
          <Img src={src("ceja_0")} style={{ ...lleno, transform: `translateY(${-cejas}px)` }} />
          <Img src={src("ceja_1")} style={{ ...lleno, transform: `translateY(${-cejas}px)` }} />
          {boca > 0.05 ? (
            <Img src={src("boca")} style={{ ...lleno, transformOrigin: `${rig.boca[0]}px ${rig.boca[1]}px`,
              transform: `scale(${0.86 + boca * 0.16}, ${0.25 + boca * 0.95})`, opacity: Math.min(1, boca * 6) }} />
          ) : null}
          {felices ? <Img src={src("parpados_feliz")} style={lleno} /> : ojos > 0.02 ? (
            <Img src={src("parpados")} style={{ ...lleno, clipPath: `inset(0px 0px ${rig.alto - (ojoArriba + ojos * 76)}px 0px)` }} />
          ) : null}
          {enCabeza ? <div style={{ position: "absolute", left: rig.cabeza[0], top: rig.cabeza[1] }}>{enCabeza}</div> : null}
          <div style={brazo}>
            <Img src={src("brazo")} style={lleno} />
            {enMano ? <div style={{ position: "absolute", left: rig.mano[0], top: rig.mano[1] }}>{enMano}</div> : null}
          </div>
        </div>
      </div>
    </div>
  );
};

/** Parpadeo automático: devuelve 0..1 para los instantes dados (segundos). */
export const parpadeo = (t: number, instantes: number[]) => {
  for (const t0 of instantes) {
    const d = t - t0;
    if (d >= 0 && d < 0.2) return d < 0.06 ? d / 0.06 : d < 0.12 ? 1 : 1 - (d - 0.12) / 0.08;
  }
  return 0;
};
