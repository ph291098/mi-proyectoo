"""Decorados y capas del tráiler, renderizados con Cycles (CPU) como imágenes fijas.
Uso: python3 scripts/escenas.py -- <toma|todas> [porcentaje=100] [muestras=64] [carpeta=public/capas]

Cada toma escribe sus PNG (fondo y capas con alfa) y un JSON con los puntos de anclaje en píxeles
(pantalla del teléfono, boca de la mamá, hueco de la puerta...) que usa la composición de Remotion."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import b3d
from b3d import (mat, esfera, caja, cilindro, capsula, arco, plano, placa_redonda, pared_con_hueco, vacio, grupo, padre,
                 limpia, mundo, sol, luz_area, luz_punto, camara, ajustes, px, render, guarda_json, desactiva)
from persona import persona, anclas_px

R = math.radians
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TOMA = ARGS[0] if ARGS else "todas"
PCT = int(ARGS[1]) if len(ARGS) > 1 else 100
MUESTRAS = int(ARGS[2]) if len(ARGS) > 2 else 64
SAL = ARGS[3] if len(ARGS) > 3 else "public/capas"

# Paleta: casa pálida y suave, para que la criatura sea siempre lo más colorido.
C = dict(pared="#F5EFE6", pared2="#EFE7DB", suelo="#D9C3A6", mueble="#CFDDD2", mueble2="#C2D3C7", encimera="#FAF6EF",
         madera="#DCC6A6", madera2="#C9AF8B", blanco="#F7F5F1", acero="#C9CED2", barro="#DDB9A0", planta="#A9C3A0",
         planta2="#93B28E", crema="#F2E6D3", azul="#C9D9E2", rosa="#F1D8CF", papel="#E6CFAE", negro="#22262B",
         amarillo="#F1E1B0", vidrio="#DCEBF2")


def M(nombre, **kw):
    return mat(nombre, C[nombre], **kw)


# ───────────────────────── piezas ─────────────────────────

def telefono(c, incl=-14, giro=0, nombre="telefono", ancho=0.1, alto=0.175):
    """Teléfono de pie, apoyado en un soportito. Devuelve el objeto pantalla (para proyectar sus esquinas)."""
    grupo(nombre)
    piv = vacio(nombre + "_piv", c)
    piv.rotation_euler = (R(incl), 0, R(giro))
    padre(piv)
    caja("tel_cuerpo", (0, 0, alto / 2), (ancho, 0.011, alto), mat("tel", "#2A2E35", rug=0.35), bisel=0.01)
    pan = plano("tel_pantalla", (0, -0.0062, alto / 2), (ancho - 0.008, alto - 0.010), mat("tel_pan", "#0E1014", rug=0.12),
                rot=(R(90), 0, 0))
    padre(None)
    # soporte detrás
    caja("tel_soporte", (c[0], c[1] + 0.035, c[2] + 0.03), (0.06, 0.05, 0.06), M("madera", rug=0.6), bisel=0.012)
    grupo("fondo")
    return pan, (ancho - 0.008, alto - 0.010)


def esquinas_pantalla(pan, tam):
    w, h = tam[0] / 2, tam[1] / 2
    # el plano está girado 90° en X: su Y local apunta hacia arriba del teléfono
    return [px(b3d.mundo_de(pan, q)) for q in ((-w, h, 0), (w, h, 0), (w, -h, 0), (-w, -h, 0))]  # ai, ad, bd, bi


def maceta(c, r=0.07, verde="planta"):
    cilindro("maceta", c, (c[0], c[1], c[2] + r * 1.5), r * 0.8, M("barro", rug=0.8), r2=r)
    for i, (dx, dy, dz, k) in enumerate(((0, 0, 2.3, 1.0), (0.7, 0.2, 2.0, 0.75), (-0.6, -0.1, 2.1, 0.8), (0.1, 0.3, 3.0, 0.7),
                                         (-0.3, 0.2, 2.9, 0.6))):
        esfera("hoja", (c[0] + dx * r, c[1] + dy * r, c[2] + dz * r), r * 0.85 * k, M(verde if i % 2 == 0 else "planta2", rug=0.7),
               esc=(1, 1, 1.15))


def tarro(c, r=0.05, h=0.14, color="crema"):
    cilindro("tarro", c, (c[0], c[1], c[2] + h), r, M(color, rug=0.35))
    cilindro("tapa", (c[0], c[1], c[2] + h), (c[0], c[1], c[2] + h + 0.025), r * 1.04, M("madera", rug=0.6))


def bolsa_compra(c, giro=0):
    piv = vacio("bolsa_piv", c)
    piv.rotation_euler = (0, 0, R(giro))
    padre(piv)
    caja("bolsa", (0, 0, 0.17), (0.26, 0.16, 0.34), M("papel", rug=0.9), bisel=0.012)
    capsula("barra_pan", (-0.06, 0.0, 0.3), (-0.1, -0.02, 0.56), 0.035, mat("pan", "#E2BE8B", rug=0.8))
    for dx, dz, k in ((0.05, 0.4, 1.0), (0.09, 0.44, 0.8), (0.02, 0.46, 0.7)):
        esfera("verdura", (dx, 0.02, dz), 0.06 * k, M("planta2", rug=0.7), esc=(1, 1, 1.3))
    padre(None)
    return piv


def mochila_suelta(c, giro=0):
    piv = vacio("mochila_piv", c)
    piv.rotation_euler = (R(-8), 0, R(giro))
    padre(piv)
    caja("mochila", (0, 0, 0.21), (0.32, 0.2, 0.42), mat("mochila", "#8FB7B1", rug=0.8, sheen=0.4), bisel=0.08)
    caja("mochila_bolsillo", (0, -0.1, 0.13), (0.24, 0.06, 0.18), mat("mochila2", "#7AA7A1", rug=0.8), bisel=0.03)
    for lado in (-1, 1):
        capsula("asa", (lado * 0.09, 0.1, 0.38), (lado * 0.1, 0.12, 0.1), 0.018, mat("mochila2", "#7AA7A1"))
    arco("asa_sup", (0, 0, 0.42), 0.05, 0, 180, 0.012, mat("mochila2", "#7AA7A1"))
    padre(None)
    return piv


def cocina():
    """Cocina de la mamá: pared del fondo en y=1.6, muebles bajos, balda, ventana, nevera."""
    grupo("fondo")
    plano("suelo", (0, 0, 0), (9, 9), M("suelo", rug=0.55))
    plano("pared", (0, 1.6, 2), (9, 4.4), M("pared", rug=0.9), rot=(R(90), 0, 0))
    plano("pared_izq", (-2.4, 0, 2), (9, 4.4), M("pared2", rug=0.9), rot=(R(90), 0, R(90)))
    # muebles bajos y encimera
    for i, x in enumerate((-1.95, -1.3, -0.65, 0.0, 0.65, 1.3, 1.95)):
        caja("mueble", (x, 1.3, 0.47), (0.62, 0.58, 0.84), M("mueble", rug=0.55), bisel=0.02)
        esfera("tirador", (x + 0.2, 0.995, 0.72), 0.02, M("madera2", rug=0.4))
    caja("zocalo", (0, 1.33, 0.03), (4.6, 0.5, 0.06), M("mueble2"), bisel=0.0)
    caja("encimera", (0, 1.28, 0.915), (4.6, 0.66, 0.05), M("encimera", rug=0.3), bisel=0.015)
    # azulejo del frente
    caja("frente", (0, 1.585, 1.25), (4.6, 0.02, 0.62), M("blanco", rug=0.25), bisel=0.0)
    # placa y olla
    caja("placa", (0.75, 1.25, 0.945), (0.6, 0.5, 0.015), M("negro", rug=0.2), bisel=0.004)
    cilindro("olla", (0.75, 1.25, 0.955), (0.75, 1.25, 1.12), 0.14, M("acero", rug=0.3, metal=0.9))
    for lado in (-1, 1):
        capsula("asa_olla", (0.75 + lado * 0.14, 1.25, 1.09), (0.75 + lado * 0.19, 1.25, 1.09), 0.014, M("negro"))
    # balda con cosas
    caja("balda", (-0.2, 1.47, 1.72), (2.2, 0.24, 0.04), M("madera", rug=0.6), bisel=0.01)
    tarro((-1.05, 1.47, 1.74), color="crema")
    tarro((-0.88, 1.47, 1.74), r=0.04, h=0.1, color="azul")
    maceta((-0.5, 1.47, 1.74), 0.06)
    for k in range(4):
        cilindro("plato", (0.0, 1.47, 1.745 + k * 0.012), (0.0, 1.47, 1.755 + k * 0.012), 0.1, M("blanco", rug=0.3))
    tarro((0.35, 1.47, 1.74), r=0.045, h=0.16, color="rosa")
    esfera("cuenco", (0.68, 1.47, 1.79), 0.08, M("azul", rug=0.4), esc=(1, 1, 0.6))
    # ventana (emite luz de día)
    caja("marco", (-1.35, 1.57, 1.72), (1.05, 0.06, 1.0), M("blanco", rug=0.4), bisel=0.015)
    plano("cristal", (-1.35, 1.535, 1.72), (0.9, 0.86), mat("cielo", "#DDEEFA", emit=2.2), rot=(R(90), 0, 0))
    caja("cruz_v", (-1.35, 1.53, 1.72), (0.03, 0.02, 0.86), M("blanco"), bisel=0.0)
    caja("cruz_h", (-1.35, 1.53, 1.72), (0.9, 0.02, 0.03), M("blanco"), bisel=0.0)
    # armario alto y nevera a la derecha
    caja("armario", (1.45, 1.42, 1.95), (1.25, 0.36, 0.72), M("mueble", rug=0.55), bisel=0.02)
    caja("nevera", (2.1, 1.2, 1.0), (0.8, 0.78, 2.0), M("blanco", rug=0.35), bisel=0.05)
    # cosas sobre la encimera
    maceta((-1.75, 1.3, 0.94), 0.09)
    tarro((-0.25, 1.4, 0.94), r=0.055, h=0.2, color="amarillo")
    caja("tabla", (-0.75, 1.48, 1.1), (0.3, 0.03, 0.4), M("madera2", rug=0.6), bisel=0.02, rot=(R(-8), 0, 0))
    # alfombra
    caja("alfombra", (0, 0.1, 0.008), (1.7, 1.1, 0.016), M("azul", rug=0.95, sheen=0.5), bisel=0.006)


def luces_dia(calida=False, centro=(0, 0, 1.1)):
    """Luz de día limpia: sol desde arriba a la derecha y algo de frente, relleno frío a la izquierda
    y contraluz cálido desde atrás a la derecha (como el que trae la criatura en su imagen)."""
    mundo("#F6F3EE" if not calida else "#FBE9D8", 0.5)
    sol((-0.62, 0.42, -0.66) if not calida else (-0.75, 0.3, -0.42), 4.4 if not calida else 4.6,
        "#FFF2DF" if not calida else "#FFCF9E", 10)
    cx, cy, cz = centro
    luz_area((cx - 2.6, cy - 3.2, cz + 2.0), centro, 200, 3.0, "#EEF4FF")
    luz_area((cx + 2.4, cy + 1.2, cz + 2.6), centro, 520, 1.2, "#FFD9B0")


# ───────────────────────── tomas de la mamá ─────────────────────────
MAMA = ["mama_cuerpo", "mama_cabeza"]


def capas_mama(prefijo, poses, construir, datos, recorta=None, antes=None):
    """Renderiza una capa con alfa por pose. `construir(clave, pose)` crea la persona y lo que lleva
    (en los grupos mama_cuerpo/mama_cabeza) y devuelve la persona. `antes(cam)` se llama una vez, con la
    primera pose ya puesta, para renderizar el fondo (así el fondo guarda su sombra)."""
    primera = True
    for k, pose in poses.items():
        per = construir(k, pose)
        if primera and antes:
            antes()
            primera = False
        render(f"{SAL}/{prefijo}_mama_{k}.png", visibles=MAMA + ["nino_cuerpo", "nino_cabeza"], transparente=True, recorta=recorta)
        datos["mama_" + k] = anclas_px(per)
        b3d.borra(MAMA + ["nino_cuerpo", "nino_cabeza"])


def toma_k1():
    """Escena 1: la mamá con las manos llenas, el teléfono en primer plano y la mochila en el suelo."""
    limpia()
    ajustes(pct=PCT, muestras=MUESTRAS)
    luces_dia()
    cocina()
    grupo("primer_plano")
    cilindro("mesita", (0.16, -2.62, 0.87), (0.16, -2.62, 0.91), 0.24, M("madera", rug=0.5))
    cilindro("mesita_pie", (0.16, -2.62, 0.0), (0.16, -2.62, 0.87), 0.03, M("madera2", rug=0.5))
    pan, tam = telefono((0.115, -2.66, 0.915), nombre="primer_plano")
    grupo("fondo")
    mochila_suelta((-0.68, 0.0, 0), giro=20)
    cam = camara((0.0, -3.62, 1.2), (-0.02, 0, 1.02), lente=45, foco=3.75, fstop=2.8)
    datos = dict(pantalla=esquinas_pantalla(pan, tam))
    base = (-0.2, 0.15, 0)
    poses = dict(
        a=dict(cabeza=(8, 22, 4), cejas=0.012, torso=(2, 6, 0),
               brazo_i=((-0.3, -0.05, 1.0), (-0.12, -0.2, 1.06)), brazo_d=((0.3, -0.1, 1.05), (0.24, -0.3, 1.2))),
        b=dict(cabeza=(-10, 4, -3), cejas=0.016, torso=(-3, 2, 0), hombros=0.04, ojos="cerrados",
               brazo_i=((-0.31, -0.05, 1.03), (-0.12, -0.2, 1.09)), brazo_d=((0.31, -0.06, 1.06), (0.27, -0.26, 1.16))),
        c=dict(cabeza=(16, 12, 5), cejas=0.014, torso=(6, 4, 0), hombros=-0.035, ojos="abajo",
               brazo_i=((-0.3, -0.05, 0.97), (-0.12, -0.2, 1.0)), brazo_d=((0.29, -0.02, 0.98), (0.3, -0.16, 0.86))),
    )

    def construir(k, pose):
        per = persona("mama", base=base, giro=4, pose=pose)
        grupo("mama_cuerpo")
        bolsa_compra((base[0] - 0.13, base[1] - 0.27, 1.0 + pose.get("hombros", 0) * 0.5), giro=12)
        mano = pose["brazo_d"][1]
        mx, my, mz = base[0] + mano[0], base[1] + mano[1], mano[2]
        for i in range(3):
            caja("sobres", (mx + 0.01, my - 0.03, mz + 0.07 + i * 0.004), (0.2, 0.012, 0.14),
                 M("blanco" if i % 2 == 0 else "crema", rug=0.7), bisel=0.003, rot=(R(-20), R(8 * i - 8), R(10)))
        grupo("fondo")
        return per

    def antes():
        render(f"{SAL}/k1_fondo.png", ocultos=MAMA + ["primer_plano"])
        cam.data.dof.use_dof = False
        render(f"{SAL}/k1_primer_plano.png", visibles=["primer_plano"], transparente=True)
        cam.data.dof.use_dof = True

    capas_mama("k1", poses, construir, datos, recorta=["primer_plano"], antes=antes)
    guarda_json(f"{SAL}/k1.json", datos)


def toma_k2():
    """Escena 2 (reacción): primer plano de la mamá, con el brillo naranja del teléfono en la cara."""
    limpia()
    ajustes(pct=PCT, muestras=MUESTRAS)
    luces_dia()
    cocina()
    base = (-0.2, 0.15, 0)
    cam = camara((-0.1, -1.55, 1.5), (-0.17, 0.12, 1.5), lente=62, foco=1.68, fstop=2.2)
    luz_punto((0.05, -0.55, 1.12), 14, "#FF9A4D", 0.12)
    datos = {}
    poses = dict(
        a=dict(cabeza=(14, 14, 3), cejas=0.016, ojos="abajo", torso=(4, 4, 0)),
        b=dict(cabeza=(10, 12, 6), cejas=0.006, ojos="abiertos", torso=(4, 4, 0), hombros=0.01),
        c=dict(cabeza=(8, 12, 9), cejas=0.004, ojos="felices", torso=(4, 4, 0), hombros=0.02),
    )
    capas_mama("k2", poses, lambda k, pose: persona("mama", base=base, giro=4, pose=pose), datos,
               antes=lambda: render(f"{SAL}/k2_fondo.png", ocultos=MAMA))
    guarda_json(f"{SAL}/k2.json", datos)


def isla_cocina(y=-0.35):
    grupo("isla")
    caja("isla", (0.0, y, 0.44), (2.3, 0.75, 0.88), M("mueble2", rug=0.55), bisel=0.02)
    caja("isla_tapa", (0.0, y, 0.895), (2.4, 0.85, 0.04), M("encimera", rug=0.3), bisel=0.012)
    grupo("fondo")


def toma_k3():
    """Escena 3: la mamá remueve la olla con las dos manos; el teléfono, apoyado al lado."""
    limpia()
    ajustes(pct=PCT, muestras=MUESTRAS)
    luces_dia()
    cocina()
    isla_cocina()
    grupo("isla")
    caja("placa_isla", (-0.16, -0.35, 0.92), (0.62, 0.5, 0.012), M("negro", rug=0.2), bisel=0.004)
    grupo("olla")
    oc = (-0.16, -0.38, 0.926)
    cilindro("olla_isla", oc, (oc[0], oc[1], oc[2] + 0.2), 0.17, M("acero", rug=0.3, metal=0.9), tapas=True)
    cilindro("agua", (oc[0], oc[1], oc[2] + 0.196), (oc[0], oc[1], oc[2] + 0.201), 0.162, mat("agua", "#F3E7C9", rug=0.25))
    for lado in (-1, 1):
        capsula("asa_olla", (oc[0] + lado * 0.17, oc[1], oc[2] + 0.16), (oc[0] + lado * 0.225, oc[1], oc[2] + 0.16), 0.016, M("negro"))
    grupo("isla")
    pan, tam = telefono((0.36, -0.56, 0.915), giro=-12, nombre="isla", ancho=0.115, alto=0.2)
    grupo("isla")
    grupo("fondo")
    cam = camara((0.26, -2.45, 1.42), (0.08, -0.2, 1.2), lente=52, foco=2.35, fstop=3.2)
    datos = dict(pantalla=esquinas_pantalla(pan, tam), olla=px((oc[0], oc[1], oc[2] + 0.2)))
    base = (-0.08, 0.28, 0)
    poses = {}
    for i, k in enumerate("abc"):
        a = R(120 * i + 30)
        punta = (oc[0] + 0.075 * math.cos(a), oc[1] + 0.06 * math.sin(a), oc[2] + 0.04)
        mango = (oc[0] - 0.02 * math.cos(a), oc[1] - 0.01 - 0.02 * math.sin(a), oc[2] + 0.5)
        poses[k] = dict(cabeza=(12, 16 if i != 1 else 20, 3 + 2 * i), torso=(12, 3, 0), cejas=0.004, _punta=punta, _mango=mango,
                        brazo_i=((-0.3, -0.2, 1.12), (mango[0] - base[0] - 0.035, mango[1] - base[1] + 0.01, mango[2] - 0.05)),
                        brazo_d=((0.3, -0.2, 1.14), (mango[0] - base[0] + 0.035, mango[1] - base[1] + 0.01, mango[2] + 0.03)))

    def construir(k, pose):
        per = persona("mama", base=base, giro=0, pose={q: v for q, v in pose.items() if not q.startswith("_")})
        grupo("mama_cuerpo")
        capsula("cuchara", pose["_punta"], pose["_mango"], 0.014, M("madera2", rug=0.6), 0.012)
        grupo("fondo")
        return per

    def antes():
        render(f"{SAL}/k3_fondo.png", ocultos=MAMA)

    capas_mama("k3", poses, construir, datos, recorta=["isla", "olla"], antes=antes)
    # la isla, la olla y el teléfono van delante de la mamá
    render(f"{SAL}/k3_primer_plano.png", visibles=["isla", "olla"], transparente=True)
    guarda_json(f"{SAL}/k3.json", datos)


def toma_k4():
    """Escena 4: la mamá saca la compra mientras dicta la lista al teléfono."""
    limpia()
    ajustes(pct=PCT, muestras=MUESTRAS)
    luces_dia()
    cocina()
    isla_cocina()
    grupo("isla")
    pan, tam = telefono((-0.4, -0.58, 0.915), giro=14, nombre="isla", ancho=0.115, alto=0.2)
    grupo("isla")
    bolsa_compra((0.4, -0.25, 0.915), giro=-10)
    caja("huevos", (0.0, -0.5, 0.95), (0.26, 0.12, 0.07), mat("carton", "#D8D2C6", rug=0.9), bisel=0.02)
    for dx in (-0.16, 0.2):
        esfera("manzana", (dx, -0.3 if dx < 0 else -0.62, 0.96), 0.045, mat("manzana", "#D9907C", rug=0.4), esc=(1, 1, 0.92))
    grupo("fondo")
    cam = camara((-0.32, -2.5, 1.45), (-0.05, -0.2, 1.2), lente=52, foco=2.4, fstop=3.2)
    datos = dict(pantalla=esquinas_pantalla(pan, tam))
    base = (0.0, 0.3, 0)
    poses = dict(
        a=dict(cabeza=(10, -18, -3), torso=(8, -4, 0), cejas=0.004,
               brazo_i=((-0.33, -0.18, 1.1), (-0.3, -0.42, 1.22)), brazo_d=((0.32, -0.2, 1.12), (0.4, -0.5, 1.2))),
        b=dict(cabeza=(12, -22, -5), torso=(10, -6, 0), cejas=0.008,
               brazo_i=((-0.34, -0.2, 1.08), (-0.26, -0.52, 1.06)), brazo_d=((0.3, -0.16, 1.16), (0.26, -0.44, 1.36))),
    )

    def construir(k, pose):
        per = persona("mama", base=base, giro=0, pose=pose)
        grupo("mama_cuerpo")
        mi, md = pose["brazo_i"][1], pose["brazo_d"][1]
        esfera("manzana_m", (base[0] + mi[0], base[1] + mi[1] - 0.03, mi[2] + 0.065), 0.045, mat("manzana", "#D9907C", rug=0.4))
        if k == "b":  # cartón de leche en alto
            x, y, z = base[0] + md[0], base[1] + md[1] - 0.04, md[2] + 0.02
            caja("leche", (x, y, z + 0.09), (0.085, 0.085, 0.18), M("blanco", rug=0.5), bisel=0.008)
            caja("leche_tapa", (x, y, z + 0.2), (0.085, 0.02, 0.05), M("azul", rug=0.5), bisel=0.006)
        grupo("fondo")
        return per

    capas_mama("k4", poses, construir, datos, recorta=["isla"], antes=lambda: render(f"{SAL}/k4_fondo.png", ocultos=MAMA))
    render(f"{SAL}/k4_primer_plano.png", visibles=["isla"], transparente=True)
    guarda_json(f"{SAL}/k4.json", datos)


def toma_k5():
    """Escena 5: por la mañana, la mamá abraza a su hijo en la puerta de casa."""
    limpia()
    ajustes(pct=PCT, muestras=MUESTRAS)
    luces_dia(calida=True, centro=(0, 0.2, 0.8))
    grupo("fondo")
    plano("suelo", (0, 0, 0), (9, 9), M("suelo", rug=0.55))
    pared_con_hueco("pared_entrada", -3.2, 3.2, 0, 3.6, 1.5, M("pared", rug=0.9), 0.45, 1.25, 2.25)
    plano("fuera", (0.45, 2.6, 1.6), (4.0, 4.0), mat("manana", "#FFE9CF", emit=3.2), rot=(R(90), 0, 0))
    plano("fuera_suelo", (0.45, 2.2, 0.005), (4, 1.6), mat("acera", "#EADCC8", rug=0.8))
    # puerta abierta hacia dentro, a la izquierda del hueco
    piv = vacio("puerta_piv", (-0.175, 1.5, 0))
    piv.rotation_euler = (0, 0, R(-100))
    padre(piv)
    placa_redonda("puerta", (0.625, -0.05, 0.02), 1.22, 2.2, 0.06, mat("puerta_casa", "#BCD0C2", rug=0.5))
    esfera("pomo", (1.1, -0.09, 1.0), 0.045, mat("laton", "#D9BE82", rug=0.3, metal=0.8))
    padre(None)
    # banco con el teléfono, percha y planta
    caja("banco", (-1.25, 1.1, 0.24), (1.0, 0.42, 0.08), M("madera", rug=0.6), bisel=0.02)
    for dx in (-0.4, 0.4):
        caja("pata", (-1.25 + dx, 1.1, 0.1), (0.06, 0.36, 0.2), M("madera2", rug=0.6), bisel=0.01)
    pan, tam = telefono((-1.12, 1.02, 0.285), giro=18, ancho=0.137, alto=0.24)
    grupo("fondo")
    caja("perchero", (-1.25, 1.47, 1.7), (1.0, 0.05, 0.1), M("madera", rug=0.6), bisel=0.015)
    for dx in (-0.35, 0, 0.35):
        capsula("gancho", (-1.25 + dx, 1.45, 1.7), (-1.25 + dx, 1.36, 1.72), 0.015, M("madera2"))
    esfera("gorro", (-1.6, 1.33, 1.6), 0.11, M("amarillo", rug=0.9, sheen=0.5), esc=(1, 0.7, 0.9))
    maceta((1.75, 1.15, 0.0), 0.16)
    caja("felpudo", (0.45, 0.95, 0.008), (1.0, 0.55, 0.016), M("crema", rug=0.95, sheen=0.5), bisel=0.006)
    cam = camara((1.1, -2.6, 1.0), (0.38, 0.2, 0.74), lente=50, foco=2.95, fstop=3.2)
    datos = dict(pantalla=esquinas_pantalla(pan, tam))
    arrod = dict(cadera=0.43, pierna_i=((-0.11, -0.2, 0.09), (-0.11, 0.26, 0.07)), pierna_d=((0.11, -0.2, 0.09), (0.11, 0.26, 0.07)))
    abrazo = dict(brazo_i=((-0.47, -0.24, 0.84), (-0.4, -0.5, 0.9)), brazo_d=((0.14, -0.36, 0.84), (-0.12, -0.56, 0.8)))
    poses = dict(
        a=dict(arrod, **abrazo, torso=(12, -8, 0), cabeza=(4, -8, -6), cejas=0.004, hombros=0.01),
        b=dict(arrod, **abrazo, torso=(15, -8, 0), cabeza=(8, -6, -13), cejas=0.0, ojos="felices", hombros=0.025),
    )
    base = (0.62, 0.45, 0)

    def construir(k, pose):
        per = persona("mama", base=base, giro=10, pose=pose)
        apr = k == "b"
        nino = dict(cabeza=(-6, 0, -10 if apr else -4), torso=(8 if apr else 5, 0, 0),
                    brazo_i=((-0.3, -0.1, 1.1), (-0.3, -0.34, 1.28)), brazo_d=((0.3, -0.1, 1.1), (0.26, -0.36, 1.3)))
        persona("nino", base=(base[0] - 0.3, base[1] - 0.5, 0), giro=160, pose=nino, nino=True, mochila=True,
                sueter="#EFDDA6", pantalon="#B9C6D4")
        return per

    for k, pose in poses.items():  # fotogramas completos: aquí no hace falta separar capas
        per = construir(k, pose)
        render(f"{SAL}/k5_{k}.png")
        datos["mama_" + k] = anclas_px(per)
        b3d.borra(MAMA + ["nino_cuerpo", "nino_cabeza"])
    guarda_json(f"{SAL}/k5.json", datos)


# ───────────────────────── la casa de la criatura (dentro del teléfono) ─────────────────────────
ANGULOS_PUERTA = (0, -12, -30, -52, -75, -96, -108)


def toma_h1(manana=False):
    """Fachada de la casita con su puerta. Sale el fondo (con el interior a la vista), la puerta en varios
    ángulos como capas y el contorno del hueco para recortar a la criatura mientras está dentro."""
    pref = "h1m" if manana else "h1"
    limpia()
    ajustes(pct=PCT, muestras=MUESTRAS)
    luces_dia(calida=manana, centro=(0, -0.8, 1.3))
    grupo("fondo")
    plano("cesped", (0, -3, 0), (16, 12), mat("cesped", "#DCE8D8", rug=0.9))
    pared_con_hueco("fachada", -3.4, 3.4, 0, 5.4, 0, mat("fachada", "#F7F0E4", rug=0.9), 0.0, 1.5, 2.25, grosor=0.18)
    # marco de madera alrededor del hueco
    arco("marco", (0, -0.02, 1.5), 0.8, 0, 180, 0.055, M("madera", rug=0.6), n=40)
    for lado in (-1, 1):
        capsula("jamba", (lado * 0.8, -0.02, 0.05), (lado * 0.8, -0.02, 1.5), 0.055, M("madera", rug=0.6))
    # zócalo, escalón y felpudo
    caja("zocalo_f", (0, -0.03, 0.14), (6.8, 0.08, 0.28), mat("zocalo_f", "#EBDCC8", rug=0.8), bisel=0.02)
    caja("escalon", (0, -0.42, 0.045), (2.3, 0.75, 0.09), mat("piedra", "#E9E1D4", rug=0.8), bisel=0.03)
    caja("felpudo", (0, -0.5, 0.098), (1.15, 0.5, 0.02), mat("felpudo", "#E8CDB4", rug=0.95, sheen=0.6), bisel=0.008)
    for k, (x, y, r) in enumerate(((-0.15, -1.5, 0.3), (0.2, -2.3, 0.34), (-0.1, -3.2, 0.36))):
        cilindro("losa", (x, y, 0.0), (x, y, 0.03), r, mat("piedra", "#E9E1D4", rug=0.8))
    # visera sobre la puerta, con remate de bolitas
    caja("visera", (0, -0.36, 2.72), (2.3, 0.85, 0.1), mat("teja", "#EFCDBF", rug=0.7), bisel=0.04, rot=(R(-14), 0, 0))
    for k in range(9):
        esfera("remate", (-1.0 + k * 0.25, -0.77, 2.6), 0.075, mat("teja2", "#E9BFAE", rug=0.7))
    # farol, buzón y macetas
    caja("farol", (1.22, -0.14, 1.95), (0.2, 0.2, 0.3), mat("farol", "#FFE2B0", emit=1.6 if not manana else 0.6), bisel=0.04)
    caja("farol_tapa", (1.22, -0.14, 2.13), (0.26, 0.26, 0.05), M("madera2", rug=0.6), bisel=0.015)
    caja("buzon", (-1.3, -0.16, 1.25), (0.36, 0.2, 0.26), M("azul", rug=0.5), bisel=0.06)
    caja("buzon_ranura", (-1.3, -0.265, 1.3), (0.22, 0.01, 0.025), M("negro"), bisel=0.0)
    maceta((1.45, -0.55, 0.0), 0.2)
    maceta((-1.5, -0.6, 0.0), 0.24)
    maceta((-1.05, -0.75, 0.0), 0.13, verde="planta2")
    # interior: un pasillo cálido
    plano("int_suelo", (0, 1.1, 0.012), (2.6, 2.0), M("madera", rug=0.6))
    plano("int_fondo", (0, 2.0, 1.6), (2.8, 3.4), mat("int_pared", "#F6DCC6", rug=0.9), rot=(R(90), 0, 0))
    for lado in (-1, 1):
        plano("int_lado", (lado * 1.3, 1.1, 1.6), (2.0, 3.4), mat("int_pared2", "#F1D3BC", rug=0.9), rot=(R(90), 0, R(90)))
    plano("int_techo", (0, 1.1, 2.9), (2.8, 2.0), mat("int_pared", "#F6DCC6"))
    caja("cuadro", (0.5, 1.97, 1.75), (0.5, 0.04, 0.62), M("blanco", rug=0.5), bisel=0.02)
    caja("cuadro_in", (0.5, 1.945, 1.75), (0.36, 0.01, 0.48), M("azul", rug=0.6), bisel=0.0)
    cilindro("alfombra_int", (0, 1.0, 0.014), (0, 1.0, 0.03), 0.75, M("rosa", rug=0.95, sheen=0.5))
    luz_punto((0, 0.9, 2.3), 55, "#FFD2A0", 0.3)
    # puerta (grupo aparte), con bisagra a la izquierda y un ojo de buey
    grupo("puerta")
    piv = vacio("puerta_piv", (-0.75, -0.03, 0.085))
    padre(piv)
    placa_redonda("puerta", (0.75, -0.07, 0.02), 1.47, 2.13, 0.07, mat("puerta_c", "#B5CFC2", rug=0.45))
    cilindro("ojo_buey_m", (0.75, -0.09, 1.55), (0.75, -0.02, 1.55), 0.23, M("madera", rug=0.5))
    cilindro("ojo_buey", (0.75, -0.1, 1.55), (0.75, -0.03, 1.55), 0.18, mat("cristal_c", "#FBE7C2", emit=0.7, rug=0.2))
    esfera("pomo", (1.33, -0.12, 1.02), 0.055, mat("laton", "#D9BE82", rug=0.3, metal=0.8))
    padre(None)
    grupo("fondo")
    camara((0, -6.5, 1.3), (0, 0, 1.32), lente=60)
    hueco = [px((-0.75, 0, 0.0))] + [px((-0.75 * math.cos(math.pi * i / 24), 0, 1.5 + 0.75 * math.sin(math.pi * i / 24)))
                                     for i in range(25)] + [px((0.75, 0, 0.0))]
    datos = dict(hueco=hueco, dentro=dict(pie=px((0, 0.55, 0.0)), alto1=px((0, 0.55, 1.0))),
                 fuera=dict(pie=px((0, -0.95, 0.09)), alto1=px((0, -0.95, 1.09))), angulos=list(ANGULOS_PUERTA))
    b3d.desactiva("puerta")
    render(f"{SAL}/{pref}_fondo.png")
    b3d.desactiva("puerta", False)
    for k, ang in enumerate(ANGULOS_PUERTA if not manana else (-86,)):
        piv.rotation_euler = (0, 0, R(ang))
        render(f"{SAL}/{pref}_puerta_{k}.png", visibles=["puerta"], transparente=True)
    guarda_json(f"{SAL}/{pref}.json", datos)


def cuarto(tipo):
    """Interior de la casita: su cocina («cocina») o su rincón de apuntes («estudio»)."""
    grupo("fondo")
    plano("suelo", (0, 0, 0), (9, 9), M("madera", rug=0.6))
    plano("pared", (0, 1.3, 2), (9, 4.6), mat("int_pared", "#F7E6D6", rug=0.9), rot=(R(90), 0, 0))
    caja("friso", (0, 1.28, 0.42), (9, 0.04, 0.84), mat("friso", "#F1DAC6", rug=0.8), bisel=0.01)
    caja("friso_tapa", (0, 1.26, 0.86), (9, 0.07, 0.05), M("blanco", rug=0.5), bisel=0.015)
    cilindro("alfombra", (0, 0.05, 0.0), (0, 0.05, 0.02), 1.15, M("rosa", rug=0.95, sheen=0.5))
    # ventana redonda arriba a la derecha
    cilindro("ventana_m", (0.72, 1.3, 2.25), (0.72, 1.22, 2.25), 0.36, M("blanco", rug=0.4))
    cilindro("ventana", (0.72, 1.24, 2.25), (0.72, 1.2, 2.25), 0.29, mat("cielo", "#DDEEFA", emit=2.0))
    if tipo == "cocina":
        caja("horno", (-0.78, 1.0, 0.36), (0.62, 0.5, 0.72), M("mueble", rug=0.5), bisel=0.05)
        caja("horno_v", (-0.78, 0.745, 0.33), (0.38, 0.01, 0.26), M("negro", rug=0.2), bisel=0.0)
        for dx in (-0.16, 0, 0.16):
            esfera("mando", (-0.78 + dx, 0.75, 0.6), 0.03, M("blanco", rug=0.4))
        cilindro("cazo", (-0.78, 1.0, 0.72), (-0.78, 1.0, 0.86), 0.15, M("acero", rug=0.3, metal=0.9))
        capsula("cazo_mango", (-0.63, 1.0, 0.82), (-0.42, 1.0, 0.84), 0.02, M("negro"))
        caja("nevera", (0.86, 1.0, 0.62), (0.56, 0.5, 1.24), M("blanco", rug=0.35), bisel=0.08)
        capsula("nevera_t", (0.66, 0.74, 0.7), (0.66, 0.74, 0.95), 0.016, M("acero", metal=0.8, rug=0.3))
        caja("balda", (-0.5, 1.2, 1.9), (1.3, 0.2, 0.04), M("madera2", rug=0.6), bisel=0.01)
        tarro((-0.98, 1.2, 1.92), r=0.07, h=0.18, color="crema")
        tarro((-0.76, 1.2, 1.92), r=0.06, h=0.13, color="azul")
        maceta((-0.45, 1.2, 1.92), 0.075)
        tarro((-0.12, 1.2, 1.92), r=0.065, h=0.2, color="amarillo")
        capsula("barra", (-1.1, 1.26, 1.45), (0.1, 1.26, 1.45), 0.012, M("acero", metal=0.8, rug=0.3))
        for k, dx in enumerate((-0.9, -0.62, -0.34)):
            capsula("cuchara_c", (dx, 1.24, 1.44), (dx, 1.24, 1.14), 0.014, M("madera2", rug=0.6))
            esfera("cuchara_p", (dx, 1.24, 1.1), 0.05, M("madera2", rug=0.6), esc=(1, 0.4, 1.2))
    else:
        caja("corcho_m", (-0.62, 1.27, 1.95), (1.0, 0.04, 0.8), M("madera2", rug=0.6), bisel=0.015)
        caja("corcho", (-0.62, 1.25, 1.95), (0.9, 0.02, 0.7), mat("corcho", "#E6CCA6", rug=0.95), bisel=0.0)
        for k, (dx, dz, col, g) in enumerate(((-0.25, 0.14, "blanco", 6), (0.08, 0.16, "amarillo", -5), (0.26, -0.1, "azul", 4),
                                                (-0.12, -0.14, "rosa", -7), (-0.33, -0.12, "blanco", 3))):
            caja("nota", (-0.62 + dx, 1.235, 1.95 + dz), (0.2, 0.008, 0.2), M(col, rug=0.8), bisel=0.0, rot=(0, R(g), 0))
            esfera("chincheta", (-0.62 + dx, 1.225, 1.95 + dz + 0.07), 0.016, mat("chincheta", "#E79B8B", rug=0.3))
        caja("estante", (0.75, 1.2, 1.55), (0.7, 0.2, 0.04), M("madera2", rug=0.6), bisel=0.01)
        for k, (col, h) in enumerate((("azul", 0.3), ("rosa", 0.26), ("amarillo", 0.32), ("mueble", 0.28), ("blanco", 0.24))):
            caja("libro", (0.52 + k * 0.085, 1.2, 1.57 + h / 2), (0.07, 0.17, h), M(col, rug=0.7), bisel=0.008)
        maceta((1.0, 1.2, 1.57), 0.06)
        # lámpara de pie a la izquierda
        capsula("lampara_pie", (-1.0, 0.9, 0.0), (-1.0, 0.9, 1.25), 0.02, M("madera2", rug=0.5))
        cilindro("lampara", (-1.0, 0.9, 1.2), (-1.0, 0.9, 1.5), 0.2, mat("pantalla_l", "#FBE9C8", emit=0.5, rug=0.8), r2=0.12)
    # mostrador en primer plano (tapa a z=0.64), para que la criatura quede detrás
    grupo("primer_plano")
    caja("mostrador", (0, -1.0, 0.3), (2.9, 0.62, 0.6), M("mueble2" if tipo == "cocina" else "madera2", rug=0.55), bisel=0.03)
    caja("mostrador_tapa", (0, -1.0, 0.62), (3.0, 0.72, 0.045), M("encimera" if tipo == "cocina" else "madera", rug=0.35), bisel=0.02)
    if tipo == "cocina":
        esfera("cuenco", (-0.66, -1.0, 0.71), 0.13, M("azul", rug=0.4), esc=(1, 1, 0.6))
        capsula("cuchara", (-0.66, -1.0, 0.72), (-0.5, -1.05, 0.93), 0.014, M("madera2", rug=0.6))
    else:
        cilindro("lapicero", (0.72, -0.95, 0.645), (0.72, -0.95, 0.8), 0.06, M("azul", rug=0.5))
        for k, (dx, col) in enumerate(((-0.02, "amarillo"), (0.02, "rosa"), (0.0, "planta"))):
            capsula("lapiz", (0.72 + dx, -0.95 + dx, 0.78), (0.72 + dx * 3, -0.95 + dx * 2, 0.98), 0.011, M(col, rug=0.5))
    grupo("fondo")


def toma_cuarto(tipo, pref):
    limpia()
    ajustes(pct=PCT, muestras=MUESTRAS)
    luces_dia(centro=(0, 0, 1.1))
    cuarto(tipo)
    cam = camara((0, -5.6, 1.25), (0, 0, 1.15), lente=60, foco=5.6, fstop=4.0)
    datos = dict(pie=px((0, 0, 0)), alto1=px((0, 0, 1.0)), mesa=px((0, -1.0, 0.645)), mesa1=px((1.0, -1.0, 0.645)),
                 mesa_alto1=px((0, -1.0, 1.645)))
    render(f"{SAL}/{pref}_fondo.png", ocultos=["primer_plano"])
    cam.data.dof.use_dof = False
    render(f"{SAL}/{pref}_primer_plano.png", visibles=["primer_plano"], transparente=True)
    guarda_json(f"{SAL}/{pref}.json", datos)


def toma_objetos():
    """Reloj de arena y gorrito de fiesta, como capas sueltas con alfa."""
    for nombre in ("reloj", "gorro"):
        limpia()
        ajustes(ancho=700, alto=900, pct=PCT, muestras=MUESTRAS)
        mundo("#F6F3EE", 0.8)
        sol((-0.62, 0.42, -0.66), 3.6, "#FFF2DF", 10)
        luz_area((-2.0, -3.0, 2.0), (0, 0, 0.3), 120, 2.5, "#EEF4FF")
        luz_area((1.8, 1.4, 1.6), (0, 0, 0.3), 160, 1.0, "#FFD9B0")
        grupo("objeto")
        if nombre == "reloj":
            mad = M("madera2", rug=0.5)
            for z in (0.0, 0.5):
                cilindro("tapa", (0, 0, z), (0, 0, z + 0.04), 0.15, mad)
            for k in range(3):
                a = R(90 + 120 * k)
                capsula("poste", (0.125 * math.cos(a), 0.125 * math.sin(a), 0.04), (0.125 * math.cos(a), 0.125 * math.sin(a), 0.5), 0.012, mad)
            vid = mat("vidrio_r", "#DCEFF5", rug=0.05, alpha=0.3, coat=1.0)
            cilindro("ampolla1", (0, 0, 0.04), (0, 0, 0.27), 0.105, vid, r2=0.014, tapas=False)
            cilindro("ampolla2", (0, 0, 0.27), (0, 0, 0.5), 0.014, vid, r2=0.105, tapas=False)
            arena = mat("arena", "#EDC98A", rug=0.9)
            cilindro("arena1", (0, 0, 0.045), (0, 0, 0.17), 0.093, arena, r2=0.045)
            cilindro("arena2", (0, 0, 0.3), (0, 0, 0.36), 0.02, arena, r2=0.045)
            camara((0, -2.6, 0.32), (0, 0, 0.27), lente=70)
        else:
            cols = [mat("gorro_a", "#35B8A6", rug=0.6, sheen=0.4), mat("gorro_b", "#FFD25A", rug=0.6, sheen=0.4)]
            n = 6
            for k in range(n):
                z0, z1 = 0.5 * k / n, 0.5 * (k + 1) / n
                cilindro("franja", (0, 0, z0), (0, 0, z1), 0.2 * (1 - k / n), cols[k % 2], r2=0.2 * (1 - (k + 1) / n) + 0.004, tapas=False)
            esfera("pompon", (0, 0, 0.52), 0.065, mat("pompon", "#FF8FA3", rug=0.95, sheen=1.0))
            for k in range(14):
                a = 2 * math.pi * k / 14
                esfera("volante", (0.2 * math.cos(a), 0.2 * math.sin(a), 0.0), 0.04, M("blanco", rug=0.8, sheen=0.6))
            camara((0, -2.6, 0.45), (0, 0, 0.27), lente=70)
        render(f"{SAL}/{nombre}.png", transparente=True)


TOMAS = dict(k1=toma_k1, k2=toma_k2, k3=toma_k3, k4=toma_k4, k5=toma_k5, h1=toma_h1, h1m=lambda: toma_h1(True),
             h2=lambda: toma_cuarto("cocina", "h2"), h3=lambda: toma_cuarto("estudio", "h3"), objetos=toma_objetos)

if __name__ == "__main__":
    os.makedirs(SAL, exist_ok=True)
    for nombre, fn in TOMAS.items():
        if TOMA in ("todas", nombre) or nombre in TOMA.split(","):
            fn()
            print("TOMA_OK", nombre, flush=True)
