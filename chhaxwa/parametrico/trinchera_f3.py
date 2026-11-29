"""Piloto paramétrico de f3, la trinchera en el montón: un montón de la cosecha partido por una trinchera forrada.

Cambian las parcelas despedregadas, que dan el alto del montón, y el alto del forro de callapos; arriba del forro, la
pared de la trinchera se tiende a 40°, el talud de la piedra suelta. Los paneles cambian el grosor de la queñua. Lo
demás es el modelo de segunda.py: un montón de 7 m de largo con medio cono en cada punta y 0,44 m³ por parcela (la
prueba 1), una trinchera de 60 cm (el paso de la prueba 3) que lo cruza, postes cada 1,0 m, codales cada 0,6 m de alto y
una celda volada con una boca de 1,0 m en la pared del este.
El empuje de la piedra se calcula en el corte del medio, el más cargado, con la cuña de Coulomb sobre una pared lisa:
la piedra suelta de 40° y 16 kN/m³. La queñua, de 10 GPa y 30 MPa. Los tres valores son supuestos: no hay ensayos.
Las reglas:
    Q  ninguna pieza de queñua trabaja a más de la mitad de lo que aguanta: los callapos y los postes, a flexión; los
       codales, a compresión o al pandeo (proyecto);
    F  el forro no pasa del lomo del montón;
    C  la boca de la celda, de 1,0 m, queda en el tramo forrado, con el dintel debajo del borde del forro: el forro sube
       por lo menos 1,1 m (proyecto).
Mide la queñua, la piedra que sale de la trinchera y lo que se abre arriba. Se corre desde la raíz:
python3 chhaxwa/parametrico/trinchera_f3.py
"""

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto as P                                         # noqa: E402

LARGO, M3, ANCHO, PASO, NIVEL, BOCA = 7.0, 0.44, 0.6, 1.0, 0.6, 1.1   # el montón, la trinchera y la celda (proyecto)
PHI, GAMMA = 40.0, 16.0                                     # la piedra suelta: grados y kN/m³ (supuestos)
E_Q, F_Q = 10e9, 30e6                                       # la queñua: módulo y resistencia, en Pa (supuestos)
USO = 0.5
PARCELAS = list(range(20, 161, 10))
FORROS = [round(0.2 * k, 1) for k in range(13)]            # alto del forro, de 0 a 2,4 m
PIEZAS = [((0.06, 0.06), "palos de 6 cm"), ((0.10, 0.08), "callapos y postes de 10 cm")]   # (callapos y postes, codales)
RAMAS = (0.04, 0.04)                                        # las ramas de 3 a 4 cm del análisis: se prueban aparte
ACTUAL = (160, 1.8, 0.10)
TG = math.tan(math.radians(PHI))


def alto_del_monton(parcelas):
    """El de segunda.py: un prisma de sección triangular con medio cono en cada punta, de talud 40°."""
    V, h = parcelas * M3, 0.1
    for _ in range(60):
        h -= (LARGO * h * h / TG + math.pi / 3 * h ** 3 / TG ** 2 - V) / (2 * LARGO * h / TG + math.pi * h * h / TG ** 2)
    return h


def niveles(hv):
    """Los codales, como en el modelo: cada 0,6 m hasta 10 cm debajo del borde, y uno más arriba si queda un tramo largo."""
    ns = [round(NIVEL * k, 3) for k in range(1, 10) if NIVEL * k <= hv - 0.1 + 1e-9]
    if hv - (ns[-1] if ns else 0.0) > 0.3 + 1e-9:
        ns.append(round(hv - 0.1, 3))
    return ns


def empuje(h, hv, z0):
    """El empuje horizontal (kN por metro de pared) sobre el forro, desde z0 hasta su borde hv, con la cuña de Coulomb.
    Detrás de la pared, la piedra sube a 40° desde el borde del forro hasta el lomo del montón, que es plano en el corte
    del medio. Pared lisa y piedra sin cohesión: P = W · tg(α − φ), con el plano de falla que da el mayor."""
    if hv - z0 <= 1e-9:
        return 0.0
    mejor = 0.0
    for k in range(1, 90):
        a = math.radians(PHI + k * (90 - PHI) / 90)
        ta = math.tan(a)
        # el área de la cuña, entre la pared, el plano de falla y la superficie: la ladera de 40° hasta u1 y el lomo
        u1 = (h - hv) / TG
        ur = (hv - z0) / (ta - TG)
        if ur <= u1:
            area = (hv - z0) * ur / 2
        else:
            u2 = (h - z0) / ta
            area = (hv - z0) * u1 + (TG - ta) * u1 * u1 / 2 + (h - z0) * (u2 - u1) - ta * (u2 * u2 - u1 * u1) / 2
        mejor = max(mejor, GAMMA * area * math.tan(a - math.radians(PHI)))
    return mejor


def presiones(h, hv, n=24):
    """La presión (kPa) a lo alto del forro, como la derivada del empuje."""
    zs = [hv * i / n for i in range(n + 1)]
    Ps = [empuje(h, hv, z) for z in zs]
    ps = []
    for i, z in enumerate(zs):
        a, b = max(0, i - 1), min(n, i + 1)
        ps.append(max(0.0, -(Ps[b] - Ps[a]) / (zs[b] - zs[a])) if b > a else 0.0)
    return zs, ps, Ps[0]


def _q(zs, ps, z):
    for i in range(len(zs) - 1):
        if zs[i] <= z <= zs[i + 1]:
            t = (z - zs[i]) / (zs[i + 1] - zs[i]) if zs[i + 1] > zs[i] else 0
            return ps[i] + t * (ps[i + 1] - ps[i])
    return ps[-1]


def tramo(zs, ps, a, b, n=40):
    """Un tramo de poste simplemente apoyado entre a y b, con la carga p·PASO: momento máximo y las dos reacciones."""
    L = b - a
    pts = [a + L * i / n for i in range(n + 1)]
    q = [_q(zs, ps, z) * PASO for z in pts]
    W = sum((q[i] + q[i + 1]) / 2 * L / n for i in range(n))
    Mz = sum((q[i] + q[i + 1]) / 2 * L / n * ((pts[i] + pts[i + 1]) / 2 - a) for i in range(n))
    Rb = Mz / L
    Ra = W - Rb
    M, Mmax = 0.0, 0.0
    corte = Ra
    for i in range(n):
        M += corte * L / n
        corte -= (q[i] + q[i + 1]) / 2 * L / n
        Mmax = max(Mmax, M)
    return Mmax, Ra, Rb


def variante(parcelas, hv, piezas):
    d, dc = piezas
    h = alto_del_monton(parcelas)
    v = dict(parcelas=parcelas, forro=hv, piezas=d, codal=dc, alto=h, niveles=niveles(hv) if hv > 0 else [])
    tope = min(hv, h)
    zs, ps, P0 = presiones(h, tope) if tope > 0 else ([0.0], [0.0], 0.0)
    usos = [0.0]
    if tope > 0:
        pmax = max(ps)
        usos.append(4 * pmax * 1e3 * PASO ** 2 / (math.pi * d * d) / F_Q)            # el callapo, a flexión entre postes
        apoyos = [0.0] + [z for z in v["niveles"] if z < tope]
        reac = [0.0] * len(apoyos)
        Mmax = 0.0
        for i in range(len(apoyos) - 1):
            M, Ra, Rb = tramo(zs, ps, apoyos[i], apoyos[i + 1])
            Mmax = max(Mmax, M)
            reac[i] += Ra
            reac[i + 1] += Rb
        n = 40                                     # el voladizo de arriba; sin codales, el poste empotrado al pie
        c = apoyos[-1]
        Mv = sum(_q(zs, ps, c + (tope - c) * (i + 0.5) / n) * PASO * (tope - c) / n * (tope - c) * (i + 0.5) / n
                 for i in range(n))
        reac[-1] += sum(_q(zs, ps, c + (tope - c) * (i + 0.5) / n) * PASO * (tope - c) / n for i in range(n))
        Mmax = max(Mmax, Mv)
        usos.append(Mmax * 1e3 / (math.pi * d ** 3 / 32) / F_Q)                          # el poste, a flexión
        Lc = ANCHO - 2 * d
        Nc = min(math.pi ** 2 * E_Q * math.pi * dc ** 4 / 64 / Lc ** 2, F_Q * math.pi * dc * dc / 4)
        usos.append(max(reac[1:] or [0.0]) * 1e3 / Nc)                                  # el codal más cargado
    v["uso"] = max(usos)
    v["usos"] = usos
    v["empuje"] = P0
    v["presion"] = max(ps) if tope > 0 else 0.0
    # lo que se abre arriba y la piedra que sale: la trinchera cruza el montón entero
    v["arriba"] = ANCHO + 2 * max(0.0, h - hv) / TG

    def ancho_trinchera(z):
        return ANCHO if z <= hv else ANCHO + 2 * (z - hv) / TG
    nz = 200
    v["piedra"] = sum(ancho_trinchera(h * (i + 0.5) / nz) * 2 * (h - h * (i + 0.5) / nz) / TG * h / nz for i in range(nz))
    # la queñua: dos paredes de callapos, los postes de cada lado y los codales, en el largo que cruza el montón
    callapos = 0.0
    z = d / 2
    while z < tope:
        callapos += 2 * 2 * (h - z) / TG
        z += d
    postes = codales = 0.0
    for i in range(-20, 21):
        y = i * PASO
        top = min(tope, h - abs(y) * TG)
        if top <= 0.1:
            continue
        postes += 2 * top
        codales += sum(ANCHO - 2 * d for zc in v["niveles"] if zc < top)
    v["madera"] = (callapos + postes) * math.pi * d * d / 4 + codales * math.pi * dc * dc / 4
    v["callapos"] = callapos
    v["falla"] = ("Q" if v["uso"] > USO + 1e-9 else "") + ("F" if hv > h + 1e-9 else "") + ("C" if hv < BOCA - 1e-9 else "")
    v["escenarios"] = [not v["falla"]] * 3
    return v


def barrer():
    return [variante(n, hv, pz) for pz, _ in PIEZAS for hv in FORROS for n in PARCELAS]


def buscar(vs, n, hv, d):
    return next(x for x in vs if (x["parcelas"], x["forro"], x["piezas"]) == (n, hv, d))


def elegir(vs):
    """Con la piedra de 160 parcelas, la que cumple con menos queñua."""
    return min([x for x in vs if not x["falla"] and x["parcelas"] == ACTUAL[0]],
               key=lambda x: (round(x["madera"], 4), -x["forro"]))


def seccion(L, v, o):
    """El corte por el eje del montón, a través de la trinchera: del montón se ven los 2,0 m de cada lado."""
    ox, oz = o
    h, hv, d, w, X = v["alto"], v["forro"], v["piezas"], ANCHO / 2, 2.0

    def m(pts):
        return [(ox + x, oz + z) for x, z in pts]
    for s in (-1, 1):
        borde = [(w, 0.0)]
        if hv >= h:
            borde += [(w, h), (X, h)]
        elif w + (h - hv) / TG < X:
            borde += [(w, hv), (w + (h - hv) / TG, h), (X, h)]
        else:                                            # la V sigue más allá de la rotura
            borde += [(w, hv), (X, hv + (X - w) * TG)]
        pts = borde + [(X, 0.0)]
        L.cortado(m([(s * x, z) for x, z in pts]), "P_LLENO", juntas=False)
        tope = min(hv, h)
        if tope > 0:
            L.cortado(m([(s * (w - d), 0.0), (s * w, 0.0), (s * w, hv), (s * (w - d), hv)]), "M_LLENO", juntas=False)
            L.linea(m([(s * (w - 2 * d), 0.0), (s * (w - 2 * d), hv - 0.05)]), "VISTA")
        L.rotura((ox + s * X, oz - 0.1), (ox + s * X, oz + h + 0.15))
    for zc in v["niveles"]:
        if zc < min(hv, h):
            L.linea(m([(-(w - 2 * d), zc), (w - 2 * d, zc)]), "VISTA")
    L.linea([(ox - X - 0.15, oz), (ox + X + 0.15, oz)], "TERRENO")


def textos(v):
    return [f"montón de {P.coma(v['alto'])} m; arriba se abre {P.coma(v['arriba'], 1)} m",
            f"salen {P.coma(v['piedra'], 1)} m³ de piedra; la queñua, al {round(v['uso'] * 100)} %",
            P.estado(v)]


def main():
    vs = barrer()
    P.escribir_csv("f3_variantes", [
        ("parcelas", "parcelas", None), ("alto_del_monton_m", "alto", 2), ("alto_del_forro_m", "forro", 2),
        ("callapos_y_postes_m", "piezas", 2), ("codales_m", "codal", 2), ("empuje_kn_por_m", "empuje", 2),
        ("presion_maxima_kpa", "presion", 2), ("uso_callapo", lambda x: x["usos"][1] if len(x["usos"]) > 1 else 0.0, 2),
        ("uso_poste", lambda x: x["usos"][2] if len(x["usos"]) > 2 else 0.0, 2),
        ("uso_codal", lambda x: x["usos"][3] if len(x["usos"]) > 3 else 0.0, 2), ("uso_maximo", "uso", 2),
        ("abre_arriba_m", "arriba", 2), ("piedra_que_sale_m3", "piedra", 2), ("callapos_m", "callapos", 1),
        ("queñua_m3", "madera", 3), ("falla", "falla", None)], vs)
    actual, mejor = buscar(vs, *ACTUAL), elegir(vs)
    print(f"f3: {len(vs)} variantes; cumplen {sum(not x['falla'] for x in vs)}")
    ramas = [variante(n, hv, RAMAS) for hv in FORROS for n in PARCELAS]
    print(f"  con ramas de 4 cm cumplen {sum(not x['falla'] for x in ramas)}; la actual, con ramas, "
          f"usa el poste al {round(variante(ACTUAL[0], ACTUAL[1], RAMAS)['usos'][2] * 100)} %")
    for t, x in (("actual", actual), ("elegida", mejor)):
        print(f"  {t}: parcelas {x['parcelas']}, alto {x['alto']:.2f}, forro {x['forro']}, piezas {x['piezas']}, "
              f"empuje {x['empuje']:.1f} kN/m, presión {x['presion']:.1f} kPa, usos {[round(u, 2) for u in x['usos']]}, "
              f"abre {x['arriba']:.2f}, piedra {x['piedra']:.1f} m3, queñua {x['madera']:.3f} m3, falla '{x['falla']}'")
    for d in (0.06, 0.10):
        ok = [x for x in vs if x["piezas"] == d and not x["falla"]]
        print(f"  con {d}: cumplen {len(ok)}; parcelas máximas {max([x['parcelas'] for x in ok], default=0)}")
    marcas = [("la actual", actual)] if mejor is actual else [("la actual", actual), ("la elegida", mejor)]
    paneles = [(nombre, [x for x in vs if x["piezas"] == pz[0]]) for pz, nombre in PIEZAS]
    P.campo("f3_campo", paneles, PARCELAS, FORROS, "parcelas", "forro", lambda x: x["madera"], "queñua (m³)",
            "parcelas despedregadas", "alto del forro (m)", marcas, fmt_x=lambda x: str(x), fmt_y=lambda y: P.coma(y, 1))
    cols, filas_n = (0.6, 1.2, 1.8, 2.4), (60, 110, 160)
    filas = [[buscar(vs, n, hv, ACTUAL[2]) for hv in cols] for n in filas_n]
    cambio = P.lamina_matriz(
        "f3_matriz", "P17", 50, "f3. La trinchera, en variantes", "Exploración paramétrica: la matriz", [
            "Cada corte es una variante de trinchera_f3.py, por el eje del montón y a través de la trinchera, con callapos y postes de 10 cm.",
            "Q: la queñua trabaja a la mitad de lo que aguanta o menos, con la piedra de 40° y 16 kN/m³ y la madera de 10 GPa y 30 MPa",
            "(supuestos); F, el forro no pasa del lomo; C, la boca de la celda, de 1,0 m, queda en el tramo forrado."],
        filas, None, (95, 70), seccion, textos, [f"{n}\nparcelas" for n in filas_n],
        [f"forro de {P.coma(hv, 1)} m" for hv in cols], "Doce variantes de la trinchera, en corte", lambda x: x is actual, 52,
        materiales={"M_LLENO": ("SOLID", 1, 40)})
    P.lamina_y_vista("f3_matriz", cambio)
    return vs, actual, mejor


if __name__ == "__main__":
    P.semilla()
    main()
