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



# ----------------------------------------------------------------------------------------------------------------
# W1 a W9. Los tipos de la lámina que ya estaban en las cinco, con la lógica del dibujo de Pezo (8 de diciembre)
# ----------------------------------------------------------------------------------------------------------------
# El autor pidió explorar los tipos de la lámina que las cinco ya cubrían, siguiendo la lógica de sus dibujos: un
# edificio solo, de frente, sin contexto, reducido a su gesto. Cada uno se traduce a la piedra de la cosecha, la tierra
# y el ichu del proyecto, con la puerta al sur para verlo de frente. Las medidas son decisiones del proyecto.

def _muro(ctx, ped, x0, x1, y0, y1, z0, z1, cara, k, sin=lambda z: [], hz=0.2, nucleo=True):
    """Un muro de pirca de doble cara alrededor de un rectángulo, hilada por hilada, con su relleno oculto."""
    z = z0
    while z < z1 - 0.01:
        h = min(hz, z1 - z)
        F.caras_de_piedra(ctx, ped, x0, x1, y0, y1, z, h, cara, k, sin=sin(z))
        z += h
    if nucleo:
        F.nucleo(ctx, x0 + cara, x1 - cara, y0 + cara, y1 - cara, z0, z1, k, mat=ctx.m.tierra)


def _vaciar(ob, cortadores):
    for c in cortadores:
        md = ob.modifiers.new("hueco", 'BOOLEAN'); md.object = c; md.operation = 'DIFFERENCE'; c.hide_render = True
    return ob


def _despejar(paja, x0, x1, y0, y1, z0, z1):
    """Quita de un techo de paja las briznas que tapan un vano: cada brizna son ocho vértices seguidos, y se quita
    entera si alguno cae dentro de la caja (en coordenadas del mundo)."""
    me = paja.data
    mw = paja.matrix_world
    fuera = set()
    for v in me.vertices:
        q = mw @ v.co
        if x0 < q.x < x1 and y0 < q.y < y1 and z0 < q.z < z1:
            fuera.add(v.index // 8)
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index // 8 in fuera], context='VERTS')
    bm.to_mesh(me)
    bm.free()
    return paja


def _lajas_voladas(ctx, k, x0, x1, y_muro, z0, n, vuelo=0.15, fondo=0.75, espesor=0.10, eje="x", cubrir=None):
    """Un techo de lajas voladas desde dos muros paralelos (a ±y_muro si eje es «x»): n hiladas que se cierran en la
    cumbre. Devuelve la altura de arriba."""
    z = z0
    for c in range(n):
        y_in = max(0.02, y_muro - vuelo * (c + 1))
        ye = y_in + fondo
        for s in (-1, 1):
            t = x0 - (0.3 if (c + (s > 0)) % 2 else 0.0)
            while t < x1 - 0.05:
                l = ctx.r.uniform(0.5, 0.75)
                a, b = max(t, x0), min(t + l, x1)
                if b - a > 0.12:
                    cx, cy = (a + b) / 2, s * (y_in + ye) / 2
                    dims = ((b - a - 0.012) * k, (ye - y_in) * k, (espesor - 0.012) * k)
                    rot = (-s * math.radians(3), 0, 0)
                    if eje == "y":
                        cx, cy = cy, cx
                        dims = (dims[1], dims[0], dims[2])
                        rot = (0, s * math.radians(3), 0)
                    C.caja(sobre(ctx, cx * k, cy * k, (z + espesor / 2) * k), dims, cubrir or ctx.m.piedra, "laja",
                           rot=(rot[0] + ctx.r.uniform(-0.02, 0.02), rot[1] + ctx.r.uniform(-0.02, 0.02), ctx.r.uniform(-0.03, 0.03)),
                           bisel=0.008 * k)
                t += l
        z += espesor
    return z


def forma_W1(ctx):
    """La casa enterrada (la casa baja de piedra de la lámina). El cuarto, de 3 × 2,4 m, se hunde 0,8 m en un montículo de
    tierra, y la pirca solo asoma 0,6 m. Encima, un techo de lajas voladas a dos aguas, con la cumbre de norte a sur,
    cubierto de champa. Se baja a la puerta, en el hastial del sur, por tres escalones de laja."""
    k = 1 / 20
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    G, Li, Wi, e, sobre_g = 0.8, 2.4, 3.0, 0.6, 0.6        # el suelo, el cuarto (x por y) y lo que asoma la pirca
    Lo, Wo = Li + 2 * e, Wi + 2 * e
    monte = F.revolver(ctx, [(4.6, 0.0), (3.6, G * 0.7), (2.6, G), (0.0, G), (0.0, 0.0)], ctx.m.tierra, k, lados=64,
                       nombre="montículo", cerrar=True)
    hoyo = C.caja(sobre(ctx, 0, 0, G * k), (Lo * k, Wo * k, 2 * G * k), ctx.m.tierra, "hoyo")
    zanja = C.caja(sobre(ctx, 0, -(Wo / 2 + 1.0) * k, G * k), (1.1 * k, 2.4 * k, 2 * G * k), ctx.m.tierra, "zanja")
    _vaciar(monte, (hoyo, zanja))
    piso, cima = G - 0.8, G + sobre_g
    puerta = lambda z: [("s", -0.35, 0.35)] if z < piso + 1.2 - 1e-6 else []
    _muro(ctx, ped, -Lo / 2, Lo / 2, -Wo / 2, Wo / 2, piso, cima, 0.25, k, sin=puerta)
    C.caja(sobre(ctx, 0, (-Wo / 2 + e / 2) * k, (piso + 1.25) * k), (1.2 * k, (e + 0.04) * k, 0.1 * k), ctx.m.piedra, "dintel",
           bisel=0.008 * k)
    for q in range(3):                               # los escalones, de laja, de la zanja a la puerta
        C.caja(sobre(ctx, 0, (-Wo / 2 - 0.35 - 0.35 * q) * k, (piso + 0.2 * (q + 1) - 0.05) * k), (1.0 * k, 0.4 * k, 0.1 * k),
               ctx.m.piedra, "escalon", bisel=0.006 * k)
    z = _lajas_voladas(ctx, k, -Wo / 2, Wo / 2, Li / 2, cima, 8, eje="y")
    champa = C.mat_tierra("champa_techo", capas=False, escala_obj=14, claro=(0.10, 0.09, 0.055), oscuro=(0.035, 0.032, 0.02), paja=True)
    alto = z - cima
    for s in (-1, 1):                                # la champa sobre las lajas, a dos aguas
        ang = math.atan2(alto, Lo / 2)
        C.caja(sobre(ctx, s * Lo / 4 * k, 0, (cima + alto / 2 + 0.12) * k), (math.hypot(Lo / 2, alto) * k, (Wo + 0.2) * k, 0.16 * k),
               champa, "champa", rot=(0, s * ang, 0))
    for sy in (-1, 1):                               # los hastiales de piedra, bajo la champa
        for c in range(8):
            y_in = max(0.02, Li / 2 - 0.15 * (c + 1))
            if y_in > 0.06:
                C.hilada_recta(ped, (-y_in * k, sy * (Wo / 2 - e / 2) * k), (y_in * k, sy * (Wo / 2 - e / 2) * k),
                               ctx.zc + (cima + 0.1 * c) * k, 0.1 * k, e * k, ctx.r, largo=(1.0, 2.0), exacto=True)
    return k, "La casa enterrada", dict(acimut=-25, elevacion=16)


def forma_W2(ctx):
    """La torre (la torre de piedra de la lámina). Una torre cuadrada de pirca de doble cara, de 2,4 m de lado y 4,6 m de
    alto, con un talud de 2°, una puerta baja al sur y una ventana chica arriba. La cierra un techo de lajas voladas."""
    k = 1 / 20
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    L, H, cara = 2.4, 4.2, 0.28
    tal = math.tan(math.radians(2))
    z = 0.0
    while z < H - 0.01:
        d = tal * z
        hueco = [("s", -0.3, 0.3)] if z < 1.2 - 1e-6 else ([("s", -0.15, 0.15)] if 3.0 <= z < 3.4 else [])
        F.caras_de_piedra(ctx, ped, -L / 2 + d, L / 2 - d, -L / 2 + d, L / 2 - d, z, 0.2, cara, k, sin=hueco)
        z += 0.2
    F.nucleo(ctx, -L / 2 + cara, L / 2 - cara, -L / 2 + cara, L / 2 - cara, 0, H, k, mat=ctx.sombra)
    C.caja(sobre(ctx, 0, (-L / 2 + cara / 2) * k, 1.25 * k), (0.9 * k, (cara + 0.04) * k, 0.1 * k), ctx.m.piedra, "dintel", bisel=0.008 * k)
    C.caja(sobre(ctx, 0, (-L / 2 + tal * 3.4 + cara / 2) * k, 3.45 * k), (0.6 * k, (cara + 0.04) * k, 0.1 * k), ctx.m.piedra, "dintel",
           bisel=0.008 * k)
    Lt = L - 2 * tal * H
    z = H
    for c in range(4):                               # el remate: lajas que vuelan hacia adentro hasta cerrar
        s_ = Lt + 0.12 - c * 0.5
        if s_ <= 0.2:
            break
        C.caja(sobre(ctx, 0, 0, (z + 0.05) * k), (s_ * k, s_ * k, 0.1 * k), ctx.m.piedra, "laja", bisel=0.01 * k,
               rot=(ctx.r.uniform(-0.01, 0.01), ctx.r.uniform(-0.01, 0.01), ctx.r.uniform(-0.05, 0.05)))
        z += 0.1
    return k, "La torre", dict(acimut=-25, elevacion=10)


def forma_W3(ctx):
    """El sombrero sobre la caja (la caja con el sombrero de paja de la lámina). Una caja de adobe de 3 × 3 m y 1,6 m, y
    encima, apoyado en ella, un sombrero de ichu redondo que vuela 0,45 m más allá de las esquinas. Arriba, el sombrero se cierra en un moño atado, más empinado, que atraviesa un palo de queñua."""
    k = 1 / 20
    ado = C.Adobera(ctx.m.adobe, n=12, semilla=41)
    L, H, hh = 3.0, 1.6, 0.11
    for i in range(int(round(H / hh))):              # la caja: adobes de 40 × 20 × 10, a soga, trabados
        z = i * hh
        for lado in "snoe":
            largo = L if lado in "sn" else L - 0.4
            n = int(largo / 0.412)
            paso = largo / n
            for j in range(n):
                u = -largo / 2 + (j + 0.5 + 0.5 * (i % 2)) * paso
                if u > largo / 2:
                    continue
                if lado == "s" and abs(u) < 0.45 and z < 1.3:
                    continue                         # la puerta
                if lado in "sn":
                    ado.poner(sobre(ctx, u * k, (-1 if lado == "s" else 1) * (L / 2 - 0.1) * k, (z + hh / 2) * k),
                              ((paso - 0.012) * k, 0.2 * k, (hh - 0.01) * k), inclinar=0.004)
                else:
                    ado.poner(sobre(ctx, (-1 if lado == "o" else 1) * (L / 2 - 0.1) * k, u * k, (z + hh / 2) * k),
                              (0.2 * k, (paso - 0.012) * k, (hh - 0.01) * k), inclinar=0.004)
    C.caja(sobre(ctx, 0, -(L / 2 - 0.1) * k, 1.36 * k), (1.1 * k, 0.24 * k, 0.12 * k), ctx.m.palo, "dintel")
    R, z0 = L / math.sqrt(2) + 0.45, H - 0.02         # el sombrero: un perfil abombado, como un hongo
    perfil = [(R * (1 - t) ** 0.8 + 0.05, z0 + 2.3 * (1 - (1 - t) ** 1.6)) for t in [q / 16 for q in range(15)]]
    perfil += [(0.30, z0 + 2.42), (0.05, z0 + 2.58)]    # arriba, el moño atado, más empinado para que la paja caiga
    gorro = F.revolver(ctx, perfil, ctx.m.adobe, k, lados=48, espesor=0.12, nombre="sombrero")
    C.paja_sobre(gorro, ctx.m.paja, densidad=900000, largo=(0.024, 0.036), ancho=0.0008, semilla=29, capa=0.2 * k)
    zt = perfil[-1][1]
    C.palo(sobre(ctx, -0.8 * k, 0, (zt - 0.02) * k), sobre(ctx, 0.8 * k, 0, (zt - 0.02) * k), 0.05 * k, ctx.m.palo, nombre="travesaño")
    return k, "El sombrero sobre la caja", dict(acimut=-25, elevacion=12)


def forma_W4(ctx):
    """La casa redonda con alero (la casa redonda de la lámina). Una pirca redonda de 4,6 m y 1,2 m de alto y, encima,
    un cono de ichu de 38° que vuela hasta un anillo de diez palos de queñua: entre los palos y la pirca queda una
    galería cubierta alrededor de la casa."""
    k = 1 / 20
    ped = ctx.pedrera()
    Ri, e, Hb = 1.8, 0.5, 1.2
    R = Ri + e
    z = 0.0
    while z < Hb - 0.01:
        for radio in (R - 0.1, Ri + 0.1):
            n = int(2 * math.pi * radio / 0.34)
            for j in range(n):
                a = 2 * math.pi * (j + 0.5 * (int(z * 10) % 2)) / n
                if abs(((a + math.pi / 2) + math.pi) % (2 * math.pi) - math.pi) * radio < 0.4 and z < 1.0:
                    continue                         # la puerta, al sur
                ped.poner(sobre(ctx, radio * math.cos(a) * k, radio * math.sin(a) * k, (z + 0.1) * k), 0.34 * k,
                          rot=(0, 0, a + math.pi / 2), aplanar=0.65)
        z += 0.2
    F.revolver(ctx, [(R - 0.2, 0.0), (R - 0.2, Hb - 0.02), (Ri + 0.2, Hb - 0.02), (Ri + 0.2, 0.0)], ctx.m.tierra, k, lados=48,
               nombre="relleno", cerrar=True)
    Rp, hp = 3.0, 1.5
    for j in range(10):
        a = 2 * math.pi * j / 10 + math.pi / 10
        C.palo(sobre(ctx, Rp * math.cos(a) * k, Rp * math.sin(a) * k), sobre(ctx, Rp * math.cos(a) * k, Rp * math.sin(a) * k, hp * k),
               0.06 * k, ctx.m.palo)
    Rb = 3.4
    alto = Rb * math.tan(math.radians(38))
    techo = C.tronco(sobre(ctx, 0, 0, (hp - 0.1) * k), Rb * k, 0.1 * k, alto * k, ctx.m.adobe, lados=40, abierto_arriba=True)
    C.paja_sobre(techo, ctx.m.paja, densidad=900000, largo=(0.022, 0.034), ancho=0.0007, semilla=31, capa=0.2 * k)
    return k, "La casa redonda con alero", dict(acimut=-25, elevacion=12)


def forma_W5(ctx):
    """La colmena (la colmena de paja de la lámina). Una colmena de ichu de 3,8 m al pie y 3,4 m de alto, hecha de seis
    faldones que se traslapan como tejas, sobre un anillo bajo de champa. La puerta, baja, al sur, con un marco de queñua."""
    k = 1 / 20
    ctx.m.champa = C.mat_tierra("champa_oscura", capas=False, escala_obj=14, claro=(0.10, 0.083, 0.06), oscuro=(0.035, 0.03, 0.022),
                                paja=True)
    R0, H, zb = 1.9, 3.4, 0.3
    for i in range(2):                               # el anillo de champa
        r = R0 - 0.2
        m = int(2 * math.pi * r / 0.42)
        for j in range(m):
            a = 2 * math.pi * (j + 0.5 * i) / m
            if abs(((a + math.pi / 2) + math.pi) % (2 * math.pi) - math.pi) * r < 0.35:
                continue
            F.bloque_champa(ctx, sobre(ctx, r * math.cos(a) * k, r * math.sin(a) * k, (i * 0.15 + 0.075) * k),
                            (0.40 * k, (2 * math.pi * r / m - 0.012) * k, 0.14 * k), rot_z=a)

    def radio(z):
        t = min(1.0, max(0.0, (z - zb) / (H - zb)))
        return R0 * math.sqrt(1 - t ** 1.6)
    n = 6
    for q in range(n):                               # los faldones, de abajo arriba, cada uno sobre el anterior
        z0 = zb + (H - zb) * q / n
        z1 = zb + (H - zb) * (q + 1) / n + 0.12
        r0, r1 = radio(z0) + 0.08, max(0.05, radio(z1))
        f_ = C.tronco(sobre(ctx, 0, 0, z0 * k), r0 * k, r1 * k, (z1 - z0) * k, ctx.m.adobe, lados=40, abierto_arriba=True, nombre="faldon")
        paja = C.paja_sobre(f_, ctx.m.paja, densidad=700000, largo=(0.022, 0.032), ancho=0.0008, semilla=40 + q, capa=0.12 * k)
        _despejar(paja, -0.33 * k, 0.33 * k, -9.0, 0.0, -9.0, ctx.zc + 1.07 * k)   # la paja se recorta en la puerta
    C.caja(sobre(ctx, 0, -(R0 + 0.05) * k, 0.55 * k), (0.62 * k, 0.12 * k, 1.0 * k), ctx.sombra if hasattr(ctx, "sombra") else
           C.mat_liso("sombra", (0.035, 0.03, 0.026)), "boca")
    for x in (-0.34, 0.34):
        C.palo(sobre(ctx, x * k, -(R0 + 0.1) * k, 0), sobre(ctx, x * k, -(R0 + 0.1) * k, 1.1 * k), 0.04 * k, ctx.m.palo)
    C.palo(sobre(ctx, -0.42 * k, -(R0 + 0.1) * k, 1.08 * k), sobre(ctx, 0.42 * k, -(R0 + 0.1) * k, 1.08 * k), 0.04 * k, ctx.m.palo)
    return k, "La colmena", dict(acimut=-20, elevacion=12)


def forma_W6(ctx):
    """El iglú de champa (el iglú de la lámina). Una cúpula de bloques de champa por aproximación de hiladas, de 4,3 m al
    pie y 2,1 m de alto, como un iglú hecho de tierra, con un túnel de entrada al sur, más bajo que la cúpula, que corta el
    viento antes de la puerta."""
    k = 1 / 20
    ctx.m.champa = C.mat_tierra("champa_oscura", capas=False, escala_obj=14, claro=(0.10, 0.083, 0.06), oscuro=(0.035, 0.03, 0.022),
                                paja=True)
    Ri, bh, cola = 1.75, 0.14, 0.40
    n = int(Ri / bh * 1.25)
    for i in range(n):                               # las hiladas: el radio sigue un cuarto de elipse
        z = i * bh
        t = min(1.0, z / (Ri * 1.05))
        r = Ri * math.sqrt(max(0.0, 1 - t * t))
        if r < 0.25:
            break
        rc = r + cola / 2
        m = max(6, int(2 * math.pi * rc / 0.27))
        for j in range(m):
            a = 2 * math.pi * (j + 0.5 * (i % 2)) / m
            if abs(((a + math.pi / 2) + math.pi) % (2 * math.pi) - math.pi) * rc < 0.42 and z < 0.95:
                continue                             # la puerta, al sur
            F.bloque_champa(ctx, sobre(ctx, rc * math.cos(a) * k, rc * math.sin(a) * k, (z + bh / 2) * k),
                            (cola * k, (2 * math.pi * rc / m - 0.012) * k, (bh - 0.01) * k), rot_z=a)
        zt = z + bh
    C.caja(sobre(ctx, 0, 0, (zt + 0.06) * k), (0.7 * k, 0.7 * k, 0.12 * k), ctx.m.champa, "tapa", bisel=0.01 * k)
    y0 = -(Ri + 0.2)                                 # el túnel: dos muros bajos de champa y un techo de champa
    for q in range(5):
        y = y0 - q * 0.26
        for x in (-0.55, 0.55):
            for h in range(6):
                F.bloque_champa(ctx, sobre(ctx, x * k, y * k, (h * bh + bh / 2) * k), (0.3 * k, 0.25 * k, (bh - 0.01) * k))
        F.bloque_champa(ctx, sobre(ctx, 0, y * k, (6 * bh + bh / 2) * k), (1.4 * k, 0.25 * k, (bh - 0.01) * k))
    return k, "El iglú de champa", dict(acimut=-25, elevacion=14)


def _nervios(ctx, k, perfil_r, z0, z1, mat, fila=0.26, paso=0.36, largo=0.17, sale=0.03, evitar=None):
    """Filas de nervios de barro en V invertida sobre una superficie de revolución de radio perfil_r(z)."""
    z, fila_n = z0, 0
    while z < z1:
        r = perfil_r(z)
        dz = 0.01
        drdz = (perfil_r(z + dz) - perfil_r(z - dz)) / (2 * dz)
        m = max(6, int(2 * math.pi * r / paso))
        for j in range(m):
            a = 2 * math.pi * (j + 0.5 * (fila_n % 2)) / m
            if evitar and evitar(a, z):
                continue
            radial = Vector((math.cos(a), math.sin(a), 0))
            arriba = (radial * drdz + Vector((0, 0, 1))).normalized()
            afuera = (radial - Vector((0, 0, 1)) * drdz).normalized()
            lado = Vector((-math.sin(a), math.cos(a), 0))
            P = radial * r + Vector((0, 0, z))
            cima = P + arriba * largo * 0.45 + afuera * sale
            for s in (-1, 1):
                pie = P - arriba * largo * 0.45 + lado * s * largo * 0.5 + afuera * sale * 0.6
                C.palo(Vector((cima.x * k, cima.y * k, ctx.zc + cima.z * k)), Vector((pie.x * k, pie.y * k, ctx.zc + pie.z * k)),
                       0.026 * k, mat, lados=6, nombre="nervio")
        z += fila
        fila_n += 1


def forma_W7(ctx):
    """La ojiva de barro (la cúpula ojival con relieves de la lámina). Una cúpula de adobe por aproximación de hiladas,
    revocada, sin base de piedra: arranca del suelo y sube en ojiva hasta 4,4 m. Por fuera la cubren nervios de barro en V
    invertida, que sirven de escalones. La puerta tiene forma de cerradura: angosta abajo y redonda arriba."""
    k = 1 / 20
    revoque = C.mat_tierra("revoque_ojiva", capas=False, escala_obj=6, claro=(0.42, 0.34, 0.25), oscuro=(0.27, 0.2, 0.14), paja=True)
    R0, H, e = 2.0, 4.4, 0.35

    def r_ext(z):
        t = min(1.0, max(0.0, z / H))
        return R0 * (1 - t ** 1.9) ** 0.62
    pts = [(r_ext(H * q / 30), H * q / 30) for q in range(31)]
    perfil = pts + [(max(0.0, r - e), z) for (r, z) in pts[::-1] if z < H - 0.3] + [(R0 - e, 0.0)]
    casco = F.revolver(ctx, perfil, revoque, k, lados=96, nombre="ojiva", cerrar=True)
    ranura = C.caja(sobre(ctx, 0, -R0 * k, 0.6 * k), (0.42 * k, 1.2 * k, 1.2 * k), revoque, "ranura")
    ojo = C.palo(sobre(ctx, 0, -(R0 + 0.6) * k, 1.3 * k), sobre(ctx, 0, -(R0 - 0.8) * k, 1.3 * k), 0.42 * k, revoque, lados=32,
                 nombre="ojo")
    _vaciar(casco, (ranura, ojo))
    C.caja(sobre(ctx, 0, -(R0 - 0.9) * k, 1.0 * k), (0.9 * k, 0.05 * k, 2.0 * k), C.mat_liso("oscuro", (0.02, 0.018, 0.015)), "fondo")
    _nervios(ctx, k, lambda z: r_ext(z), 0.35, H - 0.4, revoque,
             evitar=lambda a, z: abs(((a + math.pi / 2) + math.pi) % (2 * math.pi) - math.pi) < 0.32 and z < 1.9)
    return k, "La ojiva de barro", dict(acimut=-15, elevacion=10)


def forma_W8(ctx):
    """La cúpula sobre el cubo (la cúpula blanca sobre un cubo de la lámina). Un cubo de adobe de 3,4 m y 2,2 m de alto,
    revocado, y encima una cúpula de adobe de 2,8 m, revocada también, que arranca de un tambor bajo. Adentro, trompas de
    laja en las esquinas pasarían del cuadrado al círculo. Una puerta de arco al sur."""
    k = 1 / 20
    revoque = C.mat_tierra("revoque_cubo", capas=False, escala_obj=6, claro=(0.55, 0.5, 0.43), oscuro=(0.38, 0.34, 0.29), paja=True)
    L, H, e = 3.4, 2.2, 0.45
    cubo = C.caja(sobre(ctx, 0, 0, H / 2 * k), (L * k, L * k, H * k), revoque, "cubo", bisel=0.03 * k)
    adentro = C.caja(sobre(ctx, 0, 0, H / 2 * k), ((L - 2 * e) * k, (L - 2 * e) * k, (H + 0.2) * k), revoque, "adentro")
    vano = C.caja(sobre(ctx, 0, -L / 2 * k, 0.7 * k), (0.8 * k, 1.2 * k, 1.4 * k), revoque, "vano")
    arco = C.palo(sobre(ctx, 0, -(L / 2 + 0.6) * k, 1.4 * k), sobre(ctx, 0, -(L / 2 - 0.6) * k, 1.4 * k), 0.4 * k, revoque, lados=32,
                  nombre="arco")
    _vaciar(cubo, (adentro, vano, arco))
    C.caja(sobre(ctx, 0, -(L / 2 - e - 0.05) * k, 1.0 * k), (0.8 * k, 0.05 * k, 2.0 * k), C.mat_liso("oscuro", (0.02, 0.018, 0.015)), "fondo")
    Rt = L / 2 - 0.25
    F.revolver(ctx, [(Rt, H), (Rt, H + 0.35), (0.0, H + 0.35), (0.0, H)], revoque, k, lados=96, nombre="tambor", cerrar=True)
    pts = [(Rt * math.cos(math.pi / 2 * q / 20), H + 0.35 + Rt * math.sin(math.pi / 2 * q / 20)) for q in range(21)]
    F.revolver(ctx, pts + [(0.0, H + 0.35)], revoque, k, lados=96, nombre="cupula", cerrar=True)
    return k, "La cúpula sobre el cubo", dict(acimut=-25, elevacion=12)


def forma_W9(ctx):
    """La plataforma escalonada (la plataforma con la casita arriba de la lámina). Tres gradas de piedra de la cosecha,
    de 0,5 m cada una, que se retiran 0,6 m, sobre una base de 5,2 × 4,4 m, llenas de tierra y cubiertas de lajas. Una
    escalera de lajas sube por el frente. Arriba, una casita de adobe de 1,6 m con techo de lajas."""
    k = 1 / 20
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    X, Y, h, ret = 2.6, 2.2, 0.5, 0.6
    escalera = 0.45
    for g in range(3):
        x, y, z0 = X - g * ret, Y - g * ret, g * h
        sin = lambda z, y=y: [("s", -escalera, escalera)]
        _muro(ctx, ped, -x, x, -y, y, z0, z0 + h, 0.3, k, sin=sin, hz=0.25, nucleo=False)
        F.nucleo(ctx, -x + 0.3, x - 0.3, -y + 0.3, y - 0.3, z0, z0 + h, k, mat=ctx.m.tierra)
        for j in range(int(2 * x / 0.6)):            # las lajas de la grada
            cx = -x + (j + 0.5) * 2 * x / int(2 * x / 0.6)
            for yy in (-y + 0.3, y - 0.3):
                C.caja(sobre(ctx, cx * k, yy * k, (z0 + h + 0.03) * k), ((2 * x / int(2 * x / 0.6) - 0.02) * k, 0.62 * k, 0.06 * k),
                       ctx.m.piedra, "laja", rot=(0, 0, ctx.r.uniform(-0.04, 0.04)), bisel=0.006 * k)
    for q in range(6):                               # la escalera, de lajas, al frente
        C.caja(sobre(ctx, 0, (-Y + 0.15 + q * 0.3) * k, (q * 0.25 + 0.125) * k), (0.9 * k, 0.34 * k, 0.25 * k), ctx.m.piedra,
               "peldaño", bisel=0.008 * k)
    ado = C.Adobera(ctx.m.adobe, n=12, semilla=43)   # la casita de arriba
    z0, Lc = 3 * h + 0.06, 1.6
    for i in range(int(1.5 / 0.11)):
        z = z0 + i * 0.11
        for lado in "snoe":
            for j in range(4):
                u = -Lc / 2 + (j + 0.5) * Lc / 4
                if lado == "s" and abs(u) < 0.35 and i < 10:
                    continue
                if lado in "sn":
                    ado.poner(sobre(ctx, u * k, (-1 if lado == "s" else 1) * (Lc / 2 - 0.1) * k, (z + 0.055) * k),
                              ((Lc / 4 - 0.012) * k, 0.2 * k, 0.1 * k), inclinar=0.004)
                else:
                    ado.poner(sobre(ctx, (-1 if lado == "o" else 1) * (Lc / 2 - 0.1) * k, u * k, (z + 0.055) * k),
                              (0.2 * k, (Lc / 4 - 0.012) * k, 0.1 * k), inclinar=0.004)
    C.caja(sobre(ctx, 0, 0, (z0 + 1.55) * k), ((Lc + 0.3) * k, (Lc + 0.3) * k, 0.1 * k), ctx.m.piedra, "techo", bisel=0.01 * k)
    return k, "La plataforma escalonada", dict(acimut=-25, elevacion=14)


FORMAS_V = {"V1": forma_V1, "V2": forma_V2, "V3": forma_V3, "V4": forma_V4, "W1": forma_W1, "W2": forma_W2, "W3": forma_W3,
            "W4": forma_W4, "W5": forma_W5, "W6": forma_W6, "W7": forma_W7, "W8": forma_W8, "W9": forma_W9}
F.FORMAS.update(FORMAS_V)
