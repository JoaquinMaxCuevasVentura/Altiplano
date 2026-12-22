#!/usr/bin/env python3
"""Arma el espécimen de Contenida con Typst: contenida_especimen.pdf y sus vistas.

Uso (desde la raíz del repositorio):
    pip install typst fonttools brotli pillow numpy pymupdf opencv-python-headless scikit-image scipy shapely
    python3 tipografia/especimen/armar.py

Prepara en tipografia/especimen/.cache/, que no entra en el repositorio:
  fuentes/   Newsreader y Courier Prime en TTF (Typst no lee WOFF2), de ../laminas/fuentes/;
  img/       las letras halladas del pie, recortadas de los testigos (simulacion/testigos/),
             los 55 cuerpos de la gramática en vectores (la propuesta de la máquina),
             y los estados de la «a» y de la «z», recortados de sus cadenas (simulacion/salida/);
  datos.json la caja con sus testigos, los estados, la póliza y los versos que se componen.

Compila especimen.typ con la raíz en tipografia/ (lee también esquemas/ y simulacion/) y deja
contenida_especimen.pdf y una vista de cada página en paginas/. Si está el programa typst, puede
usarse en su lugar: typst compile --root tipografia --font-path tipografia/especimen/.cache/fuentes
tipografia/especimen/especimen.typ, después de correr este script una vez (escribe la caché).

El espécimen no compone texto con la letra: la letra todavía no existe, la hacen las manos.
Lo que hizo la máquina va rotulado como propuesta de la máquina.
"""

import datetime
import json
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

AQUI = Path(__file__).resolve().parent
TIPO = AQUI.parent
CACHE = AQUI / ".cache"
FUENTES = TIPO / "laminas" / "fuentes"
SALIDA = TIPO / "simulacion" / "salida"
TESTIGOS = TIPO / "simulacion" / "testigos"
PDF = AQUI / "contenida_especimen.pdf"
TINTA = (29, 28, 26)
FECHA = datetime.datetime(2026, 12, 22, 12, 0, tzinfo=datetime.timezone.utc)   # la del espécimen: rehacerlo no lo cambia

sys.path.insert(0, str(TIPO / "digital"))
import poliza as pz  # noqa: E402

ESTADOS = ["el pie", "la gramática", "calco", "placa, reverso", "placa", "cinta", "frotado", "agua quieta",
           "agua tocada", "voz"]
# los versos que se componen en la caja: los que piden una reconstruida, y el que cierra la obra
VERSOS = ["Quedó el contenedor", "Tocas el agua y la diosa se deforma.", "A la boca la taparon, a las manos no,",
          "Termina y empieza,"]
ESPACIO = "Termina y empieza,"          # el verso que se compone de dos maneras: una placa por celda, y montadas
NO_SE_MONTA = set("mw—0123456789")      # ocupan más de tres cuartos de la celda: la placa de al lado les taparía un trazo


def fuentes():
    """Las fuentes del proyecto, de WOFF2 a TTF: Typst no lee WOFF2."""
    from fontTools.ttLib import TTFont
    destino = CACHE / "fuentes"
    destino.mkdir(parents=True, exist_ok=True)
    for f in sorted(FUENTES.glob("*.woff2")):
        if "belle" in f.name:                 # la letra que imita una mano no se usa: lo de mano se hace a mano
            continue
        ttf = destino / (f.stem + ".ttf")
        if not ttf.exists():
            t = TTFont(f)
            t.flavor = None
            t.save(ttf)
    return destino


def tinta(g):
    """Un testigo en gris, como tinta sobre transparente: el papel es el de la página."""
    k = 1 - np.asarray(g, np.float32) / 255
    a = np.clip((k - 0.16) / 0.56, 0, 1)
    rgba = np.zeros(k.shape + (4,), np.uint8)
    rgba[..., :3] = TINTA
    rgba[..., 3] = (a * 255).astype(np.uint8)
    return Image.fromarray(rgba, "RGBA")


def testigos(caja):
    """De cada signo hallado, su primera aparición en el pie, recortada con el mismo aire arriba y abajo."""
    letras = json.loads((TESTIGOS / "pie.json").read_text(encoding="utf8"))["letras"]
    destino = CACHE / "img"
    destino.mkdir(parents=True, exist_ok=True)
    for c in caja:
        if c["estado"] != "hallada":
            continue
        L = next(l for l in letras if l["signo"] == c["signo"])
        g = Image.open(TESTIGOS / L["archivo"]).convert("L")
        xh, b = L["xh"], L["base"]
        m = 0.18 * xh
        caja_ = (max(0, int(L["x0"] - m)), int(b - 2.1 * xh), min(g.width, int(L["x1"] + m)), int(b + 0.9 * xh))
        recorte = g.crop(caja_)
        ruta = destino / f"testigo_{c['celda']:02d}.png"
        tinta(recorte).save(ruta)
        c["testigo"] = f"/especimen/.cache/img/{ruta.name}"
        c["palabra"] = L["palabra"]
        c["ancho"] = round(recorte.width / recorte.height, 3)


def cuerpos(caja, celda_px):
    """Los 55 cuerpos base de la gramática, en vectores: un SVG por signo, con la celda por lienzo.
    Son la propuesta de la máquina: en tinta lo hallado, en violeta lo reconstruido."""
    sys.path.insert(0, str(TIPO / "simulacion"))
    import contextlib, io
    with contextlib.redirect_stdout(io.StringIO()):
        from desenterrar import desenterrar
        todo = desenterrar()["gramatica"]
    x0, y0, x1, y1 = celda_px
    destino = CACHE / "img"
    for c in caja:
        if c["signo"] not in todo:
            continue
        geo = todo[c["signo"]]["geo"].simplify(0.12)
        d = ""
        for pol in (geo.geoms if hasattr(geo, "geoms") else [geo]):
            for anillo in [pol.exterior, *pol.interiors]:
                pts = list(anillo.coords)[:-1]
                d += "M" + "L".join(f"{x - x0:.1f},{y - y0:.1f}" for x, y in pts) + "Z"
        color = "#1d1c1a" if c["estado"] == "hallada" else "#4a2470"
        ruta = destino / f"cuerpo_{c['celda']:02d}.svg"
        ruta.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {x1 - x0:.1f} {y1 - y0:.1f}">'
                        f'<path d="{d}" fill="{color}" fill-rule="evenodd"/></svg>\n', encoding="utf8")
        c["cuerpo"] = f"/especimen/.cache/img/{ruta.name}"
        bx0, _, bx1, _ = todo[c["signo"]]["geo"].bounds
        c["tinta"] = [(bx0 - x0) / (x1 - x0), (bx1 - x0) / (x1 - x0)]      # dónde empieza y termina, en anchos de celda


def paneles(ruta, prefijo):
    """Los diez estados de una cadena (simulacion/salida/12_cadena_*.jpg), cada uno en su archivo."""
    im = Image.open(ruta).convert("RGB")
    a = np.asarray(im, np.float32)
    papel = a[5, 5]
    banda = np.abs(a[90:300] - papel).sum(axis=2).mean(axis=0) > 6       # las columnas con imagen
    tramos, i = [], 0
    while i < len(banda):
        if banda[i]:
            j = i
            while j + 1 < len(banda) and banda[j + 1]:
                j += 1
            if j - i > 60:
                tramos.append((i, j + 1))
            i = j + 1
        else:
            i += 1
    if len(tramos) != len(ESTADOS):
        sys.exit(f"{ruta.name}: se esperaban {len(ESTADOS)} estados y se encontraron {len(tramos)}")
    rutas = []
    for k, (x0, x1) in enumerate(tramos):
        col = np.abs(a[:, x0:x1] - papel).sum(axis=2).mean(axis=1) > 6
        filas = np.nonzero(col[40:330])[0] + 40
        y0, y1 = int(filas.min()), int(filas.max()) + 1
        destino = CACHE / "img" / f"{prefijo}_{k:02d}.jpg"
        im.crop((x0, y0, x1, y1)).save(destino, quality=92)
        rutas.append(f"/especimen/.cache/img/{destino.name}")
    return rutas


def frotadas_de_la_a():
    """Los cinco recuadros de la «a» frotada, sin el título ni los rótulos de la imagen: esos los pone Typst."""
    ruta = SALIDA / "08b_frotadas_de_la_a.jpg"
    im = Image.open(ruta).convert("RGB")
    a = np.asarray(im, np.float32)
    con = (np.abs(a - a[5, 5]).sum(axis=2) > 14)
    col = np.flatnonzero(np.diff(np.r_[False, con[100:330].mean(axis=0) > 0.3, False].astype(int)))
    tramos = [(int(i), int(j)) for i, j in zip(col[::2], col[1::2]) if j - i > 60]
    fil = np.flatnonzero(con[50:].mean(axis=1) > 0.6) + 50
    if len(tramos) != 5:
        sys.exit(f"{ruta.name}: se esperaban 5 frotadas y se encontraron {len(tramos)}")
    rutas = []
    for k, (x0, x1) in enumerate(tramos):
        destino = CACHE / "img" / f"frotada_{k}.png"
        im.crop((x0, int(fil.min()), x1, int(fil.max()) + 1)).save(destino)
        rutas.append(f"/especimen/.cache/img/{destino.name}")
    return rutas


def espaciar(verso, caja):
    """El mismo verso de dos maneras: una placa por celda, y cada placa montada un cuarto de celda sobre la anterior.
    Da la posición de cada placa y el blanco medio entre dos letras, en mm."""
    tinta_ = {c["signo"]: c.get("tinta") for c in caja}
    celda = json.loads((SALIDA / "gramatica" / "gramatica.json").read_text(encoding="utf8"))["esqueleto"]
    ancho = (celda["desague"] - celda["afuera"]) * 1.1 * json.loads(
        (TIPO / "esquemas" / "celda_medida.json").read_text(encoding="utf8"))["celda"] / 4
    v, maneras = verso.lower(), []
    for montar in (0.0, 0.25):
        x, placas, blancos = 0.0, [], []
        for i, ch in enumerate(v):
            if i:
                junto = ch != " " and v[i - 1] != " "
                x += 1 - (montar if junto and v[i - 1] not in NO_SE_MONTA else 0)
                if junto:
                    blancos.append((x + tinta_[ch][0] - placas[-1]["x"] - tinta_[v[i - 1]][1]) * ancho)
            if ch != " ":
                placas.append(dict(s=ch, x=x, tinta=tinta_[ch]))
        maneras.append(dict(placas=placas, largo=x + 1, blanco=float(np.mean(blancos))))
    return dict(verso=verso, maneras=maneras, celda_mm=ancho)


def componer(verso, placas):
    """Un verso en la caja: cada signo es una placa; a cada uno le toca la primera que no esté ya en el verso.
    Las mayúsculas se escriben en caja baja; entre palabras, una celda vacía."""
    usadas, celdas = Counter(), []
    for ch in verso.lower():
        if ch == " ":
            celdas.append(dict(s=" "))
            continue
        usadas[ch] += 1
        n = placas.get(ch, 0)
        celdas.append(dict(s=ch, placa=min(usadas[ch], n) if n else 0, de=n))
    return celdas


def datos():
    caja = json.loads((TIPO / "esquemas" / "caja.json").read_text(encoding="utf8"))["celdas"]
    testigos(caja)
    p = pz.poliza(pz.juego(), pz.versos())
    placas = dict(p)
    versos = pz.versos()
    for v in VERSOS:
        assert v in versos, v
    # las medidas de la letra, de la gramática (en px del lienzo de la placa: 4 por mm)
    e = json.loads((SALIDA / "gramatica" / "gramatica.json").read_text(encoding="utf8"))["esqueleto"]
    razon_celda = json.loads((TIPO / "esquemas" / "celda_medida.json").read_text(encoding="utf8"))["celda"]
    alto, cy = (e["desague"] - e["afuera"]) * 1.1, (e["afuera"] + e["desague"]) / 2      # como gramatica.celda()
    x0, y0, x1, y1 = 300 - razon_celda / 2 * alto, cy - alto / 2, 300 + razon_celda / 2 * alto, cy + alto / 2
    U = 1000 / (y1 - y0)
    cuerpos(caja, (x0, y0, x1, y1))
    medidas = dict(celda=dict(x0=x0 / 4, y0=y0 / 4, ancho=(x1 - x0) / 4, alto=(y1 - y0) / 4, avance=round((x1 - x0) * U)),
                   lineas={k: dict(mm=e[k] / 4, upm=round((e["fondo"] - e[k]) * U)) for k in ("afuera", "borde", "fondo", "desague")},
                   canal=dict(mm=round(e["canal"] / 4, 1), upm=round(e["canal"] * U)), celda_razon=razon_celda)
    import re
    informe = (TIPO / "simulacion" / "informe.md").read_text(encoding="utf8")
    m = re.search(r"hasta la frotada ([0-9,]+); las reconstruidas, hasta la ([0-9,]+)", informe)
    # el pie, a máquina: la primera aparición de cada signo hallado, con el número de su celda
    pie = (TIPO / "textos" / "pie_de_lamina.txt").read_text(encoding="utf8").strip()
    primera = {}
    for c in caja:
        if c["estado"] == "hallada":
            primera[pie.index(c["signo"])] = c["celda"]
    tramos, actual = [], ""
    for i, ch in enumerate(pie):
        if i in primera:
            if actual:
                tramos.append(dict(t=actual))
            tramos.append(dict(t=ch, celda=primera[i]))
            actual = ""
        else:
            actual += ch
    if actual:
        tramos.append(dict(t=actual))
    fichas = json.loads((SALIDA / "fichas_simuladas.json").read_text(encoding="utf8"))
    ultima = [dict(s=c["signo"], hallada=c["estado"] == "hallada", n=fichas[f"{c['celda']:02d}.01"]["frotado"]["legibles"])
              for c in caja if c["celda"] < 56]
    d = dict(
        espacio=espaciar(ESPACIO, caja),
        ojo_de_la_o=round((next(c["tinta"][1] - c["tinta"][0] for c in caja if c["signo"] == "o") * (x1 - x0) - 2 * e["canal"]) / 4, 1),
        pie=tramos,
        medidas=medidas,
        frotadas=dict(halladas=m.group(1), reconstruidas=m.group(2), por_signo=ultima, a=frotadas_de_la_a(),
                      de_la_a=[1, 5, 10, 20, next(u["n"] for u in ultima if u["s"] == "a")]),
        caja=caja,
        estados=dict(nombres=ESTADOS, a=paneles(SALIDA / "12_cadena_08.jpg", "a"), z=paneles(SALIDA / "12_cadena_32.jpg", "z")),
        poliza=dict(total=sum(p.values()), placas=placas, versos=len(versos),
                    maximo=max(len(v) for v in versos)),
        compuestos=[dict(verso=v, celdas=componer(v, placas)) for v in VERSOS],
        fecha=FECHA.strftime("%d.%m.%Y"),
    )
    (CACHE / "datos.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf8")
    return d


def compilar(fuentes_):
    try:
        import typst
    except ImportError:
        typst = None
    if typst is not None:
        typst.compile(str(AQUI / "especimen.typ"), output=str(PDF), root=str(TIPO), font_paths=[str(fuentes_)],
                      ignore_system_fonts=True, timestamp=FECHA)
    elif shutil.which("typst"):
        subprocess.run(["typst", "compile", "--root", str(TIPO), "--font-path", str(fuentes_), "--ignore-system-fonts",
                        str(AQUI / "especimen.typ"), str(PDF)], check=True,
                       env={"SOURCE_DATE_EPOCH": str(int(FECHA.timestamp())), "PATH": "/usr/bin:/bin:/usr/local/bin"})
    else:
        sys.exit("Falta Typst: pip install typst (o el programa typst).")


def vistas():
    try:
        import pymupdf
    except ImportError:
        return 0
    destino = AQUI / "paginas"
    if destino.exists():
        shutil.rmtree(destino)
    destino.mkdir()
    doc = pymupdf.open(PDF)
    for i, pag in enumerate(doc, 1):
        pag.get_pixmap(dpi=72).save(destino / f"{i:02d}.png")
    n = doc.page_count
    doc.close()
    return n


def main():
    CACHE.mkdir(exist_ok=True)
    f = fuentes()
    d = datos()
    compilar(f)
    n = vistas()
    print(f"listo: {PDF} · {n} páginas · {sum(1 for c in d['caja'] if c.get('testigo'))} letras halladas · "
          f"{d['poliza']['total']} placas")


if __name__ == "__main__":
    main()
