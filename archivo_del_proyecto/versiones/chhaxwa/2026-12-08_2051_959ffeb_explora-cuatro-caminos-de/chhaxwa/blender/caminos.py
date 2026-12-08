"""Cuatro caminos de Chhaxwa a partir de la lámina de Proto Vernacular, de Pezo von Ellrichshausen (2026), en maqueta.

El 8 de diciembre el autor trajo esa lámina, de veinte edificios dibujados en estantes, y pidió explorar cuatro caminos
antes de decidir qué hacer con ellos (exploraciones.md, «Cuatro caminos desde Proto Vernacular»):

    V1  la casa entre peñas: una casa metida entre pedrones que no se pueden mover, cerrada con pirca y barro;
    V2  Muruqu uta con nervios: la cúpula de E3 con nervios de barro en el revoque, para subir y para escurrir el agua;
    V3  Abcdario mural con la pared rayada: la bóveda de E5 revocada por dentro y rayada con un abecedario, hilada por
        hilada, como renglones;
    V4  la casa de techo de lajas: una casa de pirca cubierta con lajas voladas, sin madera.

Son exploraciones, no finales. Se arman con las herramientas de formas.py, que las suma a su lista con las claves V1 a V4.
Las medidas sin fuente son decisiones del proyecto. Se renderizan con renderizar.py:
    venv_bpy/bin/python chhaxwa/blender/renderizar.py V1 V2 V3 V4
"""

import math
import random

import bmesh
import bpy
from mathutils import Matrix, Vector, noise

import comun as C
import formas as F

sobre = F.sobre


# ----------------------------------------------------------------------------------------------------------------
# V1. La casa entre peñas
# ----------------------------------------------------------------------------------------------------------------

PENAS_V1 = dict(alto=1.8, muro=0.5, puerta=0.7, dintel=1.1)   # proyecto

# los pedrones: centro (x, y), radios (rx, ry, rz), el alto del centro y una semilla (proyecto)
PEDRONES_V1 = (((-1.95, 0.15), (1.55, 1.35, 1.15), 0.55, 3),
               ((0.35, 1.95), (1.35, 1.10, 1.05), 0.60, 5),
               ((0.30, -1.95), (1.30, 1.05, 1.05), 0.55, 7),
               ((-0.35, 0.05), (2.10, 1.65, 0.55), 2.20, 11))


def pedron(ctx, centro, radios, z, semilla, k, mat, corte_abajo=None):
    """Un pedrón redondeado: una esfera achatada y abollada, con la base hundida en el suelo si se pide."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    off = Vector((semilla * 1.7, semilla * 0.9, semilla * 2.3))
    for v in bm.verts:
        n = v.co.normalized()
        d = 0.16 * noise.noise(n * 1.4 + off) + 0.05 * noise.noise(n * 4.0 + off) + 0.015 * noise.noise(n * 11.0 + off)
        v.co = n * (1.0 + d)
        v.co.x *= radios[0]
        v.co.y *= radios[1]
        v.co.z *= radios[2]
        if corte_abajo is not None and v.co.z < corte_abajo - z:
            v.co.z = corte_abajo - z
    ob = C.objeto("pedron", C.malla_de_bm(bm, "pedron", mat, suave=True))
    ob.scale = (k, k, k)
    ob.location = sobre(ctx, centro[0] * k, centro[1] * k, z * k)
    ob.rotation_euler = (0, 0, random.Random(semilla).uniform(-0.08, 0.08))
    return ob


def forma_V1(ctx):
    """La casa entre peñas. En la sequía, «en la noche bajaban rodando algunos pedrones que la sequedad había desprendido
    del cerro» (Botelho Gosálvez, 1982 [1945]: 72). Las cinco exploraciones usan la piedra que se cosecha y se mueve; esta
    usa la que no se puede mover. Tres pedrones al oeste, al norte y al sur, y un cuarto, ancho y chato, que descansa
    sobre ellos y hace de techo, como en la casa entre peñas de la lámina de Proto Vernacular. Los huecos entre las
    peñas se cierran con pirca asentada en barro; al este, un muro con la puerta bajo una laja. Por la rendija entre el
    techo y el pedrón del norte sale el humo del fogón."""
    k = 1 / 20
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    peña = C.mat_piedra("peña", claro=(0.36, 0.34, 0.31), oscuro=(0.11, 0.10, 0.095), escala_obj=3)
    barro = C.mat_tierra("barro_juntas", capas=False, escala_obj=14, **F.MORTERO)
    p = PENAS_V1
    for (cx, cy), radios, z, sem in PEDRONES_V1:
        pedron(ctx, (cx, cy), radios, z, sem, k, peña, corte_abajo=-0.05 if z < 1.0 else None)
    # los muros de pirca entre las peñas, con su núcleo de barro: el del este, con la puerta, y los dos del oeste
    hz, Ht = 0.2, p["alto"]
    muros = (((1.15, 1.05), (1.15, -1.05), True), ((-0.85, 1.25), (-0.25, 1.45), False),
             ((-0.85, -1.15), (-0.25, -1.40), False))
    for (a, b, puerta) in muros:
        A, B = Vector(a), Vector(b)
        u = (B - A).normalized()
        largo = (B - A).length
        for i in range(int(round(Ht / hz))):
            z = i * hz
            if puerta and z < p["dintel"] - 1e-6:
                medio = (A + B) / 2
                for (q0, q1) in ((A, medio - u * p["puerta"] / 2), (medio + u * p["puerta"] / 2, B)):
                    C.hilada_recta(ped, (q0 * k).to_tuple(), (q1 * k).to_tuple(), ctx.zc + z * k, hz * k, p["muro"] * k, ctx.r,
                                   largo=(1.0, 2.0), exacto=True)
            else:
                C.hilada_recta(ped, (A * k).to_tuple(), (B * k).to_tuple(), ctx.zc + z * k, hz * k, p["muro"] * k, ctx.r,
                               largo=(1.0, 2.0), exacto=True)
        c = (A + B) / 2
        nuc = C.caja(sobre(ctx, c.x * k, c.y * k, Ht / 2 * k), ((largo - 0.1) * k, (p["muro"] - 0.16) * k, Ht * k), barro, "barro",
                     rot=(0, 0, math.atan2(u.y, u.x)))
        if puerta:                                   # el vano de la puerta atraviesa también el barro
            vano = C.caja(sobre(ctx, c.x * k, c.y * k, p["dintel"] / 2 * k), (p["puerta"] * k, (p["muro"] + 0.4) * k, p["dintel"] * k),
                          barro, "vano", rot=(0, 0, math.atan2(u.y, u.x)))
            md = nuc.modifiers.new("vano", 'BOOLEAN'); md.object = vano; md.operation = 'DIFFERENCE'; vano.hide_render = True
        if puerta:                                   # la laja del dintel
            C.caja(sobre(ctx, c.x * k, c.y * k, (p["dintel"] + 0.05) * k), ((p["puerta"] + 0.5) * k, (p["muro"] + 0.06) * k, 0.1 * k),
                   ctx.m.piedra, "dintel", rot=(0, 0, math.atan2(u.y, u.x)), bisel=0.008 * k)
    # la piedra suelta del despedrado, amontonada junto a la puerta, y el fogón adentro
    for _ in range(140):
        a = ctx.r.uniform(0, 2 * math.pi)
        rr = 0.9 * math.sqrt(ctx.r.random())
        zz = 0.55 * (1 - rr / 0.9) * ctx.r.uniform(0.6, 1.0)
        ped.poner(sobre(ctx, (2.6 + rr * math.cos(a)) * k, (1.9 + rr * math.sin(a)) * k, zz * k),
                  ctx.r.uniform(0.18, 0.34) * k, aplanar=0.6)
    for dx in (-0.16, 0.16):
        for j in range(3):
            ped.poner(sobre(ctx, (0.1 + (j - 1) * 0.2) * k, dx * k, 0.09 * k), 0.17 * k, aplanar=0.8)
    return k, "La casa entre peñas", dict(acimut=58, elevacion=14)


# ----------------------------------------------------------------------------------------------------------------
# V2. Muruqu uta con nervios
# ----------------------------------------------------------------------------------------------------------------

NERVIOS_V2 = dict(fila=0.26, paso=0.36, largo=0.17, grueso=0.026, sale=0.03)   # proyecto


def forma_V2(ctx):
    """Muruqu uta con nervios. La cúpula de E3 lleva en el revoque filas de nervios de barro en V invertida, como la
    cúpula de barro con relieves de la lámina de Proto Vernacular: sirven de escalones para subir a poner el sombrero y a
    revocar después de la lluvia, y cortan el agua que baja. Todo lo demás es E3."""
    k, _, vista = F.forma_E3(ctx)
    p, n_ = F.CUPULA_E3, NERVIOS_V2
    revoque = C.mat_tierra("revoque_nervio", capas=False, escala_obj=6, claro=(0.40, 0.35, 0.30), oscuro=(0.25, 0.21, 0.18),
                           paja=True)
    radios, z_top = F.cupula_e3(p)
    Rp = p["Ri"] + p["e"] - math.tan(math.radians(5)) * p["Hb"] - 0.01
    Hb, H = p["Hb"], p["alto"]

    def punto(h, a):
        """El punto de la media esfera de barro a la altura h sobre la pirca, en el ángulo a, y su vector hacia arriba."""
        q = min(0.999, h / H)
        r = Rp * math.sqrt(1 - q * q)
        drdh = -Rp * q / (H * math.sqrt(1 - q * q))
        radial = Vector((math.cos(a), math.sin(a), 0))
        arriba = (radial * drdh + Vector((0, 0, 1))).normalized()
        afuera = (radial - Vector((0, 0, 1)) * drdh).normalized()
        return radial * r + Vector((0, 0, Hb + h)), arriba, afuera
    h, fila = 0.18, 0
    while Hb + h < z_top - 0.12:
        r = Rp * math.sqrt(max(0.0, 1 - (h / H) ** 2))
        m = int(2 * math.pi * r / n_["paso"])
        for j in range(m):
            a = 2 * math.pi * (j + 0.5 * (fila % 2)) / m
            P, arriba, afuera = punto(h, a)
            lado = Vector((-math.sin(a), math.cos(a), 0))
            cima = P + arriba * n_["largo"] * 0.45 + afuera * n_["sale"]
            for s in (-1, 1):
                pie = P - arriba * n_["largo"] * 0.45 + lado * s * n_["largo"] * 0.5 + afuera * n_["sale"] * 0.6
                C.palo(Vector((cima.x * k, cima.y * k, ctx.zc + cima.z * k)), Vector((pie.x * k, pie.y * k, ctx.zc + pie.z * k)),
                       n_["grueso"] * k, revoque, lados=6, nombre="nervio")
        h += n_["fila"]
        fila += 1
    return k, "Muruqu uta con nervios", vista


# ----------------------------------------------------------------------------------------------------------------
# V3. Abcdario mural con la pared rayada
# ----------------------------------------------------------------------------------------------------------------

ABECEDARIO = "A B C D E F G H I J K L M N Ñ O P Q R S T U V W X Y Z"


def bóveda_e5():
    """Las hiladas de la bóveda de E5 (formas.py): el medio ancho libre r de cada una, con su altura de arranque."""
    Wi, zr, hh = 3.30, 0.35, 0.11
    b = 0.11 / 0.11
    a2H = (0.13 / 0.11 - b) / 2
    H = (Wi / 2 - 0.15) / (b + a2H)
    a2 = a2H / H
    n = int(round(H / hh)) + 1
    return [(max(0.15, Wi / 2 - b * i * hh - a2 * (i * hh) ** 2), zr + i * hh) for i in range(n)], zr + n * hh


def texto(ctx, cuerpo, alto, mat, matriz, nombre="letras"):
    """Un renglón de letras de Blender, en el plano que da la matriz (en metros reales, sobre la mesa)."""
    cu = bpy.data.curves.new(nombre, "FONT")
    cu.body = cuerpo
    cu.size = alto
    cu.align_x = "LEFT"
    cu.extrude = 0.0
    ob = bpy.data.objects.new(nombre, cu)
    ob.data.materials.append(mat)
    ob.matrix_world = matriz
    return C.ligar(ob)


def forma_V3(ctx):
    """Abcdario mural con la pared rayada. Por dentro, la bóveda de E5 lleva un revoque de barro y paja que tapa los
    escalones de las hiladas, y en él se raya un abecedario, un renglón por hilada. Sale de la pared de la casa de tierra
    pintada de la lámina de Proto Vernacular y del nombre que eligió el autor: la pared de la chuklla convertida «en
    abecedario mural» (Churata, 2007 [1957]: 20). Todo lo demás es E5."""
    k, _, vista = F.forma_E5(ctx)
    Li = 5.75
    hiladas, z_clave = bóveda_e5()
    revoque = C.mat_tierra("revoque_e5", capas=False, escala_obj=6, claro=(0.44, 0.35, 0.25), oscuro=(0.28, 0.21, 0.15), paja=True)
    raya = C.mat_liso("raya", (0.075, 0.055, 0.04), rugosidad=0.95)
    perfil = [(r - 0.006, z) for (r, z) in hiladas] + [(0.18, z_clave - 0.02)]
    for s in (-1, 1):                                # el revoque: una superficie por lado, de la base a la clave
        bm = bmesh.new()
        filas = [[bm.verts.new(((x0 * Li / 2) * k, s * y * k, ctx.zc + z * k)) for (y, z) in perfil] for x0 in (-1, 1)]
        for i in range(len(perfil) - 1):
            bm.faces.new((filas[0][i], filas[1][i], filas[1][i + 1], filas[0][i + 1]))
        C.objeto("revoque", C.malla_de_bm(bm, "revoque", revoque, suave=False))
        # los renglones: en cada hilada, el abecedario rayado sobre el plano del revoque
        for i in range(len(perfil) - 2):
            (y0, z0), (y1, z1) = perfil[i], perfil[i + 1]
            d = Vector((0, s * (y1 - y0), z1 - z0))
            largo = d.length
            if largo < 0.08:
                continue
            d.normalize()
            X = Vector((1, 0, 0)) if s > 0 else Vector((-1, 0, 0))
            N = X.cross(d)
            origen = Vector(((-X.x) * (Li / 2 - 0.15), s * y0, z0)) + d * (largo - 0.075) / 2 + N * 0.004
            m = Matrix((X, d, N)).transposed().to_4x4()
            m.translation = Vector((origen.x * k, origen.y * k, ctx.zc + origen.z * k))
            m = m @ Matrix.Scale(k, 4)
            ob = texto(ctx, (ABECEDARIO + "  ") * 2, 0.075, raya, m)
            ob.data.space_character = 1.25
    return k, "Abcdario mural con la pared rayada", vista


# ----------------------------------------------------------------------------------------------------------------
# V4. La casa de techo de lajas
# ----------------------------------------------------------------------------------------------------------------

LAJAS_V4 = dict(largo=3.0, ancho=2.0, muro=0.6, alto=1.2, laja=0.10, vuelo=0.15, fondo=0.75, puerta=0.7, dintel=1.1)   # proyecto


def forma_V4(ctx):
    """La casa de techo de lajas. Una casa de pirca de doble cara, de 3 × 2 m por dentro, cubierta solo con piedra, como
    la casa de techo de lajas de la lámina de Proto Vernacular. Sin madera, el techo se hace volando lajas desde los
    muros largos, 15 cm por hilada, hasta cerrarse en la cumbre, y por fuera las mismas lajas forman las dos aguas,
    escalonadas y con la punta un poco caída para que escurra el agua. Los hastiales se cierran con piedra hilada por
    hilada. Se entra por el este, bajo una laja."""
    k = 1 / 20
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    p = LAJAS_V4
    Li, Wi, e, Hb = p["largo"], p["ancho"], p["muro"], p["alto"]
    Lo, Wo = Li + 2 * e, Wi + 2 * e
    hz, cara = 0.2, 0.25
    for i in range(int(round(Hb / hz))):
        z = i * hz
        sin = [("e", -p["puerta"] / 2, p["puerta"] / 2)] if z < p["dintel"] - 1e-6 else []
        F.caras_de_piedra(ctx, ped, -Lo / 2, Lo / 2, -Wo / 2, Wo / 2, z, hz, cara, k, sin=sin)
        F.caras_de_piedra(ctx, ped, -Li / 2 - cara, Li / 2 + cara, -Wi / 2 - cara, Wi / 2 + cara, z, hz, cara, k, sin=sin)
    nucleo = C.caja(sobre(ctx, 0, 0, Hb / 2 * k), ((Lo - 2 * cara) * k, (Wo - 2 * cara) * k, Hb * k), ctx.m.tierra, "relleno")
    cuarto = C.caja(sobre(ctx, 0, 0, Hb / 2 * k), ((Li + 2 * cara - 0.02) * k, (Wi + 2 * cara - 0.02) * k, (Hb + 1) * k),
                    ctx.m.tierra, "cuarto")
    vano = C.caja(sobre(ctx, Lo / 2 * k, 0, p["dintel"] / 2 * k), ((2 * e + 0.2) * k, p["puerta"] * k, p["dintel"] * k), ctx.m.tierra,
                  "vano")
    for cort in (cuarto, vano):
        md = nucleo.modifiers.new("hueco", 'BOOLEAN'); md.object = cort; md.operation = 'DIFFERENCE'; cort.hide_render = True
    C.caja(sobre(ctx, (Lo / 2 - e / 2) * k, 0, (p["dintel"] + 0.05) * k), ((e + 0.04) * k, (p["puerta"] + 0.5) * k, 0.1 * k),
           ctx.m.piedra, "dintel", bisel=0.008 * k)
    # el techo: lajas voladas desde los dos muros largos, trabadas a medio largo, con la punta de afuera un poco caída
    n = math.ceil((Wi / 2) / p["vuelo"] - 1e-9)
    z = Hb
    for c in range(n):
        y_in = max(0.02, Wi / 2 - p["vuelo"] * (c + 1))
        ye = y_in + p["fondo"]
        for s in (-1, 1):
            x = -Lo / 2 - (0.3 if (c + (s > 0)) % 2 else 0.0)
            while x < Lo / 2 - 0.05:
                l = ctx.r.uniform(0.5, 0.75)
                x0, x1 = max(x, -Lo / 2), min(x + l, Lo / 2)
                if x1 - x0 > 0.12:
                    C.caja(sobre(ctx, (x0 + x1) / 2 * k, s * (y_in + ye) / 2 * k, (z + p["laja"] / 2) * k),
                           ((x1 - x0 - 0.012) * k, (ye - y_in) * k, (p["laja"] - 0.012) * k), ctx.m.piedra, "laja",
                           rot=(-s * math.radians(3) + ctx.r.uniform(-0.02, 0.02), ctx.r.uniform(-0.02, 0.02), ctx.r.uniform(-0.03, 0.03)),
                           bisel=0.008 * k)
                x += l
        # los hastiales: piedra entre las lajas de los dos lados, en los dos extremos
        if y_in > 0.06:
            for sx in (-1, 1):
                C.hilada_recta(ped, (sx * (Lo / 2 - e / 2) * k, -y_in * k), (sx * (Lo / 2 - e / 2) * k, y_in * k), ctx.zc + z * k,
                               p["laja"] * k, e * k, ctx.r, largo=(1.0, 2.0), exacto=True)
        z += p["laja"]
    # la cumbre: una hilada de lajas a lo largo que tapa la junta de arriba
    x = -Lo / 2
    while x < Lo / 2 - 0.05:
        l = min(ctx.r.uniform(0.5, 0.7), Lo / 2 - x)
        C.caja(sobre(ctx, (x + l / 2) * k, 0, (z + 0.04) * k), ((l - 0.012) * k, 0.55 * k, 0.08 * k), ctx.m.piedra, "cumbre",
               rot=(ctx.r.uniform(-0.02, 0.02), ctx.r.uniform(-0.02, 0.02), ctx.r.uniform(-0.03, 0.03)), bisel=0.008 * k)
        x += l
    for dx in (-0.16, 0.16):                         # el fogón
        for j in range(3):
            ped.poner(sobre(ctx, (j - 1) * 0.2 * k, dx * k, 0.09 * k), 0.17 * k, aplanar=0.8)
    return k, "La casa de techo de lajas", dict(acimut=58, elevacion=18)


FORMAS_V = {"V1": forma_V1, "V2": forma_V2, "V3": forma_V3, "V4": forma_V4}
F.FORMAS.update(FORMAS_V)
