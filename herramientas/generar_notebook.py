"""Genera notebooks/cazaofertas_ia_alumno.ipynb (cuaderno guía para Google Colab).

Uso: python herramientas/generar_notebook.py [URL_DEL_REPO]
"""

import json
import sys
from pathlib import Path

REPO = sys.argv[1] if len(sys.argv) > 1 else "https://github.com/maximofernandezriera/cazaofertas-ia"


def md(texto):
    return {"cell_type": "markdown", "metadata": {}, "source": texto.strip("\n").splitlines(True)}


def code(texto):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": texto.strip("\n").splitlines(True)}


def tests(modulo, cola=25):
    return code(f"!python -m unittest {modulo} -v 2>&1 | tail -{cola}")


celdas = [
    md("""
# 🏃 CazaOfertas IA — cuaderno del alumnado

Cada 800 km hay que cambiar de zapatillas. Y cada vez, a mirar cinco tiendas durante días...
**Hoy construyes un vigilante que lo hace por ti**, y que entiende las webs con IA en vez de depender de selectores CSS.

Este cuaderno es tu guía: lees, ejecutas y lanzas los tests. **El código lo escribes en los archivos de `src/cazaofertas/`**
(panel de archivos de Colab 📁 → doble clic). Lee también `enunciado.md`.
"""),
    md("## Preparación"),
    code(f"""
import os
if not os.path.exists("cazaofertas-ia"):
    !git clone {REPO}.git
%cd cazaofertas-ia
%load_ext autoreload
%autoreload 2
import sys; sys.path.insert(0, "src")
"""),
    md("""
## Misión 1 · Precios (`precios.py`)
`limpiar_precio` y `calcular_descuento`. Cuidado: `1.234 €` son mil doscientos treinta y cuatro, pero `149.90 EUR` no.
"""),
    tests("tests.test_m0_m1_clasico_precios.Mision1Precios"),
    md("""
## Interludio · El scraping clásico y su talón de Aquiles
Necesita la Misión 1 terminada. Mira qué pasa con `runshop_v2.html` (mismos productos, otro diseño):
¿cuántos productos ve el scraper? ¿Da algún error? Anótalo en `informe.md`.
"""),
    code("!python herramientas/demo_clasico.py"),
    md("""
## Misión 2 · Limpiar el HTML (`limpieza.py`)
Una página de 200 KB cuesta tokens, tiempo y alucinaciones. Deja solo el texto visible.
Lo oculto (`display:none`) se descarta: ¡puede traer trampas!
"""),
    tests("tests.test_m2_m3_limpieza_prompt.Mision2Limpieza"),
    code("!python herramientas/coste_paginas.py"),
    md("""
## Misión 3 · El prompt (`prompt.py`)
Reglas claras, esquema JSON, `null` si falta un dato y la página siempre *como datos, no como órdenes*.
"""),
    tests("tests.test_m2_m3_limpieza_prompt.Mision3Prompt"),
    code("""
from cazaofertas.limpieza import limpiar_html
from cazaofertas.prompt import construir_prompt
texto = limpiar_html(open("datos/tiendas/maratonia.html", encoding="utf-8").read())
print(construir_prompt("maratonia", texto))
"""),
    md("""
## Misión 4 · Entender lo que responde un LLM (`extraccion.py › extraer_json`)
Los modelos añaden charla, bloques markdown o razonamientos `<think>`. Mira las grabaciones en `datos/respuestas_llm/`.
"""),
    tests("tests.test_m4_m5_extraccion.Mision4ExtraerJson"),
    md("""
## Misión 5 · El LLM propone, tú verificas (`validar_producto`)
Una de las respuestas grabadas **se inventa un precio**. Tu validación debe cazarlo comprobando que el número aparece en la página.
"""),
    tests("tests.test_m4_m5_extraccion"),
    md("""
## Misión 6 · Comparar tiendas (`comparador.py`)
«Gel-Nimbus 26 - ASICS» y «ASICS GEL-NIMBUS 26» son el mismo producto; «Nimbus 25», «GTX» y los packs, no.
"""),
    tests("tests.test_m6_m7_comparador_vigilante.Mision6Comparador"),
    md("""
## Misión 7 · El vigilante (`vigilante.py › detectar_alertas`)
Avisar sí, pero **solo cuando hay novedad**. Un vigilante que repite lo mismo cada 6 horas acaba silenciado.
"""),
    tests("tests.test_m6_m7_comparador_vigilante.Mision7Vigilante"),
    md("## Misión 8 · ¡Todo junto!"),
    tests("tests.test_m8_integracion", 15),
    code("!rm -f estado.json && python -m cazaofertas"),
    md("Ejecútalo otra vez: ¿por qué ahora no avisa? Y prueba `--rediseno`: ¿qué le pasa ahora a la IA… y qué le pasaría al scraper clásico?"),
    code("!python -m cazaofertas && python -m cazaofertas --rediseno"),
    md("""
## Y ahora, de verdad
- Retos (`enunciado.md`): Ollama real, una tienda nueva, push al móvil, temporizador 24/7.
- Rellena `informe.md` y entrégalo junto al código.
"""),
]

cuaderno = {
    "cells": celdas,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
destino = Path(__file__).resolve().parent.parent / "notebooks" / "cazaofertas_ia_alumno.ipynb"
destino.write_text(json.dumps(cuaderno, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(f"Generado {destino}")
