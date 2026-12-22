"""Pasa los colores de un PDF de imprenta a dos tintas: negro y el directo violeta.

Uso (lo llama armar.py --imprenta; necesita pikepdf y Pillow):
    python3 tipografia/editorial/dos_tintas.py entrada.pdf [salida.pdf]

Chromium escribe todo en RGB: la tinta del texto (#1d1c1a) se separaría en cuatro planchas y un registro
corrido la vería borrosa. Aquí:

  - la tinta y los grises del texto y de los trazos pasan a negro solo (DeviceGray); la tinta, a negro pleno;
  - el violeta y el lila pasan a un directo, «Violeta Contenida», que la imprenta iguala con la tinta del esténcil;
  - las imágenes sin color pasan a escala de grises;
  - las imágenes con color (los mapas, la gramática, el agua) quedan en RGB y se listan: piden cuatricromía en
    su pliego, o una conversión que decide la prueba.
"""

import io
import sys
from pathlib import Path

NOMBRE = "/CsVioleta"
VIOLETA = (0x4a / 255, 0x24 / 255, 0x70 / 255)
VIOLETA_CMYK = (0.85, 0.95, 0.15, 0.25)           # solo para verlo en pantalla: la tinta la iguala la imprenta


def _luz(r, g, b):
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def _tinta(r, g, b):
    """('gris', valor), ('violeta', tinta) o None si el color no es de los dos."""
    if max(r, g, b) - min(r, g, b) <= 0.075:
        v = _luz(r, g, b)
        return "gris", 0.0 if v < 0.14 else 1.0 if v > 0.985 else round(v, 3)
    if b > g and r > g:
        t = (1 - _luz(r, g, b)) / (1 - _luz(*VIOLETA))
        return "violeta", round(min(1.0, t), 3)
    return None


def convertir(entrada, salida=None):
    import pikepdf
    from pikepdf import Array, Dictionary, Name, Operator
    from PIL import Image
    import numpy as np

    entrada, salida = Path(entrada), Path(salida or entrada)
    pdf = pikepdf.open(entrada, allow_overwriting_input=True)
    directo = pdf.make_indirect(Array([
        Name.Separation, Name("/Violeta#20Contenida"), Name.DeviceCMYK,
        Dictionary(FunctionType=2, Domain=Array([0, 1]), C0=Array([0, 0, 0, 0]), C1=Array(list(VIOLETA_CMYK)), N=1)]))
    cuenta = dict(gris=0, violeta=0, otro=0, imagenes_gris=0)
    otros, color, vistos = {}, {}, set()

    def contenido(objeto, recursos, pagina):
        """Cambia los operadores de color de una página o de un formulario."""
        nuevo, usa = [], False
        for operandos, op in pikepdf.parse_content_stream(objeto):
            o = str(op)
            if o in ("rg", "RG"):
                rgb = tuple(float(v) for v in operandos)
                t = _tinta(*rgb)
                if t is None:
                    cuenta["otro"] += 1
                    otros.setdefault(tuple(round(v, 2) for v in rgb), set()).add(pagina)
                elif t[0] == "gris":
                    cuenta["gris"] += 1
                    nuevo.append(([t[1]], Operator("g" if o == "rg" else "G")))
                    continue
                else:
                    cuenta["violeta"] += 1
                    usa = True
                    nuevo.append(([Name(NOMBRE)], Operator("cs" if o == "rg" else "CS")))
                    nuevo.append(([t[1]], Operator("scn" if o == "rg" else "SCN")))
                    continue
            nuevo.append((operandos, op))
        if usa:
            if Name.ColorSpace not in recursos:
                recursos.ColorSpace = Dictionary()
            recursos.ColorSpace[Name(NOMBRE)] = directo
        return pikepdf.unparse_content_stream(nuevo)

    def recorrer(recursos, pagina):
        for _, x in (recursos.get(Name.XObject) or {}).items():
            clave = x.objgen
            if x.Subtype == Name.Image:
                if clave not in vistos:
                    vistos.add(clave)
                    imagen(x, pagina)
                elif clave in color:
                    color[clave].add(pagina)
            elif x.Subtype == Name.Form and clave not in vistos:
                vistos.add(clave)
                r = x.get(Name.Resources) or Dictionary()
                x.Resources = r
                x.write(contenido(x, r, pagina))
                recorrer(r, pagina)
        for _, p in (recursos.get(Name.Pattern) or {}).items():
            if isinstance(p, pikepdf.Stream) and p.objgen not in vistos:
                vistos.add(p.objgen)
                r = p.get(Name.Resources) or Dictionary()
                p.Resources = r
                p.write(contenido(p, r, pagina))
                recorrer(r, pagina)

    def imagen(x, pagina):
        try:
            im = pikepdf.PdfImage(x).as_pil_image()
        except Exception:                             # máscaras y formatos raros: quedan como están
            return
        if im.mode != "RGB":
            return
        chica = np.asarray(im.resize((max(1, im.width // 4), max(1, im.height // 4)), Image.BOX)).astype(np.int16)
        croma = chica.max(axis=2) - chica.min(axis=2)
        if (croma > 26).mean() > 0.0015:
            color.setdefault(x.objgen, set()).add(pagina)
            return
        a = np.asarray(im).astype(np.float32) @ np.array([0.2126, 0.7152, 0.0722], np.float32)
        a = np.clip((a - 27) * 255 / (255 - 27), 0, 255)      # la tinta de las imágenes también llega a negro
        buf = io.BytesIO()
        Image.fromarray(a.astype(np.uint8)).save(buf, "JPEG", quality=90)
        x.write(buf.getvalue(), filter=Name.DCTDecode)
        x.ColorSpace = Name.DeviceGray
        x.BitsPerComponent = 8
        if Name.DecodeParms in x:
            del x[Name.DecodeParms]
        cuenta["imagenes_gris"] += 1

    for n, pag in enumerate(pdf.pages, 1):
        if Name.Resources not in pag:
            pag.Resources = Dictionary()
        pag.Contents = pdf.make_stream(contenido(pag, pag.Resources, n))
        recorrer(pag.Resources, n)
    pdf.save(salida, linearize=False)
    pdf.close()
    paginas = sorted(set().union(*color.values())) if color else []
    print(f"dos tintas: {cuenta['gris']} colores a negro, {cuenta['violeta']} al directo violeta, "
          f"{cuenta['imagenes_gris']} imágenes a grises")
    if otros:
        print("  quedan en RGB:", {k: sorted(v) for k, v in otros.items()})
    if paginas:
        print("  imágenes con color, en las páginas:", ", ".join(map(str, paginas)))
    return cuenta, otros, paginas


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    convertir(*sys.argv[1:3])
