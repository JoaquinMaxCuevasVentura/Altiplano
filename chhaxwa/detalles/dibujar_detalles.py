"""Las láminas de detalle de las seis exploraciones de Chhaxwa, en DXF.

Cada lámina es un A3 apaisado a una sola escala, dibujado en metros reales en el espacio modelo. Se abren y se editan en
QCAD Community Edition, que trabaja sobre DXF, o en cualquier programa de CAD. Las medidas salen de
chhaxwa/blender/formas.py y de chhaxwa/exploraciones.md; donde la lámina resuelve algo que el modelo no dice, el rótulo
lo marca como decisión del proyecto.

Las capas siguen la jerarquía de grosores del dibujo de arquitectura (grosores al imprimir el A3 a su escala):
    CORTE        0,50 mm, negro   el contorno de lo que el plano de corte atraviesa
    TERRENO      0,70 mm, negro   la línea del suelo
    JUNTAS       0,18 mm, negro   las hiladas y piezas dentro de lo cortado
    VISTA        0,18 mm, gris    lo que se ve más allá del corte
    OCULTO       0,18 mm, gris    lo que queda detrás, en trazos
    SOMBREADO_*  0,09 mm, gris    un sombreado por material
    COTAS, GUIAS 0,13 mm, gris    cotas y líneas de rótulo
    TEXTO        0,18 mm, negro
    MARCO        0,50 y 0,13 mm   el marco y el cajetín

Se corre con un Python que tenga ezdxf, shapely y matplotlib (pip install ezdxf shapely matplotlib), desde la raíz:
    python3 chhaxwa/detalles/dibujar_detalles.py            # las seis, en chhaxwa/detalles/
    python3 chhaxwa/detalles/dibujar_detalles.py E5         # una
Escribe detalle_EX.dxf, una vista detalle_EX.png en grises y laminas_de_detalle.pdf, con las seis en A3. Un DXF que no
cambia no se reescribe, y entonces su vista y el PDF tampoco se rehacen; con --todo se rehace todo.
"""

import math
import sys
from pathlib import Path

import ezdxf
from ezdxf import colors
from ezdxf.enums import TextEntityAlignment as TA
from shapely.geometry import Polygon
from shapely.ops import unary_union

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
ezdxf.options.write_fixed_meta_data_for_testing = True   # fechas e identificadores fijos: el mismo dibujo da el mismo DXF
NEGRO = None


def gris(v):
    return colors.rgb2int((v, v, v))


# capa: (color ACI de reserva, gris verdadero o NEGRO, grosor en centésimas de mm, tipo de línea)
CAPAS = {
    "CORTE": (7, NEGRO, 50, "Continuous"),
    "TERRENO": (7, NEGRO, 70, "Continuous"),
    "JUNTAS": (7, NEGRO, 18, "Continuous"),
    "VISTA": (8, 125, 18, "Continuous"),
    "OCULTO": (8, 125, 18, "DASHED"),
    "COTAS": (250, 60, 13, "Continuous"),
    "GUIAS": (250, 60, 13, "Continuous"),
    "TEXTO": (7, NEGRO, 18, "Continuous"),
    "ROTURA": (7, NEGRO, 18, "Continuous"),
    "MARCO": (7, NEGRO, 50, "Continuous"),
    "MARCO_FINO": (7, NEGRO, 13, "Continuous"),
}
# material: (patrón de AutoCAD o SOLID, escala del patrón, gris del sombreado)
MATERIALES = {
    "PIEDRA": ("GRAVEL", 0.5, 95),
    "PIEDRA_MENUDA": ("AR-SAND", 0.15, 95),
    "TIERRA": ("MUDST", 0.4, 105),
    "TERRENO": ("EARTH", 0.9, 175),
    "ADOBE": ("ANSI31", 0.45, 105),
    "CHAMPA": ("ANSI37", 0.5, 110),
    "PIRA": ("SOLID", 1, 135),
    "PAJA": ("DASH", 0.4, 100),
    "MADERA": ("SOLID", 1, 200),
    "LAJA": ("ANSI33", 0.4, 95),
    "GRANO": ("DOTS", 1.4, 130),
}


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def tramo(xa, xb, z0, z1):
    """Un rectángulo entre dos x dadas en cualquier orden."""
    return rect(min(xa, xb), z0, max(xa, xb), z1)


def espejo(pts):
    return [(-x, z) for (x, z) in pts]


class Lamina:
    """Un A3 a la escala 1:escala; origen = punto del papel (en mm, desde la esquina) donde cae el (0, 0) del modelo."""

    def __init__(self, escala, origen, materiales=None):
        self.e = escala
        self.mm = escala / 1000
        self.x0, self.y0 = -origen[0] * self.mm, -origen[1] * self.mm
        self.doc = ezdxf.new("R2018", setup=True)
        self.doc.units = ezdxf.units.M
        self.doc.header["$LTSCALE"] = 4 * self.mm
        self.doc.header["$LWDISPLAY"] = 1
        self.msp = self.doc.modelspace()
        for capa, (aci, g, lw, lt) in CAPAS.items():
            ly = self.doc.layers.add(capa, color=aci, linetype=lt, lineweight=lw)
            if g is not None:
                ly.rgb = (g, g, g)
        self.materiales = {**MATERIALES, **(materiales or {})}
        for mat, (_, _, g) in self.materiales.items():
            ly = self.doc.layers.add("SOMBREADO_" + mat, color=8, lineweight=9)
            ly.rgb = (g, g, g)
        mm = self.mm
        self.doc.dimstyles.new("CHHAXWA", dxfattribs={
            "dimtxt": 2.2 * mm, "dimtsz": 1.3 * mm, "dimexe": 1.5 * mm, "dimexo": 1.0 * mm, "dimgap": 0.7 * mm,
            "dimdec": 2, "dimdsep": ord(","), "dimtad": 1, "dimzin": 0, "dimclrd": 250, "dimclre": 250, "dimclrt": 7,
            "dimlwd": 13, "dimlwe": 13})
        self.cortes = []

    def h(self, x, y):
        """Un punto del papel, en mm, pasado al modelo."""
        return (self.x0 + x * self.mm, self.y0 + y * self.mm)

    # --- lo cortado y lo visto ---------------------------------------------------------------------------------------
    def sombrear(self, pts, mat, angulo=0.0):
        patron, f, _ = self.materiales[mat]
        hch = self.msp.add_hatch(dxfattribs={"layer": "SOMBREADO_" + mat, "lineweight": 9})
        if patron == "SOLID":
            hch.set_solid_fill(color=8, rgb=(self.materiales[mat][2],) * 3)
        else:
            hch.set_pattern_fill(patron, scale=self.mm * f, angle=angulo)
        hch.paths.add_polyline_path(pts, is_closed=True)

    def cortado(self, pts, mat, juntas=True, angulo=0.0):
        """Una pieza que el plano de corte atraviesa: su sombreado, su junta fina y, al final, el contorno grueso."""
        self.sombrear(pts, mat, angulo)
        if juntas:
            self.msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "JUNTAS"})
        self.cortes.append(Polygon(pts).buffer(0))

    def alzado(self, pts, mat):
        """Una pieza vista de frente: su sombreado y un contorno fino, sin el contorno de lo cortado."""
        self.sombrear(pts, mat)
        self.msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "JUNTAS"})

    def nivel(self, x, z, texto):
        """La cota de nivel: un triángulo sobre la línea y la altura desde el suelo."""
        mm = self.mm
        self.linea([(x, z), (x - 1.4 * mm, z + 2.4 * mm), (x + 1.4 * mm, z + 2.4 * mm)], "COTAS", cerrada=True)
        self.linea([(x - 3 * mm, z), (x + 14 * mm, z)], "COTAS")
        t = self.msp.add_text(texto, height=2.2 * mm, dxfattribs={"layer": "TEXTO"})
        t.set_placement((x + 2.2 * mm, z + 0.9 * mm), align=TA.LEFT)

    def rumbos(self, izq, der, x0, x1, z=0.0):
        """Los rumbos a los dos lados del corte, sobre el suelo."""
        for (x, s, al) in ((x0, izq, TA.LEFT), (x1, der, TA.RIGHT)):
            t = self.msp.add_text(s.upper(), height=2.2 * self.mm, dxfattribs={"layer": "TEXTO"})
            t.set_placement((x, z + 1.5 * self.mm), align=al)

    def linea(self, pts, capa, cerrada=False):
        self.msp.add_lwpolyline(pts, close=cerrada, dxfattribs={"layer": capa})

    def circulo(self, c, r, capa):
        self.msp.add_circle(c, r, dxfattribs={"layer": capa})

    def terreno(self, x0, x1, z=0.0, hondo=None):
        hondo = hondo or 7 * self.mm
        self.sombrear(rect(x0, z - hondo, x1, z), "TERRENO")
        self.linea([(x0, z), (x1, z)], "TERRENO")

    def rotura(self, p0, p1):
        """La línea de rotura: dice que el dibujo sigue más allá."""
        (x0, y0), (x1, y1) = p0, p1
        dx, dy = x1 - x0, y1 - y0
        n = math.hypot(dx, dy)
        ux, uy = dx / n, dy / n
        a = 2.5 * self.mm
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        self.linea([p0, (mx - ux * a, my - uy * a), (mx - ux * a * 0.4 - uy * a * 1.6, my - uy * a * 0.4 + ux * a * 1.6),
                    (mx + ux * a * 0.4 + uy * a * 1.6, my + uy * a * 0.4 - ux * a * 1.6), (mx + ux * a, my + uy * a), p1],
                   "ROTURA")

    # --- cotas, textos y rótulos ---------------------------------------------------------------------------------------
    def cota(self, p1, p2, base, angulo=0, texto=None):
        kw = {"text": texto} if texto else {}
        self.msp.add_linear_dim(base=base, p1=p1, p2=p2, angle=angulo, dimstyle="CHHAXWA",
                                dxfattribs={"layer": "COTAS"}, **kw).render()

    def cota_alineada(self, p1, p2, distancia, texto=None):
        kw = {"text": texto} if texto else {}
        self.msp.add_aligned_dim(p1=p1, p2=p2, distance=distancia, dimstyle="CHHAXWA",
                                 dxfattribs={"layer": "COTAS"}, **kw).render()

    def texto(self, x, y, s, alto=2.5, alinear=TA.LEFT, capa="TEXTO"):
        """Un texto puesto en el papel, en mm."""
        t = self.msp.add_text(s, height=alto * self.mm, dxfattribs={"layer": capa})
        t.set_placement(self.h(x, y), align=alinear)

    def rotulo(self, punto, x, y, s, lado="der", alto=2.4):
        """Un punto en la pieza, una guía hasta (x, y) en el papel y el texto a un lado."""
        mm = self.mm
        codo = self.h(x, y)
        signo = 1 if lado == "der" else -1
        hombro = (codo[0] + signo * 2.5 * mm, codo[1])
        self.linea([punto, codo, hombro], "GUIAS")
        hch = self.msp.add_hatch(dxfattribs={"layer": "GUIAS"})
        hch.set_solid_fill(color=250, rgb=(60, 60, 60))
        hch.paths.add_polyline_path([(punto[0] + 0.55 * mm * math.cos(a * math.pi / 6),
                                      punto[1] + 0.55 * mm * math.sin(a * math.pi / 6)) for a in range(12)], is_closed=True)
        lineas = s.split("\n")
        for i, ln in enumerate(lineas):
            dy = ((len(lineas) - 1) / 2 - i) * alto * 1.55
            self.texto(x + signo * 3.5, y + dy, ln, alto, TA.MIDDLE_LEFT if lado == "der" else TA.MIDDLE_RIGHT)

    def titulo(self, x, y, s, alinear=TA.LEFT):
        self.texto(x, y, s, 3.0, alinear)

    def marco(self, numero, titulo, subtitulo, notas, serie="de 6"):
        """El marco del A3, el cajetín y las notas."""
        W, H = 420, 297
        self.linea([self.h(0, 0), self.h(W, 0), self.h(W, H), self.h(0, H)], "MARCO_FINO", True)
        self.linea([self.h(10, 10), self.h(W - 10, 10), self.h(W - 10, H - 10), self.h(10, H - 10)], "MARCO", True)
        cx, cy = W - 10 - 150, 10
        self.linea([self.h(cx, cy), self.h(cx + 150, cy), self.h(cx + 150, cy + 42), self.h(cx, cy + 42)], "MARCO", True)
        self.linea([self.h(cx, cy + 30), self.h(cx + 150, cy + 30)], "MARCO_FINO")
        self.linea([self.h(cx + 122, cy), self.h(cx + 122, cy + 30)], "MARCO_FINO")
        self.texto(cx + 4, cy + 34, "CHHAXWA. Cinco pruebas de construcción a partir de Altiplano", 2.8)
        self.texto(cx + 4, cy + 21, titulo, 4.5)
        self.texto(cx + 4, cy + 14, subtitulo, 2.8)
        self.texto(cx + 4, cy + 8.5, f"Escala 1:{self.e} en A3. Medidas en metros.", 2.4)
        self.texto(cx + 4, cy + 3.5, "Joaquin Max Cuevas Ventura, noviembre de 2026. Dibujado con código (ezdxf), con asistencia de IA.", 1.8)
        self.texto(cx + 136, cy + 17, numero, 10.0, TA.MIDDLE_CENTER)
        self.texto(cx + 136, cy + 6, serie, 2.4, TA.MIDDLE_CENTER)
        for i, n in enumerate(notas):
            self.texto(16, 16 + (len(notas) - 1 - i) * 4.6, n, 2.3)

    def guardar(self, nombre, carpeta=AQUI):
        """El contorno grueso de lo cortado: la unión de las piezas, con las juntas cerradas."""
        c = 0.006
        union = unary_union(self.cortes).buffer(c, join_style=2).buffer(-c, join_style=2)
        for g in getattr(union, "geoms", [union]):
            if g.is_empty:
                continue
            for anillo in [g.exterior] + list(g.interiors):
                self.linea(list(anillo.coords)[:-1], "CORTE", cerrada=True)
        for lt in self.doc.linetypes:                 # sin espacios al final de las descripciones (git diff --check)
            if lt.dxf.hasattr("description"):
                lt.dxf.description = lt.dxf.description.rstrip()
        import io
        flujo = io.StringIO()
        self.doc.write(flujo)
        ruta = carpeta / f"{nombre}.dxf"
        if ruta.exists() and ruta.read_text(encoding="utf-8") == flujo.getvalue():
            return False                                # sin cambios: no se reescribe
        ruta.write_text(flujo.getvalue(), encoding="utf-8")
        return True


# ------------------------------------------------------------------------------------------------------------------
# E1. La montaña habitada: corte por la boca, 1:25
# ------------------------------------------------------------------------------------------------------------------

def detalle_E1():
    from shapely.geometry import Polygon, box
    L = Lamina(25, (250, 92))
    R0, R1, H, hz, v, collar = 4.2, 0.32, 2.8, 0.2, 0.12, 0.40      # desde el piloto paramétrico (28 de noviembre)
    Rt, norte = R1 + collar, 2.5                                    # al norte, el corte sigue más allá de la rotura

    def ri(i):
        return 1.4 if i < 5 else max(R1, 1.4 - v * (i - 4))

    def u(z):
        return R0 - (R0 - Rt) * z / H
    for i in range(14):                                   # el cono, hilada por hilada; arriba, el collar del óculo
        z0, z1 = i * hz, (i + 1) * hz
        for s in (1, -1):
            zb = z0 if s == 1 else max(z0, 1.1)           # al sur, la bóveda de la entrada hasta 1,10 m
            if zb >= z1:
                continue
            pts = [(ri(i), zb), (u(zb), zb), (u(z1), z1)] + ([(ri(i), z1)] if u(z1) - ri(i) > 1e-6 else [])
            if s == 1:
                pts = list(Polygon(pts).intersection(box(-1, -1, norte, 9)).exterior.coords)[:-1]
            L.cortado([(s * x, z) for (x, z) in pts], "PIEDRA")
    # la bóveda de cañón de adobe: cortada por su eje, se ve la clave; al fondo, la jamba y el arranque
    L.cortado(rect(-5.2, 0.9, -1.4, 1.1), "ADOBE")
    L.linea([(-5.2, 0.0), (-5.2, 1.1)], "VISTA")
    L.linea([(-5.2, 0.5), (-1.4, 0.5)], "VISTA")
    for yq in [-5.2 + 0.2 * q for q in range(1, 19)]:                   # los anillos de 20 cm
        L.linea([(yq, 0.9), (yq, 1.1)], "JUNTAS")
    for i in range(1, 14):                                             # las hiladas del fondo de la cámara
        L.linea([(-ri(i), i * hz), (ri(i), i * hz)], "VISTA")
    L.rotura((norte, -0.15), (norte, (R0 - norte) * H / (R0 - Rt) + 0.15))
    L.terreno(-5.6, norte + 0.9)
    L.rumbos("Sur", "Norte", -5.6, norte + 0.9)
    L.cota((-4.2, 0), (0, 0), (0, -0.8))
    L.cota((-5.2, 0), (-4.2, 0), (0, -0.45))
    L.cota((-4.2, 0), (-1.4, 0), (0, -0.45))
    L.cota((-1.4, 0), (1.4, 0), (0, -0.45))
    L.cota((-0.72, 2.8), (-0.32, 2.8), (0, 3.1))
    L.cota((-0.32, 2.8), (0.32, 2.8), (0, 3.1))
    L.cota((-4.2, 0), (-0.72, 2.8), (-5.2, 0), 90)
    L.cota((1.4, 0), (1.4, 1.0), (1.15, 0), 90)
    L.cota((-4.7, 0), (-4.7, 0.5), (-4.7, 0), 90)
    L.cota((-4.7, 0.5), (-4.7, 0.9), (-4.7, 0), 90)
    L.rotulo((0.85, 1.9), 300, 262, "Cámara de 2,80 m: vertical hasta 1 m; después,\nnueve hiladas de 20 cm que vuelan 12 cm cada\nuna hasta el óculo (piloto paramétrico).")
    L.rotulo((2.2, 0.5), 300, 238, "Cono de la piedra de la cosecha, unos 52 m³, con\nun talud de 39°. No se trae otra piedra (prueba 1).")
    L.rotulo((0.52, 2.72), 300, 216, "Collar de piedra de 40 cm alrededor del óculo:\ncarga la cola de la última hilada (piloto).")
    L.rotulo((-0.25, 2.78), 150, 262, "Óculo de 64 cm, abierto.", "izq")
    L.rotulo((-4.6, 1.0), 150, 236, "Bóveda de cañón de adobe, de medio punto: 80 cm\nde luz, arranca a 0,50 m y cierra a 0,90 m, con\ndovelas de canto de 20 cm en anillos de 20 cm.", "izq")
    L.rotulo((-3.0, 1.0), 150, 214, "Corre del frente, que asoma 1 m del pie, hasta\nla cámara. Se entra en cuclillas (proyecto).", "izq")
    L.marco("1", "E1. La montaña habitada", "Corte por la boca, que mira al sur", [
        "Pasaje: «quizá un día la montaña de piedras sobrepase la altura del cerro» (Botelho Gosálvez, 1982 [1945]: 9).",
        "Las medidas son decisiones del proyecto. La prueba 1 dirá cuánta piedra da una parcela y cuántas hacen falta."])
    return L.guardar("detalle_E1")


# ------------------------------------------------------------------------------------------------------------------
# E2. El corral techado: la pirca y el alero, 1:20
# ------------------------------------------------------------------------------------------------------------------

def detalle_E2():
    L = Lamina(20, (50, 64))
    R, base, alto, cara = 3.0, 0.7, 1.4, 0.2
    Rb, Ra, Hc, za = 3.4, 0.3, 3.4, 2.3
    pend = Hc / (Rb - Ra)
    nr, nz = pend / math.hypot(pend, 1), 1 / math.hypot(pend, 1)     # normal del cono, hacia afuera y arriba

    def zc(r):
        return za + (Rb - r) * pend

    def p(r, d):
        return (r + d * nr, zc(r) + d * nz)

    def banda(ra, rb, d0, d1):
        return [p(ra, d0), p(rb, d0), p(rb, d1), p(ra, d1)]
    for (a, b) in ((R - base, R - base + cara), (R - cara, R)):       # las dos caras de la pirca, en hiladas
        for i in range(7):
            L.cortado(rect(a, i * 0.2, b, (i + 1) * 0.2), "PIEDRA")
    L.cortado(rect(R - base + cara, 0, R - cara, alto - 0.04), "PIEDRA_MENUDA")
    rp = R - base / 2
    z_par = zc(rp) - 0.20 / nz                                         # bajo del par sobre el palo; encima, la correa
    r_an = 0.05
    L.cortado(rect(rp - 0.06, alto, rp + 0.06, z_par - 2 * r_an), "MADERA")
    L.cortado([(rp + r_an * math.cos(k * math.pi / 8), z_par - r_an + r_an * math.sin(k * math.pi / 8)) for k in range(16)],
              "MADERA")
    r1 = 2.0
    L.cortado(banda(r1, Rb - 0.03, -0.20, -0.11), "MADERA")           # el par
    faldon = math.hypot(Rb - Ra, Hc)                                   # las correas: anillos sobre los pares, a 70 cm
    nc = math.ceil((faldon - 0.10) / 0.70 - 1e-9)                      # o menos a lo largo del faldón (piloto)
    correas = [Rb - (0.05 + q * (faldon - 0.10) / nc) * (Rb - Ra) / faldon for q in range(nc + 1)]
    for rc in [r for r in correas if r > r1 + 0.05]:
        cx, cz = p(rc, -0.085)
        L.cortado([(cx + 0.025 * math.cos(q * math.pi / 8), cz + 0.025 * math.sin(q * math.pi / 8)) for q in range(16)],
                  "MADERA")
    L.cortado(banda(r1, Rb, -0.06, 0.0), "PIRA")                       # la p'ira
    ang = math.degrees(math.atan(pend))
    L.cortado(banda(r1, Rb + 0.08, 0.0, 0.25), "PAJA", angulo=-ang)    # el ichu
    L.rotura(p(r1 - 0.0, -0.3), p(r1, 0.4))
    L.terreno(1.0, 4.3)
    L.rumbos("Adentro", "Afuera", 1.0, 4.3)
    L.cota((R - base, 0), (R, 0), (R, -0.62))
    L.cota((R - base, 0), (R - base + cara, 0), (R, -0.38))
    L.cota((R - base + cara, 0), (R - cara, 0), (R, -0.38))
    L.cota((R - cara, 0), (R, 0), (R, -0.38))
    L.cota((R, 0), (R, alto), (R + 0.75, 0), 90)
    L.cota((R, alto), (Rb, za), (R + 0.75, 0), 90)
    L.cota((Rb, 0), (Rb, za), (R + 1.05, 0), 90)
    L.cota((rp, alto), (rp, z_par - 2 * r_an), (rp - 0.45, 0), 90)
    L.rotulo(p(3.0, 0.15), 262, 262, "Ichu en capas, de unos 25 cm.")
    L.rotulo(p(2.75, -0.03), 262, 244, "Fajas de p'ira de 0,70 m sobre las correas, como en Enquelga\n(Šolc, 2011 [1975]: 105-107). Pendiente de 48°.")
    paso = (faldon - 0.10) / nc
    L.rotulo(p(correas[1], -0.085), 262, 222, f"Correas de queñua atadas en anillo sobre los pares, cada\n{round(paso * 100)} cm a lo largo del faldón: en ellas se apoyan las fajas.")
    L.rotulo((3.2, 1.85), 262, 196, "Franja de cielo de 0,90 m entre la piedra y la paja.")
    L.rotulo((2.9, 0.9), 262, 150, "Pirca de doble cara: caras de 20 cm\ncon la piedra de la cosecha.")
    L.rotulo((2.65, 0.5), 262, 124, "Relleno de piedra menuda: la mitad del corte (prueba 2).")
    L.rotulo(p(2.35, -0.1), 135, 262, "Par de queñua, del anillo a la punta.", "izq")
    L.rotulo((rp + 0.03, z_par - r_an), 135, 240, "Anillo de palos atados: recibe los pares.", "izq")
    palo = z_par - 2 * r_an - alto
    L.rotulo((rp, 2.1), 135, 205, f"Palo de queñua de {palo:.2f} m, parado sobre la pirca.".replace(".", ",", 1), "izq")
    L.marco("2", "E2. El corral techado", "La pirca y el alero, con la p'ira bajo el ichu", [
        "Corte radial por la pirca, lejos de la entrada. Pasajes: «Las pircas derruidas; desfondados los techos de las casas» (p. 79)",
        "y las pircas «compuestas» (p. 156). Las medidas sin fuente son decisiones del proyecto."])
    return L.guardar("detalle_E2")


# ------------------------------------------------------------------------------------------------------------------
# E3. La casa redonda: corte por el paso de entrada, 1:20
# ------------------------------------------------------------------------------------------------------------------

def cupula_perfil(Ri=2.0, hh=0.12, v0=0.08, v1=0.13, r_oculo=0.3):
    """La misma cuenta de chhaxwa/blender/formas.py: el radio de adentro de cada hilada de la cúpula volada."""
    b = v0 / hh
    a2H = (v1 / hh - b) / 2
    H = (Ri - r_oculo) / (b + a2H)
    a2 = a2H / H
    n = int(round(H / hh)) + 1
    return [max(r_oculo, Ri - b * i * hh - a2 * (i * hh) ** 2) for i in range(n)]


def detalle_E3():
    from shapely.geometry import Polygon, box
    L = Lamina(40, (112, 52))                            # a 1:40: la casa pasa de 6,5 m de alto y 7,9 m de ancho
    Ri, Hb, hh, tal = 2.0, 1.2, 0.12, math.tan(math.radians(5))
    ha, mj, pr, ret, disco, cima = 0.19, 0.02, 0.14, 0.07, 0.1, 2.0   # la pirámide de E4, retirada 7 cm (proyecto)
    lados = []
    lado = 2 * (Ri + 0.40 + pr)
    while lado > cima + 1e-9:
        lados.append(lado)
        lado -= 2 * ret
    R_top = lados[0] / math.sqrt(2) - disco + 0.04       # las esquinas de la pirámide caen sobre el disco
    R = R_top + tal * Hb
    paso_y, Xe = 0.72, R + 0.6
    radios = cupula_perfil(Ri, hh, v0=0.08, v1=0.12)
    z_c = Hb + len(radios) * hh
    z0p = Hb + disco
    z_piel = z0p + len(lados) * (mj + ha)
    r_ocu = radios[-1] + 0.15
    # el oeste: la pirca de doble cara, en hiladas, con su talud por fuera y el relleno de piedra menuda
    for i in range(6):
        z0, z1 = i * 0.2, (i + 1) * 0.2
        L.cortado([(-(R - 0.2), z0), (-(R - tal * z0), z0), (-(R - tal * z1), z1), (-(R - 0.2), z1)], "PIEDRA")
        L.cortado(rect(-(Ri + 0.2), z0, -Ri, z1), "PIEDRA")
    L.cortado(rect(-(R - 0.2), 0, -(Ri + 0.2), Hb - 0.03), "PIEDRA_MENUDA")
    # el este: el paso, cortado por su eje
    for j in range(7, 10):
        L.cortado(rect(Ri - 0.05, j * 0.12, Xe, (j + 1) * 0.12), "PIEDRA")
    L.cortado(rect(R - 0.1, Hb, Xe + 0.05, Hb + 0.08), "LAJA")
    L.linea(rect(Ri - 0.05, 0, Xe, 0.84), "VISTA", True)
    for z in (0.12, 0.24, 0.36, 0.48, 0.6, 0.72):
        L.linea([(Ri - 0.05, z), (Xe, z)], "VISTA")
    # el disco de lajas sobre la pirca
    for sg in (1, -1):
        a_, b_ = sorted((sg * (Ri + 0.42), sg * (R_top + disco)))
        if sg == 1:
            L.cortado(rect(a_, Hb + 0.08, b_, Hb + disco), "LAJA")
        else:
            L.cortado(rect(a_, Hb, b_, Hb + disco), "LAJA")
    # la cúpula de champa, volada, a los dos lados; al este la corta la boca
    zb0, zb1 = z0p, z0p + 2 * (mj + ha)
    for i, r in enumerate(radios):
        for sg in (1, -1):
            z0, z1 = Hb + i * hh, Hb + (i + 1) * hh
            if sg == 1 and zb0 - 0.01 < z0 < zb1:
                continue
            L.cortado([(sg * x, z) for (x, z) in rect(r, z0, r + 0.4, z1)], "CHAMPA")
        if i:
            L.linea([(-r, Hb + i * hh), (r, Hb + i * hh)], "VISTA")
    # la pirámide de adobitos de pie, cortada por las caras del este y del oeste, y el relleno de tierra adentro
    for sg in (1, -1):
        hueco = [(0, Hb)] + [pt for i, r in enumerate(radios) for pt in ((r + 0.4, Hb + i * hh), (r + 0.4, Hb + (i + 1) * hh))]
        hueco += [(r_ocu, z_c), (r_ocu, z_piel + 1), (0, z_piel + 1)]
        afuera = [(0, z0p)]
        for q, ld in enumerate(lados):
            zq = z0p + q * (mj + ha)
            afuera += [(ld / 2 - pr, zq), (ld / 2 - pr, zq + mj + ha)]
        afuera += [(0, z_piel)]
        tierra = Polygon(afuera).buffer(0).difference(Polygon(hueco).buffer(0))
        if sg == 1:
            tierra = tierra.difference(box(0, zb0, 9, zb1))
        for g in getattr(tierra, "geoms", [tierra]):
            if g.area > 1e-4:
                L.cortado([(sg * x, z) for (x, z) in list(g.exterior.coords)[:-1]], "TIERRA")
        for q, ld in enumerate(lados):
            zq = z0p + q * (mj + ha)
            if sg == 1 and q < 2:
                continue                                 # la boca
            mat = "LAJA" if (sg == 1 and q == 2) else "ADOBE"
            L.cortado([(sg * x, z) for (x, z) in rect(ld / 2 - pr, zq, ld / 2, zq + mj + ha)], mat)
    L.cortado(rect(r_ocu, z_piel, lados[-1] / 2, z_piel + 0.06), "TIERRA")
    L.cortado(rect(-lados[-1] / 2, z_piel, -r_ocu, z_piel + 0.06), "TIERRA")
    z_t = z_piel + 0.06
    for sg in (1, -1):                                   # el sombrero de ichu
        L.cortado([(sg * x, z) for (x, z) in [(0.5, z_t + 0.3), (0.62, z_t + 0.3), (0.04, z_t + 0.7), (0.02, z_t + 0.7)]],
                  "PAJA", angulo=-math.degrees(math.atan(0.4 / 0.58)) * sg)
    L.linea([(-0.62, z_t + 0.3), (0.62, z_t + 0.3)], "VISTA")
    L.linea(rect(-0.3, 0, 0.3, 0.16), "VISTA", True)                   # el fogón
    L.circulo((Ri * math.cos(math.radians(45)), 0.65), 0.075, "VISTA")  # el t'uju, en el muro del noreste
    L.terreno(-R - 0.3, Xe + 0.3)
    L.rumbos("Oeste", "Este", -R - 0.3, Xe + 0.3)
    L.cota((-R, 0), (-Ri, 0), (0, -0.5))
    L.cota((-Ri, 0), (Ri, 0), (0, -0.5))
    L.cota((Ri, 0), (R, 0), (0, -0.5))
    L.cota((R, Hb + 0.08), (Xe, Hb + 0.08), (0, Hb + 0.4))
    L.cota((-lados[0] / 2, z0p), (lados[0] / 2, z0p), (0, z0p - 0.25))
    L.cota((-lados[-1] / 2, z_t), (lados[-1] / 2, z_t), (0, z_t + 0.9))
    L.nivel(-R - 0.1, Hb + disco, "+" + f"{Hb + disco:.2f}".replace(".", ","))
    L.nivel(-lados[-1] / 2 - 0.2, z_t, "+" + f"{z_t:.2f}".replace(".", ","))
    L.cota((lados[0] / 2 + 0.1, zb0), (lados[0] / 2 + 0.1, zb1), (lados[0] / 2 + 0.45, 0), 90)
    L.rotulo((0.35, z_t + 0.5), 300, 272, "Sombrero de ichu sobre tres palos atados a piedras\nhincadas, la chhaxwa (Bertonio, 2011 [1612]: 330).\nÓculo de 60 cm.")
    L.rotulo((lados[6] / 2 - 0.07, z0p + 6.5 * (mj + ha)), 300, 250,
             f"Pirámide de adobitos de pie de E4, de 19 × 14 × 6 cm,\nen aparejo de librero: {len(lados)} hiladas de 21 cm que\nse retiran 7 cm, la mitad del fondo del adobito\n(la regla R de E4), hasta un remate de {lados[-1]:.2f} m.".replace(".", ",", 1).replace("2.", "2,"))
    L.rotulo((1.2, 3.4), 300, 222, "Relleno de tierra: carga las colas de la champa\ny llena la pirámide.")
    L.rotulo((1.25, 2.4), 300, 204, f"Cúpula de champa: {len(radios)} hiladas de 12 cm que vuelan\nde 8 a 12 cm (piloto paramétrico).")
    L.rotulo((lados[0] / 2 - 0.07, zb0 + 0.25), 300, 184, "Boca de 48 cm al este, bajo un dintel de laja,\ncomo la de E4; da al cuarto sobre la cúpula.")
    L.rotulo((R_top - 0.3, Hb + 0.05), 300, 166, "Disco de lajas de 10 cm sobre la pirca: las esquinas\nde la pirámide caen sobre él.")
    L.rotulo((Xe - 0.2, 0.5), 300, 146, "Paso al este: jambas de 60 cm y tres hiladas que vuelan\n10 cm hasta cerrarse a 96 cm (prueba 3). Se entra de rodillas.")
    L.rotulo((-(R - 0.6), 0.7), 300, 128, f"Pirca de doble cara de {R - Ri:.2f} m de ancho al pie, con relleno\nde piedra menuda (prueba 2): tan ancha como pide la pirámide.".replace(".", ",", 1))
    L.rotulo((Ri * 0.707 - 0.05, 0.62), 300, 112, "T'uju de 15 cm, al noreste (Yampara Blanco, 2019: 13).")
    L.marco("3", "E3. La casa redonda", "Corte por el paso de entrada, de oeste a este", [
        "Pasajes: «Desde el portal de su chujlla el Paulo Huanca [...] miró irse a los desterrados» (p. 34) y el «dintel de Jatun-Kolla» (p. 155).",
        "La casa redonda es el muruqu uta de Yampara Blanco (2019: 13). Desde el 29 de noviembre la cubre la pirámide de E4. Las medidas",
        "sin fuente son decisiones del proyecto."])
    return L.guardar("detalle_E3")


# ------------------------------------------------------------------------------------------------------------------
# E4. La chullpa: la base, la cámara y la boca; el aparejo de librero y la cornisa, 1:25
# ------------------------------------------------------------------------------------------------------------------

def detalle_E4():
    L = Lamina(25, (150, 44))                            # 2B sobre la chullpa llega a 5,6 m
    c, Pp = 1.05, 1.2
    for sx in (-1, 1):                                  # las pilas, al fondo del paso de este a oeste
        for i in range(6):
            v = 0.1 * max(0, i - 3)
            xs = sorted((sx * (c - Pp / 2 - v), sx * (c + Pp / 2)))
            L.linea(rect(xs[0], i * 0.2, xs[1], (i + 1) * 0.2), "VISTA", True)
    S = 2 * c + Pp
    L.cortado(rect(-S / 2, 1.2, S / 2, 1.3), "LAJA")
    # las columnas de 2B, al fondo: capas de 22 cm de tierra apisonada y de piedra
    Pc, alto, capa, z0 = 0.8, 2.4, 0.22, 1.3
    cc = S / 2 - Pc / 2
    for sx in (-1, 1):
        z, q = z0, 0
        while z < z0 + alto - 0.01:
            z1 = min(z + capa, z0 + alto)
            L.alzado(rect(sx * cc - Pc / 2, z, sx * cc + Pc / 2, z1), "TIERRA" if q % 2 == 0 else "PIEDRA")
            z, q = z1, q + 1
    # el techo de 2B, cortado por el medio: pares, fajas de p'ira e ichu, a 45°, que vuela 50 cm
    zt, base, cima = z0 + alto, S / 2 + 0.5, 0.25
    for sg in (1, -1):
        def m(pts):
            return [(sg * x, z) for (x, z) in pts]
        L.cortado(m([(base, zt - 0.06), (cima, zt + base - cima - 0.06), (cima, zt + base - cima), (base, zt)]), "MADERA")
        L.cortado(m([(base + 0.02, zt + 0.02), (cima, zt + base - cima + 0.02), (cima, zt + base - cima + 0.08),
                     (base + 0.02, zt + 0.08)]), "PIRA")
        L.cortado(m([(base + 0.08, zt + 0.02), (cima, zt + base - cima + 0.08), (cima, zt + base - cima + 0.3),
                     (base + 0.08, zt + 0.24)]), "PAJA", angulo=-45 * sg)
    L.terreno(-base - 0.4, base + 0.4)
    L.rumbos("Oeste", "Este", -base - 0.4, base + 0.4)
    L.cota((-1.65, 0), (-0.45, 0), (0, -0.38))
    L.cota((-0.45, 0), (0.45, 0), (0, -0.38))
    L.cota((0.45, 0), (1.65, 0), (0, -0.38))
    L.cota((-1.65, 0), (-1.65, 1.2), (-2.1, 0), 90)
    L.cota((-1.65, 1.3), (-1.65, zt), (-2.1, 0), 90)
    L.cota((-base, zt), (base, zt), (0, zt - 0.35))
    L.cota((-0.85, z0), (0.85, z0), (0, z0 + 0.25))
    L.nivel(0.3, zt + base - cima + 0.3, "+" + f"{zt + base - cima + 0.3:.2f}".replace(".", ","))
    L.rotulo((1.2, zt + 1.0), 290, 262, "Pirámide de ichu a 45° sobre pares de queñua y\nfajas de p'ira, como el techo de E2 (prueba 4).\nVuela 50 cm; arriba queda un respiradero de 50 cm.")
    L.rotulo((cc + 0.3, z0 + 1.5), 290, 226, "Columnas de 0,80 m, de mitad y mitad: capas de\n22 cm de tierra apisonada y de piedra (forma 2B).")
    L.rotulo((cc - 0.6, z0 + 0.6), 290, 196, "Entre las columnas, el cuarto abierto bajo\nel techo, sobre la cama de lajas (proyecto).")
    L.rotulo((1.5, 1.25), 290, 170, "Cama de lajas de 10 cm que cruza los pasos.")
    L.rotulo((1.4, 0.9), 290, 150, "Pilas de pirca de 1,2 m, al fondo; las dos últimas\nhiladas vuelan 10 cm cada una hacia el paso.")
    L.rotulo((0.2, 0.4), 290, 124, "Paso de 0,90 m al pie y 0,50 m arriba:\nse pasa agachado.")
    L.marco("4", "E4. La chullpa", "Corte por el medio: pilas, columnas y techo de 2B", [
        "Pasajes: «amontonó piedras sobre el cadáver» (p. 35) y «un informe montón de rocas, lodo y maderos astillados» (p. 154).",
        "Desde el 29 de noviembre la pirámide de adobitos pasó a E3 y sobre las pilas va la forma 2B. Las medidas sin fuente son del proyecto."])
    return L.guardar("detalle_E4")


# ------------------------------------------------------------------------------------------------------------------
# E5. La casa de la bóveda: corte de través por el fogón, 1:20
# ------------------------------------------------------------------------------------------------------------------

def detalle_E5():
    L = Lamina(20, (176, 92))
    Wi, E0, Hw, zr, cara = 3.30, 0.9, 2.0, 0.35, 0.32
    Wo = Wi + 2 * E0
    tal = math.tan(math.radians(10))
    hh, b = 0.11, 0.11 / 0.11
    a2H = (0.13 / 0.11 - b) / 2
    H = (Wi / 2 - 0.15) / (b + a2H)
    a2 = a2H / H
    n = int(round(H / hh)) + 1
    zf = 1.7

    def r(i):
        h = i * hh
        return max(0.15, Wi / 2 - b * h - a2 * h * h)
    for sg in (-1, 1):
        def m(pts):
            return [(sg * x, z) for (x, z) in pts]
        for i in range(10):                                            # la cara de afuera, en talud, por hiladas
            z0, z1 = i * 0.2, (i + 1) * 0.2
            L.cortado(m([(Wo / 2 - cara - tal * z0, z0), (Wo / 2 - tal * z0, z0), (Wo / 2 - tal * z1, z1),
                         (Wo / 2 - cara - tal * z1, z1)]), "PIEDRA")
        L.cortado(m(rect(Wi / 2, 0, Wi / 2 + cara, 0.2)), "PIEDRA")    # la cara de adentro, hasta el arranque
        L.cortado(m(rect(Wi / 2, 0.2, Wi / 2 + cara, zr)), "PIEDRA")
        imax = int((zf - zr) / hh)
        cola = []
        for i in range(imax, -1, -1):
            cola += [(r(i) + 0.4, min(zr + (i + 1) * hh, zf)), (r(i) + 0.4, zr + i * hh)]
        L.cortado(m([(Wi / 2 + cara, 0), (Wo / 2 - cara, 0), (Wo / 2 - cara - tal * zf, zf)] + cola + [(Wi / 2 + cara, zr)]),
                  "TIERRA")
        for i in range(n):
            z0 = zr + i * hh
            L.cortado(m(rect(r(i), z0, r(i) + 0.4, z0 + hh)), "ADOBE")
            if i:
                L.linea([(-r(i), z0), (r(i), z0)], "VISTA")
    zc = zr + n * hh
    L.linea(rect(-0.37, zc, 0.37, zc + 0.08), "VISTA", True)          # las lajas de la clave, más allá del fogón
    L.cortado(rect(-Wi / 2, 0, -Wi / 2 + 0.7, zr), "ADOBE")            # el camastro
    for dy in (-0.16, 0.16):
        L.cortado(rect(dy - 0.085, 0, dy + 0.085, 0.16), "PIEDRA")
    L.terreno(-3.25, 3.25)
    L.rumbos("Sur", "Norte", -3.25, 3.25)
    L.cota((-Wo / 2, 0), (Wo / 2, 0), (0, -0.72))
    L.cota((-Wo / 2, 0), (-Wi / 2, 0), (0, -0.42))
    L.cota((-Wi / 2, 0), (Wi / 2, 0), (0, -0.42))
    L.cota((Wi / 2, 0), (Wo / 2, 0), (0, -0.42))
    L.cota((Wo / 2, 0), (Wo / 2 - tal * zr, zr), (2.95, 0), 90)
    L.cota((Wo / 2, 0), (Wo / 2 - tal * zf, zf), (3.2, 0), 90)
    L.cota((Wo / 2, 0), (Wo / 2 - tal * Hw, Hw), (3.45, 0), 90)
    L.cota((-0.37, 0), (-0.37, zc), (-0.62, 0), 90)
    L.cota((-r(n - 1), zc - 0.06), (r(n - 1), zc - 0.06), (0, zc - 0.06))
    L.rotulo((-2.25, 1.2), 158, 218, "Pirca de doble cara, en talud de 10° por fuera,\ncon la piedra de la cosecha. Sube hasta 2 m.", "izq")
    L.rotulo((-1.75, 1.3), 168, 240, "Relleno de tierra y piedra menuda hasta 1,70 m:\ncarga las colas de las hiladas.", "izq")
    L.rotulo((0.1, zc - 0.02), 190, 262, "La clave abierta: falta una laja sobre el fogón\ny por ahí sale el humo. Las demás, a 1,86 m.")
    L.rotulo((1.2, 0.9), 262, 232, "Bóveda de adobe de 40 × 20 × 10 cm a tizón:\nhiladas de 11 cm que vuelan de 11 a 13 cm.\nArranca a 35 cm y se cierra a 1,78 m.")
    L.rotulo((-1.45, 0.3), 178, 262, "Camastro de adobe, «apenas la altura de un adobe»\n(pp. 30-31). La bóveda arranca a su altura.", "izq")
    L.rotulo((0.16, 0.12), 262, 205, "Fogón al centro, bajo la laja que falta.")
    L.marco("5", "E5. La casa de la bóveda", "Corte de través por el fogón", [
        "Pasajes: «Rectangulares y chatas, apenas se alzan dos metros del suelo» (p. 30), y las herramientas colgadas de las vigas (p. 31).",
        "Cuarto de 5,75 × 3,30 m, la mediana de Šolc (2011 [1975]: 93-94). Hay que probar que el adobe vuele 13 cm, un tercio de su largo."])
    return L.guardar("detalle_E5")


# ------------------------------------------------------------------------------------------------------------------
# E6. La pirwa: la V volada con la trampa, y la chhaxwa, 1:20
# ------------------------------------------------------------------------------------------------------------------

def detalle_E6():
    L = Lamina(20, (112, 86))
    X, Y, Hp, g, BH, BA = 1.5, 0.8, 0.9, 0.5, 0.12, 0.25
    Hl, Hh = 3.6, 4.6
    z0 = Hp + 0.05
    for i in range(5):                                                 # el apoyo oeste: pirca
        L.cortado(rect(-X - 0.1, i * 0.18, -g, (i + 1) * 0.18), "PIEDRA")
    L.cortado([(0.0, 0), (2.0, 0), (1.55, Hp), (0.45, Hp)], "PIEDRA")  # el apoyo este: montón
    for (a, b_) in ((-X - 0.1, -g), (g, X + 0.1)):
        L.cortado(rect(a, Hp, b_, z0), "LAJA")
    zt = 2.95
    i = 0
    while z0 + i * BH < zt - 1e-6:                                     # el cuerpo de champa
        z = z0 + i * BH
        z1 = min(z + BH, zt)
        w = g - 0.06 * (i + 1)
        if w > 0.03:                                                   # la V: las cabeceras de cada pata, cortadas
            for (a, b_) in ((-X, -w), (w, X)):
                L.cortado(rect(a, z, a + BA, z1), "CHAMPA")
                L.cortado(rect(b_ - BA, z, b_, z1), "CHAMPA")
                L.linea(rect(a, z, b_, z1), "VISTA", True)              # el muro largo, al fondo
        else:
            L.cortado(rect(-X, z, -X + BA, z1), "CHAMPA")
            L.cortado(rect(X - BA, z, X, z1), "CHAMPA")
            L.linea(rect(-X, z, X, z1), "VISTA", True)
        i += 1
    zc = z0 + 7 * BH
    xs = [x for x in [-X + BA + 0.07 + 0.14 * q for q in range(20)] if x < X - BA - 0.06 and abs(x) > 0.24]
    for x in xs:                                                       # el piso: palos de queñua de muro a muro
        L.cortado([(x + 0.06 * math.cos(k * math.pi / 8), zc + 0.06 + 0.06 * math.sin(k * math.pi / 8)) for k in range(16)],
                  "MADERA")
    L.cortado(rect(-0.2, zc - 0.035, 0.2, zc - 0.005), "MADERA")       # la trampa
    L.cortado(rect(-X + BA, zc + 0.12, X - BA, zt), "GRANO", juntas=False)
    L.rotura((-X - 0.15, zt + 0.02), (X + 0.15, zt + 0.02))
    L.terreno(-2.0, 2.3)
    L.rumbos("Oeste", "Este", -2.0, 2.3)
    L.cota((-X - 0.1, 0), (-g, 0), (0, -0.38))
    L.cota((-g, 0), (0.0, 0), (0, -0.38))
    L.cota((0.0, 0), (2.0, 0), (0, -0.38))
    L.cota((-g, z0), (g, z0), (0, z0 - 0.16))
    L.cota((-X - 0.1, 0), (-X - 0.1, Hp), (-1.9, 0), 90)
    L.cota((-0.44, z0 + 0.12), (-0.38, z0 + 0.12), (0, z0 + 0.06), texto="0,06")
    L.cota((X - BA, zt - 0.3), (X, zt - 0.3), (0, zt - 0.3))
    L.nivel(X + 0.02, zc - 0.035, "+1,79, la clave")
    L.texto(112 - 1.05 / 0.02, 56, "Apoyo de pirca", 2.4, TA.MIDDLE_CENTER)
    L.texto(112 + 1.0 / 0.02, 56, "Apoyo de piedra amontonada", 2.4, TA.MIDDLE_CENTER)
    L.rotulo((0.6, 2.5), 240, 198, "Lo guardado: granos, quinua, papas deshidratadas\n(Yampara Blanco, 2019: 14).")
    L.rotulo((xs[-1] + 0.03, zc + 0.08), 240, 184, "Piso de palos de queñua de muro a muro (proyecto).")
    L.rotulo((0.1, zc - 0.02), 240, 160, "Trampa de queñua en la clave de la V: por aquí\nse saca lo guardado (proyecto).")
    L.rotulo((0.62, z0 + 0.55), 240, 132, "Champa de 40 × 25 × 12 cm. En la V cada hilada\nvuela 6 cm hasta tocarse, «forming a rude kind\nof arch» (Squier, 1877: 313).")
    L.rotulo((0.9, z0 + 0.3), 240, 108, "Muro largo, al fondo: la V vista de frente.")
    # la chhaxwa: corte de través por un palo del techo, con su propio origen en el papel
    tope = Hl + (-0.25 + X) / (2 * X) * (Hh - Hl)
    zp = tope + 0.06
    ox, oz = L.h(300, 248)

    def q(pts):
        return [(ox + y, oz + z - tope) for (y, z) in pts]
    L.titulo(262, 274, "La chhaxwa, en corte de través por un palo del techo")
    zb = tope - 5 * BH
    for sg in (-1, 1):
        for k in range(5):
            L.cortado(q(tramo(sg * (Y - BA), sg * Y, zb + k * BH, zb + (k + 1) * BH)), "CHAMPA")
        L.cortado(q(tramo(sg * (Y - 0.18), sg * (Y + 0.24), zp - 0.44, zp - 0.37)), "PIEDRA")
        L.linea(q([(sg * (Y + 0.22), zp - 0.37), (sg * (Y + 0.25), zp - 0.06)]), "JUNTAS")
        L.linea(q([(sg * (Y + 0.2), zp - 0.37), (sg * (Y + 0.23), zp - 0.06)]), "JUNTAS")
    L.cortado(q(rect(-Y - 0.28, zp - 0.06, Y + 0.28, zp + 0.06)), "MADERA")
    L.cortado(q(rect(-1.06, zp + 0.06, 1.06, zp + 0.11)), "PIRA")
    L.cortado(q(rect(-Y + BA, zb, Y - BA, Hl - 0.1)), "GRANO", juntas=False)
    L.rotura(q([(-Y - 0.1, zb - 0.02)])[0], q([(Y + 0.1, zb - 0.02)])[0])
    L.cota(q([(-Y, zb)])[0], q([(Y, zb)])[0], q([(0, zb - 0.22)])[0])
    L.rotulo(q([(Y + 0.15, zp - 0.4)])[0], 362, 222, "Piedra «hincada en la pared\npara atar en ella los palos\ndel techo»: la chhaxwa\n(Bertonio, 2011 [1612]: 330).")
    L.rotulo(q([(Y + 0.235, zp - 0.2)])[0], 362, 254, "Soga de paja.")
    L.rotulo(q([(-0.55, zp)])[0], 244, 266, "Palo de queñua y fajas de p'ira encima\n(Šolc, 2011 [1975]: 105).", "izq")
    L.marco("6", "E6. La pirwa", "La V volada con la trampa; la chhaxwa", [
        "Corte por el eje largo. Pasajes: «Todo era pronóstico de abundancia, de trojes altos y almiares llenos» y «desde la atalaya de la",
        "esperanza» (p. 157). Las pirwas son «silos aéreos» con una boca arriba y otra abajo (Yampara Blanco, 2019: 14). Alto: 3,6 a 4,6 m."])
    return L.guardar("detalle_E6")


DETALLES = {"E1": detalle_E1, "E2": detalle_E2, "E3": detalle_E3, "E4": detalle_E4, "E5": detalle_E5, "E6": detalle_E6}


def dibujar(nombre, ax, carpeta=AQUI):
    from ezdxf.addons.drawing import Frontend, RenderContext
    from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration, LineweightPolicy
    from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
    doc = ezdxf.readfile(carpeta / f"{nombre}.dxf")
    # el motor de matplotlib toma los grosores en mm como si fueran puntos: 1 mm = 1 / 0,3527 pt
    config = Configuration(background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.COLOR,
                           lineweight_policy=LineweightPolicy.ABSOLUTE, lineweight_scaling=1 / 0.3527,
                           min_lineweight=0.05 / 0.3527)
    Frontend(RenderContext(doc), MatplotlibBackend(ax), config=config).draw_layout(doc.modelspace(), finalize=True)
    marco = [e for e in doc.modelspace().query("LWPOLYLINE[layer=='MARCO_FINO']")][0]
    xs = [p[0] for p in marco.get_points()]
    ys = [p[1] for p in marco.get_points()]
    ax.set_xlim(min(xs), max(xs))
    ax.set_ylim(min(ys), max(ys))
    ax.set_aspect("equal")
    ax.axis("off")


def vistas(claves, pdf=True):
    """Una imagen en grises de cada lámina de la lista y, si se pide, el PDF en A3 con las seis."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_pdf import PdfPages
    from PIL import Image
    A3 = (420 / 25.4, 297 / 25.4)
    for c in claves:
        fig = plt.figure(figsize=A3)
        dibujar(f"detalle_{c}", fig.add_axes([0, 0, 1, 1]))
        fig.set_size_inches(*A3)
        ruta = AQUI / f"detalle_{c}.png"
        fig.savefig(ruta, dpi=200, facecolor="white")
        plt.close(fig)
        Image.open(ruta).convert("L").quantize(32).save(ruta, optimize=True)
    if pdf:
        with PdfPages(AQUI / "laminas_de_detalle.pdf", metadata={"Title": "Chhaxwa. Láminas de detalle",
                                                                  "Author": "Joaquin Max Cuevas Ventura",
                                                                  "CreationDate": None}) as pdf:
            for c in DETALLES:
                fig = plt.figure(figsize=A3)
                dibujar(f"detalle_{c}", fig.add_axes([0, 0, 1, 1]))
                fig.set_size_inches(*A3)
                pdf.savefig(fig, facecolor="white")
                plt.close(fig)


if __name__ == "__main__":
    import os
    if os.environ.get("PYTHONHASHSEED") != "0":     # el orden de algunas tablas del DXF depende del azar de los hash
        os.execve(sys.executable, [sys.executable] + sys.argv, {**os.environ, "PYTHONHASHSEED": "0"})
    # Solo se rehacen la vista y el PDF de lo que cambió; con --todo, todo.
    claves = [a for a in sys.argv[1:] if a in DETALLES] or list(DETALLES)
    todo = "--todo" in sys.argv
    cambiadas = []
    for c in claves:
        if DETALLES[c]() or todo or not (AQUI / f"detalle_{c}.png").exists():
            cambiadas.append(c)
        print(f"detalle {c}: {'rehecho' if c in cambiadas else 'sin cambios'}")
    vistas(cambiadas, pdf=bool(cambiadas) or not (AQUI / "laminas_de_detalle.pdf").exists())
