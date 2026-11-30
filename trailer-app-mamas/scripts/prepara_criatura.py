"""Convierte la imagen de referencia de la criatura en una marioneta por capas para Remotion:
cuerpo (con boca cerrada y cejas borradas), brazo que saluda, rizo, boca abierta, párpados y cejas.
Uso: python3 scripts/prepara_criatura.py ref/criatura.jpg work/criatura_birefnet-general-lite.png public/criatura"""
import sys, json, os
import numpy as np
import cv2

ref, matte, sal = sys.argv[1:4]
os.makedirs(sal, exist_ok=True)
ESC = 0.75
X0, Y0, X1, Y1 = 200, 75, 1740, 2260          # lienzo común de todas las capas (en px del original)
img = cv2.imread(ref).astype(np.float32)        # BGR
alfa = cv2.imread(matte, cv2.IMREAD_UNCHANGED)[..., 3].astype(np.float32) / 255
alfa = cv2.erode(alfa, np.ones((3, 3), np.uint8))
H, W = alfa.shape
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)


def suave(mask, r):
    return cv2.GaussianBlur(mask.astype(np.float32), (0, 0), r)


def elipse(cx, cy, rx, ry, pluma=6):
    m = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1).astype(np.float32)
    return suave(m, pluma) if pluma else m


def rellena_pelo(base, mask, fuente):
    """Tapa `mask` con pelo: color de fondo por inpainting y textura de pelo copiada de `fuente` (x0,y0,x1,y1)."""
    m8 = (mask > 0.02).astype(np.uint8) * 255
    m8 = cv2.dilate(m8, np.ones((5, 5), np.uint8))
    bajo = cv2.inpaint(np.clip(cv2.GaussianBlur(base, (0, 0), 6), 0, 255).astype(np.uint8), m8, 9, cv2.INPAINT_TELEA).astype(np.float32)
    bajo = cv2.GaussianBlur(bajo, (0, 0), 5)
    fx0, fy0, fx1, fy1 = fuente
    f = base[fy0:fy1, fx0:fx1]
    alta = f - cv2.GaussianBlur(f, (0, 0), 7)
    ys, xs = np.where(m8 > 0)
    by0, by1, bx0, bx1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    # mosaico en espejo para que no se note el borde
    fila = np.concatenate([alta, alta[:, ::-1]], axis=1)
    bloque = np.concatenate([fila, fila[::-1]], axis=0)
    rep = np.tile(bloque, ((by1 - by0) // bloque.shape[0] + 1, (bx1 - bx0) // bloque.shape[1] + 1, 1))[:by1 - by0, :bx1 - bx0]
    res = base.copy()
    zona = bajo[by0:by1, bx0:bx1] + rep
    mm = mask[by0:by1, bx0:bx1, None]
    res[by0:by1, bx0:bx1] = res[by0:by1, bx0:bx1] * (1 - mm) + zona * mm
    return res


def curva(lienzo, p0, pc, p1, color, grosor, n=40):
    pts = []
    for i in range(n + 1):
        t = i / n
        pts.append(((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * pc[0] + t * t * p1[0],
                    (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * pc[1] + t * t * p1[1]))
    cv2.polylines(lienzo, [np.array(pts, np.int32)], False, color, grosor, cv2.LINE_AA)


def guarda(nombre, rgb, a):
    rgb = np.where(a[..., None] > 0.004, rgb, 0)   # sin color bajo lo transparente: el PNG pesa mucho menos
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8)[Y0:Y1, X0:X1]
    out = cv2.resize(out, None, fx=ESC, fy=ESC, interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(sal, nombre + ".png"), out)


P = lambda x, y: [round((x - X0) * ESC, 1), round((y - Y0) * ESC, 1)]
FUR = (880, 770, 1000, 870)   # pelo limpio entre los ojos, de donde se copia la textura

# ── cara base: boca cerrada y cejas borradas ──
m_boca = elipse(939, 928, 118, 44, 9)
base = rellena_pelo(img, m_boca, (860, 965, 1020, 1030))
cejas = [(700, 635, 880, 762), (992, 635, 1178, 762)]
m_cejas = []
for (a, b, c, d) in cejas:
    m = np.zeros((H, W), np.float32)
    m[b + 6:d - 6, a + 6:c - 6] = 1
    m = suave(m, 9)
    m_cejas.append(m)
    base = rellena_pelo(base, m, FUR)
sonrisa = np.zeros((H, W, 3), np.float32)
ms = np.zeros((H, W), np.uint8)
curva(ms, (858, 908), (940, 962), (1024, 905), 255, 7)
ms = suave(ms / 255.0, 1.6)
base_sonrisa = base * (1 - ms[..., None] * 0.9) + np.array([14, 22, 58], np.float32) * ms[..., None] * 0.9

# ── capas ──
# brazo que saluda: a la derecha de la línea A–B, con solape hacia el cuerpo
A, B = np.array([1290.0, 880.0]), np.array([1410.0, 1215.0])
d = (B - A) / np.linalg.norm(B - A)
nrm = np.array([d[1], -d[0]])                       # apunta hacia la derecha y arriba (lado del brazo)
dist = (xx - A[0]) * nrm[0] + (yy - A[1]) * nrm[1]  # >0 del lado del brazo
solape = 46 * np.clip((1205 - yy) / 110, 0, 1)        # el brazo se mete ~45 px en el cuerpo (menos hacia la axila)
lado = np.clip((dist + solape) / 40, 0, 1)
zona_brazo = ((yy < 1222) & (xx > 1240) & ((yy >= 905) | (xx > 1316))).astype(np.float32)
a_brazo = alfa * lado * zona_brazo
a_cuerpo_sin_brazo = alfa * (1 - np.clip((dist - 34) / 26, 0, 1) * zona_brazo)   # deja un muñón que tapa la junta
# rizo: todo lo de arriba, menos las orejas
zona_rizo = ((yy < 492) | ((yy < 600) & (xx > 792) & (xx < 1052))).astype(np.float32)
corte = np.clip((560 - yy) / 36, 0, 1)                # se funde con la cabeza entre y=524 y y=560
a_rizo = alfa * zona_rizo * corte
a_cuerpo = a_cuerpo_sin_brazo * (1 - zona_rizo * np.clip((540 - yy) / 14, 0, 1))

guarda("cuerpo", base_sonrisa, a_cuerpo)
guarda("brazo", img, a_brazo)
guarda("rizo", img, a_rizo)
guarda("boca", img, elipse(939, 928, 112, 41, 7) * alfa)
for k, m in enumerate(m_cejas):
    guarda(f"ceja_{k}", img, m * alfa)

# párpados: pelo sobre cada ojo y una línea de pestaña (∪ cerrado, ∩ feliz)
ojos = [(800, 821), (1073, 820)]
for nombre, feliz in (("parpados", False), ("parpados_feliz", True)):
    lid = img.copy()
    m_tot = np.zeros((H, W), np.float32)
    for (cx, cy) in ojos:
        m = elipse(cx, cy, 50, 47, 5)
        lid = rellena_pelo(lid, m, FUR)
        m_tot = np.maximum(m_tot, m)
    linea = np.zeros((H, W), np.uint8)
    for (cx, cy) in ojos:
        if feliz:
            curva(linea, (cx - 40, cy + 12), (cx, cy - 34), (cx + 40, cy + 12), 255, 8)
        else:
            curva(linea, (cx - 40, cy + 2), (cx, cy + 34), (cx + 40, cy + 2), 255, 8)
    ml = suave(linea / 255.0, 1.5)[..., None]
    lid = lid * (1 - ml * 0.92) + np.array([12, 18, 44], np.float32) * ml * 0.92
    guarda(nombre, lid, m_tot * alfa)

# vista previa y datos de la marioneta
rig = dict(escala=ESC, ancho=round((X1 - X0) * ESC), alto=round((Y1 - Y0) * ESC),
           pies=P(900, 2215), hombro=P(1345, 1050), rizo=P(925, 548), boca=P(939, 906), boca_centro=P(939, 928),
           ojos=[P(*o) for o in ojos], cejas=[P((a + c) / 2, (b + d2) / 2) for (a, b, c, d2) in cejas],
           mano=P(1500, 600), mano_baja=P(445, 1730), bolsillo=P(905, 1560), cabeza=P(935, 800), centro=P(905, 1300))
json.dump(rig, open(os.path.join(sal, "rig.json"), "w"), indent=1)
print(rig)
