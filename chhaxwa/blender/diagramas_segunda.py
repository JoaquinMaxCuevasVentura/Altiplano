"""Los diagramas de la segunda generación: f1 en cuatro tiempos y los cortes de f2, f3 y f4.

Son modelos de masas con contornos, como los de diagramas.py, que los suma a su lista. Las medidas son las de
segunda.py. Se corren con diagramas.py: venv_bpy/bin/python chhaxwa/blender/diagramas.py f1 f2 f3 f4
"""

import math

import bmesh
import bpy
from mathutils import Vector

import comun as C
import piezas as P
import segunda as S

D = P.D
G = None                                             # diagramas.py, que se pasa al sumar estos diagramas


def _esfera(c, r, mat, nombre="red"):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    return C.objeto(nombre, C.malla_de_bm(bm, nombre, mat), c)


def _soga(a, b, r=0.012):
    return C.palo(a, b, r, D["paja"], lados=6, nombre="soga")


# ----------------------------------------------------------------------------------------------------------------
# f1. El corral desfondado, en cuatro tiempos: entero, con la boca abierta, vaciado y caído
# ----------------------------------------------------------------------------------------------------------------

def _f1(estado, entero=False):
    """f1 en uno de sus cuatro tiempos: el relleno al 100, 66, 33 y 0 %. La mitad del este, cortada por el eje, o entero."""
    p = S.F1
    R, base, alto, cara = p["R"], p["base"], p["alto"], p["cara"]
    relleno = {1: 1.0, 2: 0.66, 3: 0.33, 4: 0.0}[estado]
    a0, a1 = math.radians(-80), math.pi / 2                # la entrada, al sur, queda fuera del corte
    if entero:
        a0, a1 = math.radians(p["entrada"][1] - 360), math.radians(p["entrada"][0])
    boca = math.radians(p["boca"])
    caido = (math.radians(20), math.radians(70)) if estado == 4 else None
    tramos = [(a0, caido[0]), caido, (caido[1], a1)] if caido else [(a0, a1)]
    for (t0, t1) in tramos:
        cae = caido is not None and (t0, t1) == caido
        afuera = G.sector(R, R, R - cara, R - cara, 0, 0.75 if cae else alto, t0, t1, D["piedra"])
        if relleno < 1 and t0 <= boca <= t1:              # la boca al pie, por donde sale el relleno (prueba 2)
            P.restar(afuera, G.caja(*sorted((R * math.cos(boca) - 0.3, R * math.cos(boca) + 0.3)),
                                    *sorted((R * math.sin(boca) - 0.3, R * math.sin(boca) + 0.3)), -0.1, 0.3, D["piedra"]))
        G.sector(R - base + cara, R - base + cara, R - base, R - base, 0, alto, t0, t1, D["piedra"])
        if relleno > 0:
            G.sector(R - cara, R - cara, R - base + cara, R - base + cara, 0, relleno * alto, t0, t1, D["chata"])
    if caido:                                            # lo que cayó de la cara de afuera, al pie
        G.sector(R + 1.0, R + 0.2, R + 0.05, R + 0.05, 0, 0.3, caido[0] + 0.08, caido[1] - 0.08, D["piedra"])
    # el techo de E2: los postes hincados en el relleno hasta el suelo, el anillo, los pares, las correas, la p'ira y el ichu
    Rb, Ra, Hc, za = p["Rb"], p["Ra"], p["Hc"], p["z_alero"]
    nz = 1 / math.hypot(Hc / (Rb - Ra), 1)

    def zc(r):
        return za + (Rb - r) / (Rb - Ra) * Hc
    rp = R - base / 2
    z_anillo = zc(rp) - 0.20 / nz - 0.05
    for g in p["postes"]:
        a = math.radians(g)
        if not entero and not (a0 <= ((a + math.pi) % (2 * math.pi)) - math.pi <= a1):
            continue
        C.palo((rp * math.cos(a), rp * math.sin(a), 0), (rp * math.cos(a), rp * math.sin(a), z_anillo - 0.05), 0.06, D["madera"])
    h0, h1 = (0, 2 * math.pi) if entero else (-math.pi / 2, math.pi / 2)
    for i in range(16):
        a = 2 * math.pi * i / 16 + 0.1
        if not entero and math.cos(a) < -1e-6:
            continue
        C.palo(((Rb - 0.08) * math.cos(a), (Rb - 0.08) * math.sin(a), zc(Rb - 0.08) - 0.155 / nz),
               ((Ra + 0.1) * math.cos(a), (Ra + 0.1) * math.sin(a), zc(Ra + 0.1) - 0.155 / nz), 0.045, D["madera"])
    for r in G.correas_e2(Rb, Ra, Hc):
        G.sector(r + 0.025, r + 0.025, r - 0.025, r - 0.025, zc(r) - 0.085 / nz - 0.025, 0.05, h0, h1, D["madera"])
    G.sector(rp + 0.05, rp + 0.05, rp - 0.05, rp - 0.05, z_anillo - 0.05, 0.1, h0, h1, D["madera"])
    G.sector(Rb, Ra, Rb - 0.08, Ra - 0.06, za, Hc, h0, h1, D["pira"])
    G.sector(Rb + 0.3, Ra + 0.2, Rb, Ra, za - 0.05, Hc + 0.05, h0, h1, D["paja"])
    # las sogas del alero a las redes de lastre, que crecen con la ch'äta que sale del muro
    radio = S.radio_de_la_red(relleno)
    for g in p["lastres"]:
        a = math.radians(g)
        if not entero and math.cos(a) < -1e-6:
            continue
        i = min(range(16), key=lambda q: abs(((2 * math.pi * q / 16 + 0.1 - a) + math.pi) % (2 * math.pi) - math.pi))
        b = 2 * math.pi * i / 16 + 0.1
        alero = Vector(((Rb - 0.08) * math.cos(b), (Rb - 0.08) * math.sin(b), zc(Rb - 0.08) - 0.155 / nz))
        c = Vector((p["r_lastre"] * math.cos(a), p["r_lastre"] * math.sin(a), radio * 0.95))
        _soga(alero, c + Vector((0, 0, radio * 0.95)), r=0.02)
        _esfera(c, radio, D["chata"])


def f1():
    """Los cuatro tiempos del relleno, uno al lado del otro, a 11 m de distancia, mirados desde el oeste."""
    for i in range(4):
        antes = set(bpy.data.objects)
        _f1(i + 1)
        for ob in bpy.data.objects:
            if ob not in antes:                         # se corren a lo ancho de la imagen, sin bajar ni subir
                ob.location.x += 11.0 * i * math.cos(math.radians(VISTAS_F["f1"]["acimut"]))
                ob.location.y += 11.0 * i * math.sin(math.radians(VISTAS_F["f1"]["acimut"]))


# ----------------------------------------------------------------------------------------------------------------
# f2. La chujlla-estuche y la rampa del intruso: corte por el eje de la rampa (se quita la mitad sur)
# ----------------------------------------------------------------------------------------------------------------

def f2():
    p = S.F2
    L, W, e, hp, hc = p["largo"], p["ancho"], p["muro"], p["alto_pirca"], p["cumbrera"]
    X, Y = L / 2 + e, W / 2 + e
    G.caja(-X, -L / 2, 0, Y, 0, hp, D["piedra"], "pirca")
    G.caja(-X, X, W / 2, Y, 0, hp, D["piedra"], "pirca")
    G.caja(L / 2, X, 0.5, W / 2, 0, hp, D["piedra"], "pirca")
    G.caja(L / 2, X, 0.3, 0.5, 0, 0.6, D["piedra"], "jamba")
    for j in range(3):                                  # las tres hiladas que vuelan 10 cm hasta cerrar a 96 cm
        G.caja(L / 2, X, 0.2 - 0.1 * j, 0.5, 0.6 + 0.12 * j, 0.72 + 0.12 * j, D["piedra"], "hilada")
    G.caja(L / 2, X, 0, 0.5, 0.96, 1.0, D["laja"], "laja")
    xs = [-L / 2 + 0.6 * i for i in range(int(round(L / 0.6)) + 1)]
    for x in xs:
        C.palo((x, W / 2, hp), (x, 0, hc), 0.035, D["madera"])
        C.caja((x, W / 2 + 0.2, hp + 0.12), (0.12, 0.12, 0.25), D["piedra"], "chhaxwa")
    for t in (0.15, 0.4, 0.65, 0.9):
        C.palo((xs[0], W / 2 * (1 - t), hp + (hc - hp) * t), (xs[-1], W / 2 * (1 - t), hp + (hc - hp) * t), 0.022,
               D["madera"])
    G.extruir([(0, hc + 0.06), (W / 2 + 0.1, hp - 0.04), (W / 2 + 0.1, hp + 0.02), (0, hc + 0.12)], "x", -L / 2 - 0.15,
              L / 2 + 0.15, D["pira"], "pira")
    for s in (-1, 1):
        G.extruir([(0, hp), (W / 2 + 0.08, hp), (0, hc + 0.05)], "x", s * (L / 2 + 0.1), s * (L / 2 + 0.16), D["pira"],
                  "timpano")
    for dy in (0.15,):
        for j in range(3):
            G.caja((j - 1.5) * 0.18, (j - 0.5) * 0.18, dy - 0.07, dy + 0.07, 0, 0.14, D["piedra"], "fogon")
    C.palo((-1.2, 0.35, 1.55), (-0.1, 0.35, 1.3), 0.03, D["madera"])
    C.palo((0.4, 0.55, 1.5), (1.4, 0.55, 1.5), 0.035, D["madera"])
    for x in (-1.0, -0.3):
        _soga((x, 0.35, 1.5), (x, 0.3, 1.82))
    s_ = C.vector_sol()
    p_in = Vector((L / 2 - 0.05, W / 2 - 0.05, 0.65))
    C.palo(p_in - s_ * 0.05, p_in + s_ * 0.9, 0.09, D["vacio"], lados=12)
    C.palo(p_in - s_ * (p_in.z / s_.z), p_in + s_ * 2.2, 0.03, D["sol"], lados=8)
    x0, x1, H = X, X + p["rampa"], p["alto_rampa"]
    G.extruir([(x0, 0), (x1, 0), (x1, H)], "y", 0, 0.45, D["piedra"], "rampa")
    G.extruir([(x0, 0.0), (x1, H), (x1, H + 0.05), (x0, 0.05)], "y", 0, 0.44, D["laja"], "lajas")


# ----------------------------------------------------------------------------------------------------------------
# f3. La trinchera en el montón: corte por el eje del montón, a través de la trinchera y de la celda
# ----------------------------------------------------------------------------------------------------------------

def _cuadro(pts, mat, nombre):
    """Un sólido de seis caras a partir de sus ocho vértices: los cuatro de abajo y los cuatro de arriba, en orden."""
    bm = bmesh.new()
    v = [bm.verts.new(q) for q in pts]
    for cara in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)):
        bm.faces.new([v[i] for i in cara])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return C.objeto(nombre, C.malla_de_bm(bm, nombre, mat, suave=False))


def f3(entero=False):
    """La montaña partida, cortada de través por el medio de la trinchera: las dos mitades de piedra, las placas de
    corten, los troncos, las vigas y el techo de un agua. Entera, para la serie."""
    p = S.F3
    me = S.f3_medidas(p)
    Rm, w, Lm, H = p["radio"], p["ancho"] / 2, me["largo"] / 2, me["H"]
    abre, e = math.tan(math.radians(p["abre"])), 0.03
    tg = math.tan(math.radians(p["talud"]))
    y0 = -Lm if entero else 0.0

    def alto(y):
        return p["frente"] + (p["fondo"] - p["frente"]) * (y + Lm) / (2 * Lm)
    monte = G.revolucion([(0, 0), (Rm, 0), (0.001, H)], 0 if not entero else 0, math.pi if not entero else 2 * math.pi,
                         D["piedra"], nombre="montaña")
    P.restar(monte, G.caja(-w - e - abre * 4, w + e + abre * 4, -Rm - 1, Rm + 1, -0.1, 0.0001, D["piedra"]))
    corte = _cuadro([(-w - e, -Rm - 1, -0.1), (w + e, -Rm - 1, -0.1), (w + e, Rm + 1, -0.1), (-w - e, Rm + 1, -0.1),
                     (-w - e - abre * 5, -Rm - 1, 5), (w + e + abre * 5, -Rm - 1, 5), (w + e + abre * 5, Rm + 1, 5),
                     (-w - e - abre * 5, Rm + 1, 5)], D["piedra"], "corte")
    P.restar(monte, corte)
    for s_ in (-1, 1):                                    # las placas, que se abren hacia arriba
        pts = []
        for zz_fn in (lambda y: 0.0, lambda y: alto(y)):
            for (y, d) in ((y0, 0), (Lm, 0), (Lm, e), (y0, e)):
                zz = zz_fn(y)
                pts.append((s_ * (w + abre * zz + d), y, zz))
        _cuadro(pts[:4] + pts[4:], D["corten"], "placa")
    G.caja(-w - e, w + e, y0, Lm, 0, e, D["corten"], "piso")
    ny = int(round(2 * Lm / p["paso"]))
    for i in range(1, ny):                                # los troncos
        y = -Lm + i * 2 * Lm / ny
        if y < y0:
            continue
        zt = min(alto(y) - 0.2, max(2.0, (Rm - math.hypot(w, y)) * tg))
        xs = w + abre * zt
        C.palo((-(xs - 0.02), y, zt), (xs - 0.02, y, zt), p["tronco"] / 2, D["madera"])
    zt = min(alto(0) - 0.2, max(2.0, (Rm - w) * tg))
    C.palo((-0.35, 0.05, zt - 0.35), (0.25, 0.15, zt - 0.65), 0.03, D["madera"])
    C.palo((-0.45, 0.4, zt - 0.4), (0.45, 0.4, zt - 0.4), 0.035, D["madera"])
    for s_ in (-1, 1):                                    # las vigas, sobre las placas
        C.palo((s_ * (w + abre * alto(y0) + 0.05), y0, alto(y0) + 0.07),
               (s_ * (w + abre * alto(Lm) + 0.05), Lm + p["vuelo"], alto(Lm + p["vuelo"]) + 0.07), 0.07, D["madera"])
    xa = w + abre * p["fondo"] + p["vuelo"]
    ya, yb = (y0 - (p["vuelo"] if entero else 0)), Lm + p["vuelo"]
    for (z0, z1, mat, nombre) in ((0.14, 0.2, D["pira"], "pira"), (0.2, 0.42, D["paja"], "ichu")):
        _cuadro([(-xa, ya, alto(ya) + z0), (xa, ya, alto(ya) + z0), (xa, yb, alto(yb) + z0), (-xa, yb, alto(yb) + z0),
                 (-xa, ya, alto(ya) + z1), (xa, ya, alto(ya) + z1), (xa, yb, alto(yb) + z1), (-xa, yb, alto(yb) + z1)], mat, nombre)


# ----------------------------------------------------------------------------------------------------------------
# f4. El corral vaciado y la palanca: corte por la viga del medio (se quita la mitad oeste)
# ----------------------------------------------------------------------------------------------------------------

def f4():
    p = S.F4
    X, Y, e, H = p["largo"] / 2, p["ancho"] / 2, p["muro"], p["alto"]
    cara = 0.2
    vacios = S.tramos_vaciados(p)

    def muro(lado, t0, t1):
        """Un tramo de pirca de doble cara: dos caras y el relleno, salvo donde lo corta el círculo."""
        tramos = [(t0, t1, False)]
        for (l, a, b) in vacios:
            if l != lado:
                continue
            nuevos = []
            for (u0, u1, v) in tramos:
                if v or b <= u0 or a >= u1:
                    nuevos.append((u0, u1, v))
                    continue
                if a > u0:
                    nuevos.append((u0, a, False))
                nuevos.append((max(a, u0), min(b, u1), True))
                if b < u1:
                    nuevos.append((b, u1, False))
            tramos = nuevos
        for (u0, u1, vacio) in tramos:
            for (c0, c1, mat) in ((0, cara, D["piedra"]), (e - cara, e, D["piedra"])) + (() if vacio else ((cara, e - cara, D["menuda"]),)):
                if lado == "n":
                    G.caja(u0, u1, Y - e + c0, Y - e + c1, 0, H, mat)
                elif lado == "s":
                    G.caja(u0, u1, -Y + c0, -Y + c1, 0, H, mat)
                else:
                    G.caja(X - e + c0, X - e + c1, u0, u1, 0, H, mat)
    muro("n", 0, X - e)
    muro("s", p["entrada"] / 2, X - e)
    muro("e", -Y, Y)
    cx, cy, r = p["circulo"]
    anillo = G.sector(r + 0.04, r + 0.04, r - 0.04, r - 0.04, 0, 0.02, 0, 2 * math.pi, D["blanco"], nombre="radio_urbano")
    anillo.location = (cx, cy, 0)
    yf, zv, b_out, prof = Y + p["fulcro"], p["z_viga"], p["brazo_afuera"], p["techo"]
    y_in = Y - e
    zt, zb = zv + 0.06, zv + 0.06 - p["armada"]
    for x in [v for v in p["vigas"] if v >= 0]:
        G.caja(x - 0.35, x + 0.35, yf - 0.35, yf + 0.35, 0, zb - 0.06, D["piedra"], "fulcro")
        y0, y1 = yf + b_out, y_in - prof
        for zc in (zt, zb):
            C.palo((x, y0, zc), (x, y1, zc), 0.05, D["madera"])
        n_tramos = max(2, round((y0 - y1) / 0.6))
        for i in range(n_tramos + 1):
            y = y0 + (y1 - y0) * i / n_tramos
            C.palo((x, y, zb), (x, y, zt), 0.035, D["madera"])
            if i < n_tramos:
                C.palo((x, y, zb), (x, y0 + (y1 - y0) * (i + 1) / n_tramos, zt), 0.03, D["madera"])
        C.palo((x, y_in - prof, zv), (x, y_in - prof, zv + prof), 0.05, D["madera"])
        C.palo((x, y_in, zv + 0.1), (x, y_in - prof, zv + prof + 0.05), 0.05, D["madera"])
        _soga((x, yf + b_out, zb), (x, yf + b_out, zv - 1.05 + p["red"]))
        _esfera((x, yf + b_out, zv - 1.05), p["red"], D["menuda"])
    t0, t1 = (y_in + 0.05, zv + 0.17), (y_in - prof - 0.05, zv + prof + 0.2)
    G.extruir([t0, t1, (t1[0], t1[1] + 0.06), (t0[0], t0[1] + 0.06)], "x", 0, p["vigas"][-1] + 0.5, D["pira"], "pira")
    G.extruir([(t0[0] + 0.1, t0[1] + 0.06), (t1[0], t1[1] + 0.06), (t1[0], t1[1] + 0.22), (t0[0] + 0.1, t0[1] + 0.2)], "x", 0,
              p["vigas"][-1] + 0.5, D["paja"], "ichu")


# ----------------------------------------------------------------------------------------------------------------
# f5 y f6: cortes por el eje de la entrada (se quita la mitad oeste)
# ----------------------------------------------------------------------------------------------------------------

def f5():
    p = S.F5
    me = S.f5_medidas(p)
    H, af = me["H"], me["afuera"]
    perfil = [(af(H * q / 30), H * q / 30) for q in range(30)] + [(p["oculo"] + p["collar"], H), (p["oculo"], H)]
    for (rr, z) in reversed(me["hiladas"]):
        perfil += [(rr, z + p["hz"]), (rr, z)]
    cupula = G.revolucion(perfil, -math.pi / 2, math.pi / 2, D["piedra"], nombre="cupula")
    ri_b, re_b = p["luz"] / 2, p["luz"] / 2 + p["canto"]
    clave = p["arranque"] + re_b
    P.restar(cupula, G.caja(-re_b - 0.01, re_b + 0.01, -p["pie"] - 2, -p["ri"] + 0.3, -0.1, clave + 0.01, D["piedra"]))
    y_out = -(p["pie"] + p["asoma"])
    n = 16
    arco = [(re_b * math.cos(math.pi / 2 * q / n), p["arranque"] + re_b * math.sin(math.pi / 2 * q / n)) for q in range(n + 1)]
    arco += [(ri_b * math.cos(math.pi / 2 * q / n), p["arranque"] + ri_b * math.sin(math.pi / 2 * q / n)) for q in range(n, -1, -1)]
    G.extruir([(ri_b, 0.0), (re_b, 0.0)] + arco, "y", y_out, -p["ri"], D["adobe"], "boveda")
    w, hp = p["trinchera"] / 2, p["monton"] + p["sobre"]
    y0 = y_out - p["largo"]
    tg = math.tan(math.radians(p["talud"]))
    G.caja(w, w + 0.03, y0, y_out, 0, hp, D["corten"], "placa")
    G.extruir([(w + 0.03, 0), (w + 0.03, p["monton"]), (w + 0.03 + p["monton"] / tg, 0)], "y", y0, y_out, D["piedra"], "monton")
    cono = G.revolucion([(0, 0), (p["monton"] / tg, 0), (0, p["monton"])], math.pi, 1.5 * math.pi, D["piedra"], nombre="punta")
    cono.location = (w + 0.03, y0, 0)
    for i in range(int(round(p["largo"] / p["paso"])) + 1):
        y = y0 + 0.15 + i * (p["largo"] - 0.3) / int(round(p["largo"] / p["paso"]))
        C.palo((0, y, hp + 0.06), (w + 0.08, y, hp + 0.06), 0.06, D["madera"])


def f6():
    p = S.F6
    me = S.f6_medidas(p)
    Rc, h, b, w = p["radio"], p["monton"], me["b"], p["paso_ancho"] / 2
    anillo = G.revolucion([(Rc - b, 0), (Rc + b, 0), (Rc, h)], -math.pi / 2, math.pi / 2, D["piedra"], nombre="anillo")
    P.restar(anillo, G.caja(-w - 0.03, w + 0.03, -Rc - b - 1, -Rc + b + 1, -0.1, 3, D["piedra"]))
    y0, y1 = -(Rc + b + 0.15), -(Rc - b - 0.15)
    hp = h + p["sobre"]
    G.caja(w, w + 0.03, y0, y1, 0, hp, D["corten"], "placa")
    C.palo((w + 0.06, y0 - p["vuelo"], hp + 0.06), (w + 0.06, y1 + p["vuelo"], hp + 0.06), 0.06, D["madera"])
    for y in [y0 + 0.2 + q * (y1 - y0 - 0.4) / 3 for q in range(4)]:
        C.palo((0, y, h * 0.9), (w - 0.02, y, h * 0.9), p["tronco"] / 2, D["madera"])
    zl = hp + 0.12
    G.caja(0, w + p["vuelo"], y0 - p["vuelo"], y1 + p["vuelo"], zl, zl + 0.06, D["pira"], "pira")
    G.caja(0, w + p["vuelo"], y0 - p["vuelo"], y1 + p["vuelo"], zl + 0.06, zl + 0.06 + p["techo"], D["paja"], "ichu")


DIAGRAMAS_F = {"f1": f1, "f2": f2, "f3": f3, "f4": f4, "f5": f5, "f6": f6}
VISTAS_F = {"f1": dict(acimut=-62, elevacion=20, ancho=2400, alto=700, suelo=-0.01),
            "f2": dict(acimut=40, elevacion=28, ancho=2000, alto=1100, suelo=-0.01),
            "f3": dict(acimut=-28, elevacion=22, suelo=-0.01), "f4": dict(acimut=-70, elevacion=28, suelo=-0.01),
            "f5": dict(acimut=-60, elevacion=24, suelo=-0.01), "f6": dict(acimut=-62, elevacion=30, suelo=-0.01)}
