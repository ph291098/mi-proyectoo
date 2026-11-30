// Puntos de anclaje (en píxeles de 1080×1920) que escribe scripts/escenas.py junto a cada capa.
import k1 from "../../public/capas/k1.json";
import k2 from "../../public/capas/k2.json";
import k3 from "../../public/capas/k3.json";
import k4 from "../../public/capas/k4.json";
import k5 from "../../public/capas/k5.json";
import h1 from "../../public/capas/h1.json";
import h1m from "../../public/capas/h1m.json";
import h2 from "../../public/capas/h2.json";
import h3 from "../../public/capas/h3.json";

export { k1, k2, k3, k4, k5, h1, h1m, h2, h3 };

/** Dónde y a qué tamaño va la criatura en un decorado: `pie` es el punto del suelo y `alto1` un metro por encima. */
export const colocar = (pie: number[], alto1: number[], altura = 1.95) => ({ x: pie[0], y: pie[1], alto: (pie[1] - alto1[1]) * altura });
