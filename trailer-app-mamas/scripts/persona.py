"""Mamá y niño en estilo muñeco 3D (esferas y cápsulas). Cada pose se construye directamente:
las articulaciones se dan en coordenadas de la persona (mira hacia −Y, pies en z=0, +X = derecha de pantalla)."""
import math
from mathutils import Vector
import b3d
from b3d import mat, esfera, capsula, cilindro, caja, arco, vacio, grupo, padre

PIEL = "#B9774F"
PELO = "#2A1A14"

POSE0 = dict(
    cadera=0.80, torso=(0, 0, 0), cabeza=(0, 0, 0), hombros=0.0,
    brazo_i=((-0.27, 0.0, 1.02), (-0.29, -0.06, 0.80)), brazo_d=((0.27, 0.0, 1.02), (0.29, -0.06, 0.80)),
    pierna_i=((-0.10, -0.01, 0.42), (-0.11, 0.0, 0.05)), pierna_d=((0.10, -0.01, 0.42), (0.11, 0.0, 0.05)),
    ojos="abiertos", cejas=0.0,
)


def persona(nombre, base=(0, 0, 0), giro=0, pose=None, nino=False, escala=1.0,
            sueter="#8FAFC8", pantalon="#E3DACB", zapato="#F6F1E8", mochila=False):
    p = dict(POSE0)
    p.update(pose or {})
    m_piel = mat("piel", PIEL, rug=0.55, sss=0.25)
    m_pelo = mat("pelo", PELO, rug=0.45, sheen=0.3)
    m_sueter = mat("sueter_" + nombre, sueter, rug=0.85, sheen=0.5)
    m_pant = mat("pantalon_" + nombre, pantalon, rug=0.8, sheen=0.3)
    m_zap = mat("zapato_" + nombre, zapato, rug=0.5)
    m_ojo = mat("ojo", "#140D0A", rug=0.08, coat=1.0)
    m_brillo = mat("brillo", "#FFFFFF", emit=3.0)
    m_rubor = mat("rubor", "#E58A77", rug=0.7, alpha=0.55)
    m_nariz = mat("nariz", "#AB6A46", rug=0.55, sss=0.25)

    padre(None)
    raiz = vacio(nombre + "_raiz", base)
    raiz.rotation_euler = (0, 0, math.radians(giro))
    s = escala * (0.62 if nino else 1.0)
    raiz.scale = (s, s, s)

    # ── piernas (hijas de la raíz) ──
    grupo(nombre + "_cuerpo")
    padre(raiz)
    hc = p["cadera"]
    for lado, clave in ((-1, "pierna_i"), (1, "pierna_d")):
        rod, pie = p[clave]
        cad = (lado * 0.095, 0.0, hc)
        capsula("muslo", cad, rod, 0.092, m_pant, 0.078)
        capsula("pantorrilla", rod, pie, 0.078, m_pant, 0.066)
        esfera("zapato", (pie[0], pie[1] - 0.045, pie[2] - 0.005), 0.075, m_zap, esc=(0.95, 1.5, 0.72))

    # ── torso (pivote en la cadera) ──
    tp = vacio(nombre + "_torso", (0, 0, hc))
    tp.rotation_euler = [math.radians(a) for a in p["torso"]]
    padre(tp)
    T = lambda q: (q[0], q[1], q[2] - hc)
    esfera("torso", T((0, 0, hc + 0.25)), 0.2, m_sueter, esc=(1.0, 0.78, 1.5) if not nino else (0.95, 0.8, 1.35))
    esfera("cadera", T((0, 0, hc + 0.03)), 0.19, m_pant, esc=(1.0, 0.8, 0.62))
    cilindro("cuello", T((0, 0, hc + 0.48)), T((0, 0, hc + 0.6)), 0.06, m_piel)
    hy = p["hombros"]
    for lado, clave in ((-1, "brazo_i"), (1, "brazo_d")):
        codo, mano = p[clave]
        hom = (lado * 0.185, 0.0, hc + 0.46 + hy)
        capsula("brazo", T(hom), T(codo), 0.062, m_sueter, 0.055)
        capsula("antebrazo", T(codo), T(mano), 0.055, m_sueter, 0.048)
        esfera("mano", T(mano), 0.058, m_piel, seg=24)
    if mochila:
        m_moch = mat("mochila", "#8FB7B1", rug=0.8, sheen=0.4)
        caja("mochila", T((0, 0.2, hc + 0.27)), (0.36, 0.2, 0.44), m_moch, bisel=0.08)
        caja("mochila_bolsillo", T((0, 0.29, hc + 0.17)), (0.26, 0.08, 0.2), mat("mochila2", "#7AA7A1", rug=0.8), bisel=0.035)

    # ── cabeza (pivote en la base del cuello) ──
    grupo(nombre + "_cabeza")
    cp = vacio(nombre + "_cabeza", T((0, 0, hc + 0.565 + hy * 0.5)))
    cp.rotation_euler = [math.radians(a) for a in p["cabeza"]]
    ke = 1.22 if nino else 1.0
    cp.scale = (ke, ke, ke)
    padre(cp)
    zc = 0.155  # centro de la cabeza sobre el pivote
    H = lambda q: (q[0], q[1], q[2] + zc)
    esfera("cabeza", H((0, 0, 0)), 0.17, m_piel, esc=(1.0, 0.96, 1.02), seg=64)
    # pelo: casquete desplazado atrás y arriba (deja la cara libre), flequillo ladeado y moño
    esfera("pelo", H((0, 0.024, 0.02)), 0.178, m_pelo, esc=(1.02, 1.0, 1.0), seg=64)
    esfera("flequillo", H((0.035, -0.105, 0.118)), 0.1, m_pelo, esc=(1.5, 0.72, 0.52), rot=(0.25, math.radians(-14), 0), seg=32)
    if nino:
        esfera("mechon", H((-0.02, -0.02, 0.2)), 0.05, m_pelo, esc=(1.2, 1.0, 0.7))
    else:
        esfera("mono", H((0.0, 0.085, 0.215)), 0.082, m_pelo, esc=(1.1, 1.0, 0.9))
        esfera("mono2", H((0.03, 0.06, 0.275)), 0.035, m_pelo)
        for lado in (-1, 1):
            esfera("patilla", H((lado * 0.158, -0.035, -0.04)), 0.035, m_pelo, esc=(0.5, 0.9, 1.9))
    for lado in (-1, 1):
        esfera("oreja", H((lado * 0.168, 0.005, -0.02)), 0.032, m_piel, esc=(0.5, 0.8, 1.0), seg=20)
    # cara
    ojos = p["ojos"]
    for lado in (-1, 1):
        ex = lado * 0.064
        if ojos in ("abiertos", "abajo"):
            dz = -0.012 if ojos == "abajo" else 0.0
            esfera("ojo", H((ex, -0.150, 0.004 + dz)), 0.024, m_ojo, esc=(0.92, 0.6, 1.22), seg=28)
            esfera("brillo", H((ex + 0.008, -0.166, 0.018 + dz)), 0.0065, m_brillo, seg=12)
            if ojos == "abajo":  # párpado
                esfera("parpado", H((ex, -0.149, 0.026)), 0.026, m_piel, esc=(1.0, 0.62, 0.62), seg=24)
        elif ojos == "cerrados":
            arco("ojo_c", H((ex, -0.166, 0.022)), 0.026, 215, 325, 0.0052, m_ojo)
        elif ojos == "felices":
            arco("ojo_f", H((ex, -0.166, -0.022)), 0.026, 35, 145, 0.0055, m_ojo)
        # cejas: `cejas` > 0 sube el extremo interior (preocupada), < 0 lo baja
        c = p["cejas"]
        capsula("ceja", H((lado * 0.034, -0.160, 0.060 + c)), H((lado * 0.094, -0.146, 0.064 - c * 0.3)), 0.0075, m_pelo)
        esfera("rubor", H((lado * 0.098, -0.133, -0.048)), 0.03, m_rubor, esc=(1.0, 0.35, 0.72), seg=20)
    esfera("nariz", H((0, -0.168, -0.022)), 0.017, m_nariz, seg=20)
    anclas = dict(boca=cp, boca_local=H((0, -0.163, -0.074)), boca_der=H((0.03, -0.160, -0.074)),
                  cabeza_centro=H((0, 0, 0)), cuello=(0, 0, 0))
    padre(None)
    grupo("fondo")
    return dict(raiz=raiz, torso=tp, cabeza=cp, anclas=anclas)


def anclas_px(per):
    """Píxeles de la boca (centro y un punto a su derecha, para escala y giro), el centro de la cabeza y el cuello."""
    cp = per["cabeza"]
    a = per["anclas"]
    return dict(boca=b3d.px(b3d.mundo_de(cp, a["boca_local"])), boca_der=b3d.px(b3d.mundo_de(cp, a["boca_der"])),
                cabeza=b3d.px(b3d.mundo_de(cp, a["cabeza_centro"])), cuello=b3d.px(b3d.mundo_de(cp, a["cuello"])))
