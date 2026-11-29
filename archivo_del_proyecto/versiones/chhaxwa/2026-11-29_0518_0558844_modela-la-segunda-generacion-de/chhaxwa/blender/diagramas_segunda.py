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

def _f1(estado):
    p = S.F1
    R, base, alto, cara = p["R"], p["base"], p["alto"], p["cara"]
    e1 = math.radians(-45)                               # la entrada, al sur, queda en la mitad que se quita
    v0, v1 = (math.radians(g) for g in p["vaciado"])
    for (a0, a1, vaciado) in ((e1, v0, False), (v0, v1, True), (v1, math.pi / 2, False)):
        if not vaciado or estado == 1:
            G.sector(R, R, R - cara, R - cara, 0, alto, a0, a1, D["piedra"])
            G.sector(R - base + cara, R - base + cara, R - base, R - base, 0, alto, a0, a1, D["piedra"])
            G.sector(R - cara, R - cara, R - base + cara, R - base + cara, 0, alto * 0.98, a0, a1, D["menuda"])
        elif estado == 2:                                # la boca abierta: el relleno baja
            G.sector(R, R, R - cara, R - cara, 0.3, alto - 0.3, a0, a1, D["piedra"])
            G.sector(R, R, R - cara, R - cara, 0, 0.3, a0, (a0 + a1) / 2 - 0.05, D["piedra"])
            G.sector(R, R, R - cara, R - cara, 0, 0.3, (a0 + a1) / 2 + 0.05, a1, D["piedra"])
            G.sector(R - base + cara, R - base + cara, R - base, R - base, 0, alto, a0, a1, D["piedra"])
            G.sector(R - cara, R - cara, R - base + cara, R - base + cara, 0, alto * 0.55, a0, a1, D["menuda"])
        elif estado == 3:                                # vaciado: arriba se cayó la cara de afuera
            G.sector(R, R, R - cara, R - cara, 0, 0.75, a0, a1, D["piedra"])
            G.sector(R - base + cara, R - base + cara + 0.06, R - base, R - base + 0.06, 0, 1.0, a0, a1, D["piedra"])
            G.sector(R + 1.2, R + 0.3, R + 0.2, R + 0.2, 0, 0.3, a0 + 0.08, a1 - 0.08, D["piedra"])
        else:                                            # caído: el tramo es un montón
            G.sector(R + 0.9, R - base * 0.5, R - base - 0.3, R - base * 0.5, 0, 0.5, a0, a1, D["piedra"])
    # el techo, colgado: p'ira, ichu, pares, correas y los dos anillos; ningún palo sobre la pirca
    Rb, Ra, Hc, za = p["Rb"], p["Ra"], p["Hc"], p["z_alero"]
    nz = 1 / math.hypot(Hc / (Rb - Ra), 1)
    a0, a1 = -math.pi / 2, math.pi / 2

    def zc(r):
        return za + (Rb - r) / (Rb - Ra) * Hc
    for i in range(16):
        a = 2 * math.pi * i / 16 + 0.1
        if math.cos(a) < -1e-6:
            continue
        C.palo(((Rb - 0.08) * math.cos(a), (Rb - 0.08) * math.sin(a), zc(Rb - 0.08) - 0.155 / nz),
               ((Ra + 0.1) * math.cos(a), (Ra + 0.1) * math.sin(a), zc(Ra + 0.1) - 0.155 / nz), 0.045, D["madera"])
    for r in G.correas_e2(Rb, Ra, Hc):
        G.sector(r + 0.025, r + 0.025, r - 0.025, r - 0.025, zc(r) - 0.085 / nz - 0.025, 0.05, a0, a1, D["madera"])
    rp = R - base / 2
    G.sector(rp + 0.05, rp + 0.05, rp - 0.05, rp - 0.05, zc(rp) - 0.20 / nz - 0.1, 0.1, a0, a1, D["madera"])
    G.sector(Ra + 0.17, Ra + 0.17, Ra + 0.07, Ra + 0.07, zc(Ra + 0.12) - 0.2, 0.08, a0, a1, D["madera"])
    G.sector(Rb, Ra, Rb - 0.08, Ra - 0.06, za, Hc, a0, a1, D["pira"])
    G.sector(Rb + 0.3, Ra + 0.2, Rb, Ra, za - 0.05, Hc + 0.05, a0, a1, D["paja"])
    # el puente: una tijera a cada lado y la viga armada, en el plano del corte
    Y, Z = p["puente_y"], p["puente_z"]
    for s in (-1, 1):
        C.palo((1.3, s * Y, 0), (0, s * Y, Z), 0.07, D["madera"])
        C.palo((-1.3, s * Y, 0), (0, s * Y, Z), 0.07, D["madera"])
    for zz in (Z, Z - 0.45):
        C.palo((0, -Y - 0.3, zz), (0, Y + 0.3, zz), 0.06, D["madera"])
    for i in range(9):
        y = -Y + 2 * Y * i / 8
        C.palo((0, y, Z - 0.45), (0, y, Z), 0.045, D["madera"])
        if i < 8:
            C.palo((0, y, Z - 0.45), (0, -Y + 2 * Y * (i + 1) / 8, Z), 0.04, D["madera"])
    for y in (-0.3, 0.3):
        _soga((0, y, Z - 0.45), (0.25, y, zc(Ra + 0.12) - 0.2))
    # las chhaxwa y sus amarres, y las redes de lastre, que crecen a medida que sale la ch'äta
    for g in p["chhaxwa"]:
        a = math.radians(g)
        if math.cos(a) < 0:
            continue
        C.caja((rp * math.cos(a), rp * math.sin(a), alto + 0.15), (0.15, 0.3, 0.3), D["piedra"], "chhaxwa",
               rot=(0, 0, a))
        _soga((rp * math.cos(a), rp * math.sin(a), alto + 0.3),
              ((Rb - 0.15) * math.cos(a), (Rb - 0.15) * math.sin(a), zc(Rb - 0.15) - 0.155 / nz))
    radio = {1: 0.0, 2: 0.13, 3: 0.22, 4: 0.28}[estado]
    for g in p["redes"]:
        a = math.radians(g)
        borde = Vector(((Rb - 0.05) * math.cos(a), (Rb - 0.05) * math.sin(a), zc(Rb - 0.05) - 0.155 / nz))
        c = Vector((borde.x * 1.04, borde.y * 1.04, 1.55 + (0.28 - radio)))
        _soga(borde, c + Vector((0, 0, max(radio, 0.04))))
        if radio:
            _esfera(c, radio, D["menuda"])
        else:
            C.caja(c, (0.08, 0.08, 0.08), D["paja"], "red_vacia")


def f1():
    """Los cuatro tiempos, uno al lado del otro, a 11 m de distancia, mirados desde el oeste, del lado del corte."""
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

def f3():
    p = S.F3
    tg = math.tan(math.radians(p["talud"]))
    h = S.alto_del_monton(p["parcelas"], p["largo"], p["talud"])
    Lm, w, hv = p["largo"] / 2, p["trinchera"] / 2, p["forro"]
    b0 = h / tg
    xv = w + (h - hv) / tg
    cortador = C.caja((0, 0, h), (40, 20, 20), D["piedra"], "cortador", rot=(math.radians(-p["talud"]), 0, 0))
    cortador.location = Vector((0, 0, h)) + Vector((0, math.sin(math.radians(p["talud"])), math.cos(math.radians(p["talud"])))) * 10
    piezas = []
    for s in (-1, 1):
        perfil = [(s * Lm, 0), (s * w, 0), (s * w, hv), (s * xv, h), (s * Lm, h)]
        ob = G.extruir(perfil if s > 0 else list(reversed(perfil)), "y", 0, b0, D["piedra"], "monton")
        P.restar(ob, cortador)
        piezas.append(ob)
    for s, (a0, a1) in ((1, (0, math.pi / 2)), (-1, (math.pi / 2, math.pi))):
        ob = G.revolucion([(0.0, 0.0), (b0, 0.0), (0.0, h)], a0, a1, D["piedra"], nombre="punta")
        ob.location.x = s * Lm
    cortador.hide_render = True
    # la celda volada, al este de la trinchera, forrada de ichu por dentro
    rc, zc0, hz = p["celda"], 0.0, 0.15
    xc = w + 0.2 + rc
    pasos = []
    r = rc
    zz = 0.0
    while r > 0.12:
        pasos.append((r, zz))
        zz += hz
        r = rc - 0.1 * max(0, (zz - 0.75) / hz + 1) if zz > 0.75 else rc
    perfil = [(0.0, 0.0)]
    for (r_, z_) in pasos:
        perfil += [(r_, z_), (r_, z_ + hz)]
    perfil += [(0.0, pasos[-1][1] + hz)]
    hueco = G.revolucion(perfil, 0, 2 * math.pi, D["vacio"], nombre="celda")
    hueco.location.x = xc
    P.restar(piezas[1], hueco)
    forro = G.revolucion([(r_ - 0.0, z_) for (r_, z_) in perfil[1:-1]] + [(r_ - 0.08, z_) for (r_, z_) in reversed(perfil[1:-1])],
                         0, math.pi / 2 * 2, D["paja"], nombre="ichu")
    forro.location.x = xc
    boca = C.caja(((w + xc - rc) / 2 + 0.05, 0, 0.5), (xc - rc - w + 0.3, 0.6, 1.0), D["vacio"], "boca")
    P.restar(piezas[1], boca)
    C.palo((xc - 0.5, 0.05, 1.3), (xc + 0.4, 0.05, 1.05), 0.03, D["madera"])
    C.palo((xc - 0.4, 0.3, 1.2), (xc + 0.4, 0.3, 1.2), 0.035, D["madera"])
    _soga((xc - 0.4, 0.05, 1.27), (xc - 0.4, 0.05, 1.7))
    _soga((xc, 0.3, 1.22), (xc, 0.3, 1.75))
    # el forro de callapos, los postes y los codales
    zz = 0.05
    while zz < hv:
        for s in (-1, 1):
            y0 = (p["celda"] / 2 + 0.05) if (s == 1 and zz < 1.0) else 0.0
            yb = max(0.0, (h - zz) / tg)
            if yb > y0 + 0.1:
                C.palo((s * (w + 0.05), y0, zz), (s * (w + 0.05), yb, zz), 0.05, D["madera"])
        zz += 0.1
    for y in (1.0, 2.0):
        top = min(hv, h - y * tg) - 0.05
        for s in (-1, 1):
            C.palo((s * (w - 0.05), y, 0), (s * (w - 0.05), y, top), 0.05, D["madera"])
        for z_ in p["codales"]:
            if z_ < top:
                C.palo((-(w - 0.1), y, z_), (w - 0.1, y, z_), 0.04, D["madera"])
    C.palo((w + 0.05, 0, 1.05), (w + 0.05, p["celda"] / 2 + 0.1, 1.05), 0.06, D["madera"])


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


DIAGRAMAS_F = {"f1": f1, "f2": f2, "f3": f3, "f4": f4}
VISTAS_F = {"f1": dict(acimut=-62, elevacion=20, ancho=2400, alto=700, suelo=-0.01),
            "f2": dict(acimut=40, elevacion=28, ancho=2000, alto=1100, suelo=-0.01),
            "f3": dict(acimut=-25, elevacion=24, suelo=-0.01), "f4": dict(acimut=-70, elevacion=28, suelo=-0.01)}
