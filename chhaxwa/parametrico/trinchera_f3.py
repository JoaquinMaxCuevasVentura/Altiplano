"""Piloto paramétrico de f3, la trinchera en el montón: una montaña de piedra de la cosecha partida por una trinchera
forrada con placas de acero corten.

Cambian el radio de la montaña, un cono a 40° (el talud de la prueba 1), y el grueso de las placas. Los paneles cambian
cada cuánto va un tronco. Lo demás es el modelo de segunda.py, que dibujó el autor el 29 de noviembre: una trinchera
de 1,35 m que pasa por el medio, dos placas que se tocan con un piso de placa abajo y troncos de queñua de 12 cm a la
altura de la piedra, contra un larguero de queñua de 12 cm a lo largo de cada placa.
Cada placa trabaja como una losa vertical apoyada abajo, en el piso, y arriba, en el larguero, a la altura de la piedra
en el medio de la trinchera, donde la montaña es más alta. El empuje se calcula con la cuña de Coulomb sobre una pared
lisa, con la piedra que baja a 40° desde la placa. Los supuestos: la piedra suelta de 40° y 16 kN/m³; el acero corten
de 355 MPa y 210 GPa, el de un acero patinable común; la queñua de 10 GPa y 30 MPa.
Las reglas:
    R  la placa trabaja a la mitad de su fluencia o menos (proyecto);
    D  la placa no se dobla más de 1/150 de su luz (proyecto);
    M  el larguero y los troncos de queñua trabajan a la mitad de lo que aguantan o menos (proyecto).
Mide el acero, la piedra y las parcelas. Se corre desde la raíz: python3 chhaxwa/parametrico/trinchera_f3.py
"""

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto as P                                         # noqa: E402

ANCHO, SOBRE, TRONCO, M3 = 1.35, 0.6, 0.12, 0.44            # la trinchera, la placa sobre la piedra, la queñua (proyecto)
PHI, GAMMA = 40.0, 16.0                                     # la piedra suelta: talud y peso (supuestos)
FY, E_S, ACERO = 355e6, 210e9, 7850.0                       # el acero corten (supuestos)
E_Q, F_Q, USO, FLECHA = 10e9, 30e6, 0.5, 150
RADIOS = [round(3.0 + 0.25 * k, 2) for k in range(9)]      # el radio de la montaña, de 3,0 a 5,0 m
GRUESOS = [0.004 + 0.002 * k for k in range(11)]           # la placa, de 4 a 24 mm
PASOS = [(1.5, "troncos cada 1,5 m"), (3.0, "troncos cada 3,0 m")]
ACTUAL = (4.0, 0.022, 1.5)                                  # desde el 29 de noviembre, la elegida
ANTES = (4.0, 0.010, 1.5)                                   # la del dibujo del autor, antes del piloto
TG = math.tan(math.radians(PHI))


def empuje(h):
    """El empuje (kN por metro de placa) de la piedra que baja a 40° desde lo alto de la placa, con la cuña de Coulomb."""
    mejor = 0.0
    for k in range(1, 90):
        a = math.radians(PHI + k * (90 - PHI) / 90)
        mejor = max(mejor, GAMMA * h * h / (2 * (TG + math.tan(a))) * math.tan(a - math.radians(PHI)))
    return mejor


def piedra(Rm):
    """La piedra de las dos mitades (m³): el cono menos la franja de la trinchera, por tajadas."""
    w, n, V = ANCHO / 2, 300, 0.0
    for i in range(n):
        x = w + (Rm - w) * (i + 0.5) / n
        c = math.sqrt(max(0.0, Rm * Rm - x * x))
        m = 150
        V += 2 * sum((Rm - math.hypot(x, -c + 2 * c * (j + 0.5) / m)) * TG * 2 * c / m for j in range(m)) * (Rm - w) / n
    return V


def variante(Rm, t, paso):
    w = ANCHO / 2
    h = (Rm - w) * TG                                       # la piedra junto a la placa, en el medio
    P_ = empuje(h) * 1e3                                    # N/m
    q = 2 * P_ / h                                          # la carga triangular, máxima abajo (N/m²)
    M = q * h * h / (9 * math.sqrt(3))                      # el momento máximo de una losa simple con carga triangular
    I, Z = t ** 3 / 12, t * t / 6
    uso_placa = M / Z / FY
    flecha = 0.00652 * q * h ** 4 / (E_S * I)
    arriba = P_ / 3                                         # lo que la placa le da al larguero (N/m)
    Zq = math.pi * TRONCO ** 3 / 32
    uso_larguero = arriba * paso ** 2 / 8 / Zq / F_Q
    Lt = ANCHO + 2 * math.tan(math.radians(6)) * h          # el tronco, de placa a placa
    N = arriba * paso
    Nc = min(math.pi ** 2 * E_Q * math.pi * TRONCO ** 4 / 64 / Lt ** 2, F_Q * math.pi * TRONCO ** 2 / 4)
    uso_madera = max(uso_larguero, N / Nc)
    largo = 2 * math.sqrt(Rm * Rm - w * w)
    alto_placa = h + SOBRE
    acero = (2 * largo * alto_placa + ANCHO * largo) * t * ACERO / 1000
    V = piedra(Rm)
    v = dict(radio=Rm, grueso=t, paso=paso, alto=h, empuje=P_ / 1e3, uso_placa=uso_placa, flecha=flecha,
             uso_madera=uso_madera, largo=largo, acero=acero, piedra=V, parcelas=V / M3)
    v["falla"] = ("R" if uso_placa > USO + 1e-9 else "") + ("D" if flecha > h / FLECHA + 1e-9 else "") + \
        ("M" if uso_madera > USO + 1e-9 else "")
    v["escenarios"] = [not v["falla"]] * 3
    return v


def barrer():
    return [variante(Rm, t, pa) for pa, _ in PASOS for t in GRUESOS for Rm in RADIOS]


def buscar(vs, Rm, t, pa):
    return next(x for x in vs if (x["radio"], round(x["grueso"], 4), x["paso"]) == (Rm, round(t, 4), pa))


def elegir(vs):
    """Con la montaña y los troncos del modelo, la placa más delgada que cumple."""
    return min([x for x in vs if not x["falla"] and x["radio"] == ACTUAL[0] and x["paso"] == ACTUAL[2]],
               key=lambda x: x["grueso"])


def seccion(L, v, o):
    """El corte de través por el medio de la trinchera: las dos mitades de la montaña y las placas."""
    ox, oz = o
    w, h, Rm = ANCHO / 2, v["alto"], v["radio"]
    ab = math.tan(math.radians(6))
    hp = h + SOBRE
    for s in (-1, 1):
        def m(pts):
            return [(ox + s * x, oz + z) for x, z in pts]
        L.cortado(m([(w + 0.02, 0), (Rm, 0), (w + 0.02 + ab * h, h)]), "P_LLENO", juntas=False)
        L.cortado(m([(w, 0), (w + 0.02, 0), (w + 0.02 + ab * hp, hp), (w + ab * hp, hp)]), "M_LLENO", juntas=False)
        L.linea(m([(w + ab * hp, hp + 0.1), (w + ab * hp + 0.3, hp + 0.1)]), "VISTA")
    L.cortado([(ox - w, oz), (ox + w, oz), (ox + w, oz + 0.02), (ox - w, oz + 0.02)], "M_LLENO", juntas=False)
    L.linea([(ox - w - ab * h, oz + h), (ox + w + ab * h, oz + h)], "VISTA")      # el tronco
    L.linea([(ox - w - ab * hp - 0.3, oz + hp + 0.1), (ox + w + ab * hp + 0.3, oz + hp + 0.1)], "VISTA")   # el techo
    L.linea([(ox - Rm - 0.2, oz), (ox + Rm + 0.2, oz)], "TERRENO")


def textos(v):
    return [f"montaña de {P.coma(2 * v['radio'], 1)} m; piedra a {P.coma(v['alto'])} m; {round(v['parcelas'])} parcelas",
            f"placa al {round(v['uso_placa'] * 100)} %; se dobla {P.cm(v['flecha'])} cm; {P.coma(v['acero'], 1)} t",
            P.estado(v)]


def main():
    vs = barrer()
    P.escribir_csv("f3_variantes", [
        ("radio_de_la_montaña_m", "radio", 2), ("grueso_de_la_placa_m", "grueso", 3), ("troncos_cada_m", "paso", 1),
        ("piedra_junto_a_la_placa_m", "alto", 2), ("empuje_kn_por_m", "empuje", 2), ("uso_de_la_placa", "uso_placa", 2),
        ("flecha_m", "flecha", 3), ("uso_de_la_queñua", "uso_madera", 2), ("largo_de_la_trinchera_m", "largo", 2),
        ("acero_t", "acero", 2), ("piedra_m3", "piedra", 1), ("parcelas", "parcelas", 0), ("falla", "falla", None)], vs)
    actual, mejor, antes = buscar(vs, *ACTUAL), elegir(vs), buscar(vs, *ANTES)
    print(f"f3: {len(vs)} variantes; cumplen {sum(not x['falla'] for x in vs)}")
    for t_, x in (("la de antes", antes), ("actual", actual), ("elegida", mejor)):
        print(f"  {t_}: radio {x['radio']}, placa {x['grueso'] * 1000:.0f} mm, troncos cada {x['paso']} m, piedra a {x['alto']:.2f} m, "
              f"empuje {x['empuje']:.1f} kN/m, placa al {x['uso_placa'] * 100:.0f} %, flecha {x['flecha'] * 1000:.0f} mm, "
              f"queñua al {x['uso_madera'] * 100:.0f} %, acero {x['acero']:.2f} t, piedra {x['piedra']:.1f} m3 "
              f"({x['parcelas']:.0f} parcelas), falla '{x['falla']}'")
    marcas = ([("la actual", actual)] if mejor is actual else [("la actual", actual), ("la elegida", mejor)]) + [("la de antes", antes)]
    paneles = [(nombre, [x for x in vs if x["paso"] == pa]) for pa, nombre in PASOS]
    P.campo("f3_campo", paneles, RADIOS, GRUESOS, "radio", "grueso", lambda x: x["acero"], "acero corten (t)",
            "radio de la montaña (m)", "grueso de la placa (mm)", marcas, fmt_x=lambda x: P.coma(x, 1),
            fmt_y=lambda y: str(round(y * 1000)))
    cols, filas_r = (0.012, 0.016, 0.020, 0.024), (3.0, 4.0, 5.0)
    filas = [[buscar(vs, Rm, t, 1.5) for t in cols] for Rm in filas_r]
    cambio = P.lamina_matriz(
        "f3_matriz", "P17", 100, "f3. La trinchera, en variantes", "Exploración paramétrica: la matriz", [
            "Cada corte es una variante de trinchera_f3.py, de través por el medio de la trinchera, con troncos cada 1,5 m. R: la placa trabaja a",
            "la mitad de su fluencia o menos; D, no se dobla más de 1/150 de su luz; M, la queñua trabaja a la mitad o menos. Piedra de 40° y",
            "16 kN/m³, acero de 355 MPa y 210 GPa y queñua de 10 GPa y 30 MPa: son supuestos."],
        filas, None, (95, 66), seccion, textos, [f"montaña de\n{P.coma(2 * Rm, 1)} m" for Rm in filas_r],
        [f"placa de {round(t * 1000)} mm" for t in cols], "Doce variantes de la trinchera, en corte",
        lambda x: x is actual, 45, materiales={"M_LLENO": ("SOLID", 1, 40)})
    P.lamina_y_vista("f3_matriz", cambio)
    return vs, actual, mejor


if __name__ == "__main__":
    P.semilla()
    main()
