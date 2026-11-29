"""Piloto paramétrico de f4, el corral vaciado y la palanca: un techo que se equilibra con el relleno de la pirca.

Cambian cuánto del relleno de los tramos que corta el círculo se sacó y lo que mide la cola de las vigas, del fulcro a
las redes. Los paneles cambian el peso del techo. Lo demás es el modelo de segunda.py: un corral de 8,0 × 6,0 m de
pirca de doble cara, de 0,7 m de ancho y 1,4 m de alto, con caras de 0,2 m y 0,3 m de relleno; el círculo del radio
urbano, de 3,2 m de radio, con centro en (5,0; 4,0); cinco vigas sobre pilas de piedra, 0,6 m afuera del muro norte, y
un techo de un agua a 45°, de 7,0 m de largo y 2,5 m de fondo, cuyo centro queda 2,55 m adentro del fulcro.
El relleno que sale es la ch'äta del eje de los muros dentro del círculo y cuelga, repartido entre las cinco vigas,
en redes en la punta de la cola. La ch'äta suelta pesa 1600 kg/m³ y el techo, con su madera, 90 kg/m², hasta que la
prueba 4 pese la faja: el segundo panel lo sube a 120. Los tres valores son supuestos.
Las reglas:
    E  el contrapeso equilibra el techo: su momento sobre el fulcro es por lo menos el del techo;
    S  no sobra más de un cuarto: el momento del contrapeso no pasa de 1,25 veces el del techo (proyecto), porque lo
       que sobra levanta el techo y lo tiene que tomar una soga.
No hay regla para el muro: cuánto relleno puede salir antes de que la pirca caiga lo mide la prueba 2.
La viga se revisa aparte, con la queñua de 10 GPa y 30 MPa (supuestos): sobre el fulcro carga todo el momento del
techo, que un palo de 14 cm no aguanta. Por eso el modelo la arma con dos cordones de 10 cm, a 50 cm, con montantes y
diagonales cortos.
Se corre desde la raíz: python3 chhaxwa/parametrico/palanca_f4.py
"""

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto as P                                         # noqa: E402

LARGO, ANCHO, MURO, ALTO, CARA = 8.0, 6.0, 0.7, 1.4, 0.2   # el corral (proyecto)
CIRCULO = (5.0, 4.0, 3.2)                                   # el radio urbano: centro y radio (proyecto)
VIGAS, FULCRO, FONDO, Z_VIGA, LARGO_TECHO = 5, 0.6, 2.5, 2.3, 7.0
D_VIGA, ARMADA, D_CORDON, PASO_MONTANTE = 0.14, 0.50, 0.10, 0.6
CHATA, G = 1600.0, 9.81                                     # kg/m³ (supuesto) y m/s²
E_Q, F_Q, USO = 10e9, 30e6, 0.5
VACIADOS = list(range(0, 101, 10))                          # % del relleno de los tramos que corta el círculo
BRAZOS = [round(1.5 + 0.2 * k, 1) for k in range(15)]      # la cola, de 1,5 a 4,3 m
PESOS = [(90, "techo de 90 kg/m²"), (120, "techo de 120 kg/m²")]
ACTUAL = (100, 2.9, 90)                                     # desde el 29 de noviembre
ANTES = (100, 2.3, 90)


def largo_vaciado():
    """El largo del eje de los muros que queda dentro del círculo: el relleno que sale."""
    cx, cy, r = CIRCULO
    a, b = LARGO / 2 - MURO / 2, ANCHO / 2 - MURO / 2       # los ejes de los muros
    total = 0.0
    for fijo, eje, lim in ((b, "x", a), (-b, "x", a), (a, "y", b), (-a, "y", b)):
        d = (fijo - cy) if eje == "x" else (fijo - cx)
        if abs(d) >= r:
            continue
        m = math.sqrt(r * r - d * d)
        c = cx if eje == "x" else cy
        total += max(0.0, min(lim, c + m) - max(-lim, c - m))
    return total


L_VAC = largo_vaciado()
V_VAC = L_VAC * (MURO - 2 * CARA) * ALTO                    # m³ de relleno en esos tramos
FALDON = FONDO * math.sqrt(2)
AREA = LARGO_TECHO * FALDON
Y_IN = ANCHO / 2 - MURO                                     # la cara de adentro del muro norte
Y_F = ANCHO / 2 + FULCRO
BRAZO_TECHO = Y_F - (Y_IN - FONDO / 2)                      # del fulcro al centro del techo


def revisar_viga(peso):
    """Lo que trabaja la viga de una palanca sobre el fulcro: un palo de 14 cm, o la viga armada del modelo."""
    M = peso * AREA * G / VIGAS * BRAZO_TECHO               # N·m por viga
    palo = M / (math.pi * D_VIGA ** 3 / 32) / F_Q
    N = M / (ARMADA - D_CORDON)                             # el par de fuerzas de los dos cordones
    A, I = math.pi * D_CORDON ** 2 / 4, math.pi * D_CORDON ** 4 / 64
    cordon = N / min(F_Q * A, math.pi ** 2 * E_Q * I / PASO_MONTANTE ** 2)
    return palo, cordon, N


def variante(vac, b, peso):
    W = peso * AREA                                         # kg
    cuelga = vac / 100 * V_VAC * CHATA                      # kg
    razon = cuelga * b / (W * BRAZO_TECHO)
    v = dict(vaciado=vac, brazo=b, peso=peso, techo=W, cuelga=cuelga, razon=razon, viga=FONDO + FULCRO + MURO + b,
             red=(3 * vac / 100 * V_VAC / VIGAS / (4 * math.pi)) ** (1 / 3))
    v["falla"] = ("E" if razon < 1 - 1e-9 else "") + ("S" if razon > 1.25 + 1e-9 else "")
    v["escenarios"] = [not v["falla"]] * 3
    return v


def barrer():
    return [variante(vac, b, pz) for pz, _ in PESOS for b in BRAZOS for vac in VACIADOS]


def buscar(vs, vac, b, pz):
    return next(x for x in vs if (x["vaciado"], x["brazo"], x["peso"]) == (vac, b, pz))


def elegir(vs, peso=90):
    """La cola más corta con la que el techo se equilibra con todo el relleno del círculo."""
    return min([x for x in vs if not x["falla"] and x["vaciado"] == 100 and x["peso"] == peso], key=lambda x: x["brazo"])


def seccion(L, v, o):
    """El corte por la viga del este, la que pasa sobre el tramo vaciado: el muro norte, la pila y la palanca."""
    ox, oz = o
    c = 3.6                                                  # el centro del dibujo, en y

    def m(pts):
        return [(ox + y - c, oz + z) for y, z in pts]

    def rect(y0, y1, z0, z1):
        return m([(y0, z0), (y1, z0), (y1, z1), (y0, z1)])
    y0 = Y_IN
    L.cortado(rect(y0, y0 + CARA, 0, ALTO), "P_LLENO", juntas=False)
    L.cortado(rect(y0 + MURO - CARA, y0 + MURO, 0, ALTO), "P_LLENO", juntas=False)
    queda = ALTO * (1 - v["vaciado"] / 100)
    if queda > 0.01:
        L.cortado(rect(y0 + CARA, y0 + MURO - CARA, 0, queda), "R_LLENO", juntas=False)
    zv, punta, cola = Z_VIGA, Y_IN - FONDO, Y_F + v["brazo"]
    zb = zv + 0.06 - ARMADA - D_CORDON / 2                   # la cara de abajo del cordón de abajo
    L.cortado(rect(Y_F - 0.35, Y_F + 0.35, 0, zb), "P_LLENO", juntas=False)
    for z0 in (zb, zv + 0.06 - D_CORDON / 2):                # los dos cordones
        L.cortado(rect(punta, cola, z0, z0 + D_CORDON), "M_LLENO", juntas=False)
    n = max(2, round((cola - punta) / PASO_MONTANTE))
    for i in range(n + 1):                                   # montantes y diagonales, vistos
        y = cola + (punta - cola) * i / n
        L.linea(m([(y, zb + D_CORDON), (y, zv + 0.01)]), "VISTA")
        if i < n:
            L.linea(m([(y, zb + D_CORDON), (cola + (punta - cola) * (i + 1) / n, zv + 0.01)]), "VISTA")
    zt = zv + 0.06 + D_CORDON / 2
    L.cortado(rect(punta, punta + 0.1, zt, zv + FONDO + 0.1), "M_LLENO", juntas=False)
    L.cortado(m([(Y_IN, zt), (Y_IN + 0.1, zt), (punta + 0.1, zv + FONDO + 0.1 + 0.1), (punta, zv + FONDO + 0.1)]), "M_LLENO",
              juntas=False)
    L.cortado(m([(Y_IN + 0.08, zt + 0.1), (punta - 0.08, zv + FONDO + 0.28), (punta - 0.08, zv + FONDO + 0.36),
                 (Y_IN + 0.08, zt + 0.18)]), "PIRA", juntas=False)
    if v["red"] > 0.01:
        zr = zv - 1.05
        L.linea(m([(cola, zb), (cola, zr + v["red"])]), "VISTA")
        n = 24
        L.cortado(m([(cola + v["red"] * math.cos(2 * math.pi * i / n), zr + v["red"] * math.sin(2 * math.pi * i / n))
                     for i in range(n)]), "R_LLENO", juntas=False)
    L.linea([(ox + punta - c - 0.3, oz), (ox + Y_F + max(BRAZOS) - c + 0.1, oz)], "TERRENO")


def textos(v):
    return [f"cuelgan {round(v['cuelga'] / VIGAS / 10) * 10} kg por viga, en redes de {P.coma(v['red'])} m",
            f"contrapeso / techo: {P.coma(v['razon'])}; viga de {P.coma(v['viga'], 1)} m",
            P.estado(v)]


def main():
    vs = barrer()
    P.escribir_csv("f4_variantes", [
        ("vaciado_pct", "vaciado", None), ("cola_m", "brazo", 2), ("techo_kg_m2", "peso", None), ("techo_kg", "techo", 0),
        ("contrapeso_kg", "cuelga", 0), ("radio_de_la_red_m", "red", 2), ("contrapeso_sobre_techo", "razon", 3),
        ("largo_de_la_viga_m", "viga", 2), ("falla", "falla", None)], vs)
    actual, mejor, antes = buscar(vs, *ACTUAL), elegir(vs), buscar(vs, *ANTES)
    pesado = elegir(vs, 120)
    print(f"f4: {len(vs)} variantes; cumplen {sum(not x['falla'] for x in vs)}; relleno del círculo {L_VAC:.2f} m de eje, "
          f"{V_VAC:.2f} m3, {V_VAC * CHATA:.0f} kg; techo {AREA:.1f} m2 a {BRAZO_TECHO:.2f} m del fulcro")
    for t, x in (("la de antes", antes), ("actual", actual), ("elegida", mejor), ("con 120 kg/m2", pesado)):
        print(f"  {t}: vaciado {x['vaciado']} %, cola {x['brazo']}, techo {x['peso']} kg/m2, cuelga {x['cuelga']:.0f} kg, "
              f"razón {x['razon']:.3f}, red {x['red']:.2f}, viga {x['viga']:.1f} m, falla '{x['falla']}'")
    for peso, _ in PESOS:
        palo, cordon, N = revisar_viga(peso)
        print(f"  con {peso} kg/m2, sobre el fulcro: un palo de 14 cm trabaja al {palo * 100:.0f} %; la viga armada, al "
              f"{cordon * 100:.0f} %, con {N / 1000:.1f} kN en cada cordón")
    marcas = [("la actual", actual)] if mejor is actual else [("la actual", actual), ("la elegida", mejor)]
    paneles = [(nombre, [x for x in vs if x["peso"] == pz]) for pz, nombre in PESOS]
    P.campo("f4_campo", paneles, VACIADOS, BRAZOS, "vaciado", "brazo", lambda x: x["viga"], "largo de la viga (m)",
            "relleno sacado de los tramos del círculo (%)", "cola de la viga (m)", marcas,
            fmt_x=lambda x: str(x), fmt_y=lambda y: P.coma(y, 1))
    cols, filas_b = (40, 60, 80, 100), (2.3, 2.9, 3.5)
    filas = [[buscar(vs, vac, b, 90) for vac in cols] for b in filas_b]
    cambio = P.lamina_matriz(
        "f4_matriz", "P19", 100, "f4. La palanca, en variantes", "Exploración paramétrica: la matriz", [
            "Cada corte es una variante de palanca_f4.py, por la viga del este, con el techo de 90 kg/m² y la ch'äta de 1600 kg/m³ (supuestos).",
            "E: el momento del contrapeso sobre el fulcro es por lo menos el del techo; S, no pasa de 1,25 veces el del techo. Cuánto relleno",
            "puede salir antes de que la pirca caiga lo dice la prueba 2. La viga se arma con dos cordones de 10 cm, a 50 cm, por el momento sobre el fulcro."],
        filas, None, (95, 71), seccion, textos, [f"cola de\n{P.coma(b, 1)} m" for b in filas_b],
        [f"sale el {vac} %" for vac in cols], "Doce variantes de la palanca, en corte", lambda x: x is actual, 52,
        materiales={"M_LLENO": ("SOLID", 1, 40), "R_LLENO": ("SOLID", 1, 110)})
    P.lamina_y_vista("f4_matriz", cambio)
    return vs, actual, mejor


if __name__ == "__main__":
    P.semilla()
    main()
