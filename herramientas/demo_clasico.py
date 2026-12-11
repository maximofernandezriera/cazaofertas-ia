"""Interludio: ¿cuánto dura el scraping clásico? Ejecuta:  python herramientas/demo_clasico.py"""

import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / ("profesor/solucion/src" if os.environ.get("CAZA_SOLUCION") else "src")))

from cazaofertas.clasico import extraer_clasico  # noqa: E402

for fichero, tienda in (("runshop.html", "runshop"), ("runshop_v2.html", "runshop"), ("maratonia.html", "maratonia")):
    html = (RAIZ / "datos" / "tiendas" / fichero).read_text(encoding="utf-8")
    productos = extraer_clasico(html, tienda)
    print(f"{fichero:<18} -> {len(productos)} productos")
    for p in productos[:2]:
        print("   ", p)

print("\nLa web 'v2' tiene EXACTAMENTE los mismos productos... y el scraper no ve ninguno, sin dar error.")
