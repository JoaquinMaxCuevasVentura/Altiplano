"""Los diagramas de las seis exploraciones de Chhaxwa: un corte de cada una y las seis a la misma escala.

Cada corte parte la exploración por la mitad para mostrar cómo se construye: qué es piedra, qué es tierra, qué es
adobe, qué es paja y qué es madera. Son modelos de masas con contornos (Freestyle), en metros reales, con una figura de
1,65 m, como las piezas de piezas.py. Las medidas son las de formas.py. Se corre desde la raíz del repositorio:
    venv_bpy/bin/python chhaxwa/blender/diagramas.py              # los seis, en chhaxwa/renders/diagramas/
    venv_bpy/bin/python chhaxwa/blender/diagramas.py x3 serie     # algunos
Después, con el Python del sistema, aligerar_piezas.py pasa los PNG a una paleta de 64 colores.
"""

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import bpy                       # noqa: E402  (bpy primero: registra bmesh)
import bmesh                     # noqa: E402
from mathutils import Vector     # noqa: E402

import comun as C                # noqa: E402
import piezas as P               # noqa: E402

D = P.D
FIGURAS = True


def colores():
    P.mats()
    D["menuda"] = C.mat_liso("d_menuda", (0.68, 0.67, 0.65), 0.9)
    D["laja"] = C.mat_liso("d_laja", (0.38, 0.38, 0.37), 0.9)
    D["adobe"] = C.mat_liso("d_adobe", (0.62, 0.50, 0.39), 0.9)
    D["champa"] = C.mat_liso("d_champa", (0.36, 0.30, 0.24), 0.9)
    D["pira"] = C.mat_liso("d_pira", (0.56, 0.49, 0.40), 0.9)
    D["vacio"] = C.mat_liso("d_vacio", (0.16, 0.15, 0.14), 0.9)
    D["grano"] = C.mat_liso("d_grano", (0.86, 0.78, 0.55), 0.9)
    D["corten"] = C.mat_liso("d_corten", (0.45, 0.22, 0.12), 0.9)
    D["chata"] = C.mat_liso("d_chata", (0.52, 0.43, 0.36), 0.9)


def figura(pos, giro=0.0, pose="pie"):
    if FIGURAS:
        P.figura(pos, giro, pose)


# ----------------------------------------------------------------------------------------------------------------
# Ayudas de geometría
# ----------------------------------------------------------------------------------------------------------------

def sector(r_o0, r_o1, r_i0, r_i1, z0, h, a0, a1, mat, n=96, nombre="sector"):
    """Un sector de anillo con forma de tronco de cono: radio de afuera r_o0 abajo y r_o1 arriba, de adentro r_i0 y r_i1.
    Entre los ángulos a0 y a1; si da la vuelta entera no lleva tapas."""
    entero = abs((a1 - a0) - 2 * math.pi) < 1e-6
    seg = max(2, int(n * (a1 - a0) / (2 * math.pi)))
    bm = bmesh.new()

    def anillo(r, z):
        r = max(r, 0.002)
        return [bm.verts.new((r * math.cos(a0 + (a1 - a0) * j / seg), r * math.sin(a0 + (a1 - a0) * j / seg), z))
                for j in range(seg + (0 if entero else 1))]
    ob, ot, ib, it = anillo(r_o0, z0), anillo(r_o1, z0 + h), anillo(r_i0, z0), anillo(r_i1, z0 + h)
    m = len(ob)
    rango = range(m) if entero else range(m - 1)
    for j in rango:
        k = (j + 1) % m
        bm.faces.new((ob[j], ob[k], ot[k], ot[j]))
        bm.faces.new((ib[k], ib[j], it[j], it[k]))
        bm.faces.new((ot[j], ot[k], it[k], it[j]))
        bm.faces.new((ob[k], ob[j], ib[j], ib[k]))
    if not entero:
        bm.faces.new((ob[0], ot[0], it[0], ib[0]))
        bm.faces.new((ob[-1], ib[-1], it[-1], ot[-1]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return C.objeto(nombre, C.malla_de_bm(bm, nombre, mat, suave=False))


def extruir(perfil, eje, d0, d1, mat, nombre="perfil"):
    """Extruye un polígono [(u, z), ...] a lo largo de x («x», con u = y) o de y («y», con u = x), entre d0 y d1."""
    bm = bmesh.new()

    def punto(u, z, d):
        return (d, u, z) if eje == "x" else (u, d, z)
    a = [bm.verts.new(punto(u, z, d0)) for (u, z) in perfil]
    b = [bm.verts.new(punto(u, z, d1)) for (u, z) in perfil]
    n = len(perfil)
    bm.faces.new(a)
    bm.faces.new(list(reversed(b)))
    for i in range(n):
        j = (i + 1) % n
        bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return C.objeto(nombre, C.malla_de_bm(bm, nombre, mat, suave=False))


def caja(x0, x1, y0, y1, z0, z1, mat, nombre="caja"):
    return C.caja(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat, nombre)


# ----------------------------------------------------------------------------------------------------------------
# E1. La montaña habitada: medio cono de piedra, cortado por la boca
# ----------------------------------------------------------------------------------------------------------------

def x1(corte=True):
    import formas as F
    R0, R1, H, hz, COLLAR = 4.2, 0.32, 2.8, 0.2, 0.40                 # el piloto: pie de 4,2 m y collar de 40 cm
    Rt = R1 + COLLAR
    pb = F.BOVEDA_E1
    ri, re, clave = F.boveda_e1(pb)
    zs = pb["arranque"]
    a0, a1 = (-math.pi / 2, math.pi / 2) if corte else (-math.pi / 2, 1.5 * math.pi)
    for i in range(14):
        z = i * hz
        ro0, ro1 = R0 - (R0 - Rt) * z / H, R0 - (R0 - Rt) * (z + hz) / H
        ri_c = 1.4 if z < 0.99 else max(R1, 1.4 - 0.12 * (i - 4))     # la cámara: vertical hasta 1 m y después volada
        s_ = sector(ro0, ro1, ri_c, ri_c, z, hz, a0, a1, D["piedra"])
        if z < clave:                                                  # el hueco de la bóveda de la entrada
            P.restar(s_, caja(-re - 0.01, re + 0.01, -6.0, -1.0, -0.1, clave + 0.01, D["piedra"]))
    # la bóveda de cañón de adobe, de medio punto, con sus jambas; corre del frente que asoma hasta la cámara
    y_out = -(R0 + pb["asoma"])
    y_in = y_out + pb["largo"]
    n = 16
    arco_e = [(re * math.cos(math.pi / 2 * q / n), zs + re * math.sin(math.pi / 2 * q / n)) for q in range(n + 1)]
    arco_i = [(ri * math.cos(math.pi / 2 * q / n), zs + ri * math.sin(math.pi / 2 * q / n)) for q in range(n, -1, -1)]
    medio = [(ri, 0.0), (re, 0.0)] + arco_e + arco_i
    lados = (1,) if corte else (-1, 1)
    for sg in lados:
        extruir([(sg * x, z) for (x, z) in medio], "y", y_out, y_in, D["adobe"], "boveda")
    for i in range(pb["contrafuertes"]):                              # los contrafuertes del tramo que asoma
        y = y_out + 0.15 + i * (pb["asoma"] - 0.3) / max(1, pb["contrafuertes"] - 1)
        for sg in lados:
            caja(*sorted((sg * re, sg * (re + 0.24))), y - 0.1, y + 0.1, 0, zs + 0.25, D["adobe"], "contrafuerte")
    figura((0.3, -4.6, 0), giro=math.pi / 2, pose="cuclillas")
    figura((0.6, 0.3, 0), giro=2.6)


# ----------------------------------------------------------------------------------------------------------------
# E2. El corral techado: medio corral de pirca de doble cara y medio cono de ichu sobre palos
# ----------------------------------------------------------------------------------------------------------------

def correas_e2(Rb, Ra, Hc, luz=0.70):
    """Los radios de las correas de E2: anillos sobre los pares, a 70 cm o menos a lo largo del faldón, la luz que cruza
    la faja de p'ira en el techo de Šolc (prueba 4). La primera, a 5 cm del alero; la última, junto a la punta."""
    cos = (Rb - Ra) / math.hypot(Rb - Ra, Hc)
    faldon = math.hypot(Rb - Ra, Hc)
    n = math.ceil((faldon - 0.10) / luz - 1e-9)
    d = (faldon - 0.10) / n
    return [Rb - (0.05 + k * d) * cos for k in range(n + 1)]


def x2(corte=True):
    R, alto = 3.0, 1.4
    e0, e1 = math.radians(-135), math.radians(-45)                     # la entrada, al sur
    tramos = [(e1, math.pi / 2)] if corte else [(e1, 2 * math.pi + e0)]
    for (a0, a1) in tramos:
        sector(R, R, R - 0.2, R - 0.2, 0, alto, a0, a1, D["piedra"])
        sector(R - 0.5, R - 0.5, R - 0.7, R - 0.7, 0, alto, a0, a1, D["piedra"])
        sector(R - 0.2, R - 0.2, R - 0.5, R - 0.5, 0, alto * 0.98, a0, a1, D["menuda"])
    z_al, Rb, Ra, Hc = 2.3, 3.4, 0.3, 3.4

    def z_cono(r):
        return z_al + (Rb - r) / (Rb - Ra) * Hc
    rp = R - 0.35
    nz = 1 / math.hypot(Hc / (Rb - Ra), 1)                             # coseno de la pendiente
    z_an = z_cono(rp) - 0.20 / nz - 0.05                               # el anillo, bajo los pares, que bajan 5 cm por las correas
    angulos = [0, 45, 90, 135, 180, 220, 250, 290, 320]
    for g in angulos:                                                   # palos sobre la pirca y el anillo atado
        a = math.radians(g)
        if corte and math.cos(a) < -1e-6:
            continue
        z_pie = 0.0 if 225 < g < 315 else alto
        C.palo((rp * math.cos(a), rp * math.sin(a), z_pie), (rp * math.cos(a), rp * math.sin(a), z_an - 0.05), 0.06, D["madera"])
    a0, a1 = (-math.pi / 2, math.pi / 2) if corte else (0, 2 * math.pi)
    sector(rp + 0.05, rp + 0.05, rp - 0.05, rp - 0.05, z_an - 0.05, 0.1, a0, a1, D["madera"])
    for i in range(16):                                                 # los pares, bajo la p'ira
        a = 2 * math.pi * i / 16 + 0.1
        if corte and math.cos(a) < -1e-6:
            continue
        C.palo(((Rb - 0.08) * math.cos(a), (Rb - 0.08) * math.sin(a), z_cono(Rb - 0.08) - 0.155 / nz),
               ((Ra + 0.1) * math.cos(a), (Ra + 0.1) * math.sin(a), z_cono(Ra + 0.1) - 0.155 / nz), 0.045, D["madera"])
    for r in correas_e2(Rb, Ra, Hc):                                    # las correas, en anillo sobre los pares
        sector(r + 0.025, r + 0.025, r - 0.025, r - 0.025, z_cono(r) - 0.085 / nz - 0.025, 0.05, a0, a1, D["madera"])
    sector(Rb, Ra, Rb - 0.08, Ra - 0.06, z_al, Hc, a0, a1, D["pira"])            # la p'ira
    sector(Rb + 0.3, Ra + 0.2, Rb, Ra, z_al - 0.05, Hc + 0.05, a0, a1, D["paja"])   # el ichu, encima
    figura((0.8, -0.6, 0), giro=2.2)


# ----------------------------------------------------------------------------------------------------------------
# E3. La casa redonda: media casa, cortada por el paso de entrada del este
# ----------------------------------------------------------------------------------------------------------------

def revolucion(perfil, a0, a1, mat, n=96, nombre="revolucion"):
    """Un sólido de revolución: el polígono cerrado perfil [(radio, z), ...] girado entre los ángulos a0 y a1."""
    entero = abs((a1 - a0) - 2 * math.pi) < 1e-6
    seg = max(2, int(n * (a1 - a0) / (2 * math.pi)))
    cols = seg if entero else seg + 1
    bm = bmesh.new()
    anillos = [[bm.verts.new((max(r, 0.002) * math.cos(a0 + (a1 - a0) * j / seg), max(r, 0.002) * math.sin(a0 + (a1 - a0) * j / seg),
                              z)) for (r, z) in perfil] for j in range(cols)]
    npf = len(perfil)
    for j in range(cols if entero else cols - 1):
        A, B = anillos[j], anillos[(j + 1) % cols]
        for i in range(npf):
            i2 = (i + 1) % npf
            bm.faces.new((A[i], A[i2], B[i2], B[i]))
    if not entero:
        bm.faces.new(anillos[0])
        bm.faces.new(list(reversed(anillos[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    return C.objeto(nombre, C.malla_de_bm(bm, nombre, mat, suave=False))


def x3(corte=True):
    import formas as F
    Ri, Hb, hh, tal = 2.0, 1.2, 0.12, math.tan(math.radians(5))
    R = F.pirca_e3(Ri) + tal * Hb
    paso_y, Xe = 0.72, R + 0.6
    radios = F.cupula_perfil(Ri, hh, v0=0.08, v1=0.12)
    full = 2 * math.pi
    m = 0 if corte else 1
    for (ro0, ro1, ri, mat) in ((R, R - tal * Hb, R - 0.2, D["piedra"]), (R - 0.2, R - 0.2, Ri + 0.2, D["menuda"]),
                                (Ri + 0.2, Ri + 0.2, Ri, D["piedra"])):     # la pirca: dos caras y el relleno
        d = math.asin(min(1.0, (paso_y + 0.02) / ri))
        a0, a1 = (d, math.pi) if corte else (d, full - d)
        sector(ro0, ro1, ri, ri, 0, Hb, a0, a1, mat)
    for j in range(10):                                                # el paso: jambas y tres hiladas voladas
        z = j * 0.12
        y_in = 0.3 if j < 5 else 0.3 - 0.1 * (j - 4)
        if y_in <= 0.001:
            caja(Ri - 0.05, Xe, -paso_y * m, paso_y, z, z + 0.12, D["piedra"], "paso")
        else:
            caja(Ri - 0.05, Xe, y_in, paso_y, z, z + 0.12, D["piedra"], "paso")
            if not corte:
                caja(Ri - 0.05, Xe, -paso_y, -y_in, z, z + 0.12, D["piedra"], "paso")
    caja(R - 0.1, Xe + 0.05, -(paso_y + 0.04) * m, paso_y + 0.04, Hb, Hb + 0.08, D["laja"], "laja")
    a0, a1 = (0, math.pi) if corte else (0, full)
    pl = F.PIEL_E3
    zb0, zb1 = Hb + pl["disco"], Hb + pl["disco"] + 2 * (pl["mortero"] + pl["alto"])
    for i, r in enumerate(radios):                                     # la cúpula de champa, volada
        sc = sector(r + 0.4, r + 0.4, r, r, Hb + i * hh, hh - 0.005, a0, a1, D["champa"])
        if zb0 - 0.01 < Hb + i * hh < zb1:                             # el paso de la boca, al este
            P.restar(sc, caja(0, 4, -0.24, 0.24, zb0, zb1, D["champa"]))
    z_c = Hb + len(radios) * hh
    # el disco de lajas y la pirámide de adobitos de E4, cuadrada, con el relleno de tierra adentro y la boca al este
    R_disco = R - tal * Hb + pl["disco"]
    sector(R_disco, R_disco, Ri + 0.42, Ri + 0.42, Hb, pl["laja"], a0, a1, D["laja"])
    piel = F.piel_e3(Ri, Hb + pl["disco"])
    r_ocu = radios[-1] + 0.15
    hueco = [(0.0, Hb - 0.02)]
    for i, r in enumerate(radios):
        hueco += [(r + 0.4, Hb + i * hh - (0.02 if i == 0 else 0)), (r + 0.4, Hb + (i + 1) * hh)]
    hueco += [(r_ocu, z_c), (r_ocu, z_c + 8.0), (0.0, z_c + 8.0)]
    m0 = 0 if corte else 1
    for q, (lado, z0) in enumerate(piel):
        z1 = z0 + pl["mortero"] + pl["alto"]
        h2 = lado / 2
        e_ = pl["fondo"]
        caja(-h2, h2, h2 - e_, h2, z0, z1, D["adobe"], "hilada")       # la piel: cuatro caras de adobitos
        caja(-h2, -h2 + e_, -h2 * m0, h2 - e_, z0, z1, D["adobe"], "hilada")
        este = caja(h2 - e_, h2, -h2 * m0, h2 - e_, z0, z1, D["adobe"] if q != 2 else D["laja"], "hilada")
        if not corte:
            caja(-h2 + e_, h2 - e_, -h2, -h2 + e_, z0, z1, D["adobe"], "hilada")
        tierra = caja(-h2 + e_, h2 - e_, -(h2 - e_) * m0, h2 - e_, z0, z1, D["tierra"], "relleno")
        P.restar(tierra, revolucion(hueco, 0, 2 * math.pi, D["tierra"], nombre="hueco"))
        if q < 2:                                                      # la boca: atraviesa la piel y el relleno
            for ob in (este, tierra):
                P.restar(ob, caja(0, h2 + 0.1, -pl["boca"] / 2, pl["boca"] / 2, z0 - 0.01, z1 + 0.01, D["adobe"]))
    z_t = piel[-1][1] + pl["mortero"] + pl["alto"]
    h2 = piel[-1][0] / 2
    tapa = caja(-h2, h2, -h2 * m0, h2, z_t, z_t + 0.06, D["tierra"], "azotea")
    P.restar(tapa, revolucion([(0, z_t - 1), (r_ocu, z_t - 1), (r_ocu, z_t + 1), (0, z_t + 1)], 0, 2 * math.pi, D["tierra"],
                              nombre="oculo"))
    z_t += 0.06
    for j in range(3):                                                 # el sombrero, sus palos y las chhaxwa
        a = 2 * math.pi * j / 3 + 0.4
        if corte and math.sin(a) < 0:
            continue
        C.palo(((r_ocu + 0.05) * math.cos(a), (r_ocu + 0.05) * math.sin(a), z_t + 0.05),
               (0.36 * math.cos(a), 0.36 * math.sin(a), z_t + 0.36), 0.035, D["madera"])
        C.caja(((r_ocu + 0.28) * math.cos(a), (r_ocu + 0.28) * math.sin(a), z_t - 0.02), (0.5, 0.2, 0.1), D["laja"], "chhaxwa",
               rot=(0, 0, a))
    sector(0.62, 0.04, 0.5, 0.02, z_t + 0.3, 0.4, a0, a1, D["paja"])
    if not corte:                                                      # los escalones, en la cara sur
        for q, (lado, z0) in enumerate(piel):
            if q % 2 == 0 or q > len(piel) - 2:
                continue
            C.caja((0.7, -(lado / 2 + 0.1), z0 + 0.03), (0.3, 0.5, 0.07), D["laja"], "escalon")
    for dx in (-0.16, 0.16):                                           # el fogón
        caja(-0.3, 0.3, dx - 0.07 if not corte or dx > 0 else 0, dx + 0.07, 0, 0.16, D["piedra"], "fogon")
    if FIGURAS:
        C.palo((0, 0.1, 0.2), (0, 0.1, z_t + 0.5), 0.07, D["humo"], lados=10)
        s = C.vector_sol()                                              # el t'uju y el sol del 21 de junio a las 10
        p_in = Vector((Ri * math.cos(math.radians(45)), Ri * math.sin(math.radians(45)), 0.65))
        t = 0.0
        while t < 4.0 and (p_in + s * t).xy.length < R - tal * (p_in + s * t).z:
            t += 0.02
        C.palo(p_in - s * 0.05, p_in + s * (t + 0.05), 0.09, D["vacio"], lados=12)
        C.palo(p_in - s * (p_in.z / s.z), p_in + s * (t + 1.4), 0.03, D["sol"], lados=8)
    figura((-0.9, 0.6, 0), giro=0.4, pose="cuclillas")
    figura((Xe + 0.5, 0.35, 0), giro=math.pi, pose="rodillas")


# ----------------------------------------------------------------------------------------------------------------
# E4. La chullpa: media chullpa, cortada por la boca del este
# ----------------------------------------------------------------------------------------------------------------

def x4(corte=True):
    import formas as F
    m = 0 if corte else 1
    c, Pp = 1.05, 1.2
    for sx in (-1, 1):                                                  # las pilas, con sus dos hiladas voladas
        for sy in ((1,) if corte else (-1, 1)):
            for i in range(6):
                v = 0.1 * max(0, i - 3)
                xs = sorted((sx * (c - Pp / 2 - v), sx * (c + Pp / 2)))
                ys = sorted((sy * (c - Pp / 2 - v), sy * (c + Pp / 2)))
                caja(xs[0], xs[1], ys[0], ys[1], i * 0.2, (i + 1) * 0.2, D["piedra"], "pila")
    S = 2 * c + Pp
    caja(-S / 2, S / 2, -S / 2 * m, S / 2, 1.2, 1.3, D["laja"], "lajas")
    t = F.TECHO_E4                                                      # 2B: las columnas de mitad y mitad y el techo
    Pc, z0 = t["columna"], 1.3
    cc = S / 2 - Pc / 2
    for sx in (-1, 1):
        for sy in ((1,) if corte else (-1, 1)):
            z, q = z0, 0
            while z < z0 + t["alto"] - 0.01:
                caja(sx * cc - Pc / 2, sx * cc + Pc / 2, sy * cc - Pc / 2, sy * cc + Pc / 2, z, z + t["capa"],
                     D["tierra"] if q % 2 == 0 else D["piedra"], "capa")
                z += t["capa"]
                q += 1
    zt = z0 + t["alto"]
    base, cima = S / 2 + t["vuelo"], t["cima"]
    techo = C.tronco((0, 0, zt), base, cima, base - cima, D["paja"], lados=4)
    adentro = C.tronco((0, 0, zt - 0.25), base, cima, base - cima, D["paja"], lados=4)
    P.restar(techo, adentro)
    if corte:
        P.restar(techo, caja(-5, 5, -5, 0, 0, 10, D["paja"]))
    figura((0.0, 0.35 if corte else -0.2, 1.3), giro=math.pi / 2, pose="cuclillas")
    figura((-2.6, 0.6, 0), giro=0.4)


# ----------------------------------------------------------------------------------------------------------------
# E5. La casa de la bóveda: media casa, cortada de través por el fogón; se ve la bóveda volada
# ----------------------------------------------------------------------------------------------------------------

def x5(corte=True):
    Li, Wi, E0, Hw, zr, cara = 5.75, 3.30, 0.9, 2.0, 0.35, 0.32
    Lo, Wo = Li + 2 * E0, Wi + 2 * E0
    tal = math.tan(math.radians(10))
    hh, b = 0.11, 0.11 / 0.11
    a2H = (0.13 / 0.11 - b) / 2
    H = (Wi / 2 - 0.15) / (b + a2H)
    a2 = a2H / H
    n = int(round(H / hh)) + 1

    def r(h):
        return max(0.15, Wi / 2 - b * h - a2 * h * h)
    x0 = 0 if corte else -Lo / 2 + tal * Hw / 2
    xi0 = 0 if corte else -Li / 2
    zf = 1.7
    for sg in (-1, 1):                                                  # los muros largos: dos caras y el relleno
        def esp(u):
            return sg * u
        hoja = [(esp(Wo / 2 - cara), 0), (esp(Wo / 2), 0), (esp(Wo / 2 - tal * Hw), Hw), (esp(Wo / 2 - tal * Hw - cara), Hw)]
        extruir(hoja, "x", x0, Lo / 2 - tal * Hw / 2, D["piedra"], "hoja")
        caja(xi0, Li / 2, *sorted((esp(Wi / 2), esp(Wi / 2 + cara))), 0, zr, D["piedra"], "hoja_dentro")
        borde = [(esp(r(h) + 0.40), zr + h) for h in [j * hh for j in range(int((zf - zr) / hh), -1, -1)]]
        relleno = [(esp(Wi / 2 + cara), 0), (esp(Wo / 2 - cara), 0), (esp(Wo / 2 - cara - tal * zf), zf)] + borde + \
                  [(esp(Wi / 2 + cara), zr)]
        if sg < 0:
            relleno = list(reversed(relleno))
        extruir(relleno, "x", x0 + 0.001, Li / 2, D["tierra"], "relleno")
    for (xa, xb, sg) in (((Li / 2, Lo / 2, 1),) if corte else ((Li / 2, Lo / 2, 1), (-Lo / 2, -Li / 2, -1))):
        h_ = Hw - 0.004                                                # un poco más bajo, para no coincidir con el muro largo
        perfil = [(xa, 0), (xb, 0), (xb - tal * h_, h_), (xa, h_)] if sg > 0 else [(xa, 0), (xb, 0), (xb, h_), (xa + tal * h_, h_)]
        tramos = ((0.25, Wo / 2 - 0.1), (-Wo / 2 + 0.1, -0.25)) if sg > 0 else ((-Wo / 2 + 0.1, Wo / 2 - 0.1),)
        for (y0, y1) in tramos:
            extruir(perfil, "y", y0, y1, D["piedra"], "testero")
    caja(Li / 2, Li / 2 + 0.24, -0.28, 0.28, 1.1, Hw - 0.1, D["adobe"], "timpano")
    for i in range(n):                                                  # la bóveda volada
        h = i * hh
        for sg in (-1, 1):
            caja(xi0, Li / 2, *sorted((sg * r(h), sg * (r(h) + 0.40))), zr + h, zr + h + hh - 0.01, D["adobe"], "hilada")
    zc = zr + n * hh
    for xa in [x / 100 for x in range(-int(Li * 50), int(Li * 50), 48)]:   # las lajas de la clave; falta la del fogón
        if (corte and xa < 0) or abs(xa + 0.22) < 0.4:
            continue
        caja(xa, min(xa + 0.44, Li / 2), -0.37, 0.37, zc, zc + 0.08, D["laja"], "laja")
    for dx in (-0.16, 0.16):                                            # el fogón
        caja(0 if corte else -0.3, 0.3, dx - 0.07, dx + 0.07, 0, 0.16, D["piedra"], "fogon")
    if FIGURAS:
        C.palo((0.1, 0, 0.2), (0.1, 0, zc + 1.0), 0.07, D["humo"], lados=10)
        s = C.vector_sol()                                              # el t'uju y el sol del 21 de junio a las 10
        p_in = Vector((Li / 2 - 0.3, Wi / 2 - 0.02, 0.55))
        t = 0.0
        while t < 5.0:
            q = p_in + s * t
            if abs(q.x) > Lo / 2 - tal * q.z or abs(q.y) > Wo / 2 - tal * q.z:
                break
            t += 0.02
        C.palo(p_in - s * 0.05, p_in + s * (t + 0.05), 0.09, D["vacio"], lados=12)
        C.palo(p_in - s * (p_in.z / s.z), p_in + s * (t + 1.6), 0.03, D["sol"], lados=8)
    figura((0.9, -0.6, 0), giro=2.8, pose="cuclillas")


# ----------------------------------------------------------------------------------------------------------------
# E6. La pirwa: media torre de champa, cortada a lo largo; el corte atraviesa la V y la trampa
# ----------------------------------------------------------------------------------------------------------------

def x6(corte=True):
    X, Y, Hp, g, Hl, Hh, BH, BA = 1.5, 0.8, 0.9, 0.5, 3.6, 4.6, 0.12, 0.25
    m = 0 if corte else 1

    def tope(x):
        return Hl + (x + X) / (2 * X) * (Hh - Hl)
    caja(-X - 0.1, -g, -0.9 * m, 0.9, 0, Hp, D["piedra"], "pirca")
    pila = sector(1.0, 0.55, 0.0, 0.0, 0, Hp, 0, math.pi if corte else 2 * math.pi, D["piedra"], nombre="monton")
    pila.location.x = (g + X) / 2
    pila.scale.y = 1.55
    for (x0, x1_) in ((-X - 0.1, -g), (g, X + 0.1)):
        caja(x0, x1_, -0.9 * m, 0.9, Hp - 0.02, Hp + 0.05, D["laja"], "lajas")
    z0 = Hp + 0.05
    i = 0
    while True:                                                        # las patas y la V de hiladas voladas
        w = g - 0.06 * (i + 1)
        z = z0 + i * BH
        if w <= 0.03:
            break
        for (xa, xb) in ((-X, -w), (w, X)):
            caja(xa, xb, -Y * m, Y, z, z + BH, D["champa"], "hilada")
        i += 1
    zc = z0 + i * BH
    for (xa, xb, ya, yb) in ((-X, -0.18, -Y * m, Y), (0.18, X, -Y * m, Y), (-0.18, 0.18, 0.16, Y)) + \
            (((-0.18, 0.18, -Y, -0.16),) if not corte else ()):
        caja(xa, xb, ya, yb, zc, zc + BH, D["champa"], "cierre")    # la clave de la V, con la boca de abajo
    caja(-0.2, 0.2, -0.18 * m, 0.18, zc - 0.035, zc - 0.005, D["madera"], "trampa")
    zc += BH
    caja(-X + BA, X - BA, -(Y - BA) * m, Y - BA, zc, zc + 1.1, D["grano"], "grano")   # lo guardado: chuño, quinua
    perfil = [(-X, zc), (X, zc), (X, tope(X)), (-X, tope(-X))]
    extruir(perfil, "y", Y - BA, Y, D["champa"], "muro_n")
    if not corte:
        muro_s = extruir(perfil, "y", -Y, -Y + BA, D["champa"], "muro_s")
        P.restar(muro_s, caja(0.72, 1.08, -Y - 0.1, -Y + BA + 0.1, Hh - 1.1, Hh - 0.75, D["champa"], "boca_de_carga"))
        for q in range(6):                                             # la escalera de lajas hasta la boca de carga
            xl, zl = -X + 0.3 + (0.55 + X - 0.3) * q / 5, Hp + 0.45 + 0.36 * q
            caja(xl - 0.22, xl + 0.22, -Y - 0.26, -Y + 0.1, zl, zl + 0.06, D["laja"], "escalon")
    for (xa, xb) in ((-X, -X + BA), (X - BA, X)):
        extruir([(xa, zc), (xb, zc), (xb, tope(xb)), (xa, tope(xa))], "y", -(Y - BA) * m, Y - BA, D["champa"], "testero")
    for j in range(6):                                                 # palos de queñua y las piedras hincadas
        x = -X + 0.25 + j * 0.5
        zt = tope(x) + 0.06
        C.palo((x, -(Y + 0.28) * m, zt), (x, Y + 0.28, zt), 0.06, D["madera"])
        for yy in ((Y,) if corte else (-Y, Y)):
            s = 1 if yy > 0 else -1
            caja(x - 0.12, x + 0.12, yy - s * 0.1 if s > 0 else yy - 0.22, yy + 0.22 if s > 0 else yy + 0.1,
                 zt - 0.5, zt - 0.36, D["laja"], "chhaxwa")
    th = math.atan((Hh - Hl) / (2 * X))

    xa, xb = -X - 0.25, X + 0.25
    za, zb = tope(-X) + 0.12 - 0.25 * math.tan(th), tope(X) + 0.12 + 0.25 * math.tan(th)
    extruir([(xa, za), (xb, zb), (xb, zb + 0.06), (xa, za + 0.06)], "y", -(Y + 0.28) * m, Y + 0.28, D["pira"], "fajas")
    for (xl, zl) in ((-0.9, 2.4), (0.4, 2.9), (1.0, 2.2), (-0.3, 3.3), (0.8, 3.7)):      # lajas pasantes
        caja(xl - 0.2, xl + 0.2, Y - 0.15, Y + 0.25, zl, zl + 0.06, D["laja"], "laja")
    figura((-0.1, 0.25, 0), giro=math.pi / 2)


# ----------------------------------------------------------------------------------------------------------------
# Las seis a la misma escala, de izquierda a derecha
# ----------------------------------------------------------------------------------------------------------------

SERIE = (("E1", 0.0), ("E2", 9.0), ("E3", 17.6), ("E4", 24.9), ("E5", 31.9), ("f3", 40.6))   # las finales, en fila


def serie():
    """Las seis finales a la misma escala, de frente: E1, E2, E3, E4, E5 y f3."""
    global FIGURAS
    import diagramas_segunda as DS
    hacer = {"E1": lambda: x1(corte=False), "E2": lambda: x2(corte=False), "E3": lambda: x3(corte=False),
             "E4": lambda: x4(corte=False), "E5": lambda: x5(corte=False), "f3": lambda: DS.f3(entero=True)}
    for (clave, ox) in SERIE:
        antes = set(bpy.data.objects)
        FIGURAS = False
        hacer[clave]()
        FIGURAS = True
        for ob in bpy.data.objects:
            if ob not in antes:
                ob.location.x += ox


DIAGRAMAS = {"x1": x1, "x2": x2, "x3": x3, "x4": x4, "x5": x5, "x6": x6, "serie": serie}
VISTAS = {"serie": dict(acimut=0, elevacion=0, ancho=2400, alto=560, aire=1.03, suelo=-0.005)}

import diagramas_segunda as _DS                              # noqa: E402  (la segunda generación: f1 a f4)
_DS.G = sys.modules[__name__]
DIAGRAMAS.update(_DS.DIAGRAMAS_F)
VISTAS.update(_DS.VISTAS_F)




def renderizar(clave, salida, muestras=16):
    C.escena_nueva()
    colores()
    sc = bpy.context.scene
    suelo = VISTAS.get(clave, {}).get("suelo", -0.705)
    C.caja((0, 0, suelo), (120, 120, 0.01), C.mat_liso("fondo_blanco", (0.93, 0.93, 0.92), 1.0), "fondo")
    antes = set(bpy.data.objects)
    DIAGRAMAS[clave]()
    bpy.context.view_layer.update()
    pts = []
    for ob in bpy.data.objects:
        if ob in antes or ob.hide_render or ob.type != 'MESH':
            continue
        pts += [ob.matrix_world @ Vector(c) for c in ob.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts)))
    hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    centro, radio = (lo + hi) / 2, (hi - lo).length / 2
    v = VISTAS.get(clave, {})
    cam = C.camara(centro, 80, v.get("acimut", -35), v.get("elevacion", 30), lente=50)
    cam.data.type = 'ORTHO'
    ancho, alto = v.get("ancho", 1000), v.get("alto", 1000)
    if clave == "serie":
        cam.data.ortho_scale = (hi.x - lo.x) * v["aire"]
    else:
        cam.data.ortho_scale = radio * 2.1
    w = bpy.data.worlds.new("blanco"); sc.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (1, 1, 1, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.9
    sol = bpy.data.lights.new("sol", 'SUN'); sol.energy = 2.2; sol.angle = math.radians(8)
    so = C.ligar(bpy.data.objects.new("sol", sol)); so.rotation_euler = (math.radians(40), 0, math.radians(-50))
    sc.render.use_freestyle = True
    sc.render.line_thickness_mode = 'ABSOLUTE'
    sc.render.line_thickness = 1.2
    fs = sc.view_layers[0].freestyle_settings
    ls = fs.linesets[0] if fs.linesets else fs.linesets.new("lineas")
    ls.linestyle = bpy.data.linestyles.new("tinta")
    ls.linestyle.color = (0.08, 0.075, 0.07)
    ls.select_by_visibility = True
    for k in ("select_silhouette", "select_border", "select_crease", "select_external_contour"):
        setattr(ls, k, True)
    C.ajustes_render(ancho, alto, muestras, str(Path(salida) / f"diagrama_{clave}.png"), exposicion=0.0)
    sc.render.image_settings.file_format = 'PNG'
    sc.view_settings.view_transform = 'Standard'
    bpy.ops.render.render(write_still=True)
    print(f"diagrama {clave} listo")


def main():
    args = [a for a in sys.argv[1:] if a != "--"]
    salida = AQUI.parent / "renders" / "diagramas"
    if "--salida" in args:
        salida = Path(args[args.index("--salida") + 1])
    salida.mkdir(parents=True, exist_ok=True)
    for c in [a for a in args if a in DIAGRAMAS] or list(DIAGRAMAS):
        renderizar(c, salida)


if __name__ == "__main__":
    main()
