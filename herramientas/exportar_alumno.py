"""Crea un ZIP para el alumnado SIN la carpeta profesor/ (soluciones, rúbrica y guía docente).

Uso:  python herramientas/exportar_alumno.py   ->   dist/cazaofertas-ia-alumnado.zip
"""

import subprocess
import sys
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
EXCLUIR = ("profesor/", "dist/", ".github/", "herramientas/generar_alumno.py", "herramientas/exportar_alumno.py", "herramientas/generar_tiendas.py")

archivos = subprocess.run(["git", "ls-files"], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.split()
(RAIZ / "dist").mkdir(exist_ok=True)
destino = RAIZ / "dist" / "cazaofertas-ia-alumnado.zip"
with zipfile.ZipFile(destino, "w", zipfile.ZIP_DEFLATED) as z:
    for a in archivos:
        if not a.startswith(EXCLUIR):
            z.write(RAIZ / a, f"cazaofertas-ia/{a}")
print(f"Creado {destino.relative_to(RAIZ)}")
sys.exit(0)
