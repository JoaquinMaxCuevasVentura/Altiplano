"""Arma el informe de decisiones: el .docx, su PDF y el índice con sus páginas.

Uso (desde la raíz del repositorio):
    python3 tipografia/informe/mapas.py      # los seis mapas (si cambiaron)
    python3 tipografia/informe/armar.py

Antes fotografía la aplicación (capturar_aplicacion.py), para que su captura sea la de hoy.

Necesita node con el paquete docx (npm install docx; NODE_PATH si está en otra carpeta),
fontTools y brotli. Con LibreOffice (soffice, con Writer) y PyMuPDF, además convierte a PDF,
busca en qué página cae cada título y vuelve a armar el .docx con el índice paginado.
"""

import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DOCX = AQUI / "contenida_informe_de_decisiones.docx"
PDF = DOCX.with_suffix(".pdf")


DETALLES = {                 # imagen: (PDF, hoja, recuadro en mm). Una hoja A3 entera no se lee en una página de un libro
    "P-03_detalle.png": ("planos/contenida_planos.pdf", 3, (22, 13, 272, 182)),
    "R-01_detalle.png": ("taxonomia/contenida_taxonomia.pdf", 1, (22, 91, 281, 272)),
    "R-02_detalle.png": ("taxonomia/contenida_taxonomia.pdf", 2, (25, 28, 280, 186)),
}


def detalles():
    """Los recortes de las láminas A3 que van en el informe y en el libro, a 220 ppp."""
    try:
        import pymupdf
    except ImportError:
        return
    mm = 72 / 25.4
    for nombre, (pdf, hoja, caja) in DETALLES.items():
        with pymupdf.open(AQUI.parent / pdf) as doc:
            doc[hoja].get_pixmap(dpi=220, clip=pymupdf.Rect(*(v * mm for v in caja))).save(AQUI / "img" / nombre)


def armar_docx():
    subprocess.run(["node", str(AQUI / "informe.js")], check=True)


def a_pdf(destino):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        return None
    perfil = Path(tempfile.mkdtemp(prefix="contenida-lo-"))
    subprocess.run([soffice, "--headless", f"-env:UserInstallation={perfil.as_uri()}", "--convert-to", "pdf",
                    "--outdir", str(destino), str(DOCX)], check=True, capture_output=True)
    pdf = Path(destino) / (DOCX.stem + ".pdf")
    return pdf if pdf.exists() else None


def paginar(pdf):
    import pymupdf
    titulos = json.loads((AQUI / ".titulos.json").read_text(encoding="utf8"))
    doc = pymupdf.open(pdf)
    # el índice ocupa las primeras páginas: se busca cada título después de la página del índice
    inicio = next(i for i, p in enumerate(doc) if p.search_for("Índice")) + 1
    paginas, desde = {}, inicio
    for t in titulos:
        texto = t["t"]
        if texto in ("Resumen", "Índice"):
            continue
        for i in range(desde, doc.page_count):
            if doc[i].search_for(texto):
                paginas[texto] = i + 1
                desde = i
                break
    (AQUI / "paginas.json").write_text(json.dumps(paginas, ensure_ascii=False, indent=1), encoding="utf8")
    return paginas


def main():
    from capturar_aplicacion import capturar
    capturar()
    detalles()
    armar_docx()
    with tempfile.TemporaryDirectory() as tmp:
        pdf = a_pdf(tmp)
        if not pdf:
            print("Sin LibreOffice (con Writer): el índice queda sin páginas y no hay PDF.")
            return
        try:
            paginas = paginar(pdf)
        except ImportError:
            print("Sin PyMuPDF: el índice queda sin páginas.")
            shutil.copy(pdf, PDF)
            return
        armar_docx()
        pdf = a_pdf(tmp)
        shutil.copy(pdf, PDF)
    print(f"listo: {DOCX.name} y {PDF.name}, {len(paginas)} títulos paginados")


if __name__ == "__main__":
    os.chdir(AQUI.parent.parent)
    sys.exit(main())
