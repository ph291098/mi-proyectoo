"""Utilidades de Blender (bpy como módulo) para los decorados del tráiler: primitivas, materiales,
grupos de objetos para renderizar por capas y exportación de puntos de anclaje en píxeles."""
import bpy, bmesh, math, json, os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

GRUPOS = {}
_grupo = ["fondo"]
_padre = [None]
MATS = {}


def grupo(nombre):
    _grupo[0] = nombre
    GRUPOS.setdefault(nombre, [])


def padre(ob):
    _padre[0] = ob


def hexc(h, a=1.0):
    h = h.lstrip("#")
    r, g, b = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b), a)


def mat(nombre, color, rug=0.6, sss=0.0, sheen=0.0, emit=0.0, alpha=1.0, coat=0.0, metal=0.0, trans=0.0):
    if nombre in MATS:
        return MATS[nombre]
    m = bpy.data.materials.new(nombre)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    c = hexc(color) if isinstance(color, str) else color
    b.inputs["Base Color"].default_value = c
    b.inputs["Roughness"].default_value = rug
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (1.0, 0.45, 0.3)
        b.inputs["Subsurface Scale"].default_value = 0.03
    if sheen:
        b.inputs["Sheen Weight"].default_value = sheen
        b.inputs["Sheen Roughness"].default_value = 0.5
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = c
        b.inputs["Emission Strength"].default_value = emit
    if alpha < 1:
        b.inputs["Alpha"].default_value = alpha
    if trans:
        b.inputs["Transmission Weight"].default_value = trans
    MATS[nombre] = m
    return m


def _obj(nombre, bm, material, suave=True):
    me = bpy.data.meshes.new(nombre)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = suave and len(p.vertices) <= 4
    ob = bpy.data.objects.new(nombre, me)
    bpy.context.scene.collection.objects.link(ob)
    if material:
        me.materials.append(material)
    GRUPOS.setdefault(_grupo[0], []).append(ob)
    if _padre[0] is not None:
        ob.parent = _padre[0]
    return ob


def vacio(nombre, loc=(0, 0, 0)):
    ob = bpy.data.objects.new(nombre, None)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    if _padre[0] is not None:
        ob.parent = _padre[0]
    return ob


def esfera(nombre, c, r, m, esc=(1, 1, 1), rot=(0, 0, 0), seg=40):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    ob = _obj(nombre, bm, m)
    ob.location = c
    ob.scale = esc
    ob.rotation_euler = rot
    return ob


def caja(nombre, c, tam, m, bisel=0.02, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts:
        v.co = Vector((v.co.x * tam[0], v.co.y * tam[1], v.co.z * tam[2]))
    ob = _obj(nombre, bm, m)
    ob.location = c
    ob.rotation_euler = rot
    if bisel:
        md = ob.modifiers.new("bisel", "BEVEL")
        md.width = min(bisel, min(tam) * 0.49)
        md.segments = 5
        wn = ob.modifiers.new("normales", "WEIGHTED_NORMAL")
        wn.keep_sharp = False
    else:
        for p in ob.data.polygons:
            p.use_smooth = False
    return ob


def cilindro(nombre, p1, p2, r, m, r2=None, seg=40, tapas=True):
    p1, p2 = Vector(p1), Vector(p2)
    d = p2 - p1
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=tapas, segments=seg, radius1=r, radius2=r if r2 is None else r2,
                          depth=d.length)
    ob = _obj(nombre, bm, m)
    ob.location = (p1 + p2) / 2
    ob.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return ob


def capsula(nombre, p1, p2, r, m, r2=None):
    return [cilindro(nombre, p1, p2, r, m, r2, tapas=False), esfera(nombre + "_a", p1, r, m, seg=24),
            esfera(nombre + "_b", p2, r if r2 is None else r2, m, seg=24)]


def arco(nombre, c, radio, a0, a1, grosor, m, plano="XZ", n=14):
    """Línea curva hecha de esferitas (para ojos cerrados, sonrisas, asas)."""
    obs = []
    for i in range(n):
        a = math.radians(a0 + (a1 - a0) * i / (n - 1))
        if plano == "XZ":
            p = (c[0] + radio * math.cos(a), c[1], c[2] + radio * math.sin(a))
        else:
            p = (c[0] + radio * math.cos(a), c[1] + radio * math.sin(a), c[2])
        obs.append(esfera(nombre, p, grosor, m, seg=12))
    return obs


def plano(nombre, c, tam, m, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co = Vector((v.co.x * tam[0], v.co.y * tam[1], 0))
    ob = _obj(nombre, bm, m, suave=False)
    ob.location = c
    ob.rotation_euler = rot
    return ob


def placa_redonda(nombre, c, ancho, alto, grosor, m, arco_sup=True, seg=24, rot=(0, 0, 0)):
    """Placa vertical (en XZ) con la parte de arriba en medio punto: puertas y huecos."""
    bm = bmesh.new()
    r = ancho / 2
    pts = [(-r, 0), (r, 0)]
    recto = alto - r if arco_sup else alto
    if arco_sup:
        for i in range(seg + 1):
            a = math.pi * i / seg
            pts.append((r * math.cos(a), recto + r * math.sin(a)))
    else:
        pts += [(r, alto), (-r, alto)]
    vs = [bm.verts.new((x, 0, z)) for x, z in pts]
    cara = bm.faces.new(vs)
    res = bmesh.ops.extrude_face_region(bm, geom=[cara])
    for v in [g for g in res["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.y += grosor
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _obj(nombre, bm, m, suave=False)
    ob.location = c
    ob.rotation_euler = rot
    return ob


def pared_con_hueco(nombre, x0, x1, z0, z1, y, m, hueco_c, hueco_ancho, hueco_alto, grosor=0.12, seg=24):
    """Pared en el plano XZ con un hueco de puerta en medio punto, hecha de cuadriláteros sencillos."""
    bm = bmesh.new()
    r = hueco_ancho / 2
    hx = hueco_c
    recto = hueco_alto - r
    # contorno del hueco de izquierda a derecha: jamba, arco, jamba
    borde = [(hx - r, z0)] + [(hx - r * math.cos(math.pi * i / seg), z0 + recto + r * math.sin(math.pi * i / seg))
                              for i in range(seg + 1)] + [(hx + r, z0)]

    def quad(pts):
        bm.faces.new([bm.verts.new(p) for p in pts])

    for yy in (0.0, grosor):
        quad([(x0, yy, z0), (hx - r, yy, z0), (hx - r, yy, z1), (x0, yy, z1)])
        quad([(hx + r, yy, z0), (x1, yy, z0), (x1, yy, z1), (hx + r, yy, z1)])
        for a, b in zip(borde[1:-2], borde[2:-1]):
            quad([(a[0], yy, a[1]), (b[0], yy, b[1]), (b[0], yy, z1), (a[0], yy, z1)])
    for a, b in zip(borde[:-1], borde[1:]):  # interior del hueco
        quad([(a[0], 0, a[1]), (b[0], 0, b[1]), (b[0], grosor, b[1]), (a[0], grosor, a[1])])
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _obj(nombre, bm, m, suave=False)
    ob.location = (0, y, 0)
    return ob


# ───────────────────────── escena, cámara y render ─────────────────────────

def limpia():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GRUPOS.clear()
    MATS.clear()
    _padre[0] = None
    _grupo[0] = "fondo"


def mundo(color="#EAF1F8", fuerza=1.0):
    w = bpy.data.worlds.new("mundo")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = hexc(color)
    bg.inputs[1].default_value = fuerza
    bpy.context.scene.world = w


def sol(direccion, energia=3.0, color="#FFF1DC", angulo=6.0):
    """Sol que viaja en `direccion` (vector hacia donde va la luz)."""
    d = bpy.data.lights.new("sol", "SUN")
    d.energy = energia
    d.color = hexc(color)[:3]
    d.angle = math.radians(angulo)
    ob = bpy.data.objects.new("sol", d)
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = Vector(direccion).normalized().to_track_quat("-Z", "Y").to_euler()
    return ob


def luz_area(loc, apunta, energia, tam=2.0, color="#FFFFFF"):
    d = bpy.data.lights.new("area", "AREA")
    d.energy = energia
    d.size = tam
    d.color = hexc(color)[:3]
    ob = bpy.data.objects.new("area", d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(apunta) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return ob


def luz_punto(loc, energia, color="#FFB070", radio=0.1):
    d = bpy.data.lights.new("punto", "POINT")
    d.energy = energia
    d.color = hexc(color)[:3]
    d.shadow_soft_size = radio
    ob = bpy.data.objects.new("punto", d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def camara(loc, mira, lente=50, foco=None, fstop=None):
    d = bpy.data.cameras.new("cam")
    d.lens = lente
    d.sensor_fit = "VERTICAL"
    d.sensor_height = 36
    ob = bpy.data.objects.new("cam", d)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    if fstop:
        d.dof.use_dof = True
        d.dof.focus_distance = foco if foco else (Vector(mira) - Vector(loc)).length
        d.dof.aperture_fstop = fstop
    bpy.context.scene.camera = ob
    return ob


def ajustes(ancho=1080, alto=1920, pct=100, muestras=64):
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.device = "CPU"
    s.cycles.samples = muestras
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.cycles.diffuse_bounces = 3
    s.cycles.glossy_bounces = 3
    s.cycles.transmission_bounces = 4
    s.cycles.caustics_reflective = False
    s.cycles.caustics_refractive = False
    s.render.resolution_x = ancho
    s.render.resolution_y = alto
    s.render.resolution_percentage = pct
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.color_mode = "RGBA"
    s.render.threads_mode = "AUTO"
    s.view_settings.view_transform = "AgX"
    for look in ("AgX - Medium High Contrast", "Medium High Contrast"):
        try:
            s.view_settings.look = look
            break
        except TypeError:
            pass
    s.view_settings.exposure = 0.0


def px(punto):
    """Punto del mundo → píxel (x, y) con origen arriba a la izquierda, en resolución completa."""
    s = bpy.context.scene
    bpy.context.view_layer.update()
    v = world_to_camera_view(s, s.camera, Vector(punto))
    return [round(v.x * s.render.resolution_x, 1), round((1 - v.y) * s.render.resolution_y, 1)]


def mundo_de(ob, local):
    bpy.context.view_layer.update()
    return ob.matrix_world @ Vector(local)


def todos():
    return [o for o in bpy.context.scene.objects if o.type == "MESH"]


def render(ruta, visibles=None, ocultos=None, transparente=False, recorta=None):
    """Renderiza. `visibles`: solo esos grupos se ven en cámara (el resto sigue dando sombra y rebote).
    `ocultos`: esos grupos no se ven en cámara. `recorta`: grupos que tapan (dejan hueco transparente).
    Con `transparente` sale con alfa."""
    s = bpy.context.scene
    s.render.film_transparent = transparente
    for nombre, obs in GRUPOS.items():
        ver = True
        if visibles is not None:
            ver = nombre in visibles
        if ocultos is not None and nombre in ocultos:
            ver = False
        hueco = recorta is not None and nombre in recorta
        for o in obs:
            o.visible_camera = ver or hueco
            o.is_holdout = hueco
    s.render.filepath = ruta
    bpy.ops.render.render(write_still=True)
    for obs in GRUPOS.values():
        for o in obs:
            o.visible_camera = True
            o.is_holdout = False


def desactiva(nombre, quitar=True):
    """Quita un grupo del render del todo (ni se ve ni da sombra)."""
    for o in GRUPOS.get(nombre, []):
        o.hide_render = quitar


def guarda_json(ruta, datos):
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    json.dump(datos, open(ruta, "w"), indent=1)


def borra(grupos):
    for g in grupos:
        for o in GRUPOS.get(g, []):
            bpy.data.objects.remove(o, do_unlink=True)
        GRUPOS[g] = []
