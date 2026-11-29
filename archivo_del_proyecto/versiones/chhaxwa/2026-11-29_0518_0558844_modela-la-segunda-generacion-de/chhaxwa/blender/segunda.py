"""La segunda generación de Chhaxwa: f1, f2, f3 y f4, en maqueta (segunda_generacion.md).

Las cuatro salen del análisis del 29 de noviembre, con las mejoras que el autor aceptó. Se arman con las mismas
herramientas que las formas de formas.py, que las suma a su lista con las claves F1 a F4. Las medidas sin fuente son
decisiones del proyecto. Se renderizan con renderizar.py: venv_bpy/bin/python chhaxwa/blender/renderizar.py F1 F2 F3 F4
"""

import math

import bmesh
from mathutils import Vector

import comun as C
import formas as F

sobre = F.sobre


def _en(a, rango):
    a = a % (2 * math.pi)
    return rango[0] < a < rango[1]


def _soga(ctx, a, b, k, r=0.012):
    return C.palo(sobre(ctx, a[0] * k, a[1] * k, a[2] * k), sobre(ctx, b[0] * k, b[1] * k, b[2] * k), r * k, ctx.m.paja,
                  lados=6, nombre="soga")


def _palo(ctx, a, b, r, k, nombre="palo"):
    return C.palo(sobre(ctx, a[0] * k, a[1] * k, a[2] * k), sobre(ctx, b[0] * k, b[1] * k, b[2] * k), r * k, ctx.m.palo,
                  nombre=nombre)


def _atadura(ctx, p, k, r=0.07):
    """Un amarre de soga de paja en una junta: un anillo corto, más oscuro."""
    return C.palo(sobre(ctx, p[0] * k, p[1] * k, (p[2] - 0.04) * k), sobre(ctx, p[0] * k, p[1] * k, (p[2] + 0.04) * k),
                  r * k, ctx.m.paja, lados=10, nombre="atadura")


def _palo_empalmado(ctx, a, b, r, k, piezas):
    """Un palo largo hecho de piezas cortas de queñua empalmadas y atadas: no hay queñua de ese largo."""
    a, b = Vector(a), Vector(b)
    for i in range(piezas):
        t0, t1 = max(0.0, i / piezas - 0.04), min(1.0, (i + 1) / piezas + 0.04)
        _palo(ctx, a.lerp(b, t0), a.lerp(b, t1), r * (1 - 0.06 * (i % 2)), k)
        if i:
            _atadura(ctx, a.lerp(b, i / piezas), k, r * 1.5)


def _red(ctx, centro, radio, k, colgar_de=None):
    """Una red de soga de paja llena de ch'äta, la piedra menuda que salió del muro: el lastre."""
    fina = ctx.pedrera("fina")
    cx, cy, cz = centro
    n = int(60 * (radio / 0.3) ** 2)
    for i in range(n):
        u, v = ctx.r.uniform(-1, 1), ctx.r.uniform(0, 2 * math.pi)
        s = math.sqrt(1 - u * u)
        rr = radio * ctx.r.uniform(0.75, 1.0)
        fina.poner(sobre(ctx, (cx + rr * s * math.cos(v)) * k, (cy + rr * s * math.sin(v)) * k, (cz + rr * u * 0.9) * k),
                   ctx.r.uniform(0.06, 0.1) * k)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=radio * 0.78 * k)
    C.objeto("nucleo_red", C.malla_de_bm(bm, "nucleo_red", ctx.sombra), sobre(ctx, cx * k, cy * k, cz * k))
    for j in range(6):                                   # las cuerdas de la red, en meridianos
        a = math.pi * j / 6
        pts = [Vector((cx + radio * 1.02 * math.cos(t) * math.cos(a), cy + radio * 1.02 * math.cos(t) * math.sin(a),
                       cz + radio * 0.95 * math.sin(t))) for t in [math.pi * (q / 8 - 0.5) for q in range(9)]]
        for p, q in zip(pts, pts[1:]):
            _soga(ctx, p, q, k, 0.008)
    if colgar_de:
        _soga(ctx, colgar_de, (cx, cy, cz + radio * 0.95), k)


def _prisma(ctx, perfil, eje, d0, d1, mat, k, nombre="prisma"):
    """Un polígono [(u, z), ...] extruido a lo largo de x (u = y) o de y (u = x), en metros reales."""
    bm = bmesh.new()

    def punto(u, z, d):
        return (d * k, u * k, ctx.zc + z * k) if eje == "x" else (u * k, d * k, ctx.zc + z * k)
    a = [bm.verts.new(punto(u, z, d0)) for (u, z) in perfil]
    b = [bm.verts.new(punto(u, z, d1)) for (u, z) in perfil]
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(len(perfil)):
        j = (i + 1) % len(perfil)
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return C.objeto(nombre, C.malla_de_bm(bm, nombre, mat, suave=False))


def _losa(ctx, p0, p1, ancho, grueso, mat, k, nombre="losa"):
    """Una losa delgada entre dos puntos (su eje largo), de un ancho dado en horizontal y perpendicular a ese eje."""
    a, b = Vector(p0), Vector(p1)
    d = b - a
    c = (a + b) / 2
    ob = C.caja(sobre(ctx, c.x * k, c.y * k, c.z * k), (ancho * k, d.length * k, grueso * k), mat, nombre)
    ob.rotation_mode = 'QUATERNION'
    horiz = Vector((d.x, d.y, 0))
    giro = math.atan2(-d.x, d.y) if horiz.length > 1e-9 else 0.0
    from mathutils import Quaternion
    q = Quaternion((0, 0, 1), giro) @ Quaternion((1, 0, 0), math.atan2(d.z, horiz.length))
    ob.rotation_quaternion = q
    return ob


# ----------------------------------------------------------------------------------------------------------------
# f1. El corral desfondado: el corral de E2 con un tramo de pirca vaciado y el techo colgado de un puente propio
# ----------------------------------------------------------------------------------------------------------------

F1 = dict(R=3.0, base=0.7, alto=1.4, cara=0.2, entrada=(225, 315), vaciado=(20, 70), Rb=3.4, Ra=0.3, Hc=3.4,
          z_alero=2.3, chhaxwa=(45, 135, 190, 330), redes=(25, 45, 65), puente_y=4.4, puente_z=6.7)


def forma_F1(ctx):
    """El corral desfondado. La pirca de doble cara de E2, con un tramo al noreste al que se le sacó el relleno por una
    boca al pie (la prueba 2): la cara de afuera se cayó arriba y la de adentro se ladea. El techo de E2, un cono de
    p'ira e ichu sobre pares y correas, no toca la pirca: cuelga por su anillo de arriba de un puente de dos tijeras de
    queñua empalmada, como la tienda del Corral de Radić (2017: 204), y se amarra a cuatro chhaxwa hincadas en la pirca.
    La ch'äta que salió del tramo cuelga en redes del borde del techo, como lastre."""
    p = F1
    k = 1 / 20
    ped, fina = ctx.pedrera(), ctx.pedrera("fina")
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    R, base, alto, cara = p["R"], p["base"], p["alto"], p["cara"]
    entrada = tuple(math.radians(g) for g in p["entrada"])
    vacio = tuple(math.radians(g) for g in p["vaciado"])
    boca = math.radians(sum(p["vaciado"]) / 2)
    z, capa = 0.0, 0
    while z < alto - 0.05:
        hz = ctx.r.uniform(0.18, 0.26)
        for radio, lado in ((R - cara / 2, "fuera"), (R - base + cara / 2, "dentro")):
            n = int(2 * math.pi * radio / 0.36)
            for j in range(n):
                a = 2 * math.pi * j / n + (0.5 / n if capa % 2 else 0)
                if _en(a, entrada):
                    continue
                inclina, dz = 0.0, 0.0
                if _en(a, vacio):
                    if lado == "fuera" and abs(a - boca) * radio < 0.2 and z < 0.3:
                        continue                         # la boca por donde se sacó el relleno
                    if lado == "fuera" and z > 0.75:
                        continue                         # arriba, la cara de afuera ya cayó
                    if lado == "dentro" and z > 1.0:
                        continue
                    inclina = (0.08 if lado == "dentro" else -0.05) * z / alto
                    dz = -0.03 * z
                rr = radio - inclina * z * 2
                ped.poner(sobre(ctx, rr * math.cos(a) * k, rr * math.sin(a) * k, (z + dz + hz / 2) * k), 0.36 * k,
                          rot=(inclina * 3, 0, a + math.pi / 2), aplanar=hz / 0.3)
        for _ in range(120):                             # el relleno de ch'äta, salvo en el tramo vaciado
            a = ctx.r.uniform(0, 2 * math.pi)
            if _en(a, entrada) or _en(a, vacio):
                continue
            rr = ctx.r.uniform(R - base + cara, R - cara)
            fina.poner(sobre(ctx, rr * math.cos(a) * k, rr * math.sin(a) * k, (z + ctx.r.uniform(0, hz)) * k), 0.07 * k)
        z += hz
        capa += 1
    for a in entrada:                                    # las cabezas de la pirca en la entrada
        c = R - base / 2
        C.caja(sobre(ctx, c * math.cos(a) * k, c * math.sin(a) * k, alto / 2 * k), (base * k, 0.06 * k, alto * k),
               ctx.m.tierra, "corte", rot=(0, 0, a + math.pi / 2))
    C.monton(ped, ((R + 0.7) * math.cos(boca) * k, (R + 0.7) * math.sin(boca) * k), 0.85 * k, 0.32 * k, 0.3 * k, ctx.r,
             z0=ctx.zc)                                 # las piedras de la cara que cayeron
    # el techo: el cono de E2, sin palos sobre la pirca
    Rb, Ra, Hc, za = p["Rb"], p["Ra"], p["Hc"], p["z_alero"]
    pend = Hc / (Rb - Ra)
    nz = 1 / math.hypot(pend, 1)

    def zc_(r):
        return za + (Rb - r) * pend
    rp = R - base / 2
    anillo = [((rp * math.cos(math.radians(g))), rp * math.sin(math.radians(g)), zc_(rp) - 0.20 / nz - 0.05)
              for g in range(0, 360, 30)]
    for a_, b_ in zip(anillo, anillo[1:] + anillo[:1]):
        _palo(ctx, a_, b_, 0.055, k, "anillo")
    arriba = [((Ra + 0.12) * math.cos(math.radians(g)), (Ra + 0.12) * math.sin(math.radians(g)), zc_(Ra + 0.12) - 0.155 / nz)
              for g in range(0, 360, 45)]
    for a_, b_ in zip(arriba, arriba[1:] + arriba[:1]):
        _palo(ctx, a_, b_, 0.04, k, "anillo_alto")
    for i in range(16):
        a = 2 * math.pi * i / 16 + 0.1
        r0, r1 = Rb - 0.08, Ra + 0.1
        _palo(ctx, (r0 * math.cos(a), r0 * math.sin(a), zc_(r0) - 0.155 / nz),
              (r1 * math.cos(a), r1 * math.sin(a), zc_(r1) - 0.155 / nz), 0.045, k, "par")
    faldon = math.hypot(Rb - Ra, Hc)
    nc = math.ceil((faldon - 0.10) / 0.70 - 1e-9)
    for q in range(nc + 1):                              # las correas, como en E2
        rc = Rb - (0.05 + q * (faldon - 0.10) / nc) * (Rb - Ra) / faldon
        for i in range(16):
            a0, a1 = 2 * math.pi * i / 16 + 0.1, 2 * math.pi * (i + 1) / 16 + 0.1
            _palo(ctx, (rc * math.cos(a0), rc * math.sin(a0), zc_(rc) - 0.085 / nz),
                  (rc * math.cos(a1), rc * math.sin(a1), zc_(rc) - 0.085 / nz), 0.025, k, "correa")
    t = C.tronco(sobre(ctx, 0, 0, za * k), Rb * k, Ra * k, Hc * k, ctx.m.barro, lados=40, abierto_arriba=True, nombre="pira")
    md = t.modifiers.new("espesor", 'SOLIDIFY'); md.thickness = 0.06 * k; md.offset = -1
    C.paja_sobre(t, ctx.m.paja, densidad=900000, largo=(0.022, 0.034), ancho=0.0007, semilla=17, capa=0.2 * k)
    # el puente: dos tijeras de queñua empalmada, al norte y al sur, y una viga armada de piezas cortas
    Y, Z = p["puente_y"], p["puente_z"]
    for s in (-1, 1):
        for dx in (-1.3, 1.3):
            _palo_empalmado(ctx, (dx, s * Y, 0.0), (0, s * Y, Z), 0.07, k, 4)
        _atadura(ctx, (0, s * Y, Z), k, 0.12)
    for zz in (Z, Z - 0.45):                             # los dos cordones de la viga
        _palo_empalmado(ctx, (0, -Y - 0.3, zz), (0, Y + 0.3, zz), 0.06, k, 6)
    n_tramos = 8
    for i in range(n_tramos + 1):                        # montantes y diagonales cortos
        y = -Y + 2 * Y * i / n_tramos
        _palo(ctx, (0, y, Z - 0.45), (0, y, Z), 0.045, k, "montante")
        if i < n_tramos:
            y2 = -Y + 2 * Y * (i + 1) / n_tramos
            _palo(ctx, (0, y, Z - 0.45), (0, y2, Z), 0.04, k, "diagonal")
    for g in range(0, 360, 90):                          # el cono cuelga de su anillo de arriba
        a = math.radians(g + 45)
        _soga(ctx, (0, 0.25 * math.sin(a), Z - 0.45), arriba[int(g / 45)], k, 0.018)
    # las chhaxwa: piedras hincadas en lo alto de la pirca, donde se amarra el techo contra el viento
    for g in p["chhaxwa"]:
        a = math.radians(g)
        ped.poner(sobre(ctx, rp * math.cos(a) * k, rp * math.sin(a) * k, (alto + 0.16) * k), 0.42 * k,
                  rot=(math.pi / 2, 0, a), aplanar=0.45, nombre="chhaxwa")
        borde = (Rb - 0.15) * math.cos(a), (Rb - 0.15) * math.sin(a), zc_(Rb - 0.15) - 0.155 / nz
        _soga(ctx, (rp * math.cos(a), rp * math.sin(a), alto + 0.3), borde, k)
    # el lastre: la ch'äta del tramo vaciado, en redes colgadas del borde del techo
    for g in p["redes"]:
        a = math.radians(g)
        borde = (Rb - 0.05) * math.cos(a), (Rb - 0.05) * math.sin(a), zc_(Rb - 0.05) - 0.155 / nz
        _red(ctx, (borde[0] * 1.04, borde[1] * 1.04, 1.55), 0.26, k, colgar_de=borde)
    return k, "El corral desfondado", dict(elevacion=13, acimut=135)


# ----------------------------------------------------------------------------------------------------------------
# f2. La chujlla-estuche y la rampa del intruso
# ----------------------------------------------------------------------------------------------------------------

F2 = dict(largo=3.6, ancho=2.0, muro=0.5, alto_pirca=1.0, cumbrera=2.0, rampa=9.6, alto_rampa=1.6, paso=0.6)


def forma_F2(ctx):
    """La chujlla-estuche. Una pirca de un metro y, encima, un armazón de palos cortos atados en tijeras a 45° hasta los
    dos metros de la novela (p. 30), forrado con fajas de p'ira. Los pares se atan a chhaxwa hincadas en lo alto de la
    pirca. Del armazón cuelgan las hoces, el arado y el yugo (pp. 30-31). Desde el este llega una rampa recta de piedra
    de la cosecha que empieza a 1,6 m del suelo y baja hasta la puerta, un paso volado que se cierra a 96 cm (prueba 3):
    se entra de rodillas. Adentro, el fogón y el t'uju al noreste, apuntado al sol del 21 de junio a las 10."""
    p = F2
    k = 1 / 20
    ped, fina = ctx.pedrera(), ctx.pedrera("fina")
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    L, W, e, hp, hc = p["largo"], p["ancho"], p["muro"], p["alto_pirca"], p["cumbrera"]
    X, Y = L / 2 + e, W / 2 + e                          # medio largo y medio ancho por fuera
    cara = 0.17
    z = 0.0
    while z < hp - 0.02:                                 # la pirca de doble cara, con la puerta al este
        hz = 0.2
        sin_e = (("e", -0.5, 0.5),)
        F.caras_de_piedra(ctx, ped, -X, X, -Y, Y, z, hz, cara, k, sin=sin_e)
        F.caras_de_piedra(ctx, ped, -L / 2 - cara, L / 2 + cara, -W / 2 - cara, W / 2 + cara, z, hz, cara, k,
                          sin=(("e", -0.5, 0.5),))
        z += hz
    for (x0, x1, y0, y1) in ((-X + cara, -L / 2 - cara, -Y + cara, Y - cara), (L / 2 + cara, X - cara, -Y + cara, -0.5),
                             (L / 2 + cara, X - cara, 0.5, Y - cara), (-L / 2 - cara, L / 2 + cara, -Y + cara, -W / 2 - cara),
                             (-L / 2 - cara, L / 2 + cara, W / 2 + cara, Y - cara)):
        F.nucleo(ctx, x0, x1, y0, y1, 0, hp - 0.02, k)
    # la puerta: jambas de 60 cm y tres hiladas de 12 cm que vuelan 10 cm hasta cerrarse a 96 cm (prueba 3)
    xe0, xe1 = L / 2, X
    for zz in (0.0, 0.2, 0.4):
        for s in (-1, 1):
            C.hilada_recta(ped, (xe0 * k, s * 0.4 * k), (xe1 * k, s * 0.4 * k), ctx.zc + zz * k, 0.2 * k, 0.2 * k, ctx.r,
                           largo=(1.0, 1.6))
    for j in range(3):
        mitad = p["paso"] / 2 - 0.1 * (j + 1)
        for s in (-1, 1):
            y0, y1 = sorted((s * mitad, s * 0.5))
            C.hilada_recta(ped, (xe0 * k, (y0 + y1) / 2 * k - 0.0), (xe1 * k, (y0 + y1) / 2 * k), ctx.zc + (0.6 + 0.12 * j) * k,
                           0.12 * k, (y1 - y0) * k, ctx.r, largo=(1.2, 2.0))
    C.caja(sobre(ctx, (xe0 + xe1) / 2 * k, 0, 0.98 * k), ((xe1 - xe0) * k, 1.0 * k, 0.05 * k), ctx.m.piedra, "laja")
    # el armazón: tijeras de pares de 1,41 m a 45°, cada 60 cm, con correas cortas entre una y otra
    xs = [-L / 2 + 0.6 * i for i in range(int(round(L / 0.6)) + 1)]
    for x in xs:
        for s in (-1, 1):
            _palo(ctx, (x, s * W / 2, hp), (x, 0, hc), 0.035, k, "par")
            ped.poner(sobre(ctx, x * k, s * (W / 2 + 0.2) * k, (hp + 0.12) * k), 0.32 * k, rot=(math.pi / 2, 0, 0),
                      aplanar=0.4, nombre="chhaxwa")
            _soga(ctx, (x, s * (W / 2 + 0.15), hp + 0.15), (x, s * (W / 2 - 0.05), hp + 0.05), k)
        _atadura(ctx, (x, 0, hc), k, 0.05)
    for s in (-1, 1):
        for t in (0.15, 0.4, 0.65, 0.9):
            y, zz = s * W / 2 * (1 - t), hp + (hc - hp) * t
            for x0, x1 in zip(xs, xs[1:]):
                _palo(ctx, (x0, y, zz), (x1, y, zz), 0.022, k, "correa")
    # el forro: fajas de p'ira por fuera, en los dos faldones y en los dos tímpanos, y un poco de ichu encima
    for s in (-1, 1):
        f = _losa(ctx, (0, s * (W / 2 + 0.08), hp - 0.02), (0, 0.0, hc + 0.06), L + 0.3, 0.06, ctx.m.barro, k, "pira")
        C.paja_sobre(f, ctx.m.paja, densidad=500000, largo=(0.018, 0.03), ancho=0.0007, semilla=31 + s, capa=0.12 * k)
    for s in (-1, 1):
        bm = bmesh.new()
        x0 = s * (L / 2 + 0.1)
        v = [bm.verts.new((xx * k, yy * k, ctx.zc + zz * k)) for (xx, yy, zz) in
             ((x0, -W / 2 - 0.08, hp), (x0, W / 2 + 0.08, hp), (x0, 0, hc + 0.05),
              (x0 + s * 0.06, -W / 2 - 0.08, hp), (x0 + s * 0.06, W / 2 + 0.08, hp), (x0 + s * 0.06, 0, hc + 0.05))]
        for cara_ in ((0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
            bm.faces.new([v[i] for i in cara_])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
        C.objeto("timpano", C.malla_de_bm(bm, "timpano", ctx.m.barro, suave=False))
    # adentro: el fogón al centro, las herramientas colgadas y el t'uju al noreste
    for dy in (-0.15, 0.15):
        for j in range(3):
            ped.poner(sobre(ctx, (j - 1) * 0.18 * k, dy * k, 0.08 * k), 0.15 * k, aplanar=0.8)
    _palo(ctx, (-1.2, 0.35, 1.55), (-0.1, 0.35, 1.3), 0.03, k, "arado")
    C.caja(sobre(ctx, -0.05 * k, 0.35 * k, 1.27 * k), (0.25 * k, 0.06 * k, 0.05 * k), ctx.m.palo, "reja")
    _soga(ctx, (-1.0, 0.35, 1.55), (-1.0, 0.3, 1.82), k)
    _soga(ctx, (-0.3, 0.35, 1.35), (-0.3, 0.25, 1.85), k)
    _palo(ctx, (0.4, -0.55, 1.5), (1.4, -0.55, 1.5), 0.035, k, "yugo")
    for x in (0.65, 1.15):
        _palo(ctx, (x, -0.55, 1.5), (x, -0.55, 1.38), 0.02, k, "yugo")
    _soga(ctx, (0.6, -0.55, 1.52), (0.6, -0.45, 1.6), k)
    _soga(ctx, (1.2, -0.55, 1.52), (1.2, -0.45, 1.6), k)
    for x in (-1.5, -1.3):
        C.caja(sobre(ctx, x * k, -0.6 * k, 1.35 * k), (0.03 * k, 0.28 * k, 0.03 * k), ctx.m.terciado, "hoz")
        _soga(ctx, (x, -0.6, 1.45), (x, -0.55, 1.55), k)
    s_ = C.vector_sol()
    p_in = Vector((L / 2 - 0.05, W / 2 - 0.05, 0.65))
    t_ = 0.0
    while t_ < 2.0 and abs((p_in + s_ * t_).x) < X and abs((p_in + s_ * t_).y) < Y:
        t_ += 0.02
    C.palo((p_in - s_ * 0.1) * k + Vector((0, 0, ctx.zc)), (p_in + s_ * (t_ + 0.03)) * k + Vector((0, 0, ctx.zc)), 0.075 * k,
           ctx.sombra, lados=12, nombre="tuju")
    # la rampa del intruso: de piedra de la cosecha, recta, del este; empieza a 1,6 m y baja hasta la puerta
    x0, x1, H = X, X + p["rampa"], p["alto_rampa"]
    pend = H / (x1 - x0)
    zz = 0.0
    while zz < H - 0.05:
        xa = x0 + zz / pend
        for s in (-1, 1):
            C.hilada_recta(ped, (xa * k, s * 0.45 * k), (x1 * k, s * 0.45 * k), ctx.zc + zz * k, 0.2 * k, 0.22 * k, ctx.r,
                           largo=(1.2, 2.2))
        F.nucleo(ctx, xa, x1, -0.35, 0.35, zz, zz + 0.2, k)
        zz += 0.2
    n = int((x1 - x0) / 0.62)
    for i in range(n):                                   # las lajas del piso de la rampa
        xa, xb = x0 + i * (x1 - x0) / n, x0 + (i + 1) * (x1 - x0) / n
        C.caja(sobre(ctx, (xa + xb) / 2 * k, 0, (((xa + xb) / 2 - x0) * pend + 0.03) * k), ((xb - xa - 0.02) * k, 0.88 * k,
                   0.05 * k), ctx.m.piedra, "laja", rot=(0, -math.atan(pend), 0), bisel=0.004 * k)
    C.caja(sobre(ctx, (x1 + 0.3) * k, 0, H / 2 * k), (0.6 * k, 0.9 * k, H * k), ctx.sombra, "cabeza")
    for zz in range(int(H / 0.2)):
        C.hilada_recta(ped, ((x1 + 0.55) * k, -0.45 * k), ((x1 + 0.55) * k, 0.45 * k), ctx.zc + zz * 0.2 * k, 0.2 * k, 0.2 * k,
                       ctx.r, largo=(1.2, 2.0), exacto=True)
    return k, "La chujlla-estuche y la rampa del intruso", dict(acimut=52, elevacion=27)


# ----------------------------------------------------------------------------------------------------------------
# f3. La trinchera en el montón
# ----------------------------------------------------------------------------------------------------------------

F3 = dict(parcelas=160, largo=7.0, talud=40.0, trinchera=0.6, forro=1.8, codales=(0.6, 1.2, 1.7), paso_postes=1.0,
          celda=0.7)


def alto_del_monton(parcelas, largo=7.0, talud=40.0, m3=0.44):
    """El alto de un montón alargado de talud dado: un prisma de sección triangular con medio cono en cada punta."""
    V = parcelas * m3
    tg = math.tan(math.radians(talud))
    h = 0.1
    for _ in range(60):
        f = largo * h * h / tg + math.pi / 3 * h ** 3 / tg ** 2 - V
        df = 2 * largo * h / tg + math.pi * h * h / tg ** 2
        h -= f / df
    return h


def forma_F3(ctx):
    """La trinchera en el montón. La piedra de 160 parcelas despedregadas (0,44 m³ cada una, la prueba 1) en un montón
    alargado, partido por una trinchera de 60 cm forrada abajo con callapos de queñua y codales, como el plano 450 de la
    mina (p. 145); arriba, donde la piedra puede tenderse a 40°, se abre en V. Al centro, una celda volada forrada de
    ichu, donde cuelgan el arado y el yugo, sin bueyes (pp. 31, 105 y 156)."""
    p = F3
    k = 1 / 25
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    tg = math.tan(math.radians(p["talud"]))
    h = alto_del_monton(p["parcelas"], p["largo"], p["talud"])
    Lm, w, hv = p["largo"] / 2, p["trinchera"] / 2, p["forro"]

    def b(zz):                                           # medio ancho del montón a la altura zz
        return max(0.0, (h - zz) / tg)

    def medio_trinchera(zz):
        return w if zz <= hv else w + (zz - hv) / tg
    # el cuerpo oscuro del montón, en cuatro piezas, para que no se vea a través
    for s in (-1, 1):
        _prisma(ctx, [(-b(0), 0), (b(0), 0), (0, h)], "x", s * (w + (h - hv) / tg), s * Lm, ctx.sombra, k, "nucleo")
        _prisma(ctx, [(-b(0), 0), (b(0), 0), (b(hv), hv), (-b(hv), hv)], "x", s * w * 1.05, s * (w + (h - hv) / tg),
                ctx.sombra, k, "nucleo")
        cono = C.tronco(sobre(ctx, s * Lm * k, 0, 0), b(0) * 0.97 * k, 0.02 * k, h * 0.97 * k, ctx.sombra, lados=24,
                        nombre="nucleo")
    # las piedras de la superficie: los dos faldones, las dos puntas y la V de la trinchera
    paso = 0.36
    for s in (-1, 1):
        for i in range(int(Lm / paso) + 1):
            x = s * (w + 0.1 + i * paso)
            if abs(x) > Lm:
                break
            n = int(b(0) / paso * 1.3)
            for j in range(n + 1):
                for lado in (-1, 1):
                    t = j / n
                    yy, zz = lado * b(0) * (1 - t), h * t
                    if abs(x) < medio_trinchera(zz) + 0.1:
                        continue
                    ped.poner(sobre(ctx, (x + ctx.r.uniform(-0.08, 0.08)) * k, yy * k, (zz + 0.08) * k),
                              ctx.r.uniform(0.28, 0.42) * k, rot=(ctx.r.uniform(-0.5, 0.5), ctx.r.uniform(-0.5, 0.5),
                                                                   ctx.r.uniform(0, 6.28)), aplanar=0.75)
        for j in range(int(h / 0.3) + 1):               # las puntas: medio cono de piedra
            zz = j * 0.3
            rr = b(zz)
            m = max(1, int(math.pi * rr / 0.34))
            for i in range(m + 1):
                a = -math.pi / 2 + math.pi * i / m
                ped.poner(sobre(ctx, (s * Lm + s * rr * math.cos(a)) * k, rr * math.sin(a) * k, (zz + 0.1) * k),
                          ctx.r.uniform(0.28, 0.4) * k, rot=(ctx.r.uniform(-0.5, 0.5), 0.3, ctx.r.uniform(0, 6.28)),
                          aplanar=0.75)
        zz = hv                                          # la V: piedras tendidas a 40°
        while zz < h - 0.1:
            x = s * (medio_trinchera(zz) + 0.05)
            n = int(2 * b(zz) / 0.34)
            for i in range(n + 1):
                yy = -b(zz) + 2 * b(zz) * i / max(n, 1)
                ped.poner(sobre(ctx, x * k, yy * k, (zz + 0.08) * k), ctx.r.uniform(0.26, 0.36) * k,
                          rot=(0.2, s * 0.7, ctx.r.uniform(0, 6.28)), aplanar=0.7)
            zz += 0.22
    # el forro de callapos, los postes y los codales
    zz = 0.05
    while zz < hv:
        for s in (-1, 1):
            if s == 1 and zz < 1.0:
                for (y0, y1) in ((-b(zz), -p["celda"] / 2 - 0.05), (p["celda"] / 2 + 0.05, b(zz))):
                    if y1 - y0 > 0.2:
                        _palo(ctx, (s * (w + 0.05), y0, zz), (s * (w + 0.05), y1, zz), 0.05, k, "callapo")
            else:
                _palo(ctx, (s * (w + 0.05), -b(zz), zz), (s * (w + 0.05), b(zz), zz), 0.05, k, "callapo")
        zz += 0.1
    ny = int(b(0) / p["paso_postes"])
    for i in range(-ny, ny + 1):
        y = i * p["paso_postes"]
        if abs(y) < p["celda"] / 2 + 0.1:
            continue
        top = min(hv, h - abs(y) * tg) - 0.05
        if top < 0.3:
            continue
        for s in (-1, 1):
            _palo(ctx, (s * (w - 0.05), y, 0.0), (s * (w - 0.05), y, top), 0.05, k, "poste")
        for zc in p["codales"]:
            if zc < top:
                _palo(ctx, (-(w - 0.1), y, zc), (w - 0.1, y, zc), 0.04, k, "codal")
    _palo(ctx, (w + 0.05, -p["celda"] / 2 - 0.1, 1.05), (w + 0.05, p["celda"] / 2 + 0.1, 1.05), 0.06, k, "dintel")
    C.caja(sobre(ctx, (w + 0.4) * k, 0, 0.5 * k), (0.6 * k, p["celda"] * k, 1.0 * k), ctx.sombra, "boca")
    return k, "La trinchera en el montón", dict(acimut=18, elevacion=36)


# ----------------------------------------------------------------------------------------------------------------
# f4. El corral vaciado y la palanca
# ----------------------------------------------------------------------------------------------------------------

F4 = dict(largo=8.0, ancho=6.0, muro=0.7, alto=1.4, entrada=1.0, circulo=(5.0, 4.0, 3.2), vigas=(-3.0, -1.5, 0.0, 1.5, 3.0),
          fulcro=0.6, brazo_afuera=2.9, techo=2.5, z_viga=2.3, red=0.40, armada=0.50)   # cola, red y viga: palanca_f4.py


def tramos_vaciados(p=F4):
    """Los tramos de pirca que quedan dentro del círculo del radio urbano, como (lado, t0, t1) a lo largo de cada cara."""
    cx, cy, r = p["circulo"]
    X, Y = p["largo"] / 2, p["ancho"] / 2
    out = []
    for lado, fijo, eje in (("n", Y, "x"), ("s", -Y, "x"), ("e", X, "y"), ("o", -X, "y")):
        d = (fijo - cy) if eje == "x" else (fijo - cx)
        if abs(d) >= r:
            continue
        m = math.sqrt(r * r - d * d)
        c = cx if eje == "x" else cy
        lim = X if eje == "x" else Y
        t0, t1 = max(-lim, c - m), min(lim, c + m)
        if t1 > t0:
            out.append((lado, t0, t1))
    return out


def forma_F4(ctx):
    """El corral vaciado y la palanca. Un corral recto de pirca de doble cara, como el que la chola Encarnación les cede
    a los Villca (p. 92), cortado por un círculo trazado en el suelo, el radio urbano (p. 96). Donde el círculo pasa por
    la pirca se le sacó el relleno. Esa ch'äta cuelga en redes de la cola de cinco vigas de queñua empalmada que pivotan
    sobre pilas de piedra propias, afuera del muro, y cargan un techo de un agua a 45° de fajas de p'ira sobre correas,
    90 cm por encima de la pirca. Cada palanca es una viga armada de dos cordones, a 50 cm, con montantes y diagonales
    cortos, porque sobre el fulcro carga todo el momento del techo (palanca_f4.py)."""
    p = F4
    k = 1 / 25
    ped, fina = ctx.pedrera(), ctx.pedrera("fina")
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    X, Y, e, H = p["largo"] / 2, p["ancho"] / 2, p["muro"], p["alto"]
    cara = 0.2
    vacios = tramos_vaciados(p)
    sin_ext = (("s", -p["entrada"] / 2, p["entrada"] / 2),)
    z = 0.0
    while z < H - 0.05:
        hz = 0.2
        F.caras_de_piedra(ctx, ped, -X, X, -Y, Y, z, hz, cara, k, sin=sin_ext)
        F.caras_de_piedra(ctx, ped, -X + e - cara, X - e + cara, -Y + e - cara, Y - e + cara, z, hz, cara, k, sin=sin_ext)
        z += hz
    # el relleno de ch'äta, salvo en los tramos que corta el círculo
    def vaciado(lado, t):
        return any(l == lado and t0 < t < t1 for (l, t0, t1) in vacios)
    for (lado, fijo, eje, lim) in (("n", Y - e / 2, "x", X), ("s", -Y + e / 2, "x", X), ("e", X - e / 2, "y", Y),
                                   ("o", -X + e / 2, "y", Y)):
        for _ in range(int(lim * 2 / 0.08)):
            t = ctx.r.uniform(-lim + e, lim - e)
            if vaciado(lado, t) or (lado == "s" and abs(t) < p["entrada"] / 2):
                continue
            u = ctx.r.uniform(-e / 2 + cara, e / 2 - cara)
            zz = ctx.r.uniform(0.05, H - 0.1)
            xx, yy = (t, fijo + u) if eje == "x" else (fijo + u, t)
            fina.poner(sobre(ctx, xx * k, yy * k, zz * k), ctx.r.uniform(0.05, 0.08) * k)
    # el círculo del radio urbano, trazado en el suelo con una línea blanca
    cx, cy, r = p["circulo"]
    bm = bmesh.new()
    n = 160
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        pts = [(cx + rr * math.cos(a), cy + rr * math.sin(a)) for (rr, a) in ((r - 0.03, a0), (r + 0.03, a0), (r + 0.03, a1),
                                                                               (r - 0.03, a1))]
        if all(abs(x) < X and abs(y) < Y and (abs(x) > X - e or abs(y) > Y - e) for x, y in pts):
            continue                                     # sobre la pirca no se ve
        bm.faces.new([bm.verts.new((x * k, y * k, ctx.zc + 0.004)) for x, y in pts])
    C.objeto("radio_urbano", C.malla_de_bm(bm, "radio_urbano", ctx.m.yeso, suave=False))
    # las pilas del fulcro, afuera del muro norte, y las cinco palancas
    yf, zv, b_out, prof = Y + p["fulcro"], p["z_viga"], p["brazo_afuera"], p["techo"]
    y_in = Y - e                                         # la cara de adentro del muro norte
    zt, zb = zv + 0.06, zv + 0.06 - p["armada"]          # los dos cordones de la viga armada
    for x in p["vigas"]:
        zz = 0.0
        while zz < zb - 0.1:                             # la pila llega a 1,8 m, bajo el cordón de abajo
            F.caras_de_piedra(ctx, ped, x - 0.35, x + 0.35, yf - 0.35, yf + 0.35, zz, 0.2, 0.2, k)
            zz += 0.2
        F.nucleo(ctx, x - 0.15, x + 0.15, yf - 0.15, yf + 0.15, 0, zb - 0.06, k)
        y0, y1 = yf + b_out, y_in - prof
        for zc in (zt, zb):
            _palo_empalmado(ctx, (x, y0, zc), (x, y1, zc), 0.05, k, 3)
        n_tramos = max(2, round((y0 - y1) / 0.6))
        for i in range(n_tramos + 1):                     # montantes y diagonales cortos
            y = y0 + (y1 - y0) * i / n_tramos
            _palo(ctx, (x, y, zb), (x, y, zt), 0.04, k, "montante")
            if i < n_tramos:
                y2 = y0 + (y1 - y0) * (i + 1) / n_tramos
                _palo(ctx, (x, y, zb), (x, y2, zt), 0.035, k, "diagonal")
        _palo(ctx, (x, y_in - prof, zv), (x, y_in - prof, zv + prof), 0.05, k, "puntal")
        _palo(ctx, (x, y_in, zv + 0.1), (x, y_in - prof, zv + prof + 0.05), 0.05, k, "par")
        _red(ctx, (x, yf + b_out, zv - 1.05), p["red"], k, colgar_de=(x, yf + b_out, zb))
    faldon = prof * math.sqrt(2)
    nc = math.ceil((faldon - 0.1) / 0.7 - 1e-9)
    for q in range(nc + 1):
        t = (0.05 + q * (faldon - 0.1) / nc) / faldon
        yy, zz = y_in - prof * t, zv + 0.1 + prof * t + 0.05
        _palo(ctx, (p["vigas"][0] - 0.4, yy, zz), (p["vigas"][-1] + 0.4, yy, zz), 0.025, k, "correa")
    f = _losa(ctx, (0, y_in + 0.05, zv + 0.17), (0, y_in - prof - 0.05, zv + prof + 0.2), p["vigas"][-1] * 2 + 1.0, 0.06,
              ctx.m.barro, k, "pira")
    C.paja_sobre(f, ctx.m.paja, densidad=700000, largo=(0.018, 0.03), ancho=0.0007, semilla=41, capa=0.15 * k)
    return k, "El corral vaciado y la palanca", dict(acimut=140, elevacion=22)


FORMAS_F = {"F1": forma_F1, "F2": forma_F2, "F3": forma_F3, "F4": forma_F4}
F.FORMAS.update(FORMAS_F)
