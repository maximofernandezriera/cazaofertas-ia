"""Misión 6 · Comparar tiendas: el mismo modelo se llama distinto en cada web."""

import re
import unicodedata

from .precios import calcular_descuento


def normalizar(texto):
    """Minúsculas, sin tildes y sin signos: 'Gel-Nimbus 26 (Hombre)' -> 'gel nimbus 26 hombre'."""
    # PISTA: unicodedata NFKD para quitar tildes; re.sub para dejar solo letras/números/espacios
    raise NotImplementedError("Completa normalizar")


def coincide(nombre_producto, objetivo):
    """¿Este producto de la tienda es el modelo que vigilamos?

    `objetivo` es un dict como {"palabras": ["asics", "nimbus", "26"], "excluir": ["gtx", "pack"], ...}.
    Reglas: TODAS las palabras deben aparecer como palabra COMPLETA (nimbus 26 no casa con
    'Nimbus 260' ni con 'Nimbus 25'), y NINGUNA de las palabras de `excluir`.
    """
    # PISTA: compara conjuntos de palabras ya normalizadas, no subcadenas
    raise NotImplementedError("Completa coincide")


def mejores_ofertas(productos_por_tienda, objetivos):
    """Para cada modelo vigilado, el producto DISPONIBLE más barato entre todas las tiendas.

    productos_por_tienda: {"runshop": [producto, ...], ...} (productos ya validados)
    objetivos: lista de dicts con "modelo", "palabras", "excluir", "precio_objetivo"

    Devuelve {modelo: {"tienda", "nombre", "precio_actual", "precio_anterior", "url",
                       "precio_objetivo", "descuento", "ranking"}}
    donde `ranking` es la lista [(tienda, precio), ...] ordenada de menor a mayor precio.
    Los modelos sin ningún producto disponible NO aparecen en el resultado.
    En caso de empate de precio gana la tienda que va antes alfabéticamente.
    """
    # PISTA: recorre tiendas ordenadas, filtra disponibles y coincidentes, ordena por (precio, tienda)
    raise NotImplementedError("Completa mejores_ofertas")


def tabla_comparativa(mejores):
    """Texto con una línea por modelo, alineado, para mostrar en consola o en una notificación."""
    lineas = []
    for modelo, m in sorted(mejores.items()):
        marca = "✅" if m["precio_actual"] <= m["precio_objetivo"] else "⏳"
        lineas.append(
            f"{marca} {modelo:<22} {m['precio_actual']:>8.2f} € en {m['tienda']:<10} (objetivo {m['precio_objetivo']:.2f} €)"
        )
    return "\n".join(lineas)
