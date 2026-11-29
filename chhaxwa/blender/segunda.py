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


def _red(ctx, centro, radio, k, colgar_de=None, r_soga=0.012):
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
        _soga(ctx, colgar_de, (cx, cy, cz + radio * 0.95), k, r_soga)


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

F1 = dict(R=3.0, base=0.7, alto=1.4, cara=0.2, entrada=(260, 280), boca=45, relleno=1.0, z_alero=2.3, Rb=3.4, Ra=0.3,
          Hc=3.4, postes=tuple(range(0, 360, 36)), lastres=(0, 45, 90, 135, 180, 225, 315), r_lastre=4.4, red0=0.25)


def radio_de_la_red(relleno, p=F1):
    """El radio de cada red de lastre: la piedra con que empieza y la ch'äta que sale del relleno, repartida."""
    R, base, alto, cara = p["R"], p["base"], p["alto"], p["cara"]
    rp = R - base / 2
    nucleo = (base - 2 * cara) * alto * 2 * math.pi * rp * (1 - (p["entrada"][1] - p["entrada"][0]) / 360)
    v = 4 / 3 * math.pi * p["red0"] ** 3 + (1 - relleno) * nucleo / len(p["lastres"])
    return (3 * v / (4 * math.pi)) ** (1 / 3)


def techo_de_e2(ctx, k, rp, angulos, z_pie, alto, nombre_pie="poste"):
    """El cono de E2: palos hasta un anillo atado, dieciséis pares, correas, fajas de p'ira e ichu. Devuelve el alero."""
    p = F1
    Rb, Ra, Hc, z_alero = p["Rb"], p["Ra"], p["Hc"], p["z_alero"]

    def z_cono(r):
        return z_alero + (Rb - r) / (Rb - Ra) * Hc
    nz = 1 / math.hypot(Hc / (Rb - Ra), 1)
    z_anillo = z_cono(rp) - 0.20 / nz - 0.05
    for g in angulos:
        a = math.radians(g)
        _palo(ctx, (rp * math.cos(a), rp * math.sin(a), z_pie), (rp * math.cos(a), rp * math.sin(a), z_anillo - 0.05), 0.06,
              k, nombre_pie)
    for g0, g1 in zip(angulos, list(angulos[1:]) + [angulos[0] + 360]):
        a0, a1 = math.radians(g0), math.radians(g1)
        _palo(ctx, (rp * math.cos(a0), rp * math.sin(a0), z_anillo), (rp * math.cos(a1), rp * math.sin(a1), z_anillo), 0.055,
              k, "anillo")
    aleros = []
    for i in range(16):
        a = 2 * math.pi * i / 16 + 0.1
        r0, r1 = Rb - 0.08, Ra + 0.1
        _palo(ctx, (r0 * math.cos(a), r0 * math.sin(a), z_cono(r0) - 0.155 / nz),
              (r1 * math.cos(a), r1 * math.sin(a), z_cono(r1) - 0.155 / nz), 0.045, k, "par")
        aleros.append((a, (r0 * math.cos(a), r0 * math.sin(a), z_cono(r0) - 0.155 / nz)))
    faldon = math.hypot(Rb - Ra, Hc)
    nc = math.ceil((faldon - 0.10) / 0.70 - 1e-9)
    for q in range(nc + 1):
        rc = Rb - (0.05 + q * (faldon - 0.10) / nc) * (Rb - Ra) / faldon
        zc = z_cono(rc) - 0.085 / nz
        for i in range(16):
            a0_, a1_ = 2 * math.pi * i / 16 + 0.1, 2 * math.pi * (i + 1) / 16 + 0.1
            _palo(ctx, (rc * math.cos(a0_), rc * math.sin(a0_), zc), (rc * math.cos(a1_), rc * math.sin(a1_), zc), 0.025, k,
                  "correa")
    t = C.tronco(sobre(ctx, 0, 0, z_alero * k), Rb * k, Ra * k, Hc * k, ctx.m.barro, lados=40, abierto_arriba=True,
                 nombre="pira")
    md = t.modifiers.new("espesor", 'SOLIDIFY'); md.thickness = 0.06 * k; md.offset = -1
    C.paja_sobre(t, ctx.m.paja, densidad=900000, largo=(0.022, 0.034), ancho=0.0007, semilla=17, capa=0.2 * k)
    return aleros


def forma_F1(ctx):
    """El corral desfondado, alternativa a E2, como lo dibujó el autor el 29 de noviembre. La pirca y el cono son los de
    E2, con su franja de cielo de 90 cm, pero los palos no se paran sobre la pirca: se hincan en el relleno de ch'äta
    hasta el suelo, y el relleno es lo que los tiene derechos. Del alero bajan sogas a redes de lastre en el suelo. A
    medida que el relleno sale por una boca al pie (la prueba 2), los palos se sueltan, las sogas toman el techo y la
    ch'äta pasa a las redes. Se dibuja con el relleno entero, como el corte del autor."""
    p = F1
    k = 1 / 20
    ped, fina = ctx.pedrera(), ctx.pedrera("fina")
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    R, base, alto, cara = p["R"], p["base"], p["alto"], p["cara"]
    e0, e1 = (math.radians(g) for g in p["entrada"])
    boca = math.radians(p["boca"])
    nivel = p["relleno"] * alto
    z = 0.0
    while z < alto - 0.05:
        hz = ctx.r.uniform(0.18, 0.26)
        for radio, lado in ((R - cara / 2, "fuera"), (R - base + cara / 2, "dentro")):
            n = int(2 * math.pi * radio / 0.36)
            for j in range(n):
                a = 2 * math.pi * j / n + (0.5 / n if int(z * 10) % 2 else 0)
                if e0 < a < e1:
                    continue
                if lado == "fuera" and p["relleno"] < 1 and abs(a - boca) * radio < 0.22 and z < 0.3:
                    continue                             # la boca por donde sale el relleno (prueba 2)
                ped.poner(sobre(ctx, radio * math.cos(a) * k, radio * math.sin(a) * k, (z + hz / 2) * k), 0.36 * k,
                          rot=(0, 0, a + math.pi / 2), aplanar=hz / 0.3)
        if z < nivel:
            for _ in range(120):                         # el relleno de ch'äta, hasta donde queda
                a = ctx.r.uniform(0, 2 * math.pi)
                if e0 < a < e1:
                    continue
                rr = ctx.r.uniform(R - base + cara, R - cara)
                zz = z + ctx.r.uniform(0, hz)
                if zz < nivel:
                    fina.poner(sobre(ctx, rr * math.cos(a) * k, rr * math.sin(a) * k, zz * k), 0.07 * k)
        z += hz
    for a in (e0, e1):                                   # las cabezas de la pirca en la entrada
        c = R - base / 2
        C.caja(sobre(ctx, c * math.cos(a) * k, c * math.sin(a) * k, alto / 2 * k), (base * k, 0.06 * k, alto * k),
               ctx.m.tierra, "cabeza", rot=(0, 0, a + math.pi / 2))
    rp = R - base / 2
    aleros = techo_de_e2(ctx, k, rp, p["postes"], 0.0, alto)
    # las sogas del alero a las redes de lastre, que se apoyan en el suelo y se levantan si el viento tira del techo
    rr = radio_de_la_red(p["relleno"])
    for g in p["lastres"]:
        a = math.radians(g)
        _, punta = min(aleros, key=lambda t: abs(((t[0] - a) + math.pi) % (2 * math.pi) - math.pi))
        c = (p["r_lastre"] * math.cos(a), p["r_lastre"] * math.sin(a), rr * 0.95)
        _red(ctx, c, rr, k, colgar_de=punta, r_soga=0.025)
    return k, "El corral desfondado", dict(elevacion=13, acimut=-28)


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

F3 = dict(radio=4.0, talud=40.0, ancho=1.35, abre=6.0, frente=2.4, fondo=3.6, placa=0.022, paso=1.5, tronco=0.12,
          vuelo=0.3)


def f3_medidas(p=F3):
    """Las medidas de la montaña de f3: alto de la punta, alto de la piedra junto a la placa en el medio, largo de la
    trinchera y piedra (m³) que queda en las dos mitades."""
    tg = math.tan(math.radians(p["talud"]))
    H = p["radio"] * tg
    w = p["ancho"] / 2
    h0 = (p["radio"] - w) * tg
    L = 2 * math.sqrt(p["radio"] ** 2 - w * w)
    n, V = 400, 0.0                                        # el cono menos la franja de la trinchera, por tajadas
    for i in range(n):
        x = w + (p["radio"] - w) * (i + 0.5) / n
        c = math.sqrt(max(0.0, p["radio"] ** 2 - x * x))
        # la sección del cono por el plano x: alto (R - sqrt(x²+y²))·tg, para |y| < c
        m, a = 200, 0.0
        for j in range(m):
            y = -c + 2 * c * (j + 0.5) / m
            a += (p["radio"] - math.sqrt(x * x + y * y)) * tg * 2 * c / m
        V += 2 * a * (p["radio"] - w) / n
    return dict(H=H, h0=h0, largo=L, piedra=V)


def forma_F3(ctx):
    """La trinchera en el montón, como la imaginó el autor el 29 de noviembre: una montaña de piedra de la cosecha,
    cortada al medio por una trinchera forrada con placas de acero corten que se abren un poco hacia arriba y pasan por
    encima de la piedra. Troncos de queñua, a la altura de la piedra, impiden que su peso cierre las placas, y vigas de
    queñua en lo alto de las placas cargan un techo de ichu de un agua, más alto atrás. Del tronco del medio cuelgan el
    arado y el yugo, sin bueyes (pp. 31, 105 y 156)."""
    p = F3
    k = 1 / 25
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    corten = C.mat_liso("corten", (0.22, 0.075, 0.03), 0.65)
    me = f3_medidas(p)
    Rm, tg, w, Lm = p["radio"], math.tan(math.radians(p["talud"])), p["ancho"] / 2, me["largo"] / 2
    abre = math.tan(math.radians(p["abre"]))
    e = max(p["placa"], 0.012)

    def alto_placa(y):                                     # el borde de arriba de las placas sube hacia atrás
        return p["frente"] + (p["fondo"] - p["frente"]) * (y + Lm) / (2 * Lm)

    def piedra(x, y):
        return max(0.0, (Rm - math.hypot(x, y)) * tg)
    # la montaña: el cuerpo oscuro, partido por la trinchera, y la piedra de la superficie en anillos
    cono = C.tronco(sobre(ctx, 0, 0), Rm * 0.985 * k, 0.02 * k, me["H"] * 0.985 * k, ctx.sombra, lados=48)
    corte = C.caja(sobre(ctx, 0, 0, 2.5 * k), (2 * (w + e) * k, 2 * Rm * 1.1 * k, 5.2 * k), ctx.sombra, "corte")
    md = cono.modifiers.new("trinchera", 'BOOLEAN'); md.object = corte; md.operation = 'DIFFERENCE'; corte.hide_render = True
    z = 0.0
    while z < me["H"] - 0.15:
        rr = Rm - z / tg
        m = max(3, int(2 * math.pi * rr / 0.31))
        fase = ctx.r.uniform(0, 6.28)
        for j in range(m):
            a = fase + 2 * math.pi * j / m
            x, y = rr * math.cos(a), rr * math.sin(a)
            if abs(x) < w + e + 0.15:
                continue
            ped.poner(sobre(ctx, x * k, y * k, (z + 0.1) * k), ctx.r.uniform(0.32, 0.46) * k,
                      rot=(ctx.r.uniform(-0.3, 0.3), -math.radians(p["talud"]) * 0.6, a), aplanar=0.7)
        z += 0.22
    # las placas de acero corten: dos paredes que se abren hacia arriba, con el borde de arriba en pendiente, y el piso
    import bmesh as _bm
    for s_ in (-1, 1):
        bm = _bm.new()
        vs = []
        for (y, zz) in ((-Lm, 0.0), (Lm, 0.0), (Lm, alto_placa(Lm)), (-Lm, alto_placa(-Lm))):
            x = s_ * (w + abre * zz)
            vs.append(bm.verts.new((x * k, y * k, ctx.zc + zz * k)))
        bm.faces.new(vs)
        ob = C.objeto("placa", C.malla_de_bm(bm, "placa", corten, suave=False))
        md = ob.modifiers.new("espesor", 'SOLIDIFY'); md.thickness = e * k; md.offset = -s_
    C.caja(sobre(ctx, 0, 0, e / 2 * k), ((2 * w + 2 * e) * k, 2 * Lm * k, e * k), corten, "piso")
    # los troncos, a la altura de la piedra junto a la placa, y un larguero a lo largo de cada placa
    ny = int(round(2 * Lm / p["paso"]))
    for i in range(1, ny):
        y = -Lm + i * 2 * Lm / ny
        zt = min(alto_placa(y) - 0.2, max(2.0, piedra(w, y)))
        xs = w + abre * zt
        _palo(ctx, (-(xs - 0.02), y, zt), (xs - 0.02, y, zt), p["tronco"] / 2, k, "tronco")
    # las vigas de queñua sobre las placas y el techo de un agua: pares de lado a lado, fajas de p'ira e ichu
    for s_ in (-1, 1):
        a_ = (s_ * (w + abre * alto_placa(-Lm) + 0.05), -Lm - p["vuelo"], alto_placa(-Lm - p["vuelo"]) + 0.07)
        b_ = (s_ * (w + abre * alto_placa(Lm) + 0.05), Lm + p["vuelo"], alto_placa(Lm + p["vuelo"]) + 0.07)
        _palo(ctx, a_, b_, 0.07, k, "viga")
    xa = w + abre * p["fondo"] + p["vuelo"]
    for i in range(int(round(2 * Lm / 0.6)) + 1):
        y = -Lm + i * 2 * Lm / int(round(2 * Lm / 0.6))
        _palo(ctx, (-xa, y, alto_placa(y) + 0.17), (xa, y, alto_placa(y) + 0.17), 0.035, k, "par")
    f = _losa(ctx, (0, -Lm - p["vuelo"], alto_placa(-Lm - p["vuelo"]) + 0.24), (0, Lm + p["vuelo"], alto_placa(Lm + p["vuelo"]) + 0.24),
              2 * xa, 0.05, ctx.m.barro, k, "pira")
    C.paja_sobre(f, ctx.m.paja, densidad=700000, largo=(0.02, 0.032), ancho=0.0007, semilla=33, capa=0.15 * k)
    # el arado y el yugo, colgados de un tronco
    zt = min(alto_placa(0) - 0.2, max(2.0, piedra(w, 0)))
    _palo(ctx, (-0.35, 0.0, zt - 0.35), (0.25, 0.1, zt - 0.65), 0.03, k, "arado")
    _soga(ctx, (-0.3, 0.0, zt - 0.05), (-0.3, 0.02, zt - 0.37), k)
    _palo(ctx, (-0.45, 0.35, zt - 0.4), (0.45, 0.35, zt - 0.4), 0.035, k, "yugo")
    for x in (-0.25, 0.25):
        _soga(ctx, (x, 0.35, zt - 0.05), (x, 0.35, zt - 0.38), k)
    return k, "La trinchera en el montón", dict(acimut=-25, elevacion=18)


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


# ----------------------------------------------------------------------------------------------------------------
# f5 y f6. Dos exploraciones más del autor (29 de noviembre), con nombres provisionales
# ----------------------------------------------------------------------------------------------------------------

def _boveda_canon(ctx, ado, k, y_out, largo, ri, canto, zs, anillo=0.20, hh=0.10):
    """Una bóveda de cañón de adobe, de medio punto, a lo largo de y: jambas de adobes echados y anillos de dovelas de
    canto con la junta hacia el centro, trabados a medio adobe. Es la de la entrada de E1."""
    n_anillos = int(round(largo / anillo))
    n_dov = int(round(math.pi * (ri + canto / 2) / hh))
    for q in range(n_anillos):
        y = y_out + (q + 0.5) * anillo
        dy = anillo - 0.012
        for lado in (-1, 1):
            for h in range(int(round(zs / hh))):
                ado.poner(sobre(ctx, lado * (ri + canto / 2) * k, y * k, (h + 0.5) * hh * k), (canto * k, dy * k, (hh - 0.01) * k),
                          inclinar=0.005)
        desfase = 0.5 * (q % 2)
        for j in range(n_dov):
            t0 = math.pi * (j + desfase) / n_dov
            t1 = min(math.pi, math.pi * (j + 1 + desfase) / n_dov)
            if t1 - t0 < 0.05:
                continue
            tm, rm = (t0 + t1) / 2, ri + canto / 2
            ob = ado.poner(sobre(ctx, rm * math.cos(tm) * k, y * k, (zs + rm * math.sin(tm)) * k),
                           (canto * k, dy * k, (rm * (t1 - t0) - 0.01) * k), inclinar=0.003, nombre="dovela")
            ob.rotation_euler[1] = -tm


def _monton_recto(ctx, ped, k, x0, sx, y0, y1, h, tg, puntas=(True, True)):
    """Un montón de piedra apoyado en una placa: sección triangular a lo largo de y, del lado sx, con un cuarto de cono
    en las puntas que se pidan."""
    b = h / tg
    _prisma(ctx, [(x0, 0), (x0, h), (x0 + sx * b, 0)], "y", y0, y1, ctx.sombra, k, "nucleo")
    paso = 0.34
    nf = int(b / paso * 1.4) + 1
    for j in range(nf + 1):
        t = j / nf
        xx, zz = x0 + sx * b * t, h * (1 - t)
        for i in range(int((y1 - y0) / paso) + 1):
            yy = y0 + i * paso + ctx.r.uniform(-0.05, 0.05)
            ped.poner(sobre(ctx, (xx + sx * 0.05) * k, yy * k, (zz + 0.05) * k), ctx.r.uniform(0.26, 0.38) * k,
                      rot=(ctx.r.uniform(-0.4, 0.4), sx * math.atan(tg), ctx.r.uniform(0, 6.28)), aplanar=0.7)
    for (yy, haz, sy) in ((y0, puntas[0], -1), (y1, puntas[1], 1)):
        if not haz:
            continue
        for j in range(int(h / 0.25) + 1):
            zz = j * 0.25
            rr = (h - zz) / tg
            m = max(1, int(math.pi / 2 * rr / 0.32))
            for i in range(m + 1):
                a = math.pi / 2 * i / m
                ped.poner(sobre(ctx, (x0 + sx * rr * math.cos(a)) * k, (yy + sy * rr * math.sin(a)) * k, (zz + 0.07) * k),
                          ctx.r.uniform(0.26, 0.36) * k, rot=(ctx.r.uniform(-0.4, 0.4), 0.3, ctx.r.uniform(0, 6.28)), aplanar=0.7)


F5 = dict(ri=1.4, vertical=1.0, hz=0.2, vuelo=0.12, oculo=0.32, collar=0.40, pie=2.6, luz=0.8, arranque=0.5, canto=0.2,
          asoma=1.0, trinchera=0.9, largo=5.0, monton=0.7, sobre=0.2, placa=0.008, paso=1.25, talud=40.0)


def f5_medidas(p=F5):
    """La cúpula de f5: el radio de adentro y el de afuera de cada hilada, su alto y la piedra (m³)."""
    hil = []
    r, z = p["ri"], 0.0
    while True:
        hil.append((r, z))
        z += p["hz"]
        if z >= p["vertical"] - 1e-9:
            r -= p["vuelo"]
        if r <= p["oculo"] + 1e-9:
            hil.append((p["oculo"], z))
            break
    H = hil[-1][1] + p["hz"]
    tope = p["oculo"] + p["collar"]
    Hd = H / math.sqrt(1 - (tope / p["pie"]) ** 2)        # la cúpula de afuera: media elipse que pasa por el collar

    def afuera(zz):
        return p["pie"] * math.sqrt(max(0.0, 1 - (zz / Hd) ** 2))
    V = sum(math.pi * (afuera(zz + p["hz"] / 2) ** 2 - rr ** 2) * p["hz"] for rr, zz in hil)
    tg = math.tan(math.radians(p["talud"]))
    h = p["monton"]
    V_m = 2 * p["largo"] * h * h / (2 * tg) + 4 * math.pi / 12 * h * (h / tg) ** 2
    return dict(hiladas=hil, H=H, Hd=Hd, afuera=afuera, piedra=V, monton=V_m)


def forma_F5(ctx):
    """La cúpula y la trinchera (nombre provisional), como la imaginó el autor el 29 de noviembre. Una cúpula de piedra
    de la cosecha, volada hilada a hilada como la cámara de E1 hasta un óculo con su collar, a la que se entra por la
    bóveda de cañón de adobe de E1. A la bóveda se llega por una trinchera de placas de acero corten entre dos montones
    bajos de piedra, cruzada por troncos de queñua, como f3. Medidas del proyecto."""
    p = F5
    k = 1 / 20
    ped = ctx.pedrera()
    ado = C.Adobera(ctx.m.adobe, n=12, semilla=51)
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    corten = C.mat_liso("corten", (0.22, 0.075, 0.03), 0.65)
    me = f5_medidas(p)
    afuera, H = me["afuera"], me["H"]
    ri_b, re_b = p["luz"] / 2, p["luz"] / 2 + p["canto"]
    clave = p["arranque"] + re_b
    # la cúpula: un cuerpo oscuro y la piedra de la cara de afuera, hilada por hilada, sin tapar la bóveda
    perfil = [(afuera(z), z) for z in [H * q / 30 for q in range(31)]]
    F.revolver(ctx, perfil, ctx.sombra, k, espesor=0.35, nombre="nucleo")
    for (rr, z) in me["hiladas"]:
        ro = afuera(z + p["hz"] / 2)
        if ro < p["oculo"] + 0.05:
            continue
        m = max(6, int(2 * math.pi * ro / 0.34))
        fase = ctx.r.uniform(0, 6.28)
        pend = math.atan2(afuera(z) - afuera(min(H, z + p["hz"])), p["hz"])
        for j in range(m):
            a = fase + 2 * math.pi * j / m
            x, y = ro * math.cos(a), ro * math.sin(a)
            if y < 0 and abs(x) < re_b + 0.1 and z < clave + 0.05:
                continue
            ped.poner(sobre(ctx, x * k, y * k, (z + p["hz"] / 2) * k), 0.36 * k, rot=(0, -pend * 0.8, a), aplanar=p["hz"] / 0.3)
    for rr in (p["oculo"] + p["collar"] - 0.1, p["oculo"] + 0.12):     # el collar de piedra del óculo
        m = int(2 * math.pi * rr / 0.3)
        for j in range(m):
            a = 2 * math.pi * j / m
            ped.poner(sobre(ctx, rr * math.cos(a) * k, rr * math.sin(a) * k, (H - 0.05) * k), 0.3 * k, rot=(0, 0, a + math.pi / 2),
                      aplanar=0.45)
    # la entrada: la bóveda de cañón de adobe de E1, del frente que asoma hasta la cámara
    y_out = -(p["pie"] + p["asoma"])
    largo_b = p["pie"] + p["asoma"] - p["ri"]
    _boveda_canon(ctx, ado, k, y_out, largo_b, ri_b, p["canto"], p["arranque"])
    C.caja(sobre(ctx, 0, (y_out + largo_b - 0.1) * k, (p["arranque"] + ri_b) / 2 * k), (p["luz"] * k, 0.05 * k, (p["arranque"] + ri_b) * k),
           C.mat_liso("oscuro", (0.02, 0.018, 0.015)), "fondo")
    # la trinchera: dos placas de corten entre dos montones bajos, cruzadas por troncos
    w = p["trinchera"] / 2
    y1, y0 = y_out, y_out - p["largo"]
    hp = p["monton"] + p["sobre"]
    tg = math.tan(math.radians(p["talud"]))
    for s_ in (-1, 1):
        C.caja(sobre(ctx, s_ * (w + 0.006) * k, (y0 + y1) / 2 * k, hp / 2 * k), (0.012 * k, p["largo"] * k, hp * k), corten, "placa")
        _monton_recto(ctx, ped, k, s_ * (w + 0.012), s_, y0, y1, p["monton"], tg, puntas=(True, False))
    for i in range(int(round(p["largo"] / p["paso"])) + 1):
        y = y0 + 0.15 + i * (p["largo"] - 0.3) / int(round(p["largo"] / p["paso"]))
        _palo(ctx, (-(w + 0.08), y, hp + 0.06), (w + 0.08, y, hp + 0.06), 0.06, k, "tronco")
    return k, "La cúpula y la trinchera", dict(acimut=-32, elevacion=20)


F6 = dict(radio=5.0, monton=1.0, talud=40.0, paso_ancho=1.1, sobre=0.25, placa=0.010, tronco=0.12, techo=0.22, vuelo=0.25)


def f6_medidas(p=F6):
    tg = math.tan(math.radians(p["talud"]))
    b = p["monton"] / tg
    V = 2 * math.pi * p["radio"] * b * p["monton"] - p["paso_ancho"] * b * p["monton"]
    return dict(b=b, piedra=V, adentro=p["radio"] - b)


def forma_F6(ctx):
    """El anillo de piedra (nombre provisional), como lo imaginó el autor el 29 de noviembre. La piedra de la cosecha
    amontonada en un anillo, sin pirca, que encierra un círculo de tierra a cielo abierto. Se entra por un paso de
    placas de acero corten que atraviesa el anillo, cubierto por una losa plana de ichu sobre un marco de queñua.
    Medidas del proyecto."""
    p = F6
    k = 1 / 25
    ped = ctx.pedrera()
    ctx.sombra = C.mat_liso("sombra", (0.035, 0.03, 0.026))
    corten = C.mat_liso("corten", (0.22, 0.075, 0.03), 0.65)
    me = f6_medidas(p)
    Rc, h, b = p["radio"], p["monton"], me["b"]
    tg = math.tan(math.radians(p["talud"]))
    w = p["paso_ancho"] / 2
    # el anillo: un cuerpo oscuro, cortado por el paso, y la piedra de los dos faldones
    anillo = F.revolver(ctx, [(Rc - b, 0.0), (Rc, h * 0.97), (Rc + b, 0.0)], ctx.sombra, k, lados=96, espesor=0.3, nombre="nucleo")
    corte = C.caja(sobre(ctx, 0, -Rc * k, h * k), ((2 * w + 0.03) * k, (2 * b + 1.0) * k, 2.2 * h * k), ctx.sombra, "corte")
    md = anillo.modifiers.new("paso", 'BOOLEAN'); md.object = corte; md.operation = 'DIFFERENCE'; corte.hide_render = True
    for lado in (-1, 1):
        for j in range(int(b / 0.3) + 1):
            t = j / max(1, int(b / 0.3))
            rr, zz = Rc + lado * b * (1 - t), h * t
            m = max(6, int(2 * math.pi * rr / 0.34))
            fase = ctx.r.uniform(0, 6.28)
            for i in range(m):
                a = fase + 2 * math.pi * i / m
                x, y = rr * math.cos(a), rr * math.sin(a)
                if y < 0 and abs(x) < w + 0.15:
                    continue
                ped.poner(sobre(ctx, x * k, y * k, (zz + 0.07) * k), ctx.r.uniform(0.3, 0.44) * k,
                          rot=(ctx.r.uniform(-0.3, 0.3), -lado * math.atan(tg) * 0.7, a), aplanar=0.7)
    # el paso: dos placas de corten que atraviesan el anillo, troncos y una losa plana de ichu sobre un marco de queñua
    y0, y1 = -(Rc + b + 0.15), -(Rc - b - 0.15)
    hp = h + p["sobre"]
    for s_ in (-1, 1):
        C.caja(sobre(ctx, s_ * (w + 0.006) * k, (y0 + y1) / 2 * k, hp / 2 * k), (0.012 * k, (y1 - y0) * k, hp * k), corten, "placa")
        _palo(ctx, (s_ * (w + 0.06), y0 - p["vuelo"], hp + 0.06), (s_ * (w + 0.06), y1 + p["vuelo"], hp + 0.06), 0.06, k, "larguero")
    for y in [y0 + 0.2 + q * (y1 - y0 - 0.4) / 3 for q in range(4)]:
        _palo(ctx, (-(w - 0.02), y, h * 0.9), (w - 0.02, y, h * 0.9), p["tronco"] / 2, k, "tronco")
    ax, ay = w + p["vuelo"], (y1 - y0) / 2 + p["vuelo"]
    yc, zl = (y0 + y1) / 2, hp + 0.12
    C.caja(sobre(ctx, 0, yc * k, (zl + 0.03) * k), (2 * ax * k, 2 * ay * k, 0.06 * k), ctx.m.barro, "pira")
    bm = bmesh.new()                                     # el ichu: una superficie plana encima, para que crezca hacia arriba
    vs = [bm.verts.new((x * k, (yc + y) * k, ctx.zc + (zl + 0.07) * k)) for (x, y) in ((-ax, -ay), (ax, -ay), (ax, ay), (-ax, ay))]
    bm.faces.new(vs)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=8, use_grid_fill=True)
    cara = C.objeto("ichu", C.malla_de_bm(bm, "ichu", ctx.m.paja, suave=False))
    C.paja_sobre(cara, ctx.m.paja, densidad=900000, largo=(0.006, 0.009), ancho=0.0006, semilla=61)
    return k, "El anillo de piedra", dict(acimut=-20, elevacion=26)


FORMAS_F = {"F1": forma_F1, "F2": forma_F2, "F3": forma_F3, "F4": forma_F4, "F5": forma_F5, "F6": forma_F6}
F.FORMAS.update(FORMAS_F)
