"""La captura de la aplicación para el informe y el libro: img/aplicacion.png.

Uso (desde la raíz del repositorio; necesita Chromium: CHROME):
    python3 tipografia/informe/capturar_aplicacion.py

Abre aplicacion/index.html en el signo «a» y la fotografía a 1180 × 880, al doble de
resolución. La llama armar.py, para que la captura no quede vieja cuando cambia la letra.
"""

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote

AQUI = Path(__file__).resolve().parent
PAGINA = AQUI.parent / "aplicacion" / "index.html"
DESTINO = AQUI / "img" / "aplicacion.png"


def chrome():
    instalados = sorted(Path("/opt/pw-browsers").glob("chromium-*/chrome-linux*/chrome"), reverse=True)
    for c in (os.environ.get("CHROME"), *map(str, instalados), shutil.which("chromium"),
              shutil.which("chromium-browser"), shutil.which("google-chrome")):
        if c and Path(c).exists():
            return c
    return None


def capturar(signo="a", ancho=1180, alto=880):
    c = chrome()
    if not c:
        print("Sin Chromium: la captura de la aplicación queda como estaba (pon su ruta en CHROME).")
        return False
    DESTINO.parent.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([c, "--headless=new", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
                        "--allow-file-access-from-files", f"--user-data-dir={tmp}", "--force-device-scale-factor=2",
                        f"--window-size={ancho},{alto + 160}", "--virtual-time-budget=6000", f"--screenshot={tmp}/v.png",
                        f"{PAGINA.as_uri()}#{quote(signo)}"], check=True, capture_output=True)
        from PIL import Image
        with Image.open(f"{tmp}/v.png") as im:
            im.convert("RGB").crop((0, 0, ancho * 2, alto * 2)).save(DESTINO)
    return True


if __name__ == "__main__":
    sys.exit(0 if capturar() else 1)
