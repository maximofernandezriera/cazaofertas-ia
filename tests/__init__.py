"""Prepara el path: por defecto prueba src/ (alumnado). Con CAZA_SOLUCION=1 prueba la solución del profesorado."""

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
_src = RAIZ / "profesor" / "solucion" / "src" if os.environ.get("CAZA_SOLUCION") else RAIZ / "src"
sys.path.insert(0, str(_src))
