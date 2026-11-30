"""El laboratorio de la presentación, modelado en Blender (Cycles), en metros.

Una mesada contra la pared con las estaciones del trabajo, de izquierda a derecha:

    pizarrón · heladerita con muestras · preparación (sonicador, vidrios, micropipeta) ·
    el kit de pinzas ópticas sobre su mesa óptica · la computadora con ThorCam y los resultados

La cámara recorre las estaciones: cada VISTA es una posición de cámara con su foco.
El kit sigue las fotos y la lista de componentes de Thorlabs (EDU-OT3): columna del microscopio
sobre un poste, periscopio de dos espejos, brazo del láser en jaula, platina XYZ, controladores.
Los materiales y la luz siguen la «MESA OPTICA» de TouchDesigner: mesa negra con agujeros M6
cada 25 mm, aluminio anodizado negro, postes de acero, luz de estudio suave.

Uso (desde «pinzas ópticas/»):
    blender -b --factory-startup -P presentación/armado/laboratorio_blender.py -- kit
    blender -b --factory-startup -P presentación/armado/laboratorio_blender.py -- todas --calidad final
Escribe recursos/laboratorio/crudo_<vista>.png. Las texturas (pizarrón, pantalla, etiquetas) las
hace antes texturas_laboratorio.py.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

AQUI = os.path.dirname(os.path.abspath(__file__))
REC = os.path.join(AQUI, "..", "recursos")
TEX = os.path.join(REC, "laboratorio", "texturas")
HDRI = os.path.join(os.path.dirname(bpy.app.binary_path), "%d.%d" % bpy.app.version[:2],
                    "datafiles", "studiolights", "world", "interior.exr")

# ------------------------------------------------------------------ vistas de la cámara
# posición de la cámara, punto al que mira, distancia focal [mm], número f, punto en foco (None = donde mira)
X_PIZARRON, X_HELADERA, X_PREPARACION, X_KIT, X_COMPU = -1.75, -0.78, -0.02, 1.02, 1.98
VISTAS = {
    # abren secciones: el sujeto queda a la derecha y a la izquierda va la tarjeta con el título
    "general":       dict(cam=(0.95, -2.75, 0.98), mira=(0.90, 0.1, 0.34), lente=32, f=8, foco=(X_KIT, 0, 0.2), corr=-0.10),
    "kit_lejos":     dict(cam=(1.95, -1.42, 0.72), mira=(1.00, 0.02, 0.16), lente=45, f=11, corr=-0.14),
    "computadora":   dict(cam=(1.52, -1.00, 0.56), mira=(1.96, 0.10, 0.27), lente=40, f=4.0, corr=-0.13),
    "pizarron":      dict(cam=(-1.40, -1.95, 0.98), mira=(-1.72, 0.4, 0.98), lente=36, f=4.0, corr=-0.14),
    "kit_encendido": dict(cam=(1.95, -1.42, 0.72), mira=(1.00, 0.02, 0.16), lente=45, f=11, corr=-0.14, laser=True),
    "controladores": dict(cam=(1.50, -0.78, 0.27), mira=(1.08, -0.07, 0.075), lente=60, f=5.6, corr=-0.14, laser=True),
    "cierre":        dict(cam=(2.85, -2.3, 1.0), mira=(0.9, 0.1, 0.38), lente=35, f=4.0, foco=(X_COMPU, 0, 0.3), corr=-0.10),
    # van nítidas y a pantalla completa, con rótulos (armado/rotulos_kit.json)
    "preparacion":   dict(cam=(0.30, -1.02, 0.58), mira=(-0.13, 0.03, 0.09), lente=46, f=8, corr=0.10),
    "kit":           dict(cam=(1.80, -1.16, 0.66), mira=(0.99, 0.02, 0.185), lente=50, f=16),
    "muestra":       dict(cam=(0.685, -0.30, 0.215), mira=(0.862, 0.02, 0.128), lente=80, f=16),
    # el kit entero de frente, con las carcasas transparentes y el láser prendido: todo el camino del haz
    "radiografia":   dict(cam=(1.20, -1.06, 0.30), mira=(1.04, 0.02, 0.238), lente=48, f=16, corr=-0.13, laser=True, radiografia=True),
}


# ------------------------------------------------------------------ materiales
_MATS = {}


def mat(nombre, color=(0.8, 0.8, 0.8), metal=0.0, rug=0.5, transmision=0.0, ior=1.45, capa=0.0,
        emision=None, fuerza=1.0, textura=None, relieve=0.0, aniso=0.0):
    if nombre in _MATS:
        return _MATS[nombre]
    m = bpy.data.materials.new(nombre)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]

    def poner(entrada, valor):
        if entrada in b.inputs:
            b.inputs[entrada].default_value = valor

    poner("Base Color", (*color, 1))
    poner("Metallic", metal)
    poner("Roughness", rug)
    poner("IOR", ior)
    poner("Transmission Weight", transmision)
    poner("Coat Weight", capa)
    poner("Anisotropic", aniso)
    if emision is not None:
        poner("Emission Color", (*emision, 1))
        poner("Emission Strength", fuerza)
    if textura:
        img = nt.nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(os.path.join(TEX, textura), check_existing=True)
        img.extension = "EXTEND"
        nt.links.new(img.outputs["Color"], b.inputs["Base Color"])
        if emision is not None:
            nt.links.new(img.outputs["Color"], b.inputs["Emission Color"])
    if relieve > 0:
        ruido = nt.nodes.new("ShaderNodeTexNoise")
        ruido.inputs["Scale"].default_value = 180.0
        ruido.inputs["Detail"].default_value = 6.0
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = relieve
        bump.inputs["Distance"].default_value = 0.0005
        nt.links.new(ruido.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    _MATS[nombre] = m
    return m


def madera(nombre, oscuro, claro, escala=1.0, rug=0.50):
    """Madera con veta: ruido estirado a lo largo de x, entre dos tonos."""
    if nombre in _MATS:
        return _MATS[nombre]
    m = bpy.data.materials.new(nombre)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapa = nt.nodes.new("ShaderNodeMapping")
    mapa.inputs["Scale"].default_value = (0.9 * escala, 13 * escala, 13 * escala)
    ruido = nt.nodes.new("ShaderNodeTexNoise")
    ruido.inputs["Scale"].default_value = 5.0
    ruido.inputs["Detail"].default_value = 9.0
    ruido.inputs["Distortion"].default_value = 1.6
    rampa = nt.nodes.new("ShaderNodeValToRGB")
    rampa.color_ramp.elements[0].position, rampa.color_ramp.elements[1].position = 0.32, 0.72
    rampa.color_ramp.elements[0].color, rampa.color_ramp.elements[1].color = (*oscuro, 1), (*claro, 1)
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.12
    bump.inputs["Distance"].default_value = 0.001
    nt.links.new(coord.outputs["Object"], mapa.inputs["Vector"])
    nt.links.new(mapa.outputs["Vector"], ruido.inputs["Vector"])
    nt.links.new(ruido.outputs["Fac"], rampa.inputs["Fac"])
    nt.links.new(rampa.outputs["Color"], b.inputs["Base Color"])
    nt.links.new(ruido.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rug
    # barniz mate: con una capa brillante la mesada espeja lo blanco que tiene apoyado (quedaba un halo debajo de la piseta)
    if "Coat Weight" in b.inputs:
        b.inputs["Coat Weight"].default_value = 0.10
    if "Coat Roughness" in b.inputs:
        b.inputs["Coat Roughness"].default_value = 0.45
    _MATS[nombre] = m
    return m


def materiales():
    M = dict(
        negro=mat("anodizado negro", (0.018, 0.018, 0.020), metal=1.0, rug=0.40),
        mesa=mat("mesa óptica", (0.022, 0.022, 0.024), metal=1.0, rug=0.52, relieve=0.15),
        agujero=mat("agujero", (0.002, 0.002, 0.002), rug=0.9),
        acero=mat("acero", (0.66, 0.67, 0.69), metal=1.0, rug=0.24),
        inox=mat("acero cepillado", (0.70, 0.71, 0.72), metal=1.0, rug=0.30, aniso=0.6),
        cromo=mat("cromo", (0.80, 0.81, 0.82), metal=1.0, rug=0.12),
        rojo=mat("anodizado rojo", (0.17, 0.010, 0.013), metal=1.0, rug=0.50),
        goma=mat("goma", (0.012, 0.012, 0.012), rug=0.75),
        cable=mat("cable", (0.015, 0.015, 0.016), rug=0.55),
        vidrio=mat("vidrio", (1, 1, 1), rug=0.02, transmision=1.0, ior=1.5),
        vidrio_ambar=mat("vidrio ámbar", (0.55, 0.22, 0.03), rug=0.05, transmision=1.0, ior=1.5),
        plastico=mat("plástico blanco", (0.82, 0.82, 0.80), rug=0.38, capa=0.2),
        plastico_gris=mat("plástico gris", (0.30, 0.31, 0.33), rug=0.45),
        plastico_negro=mat("plástico negro", (0.03, 0.03, 0.032), rug=0.42),
        plastico_azul=mat("plástico azul apagado", (0.10, 0.15, 0.21), rug=0.45, capa=0.1),
        amarillo=mat("plástico amarillo", (0.62, 0.50, 0.16), rug=0.5),
        ldpe=mat("polietileno", (0.92, 0.93, 0.92), rug=0.35, transmision=0.6, ior=1.5),
        liquido=mat("suspensión", (0.93, 0.94, 0.95), rug=0.1, transmision=0.35, ior=1.34),
        agua=mat("agua", (0.96, 0.99, 1.0), rug=0.0, transmision=1.0, ior=1.333),
        mesada=madera("mesada de roble", (0.20, 0.13, 0.075), (0.40, 0.28, 0.17)),
        madera=madera("madera oscura", (0.20, 0.12, 0.07), (0.36, 0.23, 0.13), escala=1.6),
        pared=mat("pared", (0.44, 0.45, 0.45), rug=0.9, relieve=0.25),
        carton=mat("cartón", (0.55, 0.42, 0.28), rug=0.8),
        papel=mat("papel", (0.92, 0.92, 0.90), rug=0.8),
        led=mat("led verde", (0.0, 0.0, 0.0), emision=(0.2, 1.0, 0.3), fuerza=6.0),
        pantallita=mat("pantallita", (0.0, 0.0, 0.0), emision=(0.35, 0.75, 1.0), fuerza=0.55),
        luz_heladera=mat("luz heladera", (1, 1, 1), emision=(1.0, 0.97, 0.9), fuerza=14.0),
        haz=mat("haz", (0, 0, 0), emision=(1.0, 0.03, 0.02), fuerza=22.0),
        lente_azul=mat("recubrimiento", (0.75, 0.80, 1.0), rug=0.02, transmision=1.0, ior=1.5, capa=1.0),
        espejo=mat("espejo de plata", (0.96, 0.96, 0.97), metal=1.0, rug=0.02),
        dicroico=mat("dicroico", (1.0, 0.52, 0.46), rug=0.03, transmision=0.72, ior=1.5, capa=1.0),
        filtro=mat("filtro", (0.55, 0.90, 1.0), rug=0.02, transmision=0.9, ior=1.5),
    )
    return M


# ------------------------------------------------------------------ geometría básica
def _terminar(o, material, bisel, nombre):
    o.name = nombre
    o.data.materials.append(material)
    for p in o.data.polygons:
        p.use_smooth = bisel > 0
    if bisel > 0:
        b = o.modifiers.new("bisel", "BEVEL")
        b.width = bisel
        b.segments = 3
        b.limit_method = "ANGLE"
        b.angle_limit = math.radians(35)
        w = o.modifiers.new("normales", "WEIGHTED_NORMAL")
        w.keep_sharp = False
    return o


def caja(nombre, tam, pos, material, bisel=0.0008, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object
    o.scale = tam
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    return _terminar(o, material, bisel, nombre)


_EJES = {"z": (0, 0, 0), "x": (0, math.pi / 2, 0), "y": (math.pi / 2, 0, 0)}


def cilindro(nombre, r, h, pos, material, eje="z", bisel=0.0005, seg=48, r2=None):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=h, location=pos, rotation=_EJES[eje])
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r, radius2=r2, depth=h, location=pos, rotation=_EJES[eje])
    return _terminar(bpy.context.object, material, bisel, nombre)


def entre(nombre, r, a, b, material, bisel=0.0003, seg=32):
    """Cilindro del punto a al punto b."""
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg, radius=r, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return _terminar(o, material, bisel, nombre)


_PISOS = []          # rectángulos (x0, x1, y0, y1, z) de lo que hay apoyado sobre la mesada: los cables no los atraviesan


def altura_del_piso(x, y):
    return max([z for x0, x1, y0, y1, z in _PISOS if x0 <= x <= x1 and y0 <= y <= y1] or [0.0])


def cable(nombre, puntos, r, material):
    """Cable que pasa por «puntos» con una curva suave (Catmull-Rom). Después de suavizar, ningún
    punto queda por debajo de lo que tiene apoyado abajo (la mesada o la mesa óptica)."""
    P = [Vector(q) for q in puntos]
    P = [P[0]] + P + [P[-1]]
    fino = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(16):
            t = k / 16
            fino.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    fino.append(P[-1])
    for q in fino:
        q.z = max(q.z, altura_del_piso(q.x, q.y) + r + 0.0004)
    cu = bpy.data.curves.new(nombre, "CURVE")
    cu.dimensions = "3D"
    sp = cu.splines.new("POLY")
    sp.points.add(len(fino) - 1)
    for pt, q in zip(sp.points, fino):
        pt.co = (q.x, q.y, q.z, 1)
    cu.bevel_depth = r
    cu.bevel_resolution = 4
    o = bpy.data.objects.new(nombre, cu)
    bpy.context.collection.objects.link(o)
    o.data.materials.append(material)
    for spl in cu.splines:
        spl.use_smooth = True
    return o


def disco_inclinado(nombre, r, h, pos, giro_y, material):
    """Un disco (espejo, placa) girado alrededor del eje y: a 45° desvía el haz 90°."""
    bpy.ops.mesh.primitive_cylinder_add(vertices=64, radius=r, depth=h, location=pos, rotation=(0, giro_y, 0))
    return _terminar(bpy.context.object, material, 0.0004, nombre)


def fantasma():
    """Material de «radiografía»: transparente de frente y oscuro en los bordes, para ver lo de adentro."""
    if "fantasma" in _MATS:
        return _MATS["fantasma"]
    m = bpy.data.materials.new("fantasma")
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    borde = nt.nodes.new("ShaderNodeLayerWeight")
    borde.inputs["Blend"].default_value = 0.30
    pot = nt.nodes.new("ShaderNodeMath")
    pot.operation = "POWER"
    pot.inputs[1].default_value = 1.6
    mas = nt.nodes.new("ShaderNodeMath")
    mas.operation = "MULTIPLY_ADD"
    mas.inputs[1].default_value = 0.85
    mas.inputs[2].default_value = 0.07
    transparente = nt.nodes.new("ShaderNodeBsdfTransparent")
    solido = nt.nodes.new("ShaderNodeBsdfPrincipled")
    solido.inputs["Base Color"].default_value = (0.05, 0.07, 0.10, 1)
    solido.inputs["Roughness"].default_value = 0.35
    mezcla = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(borde.outputs["Facing"], pot.inputs[0])
    nt.links.new(pot.outputs[0], mas.inputs[0])
    nt.links.new(mas.outputs[0], mezcla.inputs["Fac"])
    nt.links.new(transparente.outputs[0], mezcla.inputs[1])
    nt.links.new(solido.outputs[0], mezcla.inputs[2])
    nt.links.new(mezcla.outputs[0], out.inputs["Surface"])
    _MATS["fantasma"] = m
    return m


def luz_en_el_aire(nombre, color, fuerza, opacidad):
    """Un haz dibujado: emite y deja ver lo que tiene detrás."""
    if nombre in _MATS:
        return _MATS[nombre]
    m = bpy.data.materials.new(nombre)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*color, 1)
    e.inputs["Strength"].default_value = fuerza
    t = nt.nodes.new("ShaderNodeBsdfTransparent")
    mezcla = nt.nodes.new("ShaderNodeMixShader")
    mezcla.inputs["Fac"].default_value = opacidad
    nt.links.new(t.outputs[0], mezcla.inputs[1])
    nt.links.new(e.outputs[0], mezcla.inputs[2])
    nt.links.new(mezcla.outputs[0], out.inputs["Surface"])
    _MATS[nombre] = m
    return m


def plano_imagen(nombre, ancho, alto, pos, rot, material):
    """Un rectángulo con UV de 0 a 1 para pegarle una textura. Sin rotar, mira hacia −y."""
    bpy.ops.mesh.primitive_plane_add(size=1, location=pos, rotation=rot)
    o = bpy.context.object
    o.name = nombre
    o.scale = (ancho, alto, 1)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(material)
    return o


def haz_dibujado(nombre, tramos, color, fuerza, r_ref, pasos=12):
    """Un haz que cambia a lo largo del camino. tramos: [(desde, hasta, radio al entrar, radio al salir,
    fracción de la potencia que queda)]. La intensidad dibujada es potencia / área: donde el haz se
    angosta brilla más y se ve más denso; donde se ensancha, se apaga y se vuelve más transparente.
    Está exagerado a propósito (y los radios también) para que se vea qué hace cada lente y cada espejo."""
    for desde, hasta, r_a, r_b, potencia in tramos:
        desde, hasta = Vector(desde), Vector(hasta)
        n = 1 if abs(r_a - r_b) < 1e-6 else pasos
        for k in range(n):
            t0, t1 = k / n, (k + 1) / n
            r0, r1 = r_a + (r_b - r_a) * t0, r_a + (r_b - r_a) * t1
            medio = max(0.5 * (r0 + r1), 0.0004)
            inten = min(potencia * (r_ref / medio) ** 1.25, 9.0)
            opacidad = min(0.95, 0.18 + 0.75 * min(inten, 1.03))
            m = luz_en_el_aire("%s %.2f" % (nombre, inten), color, fuerza * inten, opacidad)
            cono_entre(nombre, desde.lerp(hasta, t0), desde.lerp(hasta, t1), max(r0, 0.00035), max(r1, 0.00035), m)


# ------------------------------------------------------------------ el kit de pinzas ópticas
def kit(M, bx, by, laser=False, radiografia=False):
    """Kit EDU-OT3 sobre su mesa óptica de 60 × 30 cm, centrada en (bx, by). La mesada está en z = 0."""
    z0 = 0.012                                    # la mesa óptica apoya sobre patas de goma
    T = z0 + 0.0127                               # cara de arriba de la mesa óptica

    def p(x, y, z):
        return (bx + x, by + y, T + z)

    _PISOS.append((bx - 0.30, bx + 0.30, by - 0.15, by + 0.15, T))
    # en la radiografía, las carcasas de la columna y del periscopio se vuelven transparentes
    N = fantasma() if radiografia else M["negro"]

    # --- la mesa óptica: negra, con agujeros M6 cada 25 mm, manijas y patas
    caja("mesa óptica", (0.60, 0.30, 0.0127), (bx, by, z0 + 0.00635), M["mesa"], bisel=0.0015)
    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0031, depth=0.0006, location=p(-0.2875, -0.1375, 0.0001))
    ag = _terminar(bpy.context.object, M["agujero"], 0, "agujeros")
    for eje, n in ((0, 24), (1, 12)):
        a = ag.modifiers.new("fila%d" % eje, "ARRAY")
        a.use_relative_offset, a.use_constant_offset = False, True
        a.constant_offset_displace = (0.025, 0, 0) if eje == 0 else (0, 0.025, 0)
        a.count = n
    for sx in (-1, 1):
        for sy in (-1, 1):
            cilindro("pata", 0.014, z0, (bx + sx * 0.27, by + sy * 0.125, z0 / 2), M["goma"], bisel=0.001)
        cilindro("manija", 0.006, 0.18, p(sx * 0.288, 0, 0.032), M["negro"], eje="y")
        for sy in (-1, 1):
            cilindro("manija pie", 0.006, 0.032, p(sx * 0.288, sy * 0.09, 0.016), M["negro"])

    xo, yo = -0.165, 0.0                          # eje óptico del microscopio (vertical)
    yp = yo + 0.064                               # el poste, detrás

    def placa(nombre, pos, eje="z", grueso=0.009, material=None):
        tam = (0.041, 0.041, grueso) if eje == "z" else (grueso, 0.041, 0.041)
        return caja(nombre, tam, pos, material or M["negro"], bisel=0.0012)

    def abrazadera(z):
        caja("abrazadera", (0.046, 0.094, 0.019), p(xo, (yo + yp) / 2 + 0.012, z), M["negro"], bisel=0.002)
        cilindro("tornillo", 0.004, 0.006, p(xo + 0.026, yp, z), M["acero"], eje="x")

    # --- el poste amortiguado
    cilindro("poste", 0.019, 0.37, p(xo, yp, 0.185), M["acero"], bisel=0.001, seg=64)
    cilindro("poste base", 0.031, 0.012, p(xo, yp, 0.006), M["acero"], bisel=0.002, seg=64)
    cilindro("poste tapa", 0.0195, 0.006, p(xo, yp, 0.373), M["negro"], bisel=0.001, seg=64)

    # --- LED, abajo, apuntando hacia arriba
    cilindro("led cuerpo", 0.0152, 0.05, p(xo, yo, 0.035), M["negro"], seg=64)
    for k in range(7):
        cilindro("led aleta", 0.020, 0.0018, p(xo, yo, 0.014 + k * 0.005), M["negro"], bisel=0.0003, seg=64)
    cilindro("led tubo", 0.0152, 0.024, p(xo, yo, 0.074), M["negro"], seg=64)
    cilindro("difusor", 0.0115, 0.001, p(xo, yo, 0.0862), M["papel"], bisel=0)
    placa("placa led", p(xo, yo, 0.058))
    abrazadera(0.058)

    # --- objetivo 63×, apuntando hacia abajo; la muestra queda en z = 0.108
    zm = 0.108
    cromo = N if radiografia else M["cromo"]
    cilindro("objetivo punta", 0.0115, 0.016, p(xo, yo, zm + 0.0095), cromo, r2=0.0042, seg=64)
    cilindro("objetivo lente", 0.0030, 0.0006, p(xo, yo, zm + 0.0012), M["vidrio"], bisel=0, seg=32)
    cilindro("objetivo cuerpo", 0.0118, 0.024, p(xo, yo, zm + 0.0295), cromo, seg=64)
    cilindro("objetivo banda", 0.0121, 0.003, p(xo, yo, zm + 0.024), M["plastico_azul"], bisel=0.0002, seg=64)
    cilindro("objetivo anillo", 0.0135, 0.010, p(xo, yo, zm + 0.0465), M["negro"], seg=64)
    placa("placa objetivo", p(xo, yo, zm + 0.056), material=N)
    abrazadera(zm + 0.056)

    # --- cubo con el espejo dicroico
    zc = 0.215
    caja("cubo dicroico", (0.051, 0.051, 0.051), p(xo, yo, zc), N, bisel=0.002)
    if not radiografia:
        cilindro("cubo tapa", 0.019, 0.003, p(xo, yo - 0.0262, zc), M["plastico_negro"], eje="y", bisel=0.0006)
    cilindro("cubo tubo abajo", 0.0152, 0.022, p(xo, yo, zc - 0.0365), N, seg=64)
    # adentro: la placa dicroica a 45° (refleja el rojo hacia abajo, deja pasar la luz blanca hacia arriba)
    caja("dicroico", (0.036, 0.025, 0.0011), p(xo, yo, zc), M["dicroico"], bisel=0, rot=(0, -math.pi / 4, 0))

    # --- lente de tubo, filtro y cámara
    cilindro("tubo lente", 0.0152, 0.070, p(xo, yo, zc + 0.0605), N, seg=64)
    cilindro("filtro", 0.0115, 0.002, p(xo, yo, zc + 0.045), M["filtro"], bisel=0.0003, seg=64)
    cilindro("lente de tubo", 0.0115, 0.0045, p(xo, yo, zc + 0.070), M["lente_azul"], bisel=0.0016, seg=64)
    placa("placa tubo", p(xo, yo, zc + 0.034), material=N)
    placa("placa cámara", p(xo, yo, zc + 0.094), grueso=0.0127)
    abrazadera(zc + 0.094)
    cilindro("tubo cámara", 0.0152, 0.030, p(xo, yo, zc + 0.115), M["negro"], seg=64)
    caja("cámara", (0.050, 0.050, 0.034), p(xo, yo, zc + 0.147), M["negro"], bisel=0.0025)
    caja("cámara franja", (0.0505, 0.0505, 0.004), p(xo, yo, zc + 0.160), M["rojo"], bisel=0.0005)
    cilindro("cámara conector", 0.006, 0.012, p(xo, yo + 0.012, zc + 0.170), M["plastico_negro"])
    # el cable de la cámara baja por detrás de la columna y sigue por la mesada, detrás de la mesa óptica, hasta la computadora
    cable("cable usb", [p(xo, yo + 0.012, zc + 0.176), p(xo + 0.004, yo + 0.06, zc + 0.205), p(xo + 0.015, yo + 0.125, zc + 0.12),
                        p(xo + 0.03, yo + 0.175, 0.03), (bx + xo + 0.09, by + 0.20, 0.004), (bx + 0.10, by + 0.23, 0.004),
                        (bx + 0.50, by + 0.25, 0.004), (bx + 0.85, by + 0.22, 0.004)], 0.0022, M["cable"])
    for sx in (-1, 1):
        for sy in (-1, 1):
            cilindro("varilla", 0.003, 0.155, p(xo + sx * 0.015, yo + sy * 0.015, zc + 0.022), M["acero"], bisel=0.0003, seg=20)

    # --- periscopio: dos espejos a 45° que suben el haz hasta el cubo
    xe, zl = xo + 0.100, 0.125                    # x de los espejos, altura del brazo del láser
    cilindro("tubo al cubo", 0.0152, 0.046, p(xo + 0.0485, yo, zc), N, eje="x", seg=64)
    d45 = 0.003 * math.sqrt(0.5)                 # medio espesor del espejo, a lo largo de su normal
    disco_inclinado("espejo de arriba vidrio", 0.0127, 0.006, p(xe + d45, yo, zc + d45), math.pi / 4, M["espejo"])
    disco_inclinado("espejo de abajo vidrio", 0.0127, 0.006, p(xe - d45, yo, zl - d45), math.pi / 4, M["espejo"])
    for nombre, z, perilla in (("espejo de arriba", zc, 1), ("espejo de abajo", zl, -1)):
        caja(nombre, (0.056, 0.050, 0.056), p(xe, yo, z), N, bisel=0.003)
        cilindro("perilla", 0.0055, 0.014, p(xe + 0.016, yo - 0.012, z + perilla * 0.035), M["acero"], bisel=0.0008)
        cilindro("perilla", 0.0055, 0.014, p(xe + 0.035, yo + 0.012, z + perilla * 0.016), M["acero"], eje="x", bisel=0.0008)
    cilindro("tubo entre espejos", 0.0152, zc - zl - 0.056, p(xe, yo, (zc + zl) / 2), N, seg=64)

    # --- brazo del láser: jaula horizontal con el expansor de haz
    x_fin = xo + 0.430                           # el láser, sobre la mesa óptica (que llega hasta x = 0.30)
    for sy in (-1, 1):
        for sz in (-1, 1):
            cilindro("varilla láser", 0.003, x_fin - xe - 0.02, p((xe + x_fin) / 2 + 0.008, yo + sy * 0.015, zl + sz * 0.015),
                     M["acero"], eje="x", bisel=0.0003, seg=20)
    for nombre, x, r_lente in (("placa lente 100", xo + 0.235, 0.0115), ("placa lente 20", xo + 0.355, 0.0058)):
        placa(nombre, p(x, yo, zl), eje="x")
        cilindro("lente", r_lente, 0.004, p(x, yo, zl), M["lente_azul"], eje="x", bisel=0.0012, seg=48)
        cilindro("aro", r_lente + 0.003, 0.0095, p(x, yo, zl), M["plastico_negro"], eje="x", bisel=0.0005)
    placa("placa soporte", p(xo + 0.165, yo, zl), eje="x", grueso=0.0127)
    # soporte del brazo: poste de 1/2" en su portaposte, con horquilla
    xs = xo + 0.165
    cilindro("portaposte", 0.0125, 0.060, p(xs, yo, 0.030), M["negro"], bisel=0.001)
    cilindro("poste fino", 0.00635, 0.050, p(xs, yo, 0.082), M["acero"], bisel=0.0004)
    caja("horquilla", (0.028, 0.075, 0.007), p(xs, yo - 0.022, 0.0035), M["negro"], bisel=0.002)
    cilindro("tornillo horquilla", 0.005, 0.006, p(xs, yo - 0.045, 0.009), M["acero"])
    # el láser: diodo en su tubo colimador, en una montura con ajuste de inclinación
    placa("montura láser", p(x_fin - 0.012, yo, zl), eje="x", grueso=0.011)
    caja("montura láser atrás", (0.011, 0.052, 0.052), p(x_fin + 0.004, yo, zl), M["negro"], bisel=0.002)
    for sy, sz in ((1, 1), (-1, -1)):
        cilindro("perilla láser", 0.0055, 0.018, p(x_fin + 0.018, yo + sy * 0.018, zl + sz * 0.018), M["acero"], eje="x", bisel=0.0008)
    cilindro("colimador", 0.0075, 0.050, p(x_fin - 0.005, yo, zl), M["negro"], eje="x")
    cilindro("diodo", 0.0045, 0.012, p(x_fin + 0.026, yo, zl), M["acero"], eje="x")
    cilindro("pedestal láser", 0.0127, zl - 0.030, p(x_fin, yo, (zl - 0.030) / 2), M["acero"], bisel=0.001, seg=64)
    caja("horquilla láser", (0.028, 0.075, 0.007), p(x_fin, yo - 0.022, 0.0035), M["negro"], bisel=0.002)
    cilindro("tornillo horquilla", 0.005, 0.006, p(x_fin, yo - 0.045, 0.009), M["acero"])

    # --- platina XYZ con el portaobjetos
    xs_, ys_ = xo - 0.088, yo
    caja("platina base", (0.090, 0.076, 0.008), p(xs_, ys_, 0.004), M["negro"], bisel=0.0015)
    caja("platina x", (0.061, 0.061, 0.019), p(xs_, ys_, 0.0175), M["negro"], bisel=0.0015)
    caja("platina y", (0.061, 0.061, 0.019), p(xs_, ys_, 0.0375), M["negro"], bisel=0.0015)
    caja("escuadra", (0.010, 0.061, 0.066), p(xs_ - 0.0255, ys_, 0.080), M["negro"], bisel=0.0015)
    caja("platina z", (0.019, 0.061, 0.061), p(xs_ - 0.011, ys_, 0.0775), M["negro"], bisel=0.0015)
    caja("brazo soporte", (0.040, 0.050, 0.008), p(xs_ + 0.016, ys_, zm - 0.006), M["negro"], bisel=0.0012)
    for sy in (-1, 1):
        caja("riel", (0.120, 0.005, 0.003), p(xs_ + 0.090, ys_ + sy * 0.0145, zm - 0.0025), M["negro"], bisel=0.0006)
    caja("riel fin", (0.005, 0.034, 0.003), p(xs_ + 0.1525, ys_, zm - 0.0025), M["negro"], bisel=0.0006)
    caja("portaobjetos", (0.076, 0.026, 0.001), p(xo + 0.004, yo, zm - 0.0005), M["vidrio"], bisel=0.0002)
    caja("portaobjetos banda", (0.017, 0.026, 0.00004), p(xo + 0.0335, yo, zm + 0.00003), M["papel"], bisel=0)       # la banda esmerilada para rotular
    cilindro("gota", 0.0078, 0.00012, p(xo, yo, zm + 0.00002), M["liquido"], bisel=0, seg=48)
    caja("cubreobjetos", (0.018, 0.018, 0.0002), p(xo, yo, zm + 0.0001), M["vidrio"], bisel=0)
    cilindro("motor x", 0.0085, 0.105, p(xs_ - 0.083, ys_, 0.0175), M["negro"], eje="x", bisel=0.001)
    cilindro("motor x aro", 0.0088, 0.006, p(xs_ - 0.034, ys_, 0.0175), M["acero"], eje="x", bisel=0.0005)
    cilindro("motor y", 0.0085, 0.105, p(xs_, ys_ - 0.083, 0.0375), M["negro"], eje="y", bisel=0.001)
    cilindro("motor y aro", 0.0088, 0.006, p(xs_, ys_ - 0.034, 0.0375), M["acero"], eje="y", bisel=0.0005)
    cilindro("perilla z eje", 0.003, 0.022, p(xs_ - 0.011, ys_, 0.119), M["acero"])
    cilindro("perilla z", 0.009, 0.016, p(xs_ - 0.011, ys_, 0.136), M["plastico_negro"], bisel=0.0015)

    # --- controladores, adelante: dos de motores, el del láser y el del LED
    def cubo_k(nombre, x, y, ancho=0.060):
        caja(nombre, (ancho, 0.060, 0.046), p(x, y, 0.025), M["rojo"], bisel=0.002)
        caja(nombre + " base", (ancho + 0.012, 0.066, 0.004), p(x, y, 0.002), M["negro"], bisel=0.001)
        caja(nombre + " panel", (ancho - 0.006, 0.054, 0.002), p(x, y, 0.0485), M["plastico_negro"], bisel=0.0005)
        caja(nombre + " pantalla", (0.026, 0.014, 0.0006), p(x - 0.008, y + 0.012, 0.0497), M["pantallita"], bisel=0)
        cilindro(nombre + " rueda", 0.008, 0.008, p(x + 0.012, y - 0.010, 0.0535), M["plastico_negro"], bisel=0.0012)
        cilindro(nombre + " led", 0.0012, 0.0006, p(x - 0.018, y - 0.016, 0.0497), M["led"], bisel=0)

    cubo_k("motor 1", 0.005, -0.105)
    cubo_k("motor 2", 0.080, -0.105)
    cubo_k("controlador láser", 0.180, -0.105, ancho=0.075)
    caja("controlador led", (0.060, 0.047, 0.046), p(-0.245, -0.108, 0.023), M["plastico_negro"], bisel=0.002)
    cilindro("led perilla", 0.007, 0.010, p(-0.245, -0.108, 0.051), M["plastico_negro"], bisel=0.0012)
    # cables: motores → controladores, láser → su controlador, LED → el suyo
    cable("cable motor x", [p(xs_ - 0.136, ys_, 0.0175), p(xs_ - 0.165, ys_ - 0.05, 0.004), p(-0.20, -0.07, 0.003),
                            p(-0.06, -0.07, 0.003), p(0.005, -0.075, 0.02)], 0.002, M["cable"])
    cable("cable motor y", [p(xs_, ys_ - 0.136, 0.0375), p(xs_ + 0.03, ys_ - 0.17, 0.004), p(0.04, -0.06, 0.003),
                            p(0.080, -0.075, 0.02)], 0.002, M["cable"])
    cable("cable láser", [p(x_fin + 0.032, yo, zl), p(x_fin + 0.05, yo - 0.02, zl - 0.02), p(x_fin + 0.035, yo - 0.055, zl - 0.07),
                          p(x_fin + 0.01, yo - 0.085, 0.006), p(0.215, -0.085, 0.004), p(0.180, -0.078, 0.02)], 0.002, M["cable"])
    cable("cable led", [p(xo, yo - 0.016, 0.02), p(xo - 0.03, yo - 0.06, 0.004), p(-0.245, -0.07, 0.003), p(-0.245, -0.085, 0.02)],
          0.0018, M["cable"])

    # --- el haz, solo si el láser está prendido
    fino = 0.0011                                 # radio del haz al salir del colimador (exagerado)
    ancho = 5 * fino                              # después del expansor: f2 / f1 = 100 / 20 = 5 veces más ancho
    if laser:
        x1, xf, x2 = xo + 0.355, xo + 0.335, xo + 0.235      # lente de 20 mm, su foco y lente de 100 mm
        z_obj = zm + 0.052                                    # por donde entra al objetivo
        haz_dibujado("haz", [
            (p(x_fin - 0.03, yo, zl), p(x1, yo, zl), fino, fino, 1.0),        # sale fino y colimado
            (p(x1, yo, zl), p(xf, yo, zl), fino, 0.0, 1.0),                   # la lente de 20 mm lo enfoca en un punto
            (p(xf, yo, zl), p(x2, yo, zl), 0.0, ancho, 1.0),                  # se abre hasta la lente de 100 mm
            (p(x2, yo, zl), p(xe, yo, zl), ancho, ancho, 1.0),                # que lo colima: ancho y tenue
            (p(xe, yo, zl), p(xe, yo, zc), ancho, ancho, 0.85),               # primer espejo: lo sube
            (p(xe, yo, zc), p(xo, yo, zc), ancho, ancho, 0.72),               # segundo espejo: lo lleva al cubo
            (p(xo, yo, zc), p(xo, yo, z_obj), ancho, ancho, 0.60),            # el dicroico lo manda hacia abajo
            (p(xo, yo, z_obj), p(xo, yo, zm), ancho * 0.9, 0.0, 0.60),        # el objetivo lo enfoca en la muestra
            (p(xo, yo, zm), p(xo, yo, zm - 0.014), 0.0, 0.0035, 0.35),        # y sigue de largo, abriéndose
        ], (1.0, 0.03, 0.02), 9.0, fino)
    if radiografia:
        # la luz blanca: del LED a la muestra, del objetivo (colimada) a la lente de tubo, que forma la imagen en la cámara
        blanco = 0.0048
        haz_dibujado("luz blanca", [
            (p(xo, yo, 0.088), p(xo, yo, zm), 0.0095, 0.0022, 0.5),
            (p(xo, yo, zm), p(xo, yo, zm + 0.052), 0.0008, blanco, 1.0),
            (p(xo, yo, zm + 0.052), p(xo, yo, zc + 0.070), blanco, blanco, 1.0),
            (p(xo, yo, zc + 0.070), p(xo, yo, zc + 0.132), blanco, 0.0007, 1.0),
        ], (1.0, 0.82, 0.36), 0.95, blanco)


# ------------------------------------------------------------------ la sala
def sala(M):
    caja("mesada", (5.6, 0.90, 0.04), (0.1, 0.0, -0.02), M["mesada"], bisel=0.004)
    caja("mesada frente", (5.6, 0.02, 0.10), (0.1, -0.44, -0.07), M["madera"], bisel=0.002)
    caja("pared", (9.0, 0.05, 3.2), (0.1, 0.475, 1.0), M["pared"], bisel=0)
    caja("zócalo", (5.6, 0.012, 0.08), (0.1, 0.444, 0.04), M["plastico"], bisel=0.002)
    caja("piso", (9.0, 6.0, 0.05), (0.1, -2.0, -0.95), M["plastico_gris"], bisel=0)


def luces():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("mundo")
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    fondo = nt.nodes["Background"]
    if os.path.exists(HDRI):
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(HDRI)
        coord = nt.nodes.new("ShaderNodeTexCoord")
        mapa = nt.nodes.new("ShaderNodeMapping")
        mapa.inputs["Rotation"].default_value = (0, 0, math.radians(110))
        nt.links.new(coord.outputs["Generated"], mapa.inputs["Vector"])
        nt.links.new(mapa.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], fondo.inputs["Color"])
    fondo.inputs["Strength"].default_value = 0.20
    sc.world = w

    def area(nombre, pos, mira, potencia, tam, color=(1, 1, 1)):
        d = bpy.data.lights.new(nombre, "AREA")
        d.energy, d.color, d.shape, d.size, d.size_y = potencia, color, "RECTANGLE", tam[0], tam[1]
        o = bpy.data.objects.new(nombre, d)
        o.location = pos
        bpy.context.collection.objects.link(o)
        o.rotation_euler = (Vector(mira) - Vector(pos)).to_track_quat("-Z", "Y").to_euler()

    # una ventana grande arriba a la izquierda (luz de día suave) y un relleno frío desde la derecha
    area("ventana", (-2.9, -2.0, 2.2), (0.3, 0.1, 0.1), 560, (2.0, 1.4), (1.0, 0.93, 0.84))
    area("relleno", (3.6, -2.4, 1.6), (0.8, 0.1, 0.2), 38, (2.0, 1.4), (0.86, 0.92, 1.0))
    area("cenital", (0.6, -0.3, 2.2), (0.6, 0.0, 0.0), 30, (3.0, 0.6), (1.0, 1.0, 1.0))


def camara(v):
    cam = bpy.data.cameras.new("cámara")
    cam.lens, cam.sensor_width = v["lente"], 36
    cam.clip_start, cam.clip_end = 0.01, 60
    o = bpy.data.objects.new("cámara", cam)
    bpy.context.collection.objects.link(o)
    o.location = v["cam"]
    o.rotation_euler = (Vector(v["mira"]) - Vector(v["cam"])).to_track_quat("-Z", "Y").to_euler()
    cam.dof.use_dof = True
    cam.dof.focus_distance = (Vector(v.get("foco") or v["mira"]) - Vector(v["cam"])).length
    cam.dof.aperture_fstop = v["f"]
    cam.shift_x = v.get("corr", 0.0)        # corre el cuadro sin cambiar la perspectiva (negativo: la escena va a la derecha)
    bpy.context.scene.camera = o


def escena(nombre, prueba):
    v = VISTAS[nombre]
    _MATS.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        pr = bpy.context.preferences.addons["cycles"].preferences
        pr.compute_device_type = "OPTIX"
        pr.get_devices()
        for d in pr.devices:
            d.use = d.type == "OPTIX"
        sc.cycles.device = "GPU"
    except Exception as ex:
        print("sin GPU:", ex)
    sc.cycles.samples = 96 if prueba else 280
    sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 12
    sc.cycles.transparent_max_bounces = 32
    sc.render.resolution_x, sc.render.resolution_y = (1280, 720) if prueba else (1920, 1080)
    sc.render.image_settings.file_format = "PNG"
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.exposure = -0.2
    try:
        sc.view_settings.look = "AgX - Medium High Contrast"
    except Exception:
        pass
    M = materiales()
    sala(M)
    luces()
    _PISOS.clear()
    kit(M, X_KIT, 0.02, laser=v.get("laser", False), radiografia=v.get("radiografia", False))
    for extra in (pizarron, heladera, preparacion, computadora):
        extra(M)
    camara(v)
    sal = os.path.join(REC, "laboratorio", f"crudo_{nombre}{'_prueba' if prueba else ''}.png")
    sc.render.filepath = sal
    bpy.ops.render.render(write_still=True)
    print("ESCRITO", sal)


# ------------------------------------------------------------------ piezas chicas que se repiten
def cono_entre(nombre, a, b, r1, r2, material, seg=40):
    a, b = Vector(a), Vector(b)
    d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=seg, radius1=r1, radius2=r2, depth=d.length, location=(a + b) / 2)
    o = bpy.context.object
    o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
    return _terminar(o, material, 0.0003, nombre)


def tubo_ensayo(M, x, y, z, alto=0.075, r=0.006, nivel=0.55, tapa=None):
    """Tubo de vidrio parado con la suspensión lechosa adentro. (x, y, z) es el fondo."""
    cilindro("tubo", r, alto, (x, y, z + alto / 2 + r * 0.5), M["vidrio"], bisel=0.0004, seg=24)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, radius=r, location=(x, y, z + r))
    _terminar(bpy.context.object, M["vidrio"], 0, "tubo fondo")
    if nivel > 0:
        cilindro("suspensión", r * 0.80, alto * nivel, (x, y, z + r + alto * nivel / 2), M["liquido"], bisel=0, seg=20)
    if tapa:
        cilindro("tapa", r * 1.15, 0.008, (x, y, z + alto + r * 0.5 + 0.003), tapa, bisel=0.001, seg=24)


def gradilla(M, x, y, z, nx, ny, paso=0.020, alto=0.055, niveles=None):
    """Gradilla de plástico con nx × ny tubos."""
    w, d = nx * paso + 0.012, ny * paso + 0.012
    for zz in (0.004, alto):
        caja("gradilla", (w, d, 0.004), (x, y, z + zz), M["plastico_azul"], bisel=0.001)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cilindro("gradilla pata", 0.003, alto, (x + sx * (w / 2 - 0.006), y + sy * (d / 2 - 0.006), z + alto / 2), M["plastico_azul"], bisel=0)
    rng = random.Random(int(1000 * abs(x) + 17))
    for i in range(nx):
        for j in range(ny):
            if rng.random() < 0.82:
                tubo_ensayo(M, x + (i - (nx - 1) / 2) * paso, y + (j - (ny - 1) / 2) * paso, z + 0.006,
                            nivel=rng.uniform(0.3, 0.7) if niveles is None else niveles, tapa=M["plastico"] if rng.random() < 0.5 else None)


def frasco(M, x, y, z, r, alto, material, tapa, etiqueta=None):
    cilindro("frasco", r, alto, (x, y, z + alto / 2), material, bisel=0.004, seg=48)
    cilindro("frasco cuello", r * 0.45, 0.02, (x, y, z + alto + 0.008), material, bisel=0.001, seg=32)
    cilindro("frasco tapa", r * 0.52, 0.018, (x, y, z + alto + 0.024), tapa, bisel=0.002, seg=32)
    if etiqueta:
        cilindro("etiqueta", r + 0.0004, alto * 0.5, (x, y, z + alto * 0.45), M["papel"], bisel=0, seg=48)
        plano_imagen("etiqueta texto", r * 1.5, alto * 0.42, (x, y - r - 0.0008, z + alto * 0.45), (math.pi / 2, 0, 0),
                     mat("etiqueta " + etiqueta, rug=0.7, textura=f"etiqueta_{etiqueta}.png"))


# ------------------------------------------------------------------ las otras estaciones
def pizarron(M):
    x, y, z, w, h = X_PIZARRON, 0.447, 1.03, 1.65, 1.02
    caja("pizarrón marco", (w + 0.07, 0.03, h + 0.07), (x, y - 0.013, z), M["madera"], bisel=0.004)
    plano_imagen("pizarrón", w, h, (x, y - 0.0288, z), (math.pi / 2, 0, 0), mat("pizarra", rug=0.86, textura="pizarron.png"))
    caja("repisa de tizas", (w + 0.07, 0.07, 0.016), (x, y - 0.058, z - h / 2 - 0.035), M["madera"], bisel=0.003)
    zr = z - h / 2 - 0.027
    for k, (dx, m) in enumerate(((-0.42, "papel"), (-0.33, "amarillo"), (-0.26, "papel"), (0.31, "papel"))):
        cilindro("tiza", 0.0055, 0.07 - 0.012 * k, (x + dx, y - 0.060 + 0.006 * (k % 2), zr + 0.0055), M[m], eje="x", bisel=0.0006, seg=20)
    caja("borrador", (0.13, 0.05, 0.022), (x + 0.52, y - 0.058, zr + 0.011), M["madera"], bisel=0.003)
    caja("borrador fieltro", (0.13, 0.05, 0.012), (x + 0.52, y - 0.058, zr + 0.028), M["plastico_gris"], bisel=0.002)
    # sobre la mesada, debajo del pizarrón: el cuaderno de laboratorio y los anteojos de seguridad
    caja("cuaderno", (0.21, 0.29, 0.016), (x + 0.15, -0.05, 0.008), M["plastico_negro"], bisel=0.002, rot=(0, 0, 0.25))
    caja("cuaderno hojas", (0.20, 0.28, 0.012), (x + 0.152, -0.05, 0.0085), M["papel"], bisel=0.0005, rot=(0, 0, 0.25))
    cilindro("lapicera", 0.004, 0.14, (x + 0.34, -0.10, 0.004), M["plastico_azul"], eje="x", bisel=0.0008, seg=16)
    caja("anteojos", (0.15, 0.045, 0.05), (x - 0.25, 0.02, 0.025), mat("anteojos", (0.04, 0.16, 0.10), rug=0.05, transmision=0.7), bisel=0.012, rot=(0, 0, -0.3))


def heladera(M):
    x, y, w, d, h, g = X_HELADERA, 0.19, 0.46, 0.44, 0.52, 0.028
    yf = y - d / 2                                              # el frente
    caja("heladera atrás", (w, g, h), (x, y + d / 2 - g / 2, h / 2 + 0.012), M["plastico"], bisel=0.004)
    for sx in (-1, 1):
        caja("heladera lado", (g, d, h), (x + sx * (w / 2 - g / 2), y, h / 2 + 0.012), M["plastico"], bisel=0.004)
    for zz in (0.012 + g / 2, h + 0.012 - g / 2):
        caja("heladera tapa", (w, d, g), (x, y, zz), M["plastico"], bisel=0.004)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cilindro("heladera pata", 0.015, 0.012, (x + sx * 0.19, y + sy * 0.17, 0.006), M["goma"], bisel=0.001)
    caja("luz", (w - 0.12, 0.02, 0.006), (x, y + 0.06, h - g + 0.008), M["luz_heladera"], bisel=0)
    caja("estante", (w - 2 * g - 0.004, d - g - 0.03, 0.004), (x, y - 0.005, 0.25), M["vidrio"], bisel=0.0008)
    # adentro: gradillas con tubos de muestra y frascos
    gradilla(M, x - 0.08, y - 0.02, 0.252, 5, 2, niveles=0.6)
    gradilla(M, x + 0.07, y + 0.03, 0.04, 4, 3)
    frasco(M, x + 0.13, y - 0.06, 0.252, 0.026, 0.085, M["vidrio"], M["plastico_azul"])
    frasco(M, x - 0.12, y - 0.03, 0.04, 0.030, 0.10, M["vidrio_ambar"], M["plastico"])
    # la puerta, abierta hacia la izquierda
    ang = math.radians(108)
    bx, by_ = x - w / 2, yf
    cx, cy = bx + (w / 2) * math.cos(ang), by_ - (w / 2) * math.sin(ang)
    caja("puerta", (w, 0.034, h), (cx, cy, h / 2 + 0.012), M["plastico"], bisel=0.006, rot=(0, 0, -ang))
    nx, ny = math.sin(ang), math.cos(ang)                      # hacia adentro de la puerta
    caja("puerta estante", (w - 0.08, 0.06, 0.07), (cx + nx * 0.045, cy + ny * 0.045, 0.16), M["ldpe"], bisel=0.003, rot=(0, 0, -ang))
    plano_imagen("cartel muestras", 0.20, 0.10, (cx - nx * 0.0178, cy - ny * 0.0178, 0.36), (math.pi / 2, 0, math.pi - ang),
                 mat("cartel", rug=0.7, textura="etiqueta_muestras.png"))


def preparacion(M):
    x = X_PREPARACION
    # --- el sonicador: batea de acero con agua, panel al frente, la tapa apoyada contra la pared
    sx_, sy_, w, d, h = x - 0.24, 0.14, 0.30, 0.20, 0.20
    caja("sonicador", (w, d, 0.11), (sx_, sy_, 0.012 + 0.055), M["inox"], bisel=0.004)
    for sgn in (-1, 1):
        caja("sonicador pared", (0.012, d, h - 0.11), (sx_ + sgn * (w / 2 - 0.006), sy_, 0.122 + (h - 0.11) / 2), M["inox"], bisel=0.002)
        caja("sonicador pared", (w, 0.012, h - 0.11), (sx_, sy_ + sgn * (d / 2 - 0.006), 0.122 + (h - 0.11) / 2), M["inox"], bisel=0.002)
    caja("sonicador agua", (w - 0.026, d - 0.026, 0.066), (sx_, sy_, 0.122 + 0.033), M["agua"], bisel=0)
    for sgn in (-1, 1):
        for sg2 in (-1, 1):
            cilindro("sonicador pata", 0.012, 0.012, (sx_ + sgn * 0.12, sy_ + sg2 * 0.07, 0.006), M["goma"], bisel=0.001)
    caja("sonicador panel", (0.20, 0.004, 0.06), (sx_, sy_ - d / 2 - 0.002, 0.065), M["plastico_negro"], bisel=0.001)
    caja("sonicador display", (0.05, 0.002, 0.022), (sx_ - 0.05, sy_ - d / 2 - 0.0045, 0.068), M["pantallita"], bisel=0)
    for dx in (0.02, 0.065):
        cilindro("sonicador perilla", 0.011, 0.012, (sx_ + dx, sy_ - d / 2 - 0.009, 0.066), M["plastico_gris"], eje="y", bisel=0.0015)
    cilindro("sonicador led", 0.002, 0.002, (sx_ - 0.085, sy_ - d / 2 - 0.0045, 0.086), M["led"], eje="y", bisel=0)
    # adentro, un vaso con los portaobjetos parados
    cilindro("vaso baño", 0.034, 0.085, (sx_ + 0.03, sy_, 0.125 + 0.0425), M["vidrio"], bisel=0.002, seg=48)
    for k in range(5):
        caja("porta en baño", (0.001, 0.026, 0.076), (sx_ + 0.012 + k * 0.009, sy_, 0.170), M["vidrio"], bisel=0, rot=(0, 0.10, 0))
    caja("sonicador tapa", (w + 0.006, 0.004, d + 0.006), (sx_ - 0.02, 0.425, 0.115), M["inox"], bisel=0.002, rot=(-0.16, 0, 0))
    cilindro("tapa perilla", 0.012, 0.016, (sx_ - 0.02, 0.405, 0.125), M["plastico_negro"], eje="y", bisel=0.002)

    # --- las muestras, que ya venían preparadas, y la piseta para enjuagar
    gradilla(M, x + 0.10, 0.12, 0.0, 5, 2, niveles=0.6)
    px_, py_ = x - 0.03, 0.27
    cilindro("piseta", 0.030, 0.12, (px_, py_, 0.06), M["ldpe"], bisel=0.006, seg=48)
    cilindro("piseta hombro", 0.030, 0.03, (px_, py_, 0.135), M["ldpe"], r2=0.012, seg=48)
    cilindro("piseta tapa", 0.014, 0.022, (px_, py_, 0.160), M["plastico_azul"], bisel=0.002)
    cable("piseta pico", [(px_, py_, 0.17), (px_, py_, 0.20), (px_ + 0.03, py_ - 0.015, 0.205), (px_ + 0.07, py_ - 0.035, 0.19)], 0.0025, M["ldpe"])

    # --- adelante: la micropipeta, y los portaobjetos y cubreobjetos limpios sobre un papel
    a = Vector((x + 0.03, -0.17, 0.0127))                     # acostada: el mango apoya en la mesada y todo va sobre un mismo eje
    u = Vector((0.94, 0.33, 0.0)).normalized()
    entre("pipeta mango", 0.0125, a, a + u * 0.105, M["plastico"], bisel=0.003)
    cono_entre("pipeta cuerpo", a + u * 0.105, a + u * 0.20, 0.010, 0.0042, M["plastico_gris"])
    cono_entre("pipeta punta", a + u * 0.198, a + u * 0.255, 0.0036, 0.0008, M["amarillo"])
    entre("pipeta botón", 0.0075, a - u * 0.024, a, M["plastico_azul"], bisel=0.002)
    entre("pipeta émbolo", 0.003, a - u * 0.034, a - u * 0.02, M["acero"], bisel=0)
    caja("pipeta visor", (0.022, 0.010, 0.004), tuple(a + u * 0.045 + Vector((0, 0, 0.0115))), M["pantallita"], bisel=0, rot=(0, 0, math.atan2(u.y, u.x)))
    caja("papel", (0.21, 0.15, 0.0006), (x - 0.17, -0.20, 0.0003), M["papel"], bisel=0, rot=(0, 0, 0.12))
    for k in range(3):
        caja("portaobjetos", (0.076, 0.026, 0.001), (x - 0.21 + k * 0.035, -0.20 + k * 0.012, 0.0012 + k * 0.0001), M["vidrio"],
             bisel=0.0002, rot=(0, 0, 0.3 + 0.25 * k))
    for k in range(4):
        caja("cubreobjetos", (0.018, 0.018, 0.0002), (x - 0.10 + 0.012 * k, -0.245 + 0.02 * (k % 2), 0.0008), M["vidrio"], bisel=0, rot=(0, 0, 0.4 * k))
    caja("caja portaobjetos", (0.085, 0.036, 0.032), (x - 0.30, -0.10, 0.016), M["carton"], bisel=0.0015, rot=(0, 0, -0.2))
    plano_imagen("etiqueta portaobjetos", 0.07, 0.026, (x - 0.3036, -0.1177, 0.016), (math.pi / 2, 0, -0.2),
                 mat("etiqueta portas", rug=0.7, textura="etiqueta_portaobjetos.png"))


def computadora(M):
    x, y = X_COMPU, 0.16
    inc = math.radians(6)                                      # el monitor, apenas inclinado hacia atrás
    zc = 0.34
    caja("monitor", (0.56, 0.022, 0.335), (x, y + 0.012, zc), M["plastico_negro"], bisel=0.004, rot=(-inc, 0, 0))
    plano_imagen("pantalla", 0.536, 0.3015, (x, y - 0.0003, zc + 0.004), (math.pi / 2 - inc, 0, 0),
                 mat("pantalla", (0, 0, 0), rug=0.12, emision=(1, 1, 1), fuerza=0.75, textura="pantalla.png"))
    caja("monitor cuello", (0.05, 0.03, 0.20), (x, y + 0.045, 0.11), M["plastico_gris"], bisel=0.004)
    caja("monitor base", (0.24, 0.18, 0.012), (x, y + 0.03, 0.006), M["plastico_gris"], bisel=0.004)
    # teclado y mouse
    kx, ky = x - 0.04, -0.17
    caja("teclado", (0.37, 0.125, 0.012), (kx, ky, 0.007), M["plastico_negro"], bisel=0.003)
    for f in range(5):
        for c in range(15):
            caja("tecla", (0.0195, 0.0185, 0.004), (kx - 0.168 + c * 0.024, ky - 0.046 + f * 0.023, 0.0145), M["plastico_gris"], bisel=0.001)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1, location=(x + 0.24, -0.17, 0.012))
    m = bpy.context.object
    m.scale = (0.032, 0.055, 0.019)
    _terminar(m, M["plastico_negro"], 0, "mouse")
    for pol in m.data.polygons:
        pol.use_smooth = True
    cable("cable mouse", [(x + 0.24, -0.115, 0.008), (x + 0.25, -0.02, 0.004), (x + 0.20, 0.12, 0.004), (x + 0.10, 0.20, 0.004)], 0.0016, M["cable"])


def main():
    arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    prueba = not ("--calidad" in arg and arg[arg.index("--calidad") + 1] == "final")
    nombres = [a for a in arg if not a.startswith("--") and a not in ("final", "prueba")] or ["kit"]
    if nombres == ["todas"]:
        nombres = list(VISTAS)
    for n in nombres:
        escena(n, prueba)


if __name__ == "__main__":
    main()
