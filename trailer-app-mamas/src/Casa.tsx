import React from "react";
import { Criatura, parpadeo } from "./Criatura";
import { Capa } from "./Mama";
import { colocar, h1, h1m, h2, h3 } from "./datos/capas";

/** La criatura en su casa, tranquila: es lo que se ve en la pantalla del teléfono en los planos de la mamá. */
export const CasaQuieta: React.FC<{ tipo: "h1" | "h1m" | "h2" | "h3"; t: number; saluda?: boolean; puertaCerrada?: boolean; conCriatura?: boolean }> = ({
  tipo, t, saluda = false, puertaCerrada = false, conCriatura = true,
}) => {
  const respira = 1 + 0.008 * Math.sin(t * 2.4);
  const rizo = 2.5 * Math.sin(t * 1.9);
  const saludo = saluda ? 11 * Math.sin(t * 15) : 1.5 * Math.sin(t * 2.1);
  const ojos = parpadeo(t % 2.6, [1.1]);
  if (tipo === "h1" || tipo === "h1m") {
    const d = tipo === "h1" ? h1 : h1m;
    const c = colocar(d.fuera.pie, d.fuera.alto1);
    return (
      <div style={{ position: "absolute", inset: 0 }}>
        <Capa nombre={`${tipo}_fondo`} />
        <Capa nombre={tipo === "h1" ? `h1_puerta_${puertaCerrada ? 0 : 5}` : "h1m_puerta_0"} />
        {conCriatura && !puertaCerrada ? <Criatura {...c} sy={respira} rizo={rizo} saludo={saludo} ojos={ojos} sombra /> : null}
      </div>
    );
  }
  const d = tipo === "h2" ? h2 : h3;
  const c = colocar(d.pie, d.alto1);
  return (
    <div style={{ position: "absolute", inset: 0 }}>
      <Capa nombre={`${tipo}_fondo`} />
      {conCriatura ? <Criatura {...c} sy={respira} rizo={rizo} saludo={saludo} ojos={ojos} /> : null}
      <Capa nombre={`${tipo}_primer_plano`} />
    </div>
  );
};
