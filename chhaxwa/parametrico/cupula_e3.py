"""Piloto paramétrico de E3, la casa redonda: una pirca redonda con una cúpula de adobe volada, redondeada por fuera
con barro como media esfera.

Cambian el radio del cuarto, el alto de la pirca y cómo vuela la cúpula: lo que vuela la primera hilada y lo que vuela
la última. La cúpula es la del modelo desde el boceto del autor del 29 de noviembre (chhaxwa/blender/formas.py,
CUPULA_E3, y la lámina 3): hiladas de 11 cm de adobes de 40 × 20 × 10 cm a tizón que vuelan cada vez más, hasta un
óculo de 1,10 m. Por fuera, el barro hace una media esfera achatada de 2 m de alto que arranca del borde de la pirca;
en los hombros es relleno y carga las colas de las hiladas.
Las reglas:
    K  la pirca es al menos tan alta como el paso de 96 cm de la prueba 3 y la laja que lo cubre, de 8 cm;
    B  el barro de afuera cubre el canto de afuera de todas las hiladas, con 3 cm de revoque por lo menos;
    V  la hilada que más vuela no pasa de lo que aguanta el adobe con la cola cargada, en los escenarios de la prueba 3.
Mide el área donde se está de pie (1,70 m libres), los adobes, el barro y la piedra de la pirca, en parcelas de
2 × 2 m. Se corre desde la raíz: python3 chhaxwa/parametrico/cupula_e3.py
"""

import math
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import piloto as P                                         # noqa: E402
from dibujar_detalles import CUPULA_E3, cupula_perfil     # noqa: E402

HH, COLA, ANCHO, R_OCULO = CUPULA_E3["hh"], 0.40, 0.20, CUPULA_E3["oculo"]   # hilada, adobe a tizón, óculo (proyecto)
ESPESOR, ALTO, REVOQUE = CUPULA_E3["e"], CUPULA_E3["alto"], 0.03            # la pirca y la media esfera de barro (proyecto)
PASO, LAJA, CABEZA, TALUD = 0.96, 0.08, 1.70, math.tan(math.radians(5))
PARCELA = 0.44
RADIOS = [round(1.4 + 0.1 * k, 1) for k in range(15)]      # radio del cuarto, de 1,4 a 2,8 m
PIRCAS = [round(0.9 + 0.1 * k, 1) for k in range(8)]       # alto de la pirca, de 0,9 a 1,6 m
VUELOS = [(0.04, 0.13), (0.06, 0.13), (0.08, 0.13)]        # lo que vuelan la primera y la última hilada
ACTUAL = (2.0, 1.2, (0.06, 0.13))                          # desde el 29 de noviembre, la de la imagen del autor
ANTES = (2.0, 1.2, (0.04, 0.13))                           # la colmena de la foto, más alta, que se probó antes


def variante(Ri, Hb, vuelos):
    v0, v1 = vuelos
    rs = cupula_perfil(Ri, HH, v0=v0, v1=v1, r_oculo=R_OCULO)
    n = len(rs)
    z_c = Hb + n * HH
    Rp = Ri + ESPESOR - TALUD * Hb - 0.01                    # el barro arranca del borde de la pirca

    def afuera(z):                                           # la media esfera de barro a la altura z
        h = z - Hb
        return Rp * math.sqrt(max(0.0, 1 - (h / ALTO) ** 2)) if h < ALTO else 0.0
    holgura = min(afuera(Hb + (i + 1) * HH) - (r + COLA) for i, r in enumerate(rs))
    vuelo_max = max(a - b for a, b in zip(rs, rs[1:]))
    k = math.floor((CABEZA - Hb) / HH + 1e-9)
    r_pie = Ri if Hb >= CABEZA else (rs[k] if k < n else 0.0)
    adobes = sum(2 * math.pi * (r + COLA / 2) / (ANCHO + 0.012) for r in rs)
    barro, pasos = 0.0, 400
    for q in range(pasos):                                   # el barro: la media esfera menos la cúpula y el óculo
        z = Hb + (z_c - Hb) * (q + 0.5) / pasos
        i = min(n - 1, int((z - Hb) / HH))
        barro += max(0.0, math.pi * (afuera(z) ** 2 - (rs[i] + COLA) ** 2)) * (z_c - Hb) / pasos
    piedra = math.pi * ((Ri + ESPESOR) ** 2 - Ri * Ri) * Hb
    v = dict(radio=Ri, pirca=Hb, vuelos=vuelos, v0=v0, v1=v1, hiladas=n, radios=rs, cima=z_c, alto=z_c, Rp=Rp,
             vuelo_max=vuelo_max, holgura=holgura, r_pie=r_pie, de_pie=math.pi * r_pie ** 2, piso=math.pi * Ri * Ri,
             adobes=adobes, barro=barro, piedra=piedra, parcelas=piedra / PARCELA)
    v["falla"] = ("K" if Hb < PASO + LAJA - 1e-9 else "") + ("B" if holgura < REVOQUE - 1e-9 else "")
    v["escenarios"] = [not v["falla"] and vuelo_max <= f * COLA + 1e-9 for _, f in P.FRACCIONES]
    v["rinde"] = v["de_pie"] / v["adobes"] * 100
    return v


def barrer():
    return [variante(Ri, Hb, vu) for vu in VUELOS for Hb in PIRCAS for Ri in RADIOS]


def buscar(vs, Ri, Hb, vu):
    return next(x for x in vs if (x["radio"], x["pirca"], x["vuelos"]) == (Ri, Hb, vu))


def elegir(vs):
    """Con el cuarto y la pirca de ahora, la que cumple aunque el adobe vuele un tercio de su largo, con más área de pie."""
    return max([x for x in vs if x["escenarios"][1] and (x["radio"], x["pirca"]) == ACTUAL[:2]], key=lambda x: x["de_pie"])


def seccion(L, v, o):
    ox, oz = o
    Ri, Hb, rs, z_c, Rp = v["radio"], v["pirca"], v["radios"], v["cima"], v["Rp"]
    R = Ri + ESPESOR
    for s in (-1, 1):
        def m(pts):
            return [(ox + s * x, oz + z) for x, z in pts]
        L.cortado(m([(Ri, 0), (R, 0), (R - TALUD * Hb, Hb), (Ri, Hb)]), "P_LLENO", juntas=False)
        dentro, subida = [], []
        for i, r in enumerate(rs):
            dentro += [(r, Hb + i * HH), (r, Hb + (i + 1) * HH)]
            subida += [(r + COLA, Hb + i * HH), (r + COLA, Hb + (i + 1) * HH)]
        L.cortado(m(dentro + subida[::-1]), "A_LLENO", juntas=False)
        esfera = [(Rp * math.sqrt(max(0.0, 1 - (q * (z_c - Hb) / 20 / ALTO) ** 2)), Hb + q * (z_c - Hb) / 20) for q in range(21)]
        L.cortado(m(esfera + subida[::-1]), "T_LLENO", juntas=False)
    L.linea([(ox - R - 0.3, oz), (ox + R + 0.3, oz)], "TERRENO")
    if v["r_pie"] > 0:
        L.linea([(ox - v["r_pie"], oz + CABEZA), (ox + v["r_pie"], oz + CABEZA)], "JUNTAS")


def textos(v):
    return [f"{v['hiladas']} hiladas; cúpula a {P.coma(v['cima'])} m; vuela hasta {P.cm(v['vuelo_max'])} cm",
            f"{P.coma(v['de_pie'], 1)} m² de pie; {round(v['adobes'] / 10) * 10} adobes",
            P.estado(v)]


def main():
    vs = barrer()
    P.escribir_csv("e3_variantes", [
        ("radio_del_cuarto_m", "radio", 2), ("alto_de_la_pirca_m", "pirca", 2), ("vuelo_primera_m", "v0", 3),
        ("vuelo_ultima_m", "v1", 3), ("hiladas", "hiladas", None), ("alto_m", "alto", 2), ("vuelo_maximo_m", "vuelo_max", 3),
        ("holgura_del_barro_m", "holgura", 3), ("area_de_pie_m2", "de_pie", 2), ("piso_m2", "piso", 2),
        ("adobes", "adobes", 0), ("barro_m3", "barro", 2), ("piedra_m3", "piedra", 2), ("parcelas", "parcelas", 1),
        ("falla", "falla", None),
        ("cumple_con_0_30", lambda x: x["escenarios"][0], None), ("cumple_con_un_tercio", lambda x: x["escenarios"][1], None),
        ("cumple_con_0_375", lambda x: x["escenarios"][2], None)], vs)
    actual, mejor, antes = buscar(vs, *ACTUAL), elegir(vs), buscar(vs, *ANTES)
    print(f"E3: {len(vs)} variantes; cumplen K y B {sum(not x['falla'] for x in vs)}; "
          f"con 0,30 {sum(x['escenarios'][0] for x in vs)}; con un tercio {sum(x['escenarios'][1] for x in vs)}; "
          f"con 0,375 {sum(x['escenarios'][2] for x in vs)}")
    for t, x in (("la de antes", antes), ("actual", actual), ("elegida", mejor)):
        print(f"  {t}: radio {x['radio']}, pirca {x['pirca']}, vuelos {x['vuelos']}, hiladas {x['hiladas']}, alto {x['alto']:.2f}, "
              f"vuelo máx {x['vuelo_max']:.3f}, holgura {x['holgura']:.2f}, de pie {x['de_pie']:.2f} de {x['piso']:.2f} m2, "
              f"adobes {x['adobes']:.0f}, barro {x['barro']:.1f}, piedra {x['piedra']:.1f} ({x['parcelas']:.0f} parcelas), "
              f"falla '{x['falla']}', escenarios {x['escenarios']}")
    nombre = {(0.04, 0.13): "de 4 a 13 cm", (0.06, 0.13): "de 6 a 13 cm", (0.08, 0.13): "de 8 a 13 cm"}
    paneles = [(f"las hiladas vuelan {nombre[vu]}" + (", la actual" if vu == ACTUAL[2] else ", la colmena de antes"),
                [x for x in vs if x["vuelos"] == vu]) for vu in (ACTUAL[2], ANTES[2])]
    marcas = ([("la actual", actual)] if mejor is actual else [("la actual", actual), ("la elegida", mejor)]) + \
        [("la de antes", antes)]
    P.campo("e3_campo", paneles, RADIOS, PIRCAS, "radio", "pirca", lambda x: x["de_pie"],
            "área de pie (m²)", "radio del cuarto (m)", "alto de la pirca (m)",
            marcas, fmt_x=lambda x: P.coma(x, 1), fmt_y=lambda y: P.coma(y, 1))
    cols = (1.6, 2.0, 2.4, 2.8)
    filas = [[buscar(vs, Ri, ACTUAL[1], vu) for Ri in cols] for vu in VUELOS]
    cambio = P.lamina_matriz(
        "e3_matriz", "P11", 100, "E3. La casa redonda, en variantes", "Exploración paramétrica: la matriz", [
            "Cada corte es una variante de cupula_e3.py, con la pirca de 1,2 m. K: la pirca es al menos tan alta como el paso de 96 cm de la",
            "prueba 3 y su laja; B, la media esfera de barro de 2 m cubre el canto de todas las hiladas; el adobe vuela, con la cola cargada,",
            "0,30 del largo, un tercio o 0,375 (prueba 3). La línea corta marca el ancho donde quedan 1,70 m libres. Adobes de 40 × 20 × 10 cm."],
        filas, None, (95, 66), seccion, textos, [f"vuela\n{nombre[vu]}" for vu in VUELOS],
        [f"cuarto de {P.coma(2 * Ri, 1)} m" for Ri in cols],
        "Doce variantes de la casa redonda, en corte", lambda x: x is actual, 45)
    P.lamina_y_vista("e3_matriz", cambio)
    return vs, actual, mejor


if __name__ == "__main__":
    P.semilla()
    main()
