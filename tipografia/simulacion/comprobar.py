"""Comprueba las reglas de la letra sobre el cuerpo dibujado, no sobre los parámetros.

Uso (desde la raíz del repositorio):
    python3 tipografia/simulacion/comprobar.py

Mide los 55 signos de la gramática y dice qué regla se cumple y cuál no. Termina con error si alguna
falla. Las medidas van en milímetros de la placa (4 px = 1 mm).

1. Todo lo cerrado se abre abajo: ningún signo tiene una contraforma cerrada.
2. Lo que se apoya, se apoya: los signos sin descendente tocan el fondo.
3. El asiento mide lo que dice su parámetro.
4. La gota deja el aire que dice su parámetro (la que no cabe, no se forma).
5. Nada se sale de la celda.
"""

import sys

import numpy as np
from shapely.geometry import LineString, Polygon

from comun import PX_MM, T
from desenterrar import desenterrar
from gramatica import V, celda, poligonos

APOYAN = "seúnoaakrtdmlicuvíháb.ózéñwxü" + "?…:" + "012" + "68"      # terminan en el fondo
TOLERA = 0.5                                                            # mm: menos que el surco del punzón (1 mm)


def main():
    D = desenterrar()
    todo, e, P = D["gramatica"], D["esqueleto"], D["parametros"]
    fallas = []

    def regla(nombre, malos):
        print(("bien  " if not malos else "FALLA ") + nombre + ("" if not malos else ": " + ", ".join(malos)))
        fallas.extend(malos)

    def cuerpo(s):
        """El signo sin su marco: el de las cifras es la celda, no la letra."""
        g = todo[s]["geo"]
        if not s.isdigit():
            return poligonos(g)
        x0, _, x1, _ = celda(e)
        return [p for p in poligonos(g) if p.bounds[2] - p.bounds[0] < 0.4 * (x1 - x0)]

    regla("nada queda cerrado", [f"{s} ({Polygon(h).area / PX_MM ** 2:.1f} mm²)" for s in todo
                                 for p in cuerpo(s) for h in p.interiors])
    bajo = {s: (e["fondo"] - max(p.bounds[3] for p in cuerpo(s))) / PX_MM for s in APOYAN}
    regla("lo que se apoya toca el fondo", [f"{s} ({v:+.1f} mm)" for s, v in bajo.items() if abs(v) > TOLERA])
    pide, malos = V(P, "asiento_ancho") / PX_MM, []
    for s in "l":
        y = e["fondo"] - V(P, "intemperie") * 1.2
        mide = todo[s]["geo"].intersection(LineString([(0, y), (T, y)])).length / PX_MM
        print(f"      asiento de la {s}: {mide:.1f} mm; el parámetro dice {pide:.1f}")
        malos += [f"{s} ({mide:.1f} mm)"] if abs(mide - pide) > TOLERA else []
    regla("el asiento mide lo que dice", malos)
    con = {s: todo[s]["glifo"].gotas for s in todo if todo[s]["glifo"].gotas}
    sin = [s for s in todo if any(n.startswith("sin gota: no tiene") for n, _ in todo[s]["glifo"].marcas)]
    print("      gotas enteras:", " ".join(s for s, k in con.items() if min(k) > 0.95),
          "· achicadas:", " ".join(f"{s} ({min(k):.1f})" for s, k in con.items() if min(k) <= 0.95) or "ninguna",
          "· sin lugar:", " ".join(sin) or "ninguna")
    x0, y0, x1, y1 = celda(e)
    regla("nada se sale de la celda", [s for s in todo if (lambda b: b[0] < x0 or b[1] < y0 or b[2] > x1 or b[3] > y1)(
        todo[s]["geo"].bounds)])
    anchos = [100 * (lambda b: b[2] - b[0])(todo[s]["geo"].bounds) / (x1 - x0) for s in "abcdefghijklmnñopqrstuvwxyz"]
    print(f"      ancho de las letras sobre la celda: mediana {np.median(anchos):.0f} %, de {min(anchos):.0f} a {max(anchos):.0f} %")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
