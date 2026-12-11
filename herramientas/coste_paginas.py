"""Tamaño y coste de pasar cada página a un LLM, antes y después de limpiarla (Misión 2).

Uso:  python herramientas/coste_paginas.py [--eur-por-millon 0.50]
Los precios por millón de tokens son ILUSTRATIVOS: consulta la tarifa real del proveedor.
"""

import argparse
import os
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / ("profesor/solucion/src" if os.environ.get("CAZA_SOLUCION") else "src")))

from cazaofertas.limpieza import estimar_tokens, limpiar_html, porcentaje_reduccion  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--eur-por-millon", type=float, default=0.50, help="€ por millón de tokens de entrada")
ap.add_argument("--ejecuciones-dia", type=int, default=4, help="cada 6 horas = 4")
args = ap.parse_args()

print(f"{'página':<18}{'bruto KB':>10}{'limpio KB':>11}{'reducción':>11}{'tokens':>8}{'€/mes (esta página)':>26}")
for f in sorted((RAIZ / "datos" / "tiendas").glob("*.html")):
    html = f.read_text(encoding="utf-8")
    texto = limpiar_html(html)
    tokens_brutos, tokens = estimar_tokens(html), estimar_tokens(texto)
    mes = tokens * args.ejecuciones_dia * 30 * args.eur_por_millon / 1e6
    print(
        f"{f.name:<18}{len(html) / 1024:>10.1f}{len(texto) / 1024:>11.2f}"
        f"{porcentaje_reduccion(html, texto):>10.1f}%{tokens:>8}{mes:>20.4f} €  (sin limpiar: {tokens_brutos * args.ejecuciones_dia * 30 * args.eur_por_millon / 1e6:.2f} €)"
    )
