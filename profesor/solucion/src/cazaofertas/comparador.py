"""Misión 6 · Comparar tiendas: el mismo modelo se llama distinto en cada web."""

import re
import unicodedata

from .precios import calcular_descuento


def normalizar(texto):
    """Minúsculas, sin tildes y sin signos: 'Gel-Nimbus 26 (Hombre)' -> 'gel nimbus 26 hombre'."""
    # >>> SOLUCION: unicodedata NFKD para quitar tildes; re.sub para dejar solo letras/números/espacios
    sin_tildes = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", sin_tildes.lower()).strip()
    # <<< SOLUCION


def coincide(nombre_producto, objetivo):
    """¿Este producto de la tienda es el modelo que vigilamos?

    `objetivo` es un dict como {"palabras": ["asics", "nimbus", "26"], "excluir": ["gtx", "pack"], ...}.
    Reglas: TODAS las palabras deben aparecer como palabra COMPLETA (nimbus 26 no casa con
    'Nimbus 260' ni con 'Nimbus 25'), y NINGUNA de las palabras de `excluir`.
    """
    # >>> SOLUCION: compara conjuntos de palabras ya normalizadas, no subcadenas
    tokens = set(normalizar(nombre_producto).split())
    if not all(normalizar(p) in tokens for p in objetivo["palabras"]):
        return False
    return not any(normalizar(p) in tokens for p in objetivo.get("excluir", []))
    # <<< SOLUCION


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
    # >>> SOLUCION: recorre tiendas ordenadas, filtra disponibles y coincidentes, ordena por (precio, tienda)
    resultado = {}
    for objetivo in objetivos:
        candidatos = []
        for tienda in sorted(productos_por_tienda):
            for p in productos_por_tienda[tienda]:
                if p["disponible"] and coincide(p["nombre"], objetivo):
                    candidatos.append((p["precio_actual"], tienda, p))
        if not candidatos:
            continue
        candidatos.sort(key=lambda c: (c[0], c[1]))
        precio, tienda, p = candidatos[0]
        resultado[objetivo["modelo"]] = {
            "tienda": tienda,
            "nombre": p["nombre"],
            "precio_actual": precio,
            "precio_anterior": p["precio_anterior"],
            "url": p["url"],
            "precio_objetivo": objetivo["precio_objetivo"],
            "descuento": calcular_descuento(precio, p["precio_anterior"]),
            "ranking": [(t, pr) for pr, t, _ in candidatos],
        }
    return resultado
    # <<< SOLUCION


def tabla_comparativa(mejores):
    """Texto con una línea por modelo, alineado, para mostrar en consola o en una notificación."""
    lineas = []
    for modelo, m in sorted(mejores.items()):
        marca = "✅" if m["precio_actual"] <= m["precio_objetivo"] else "⏳"
        lineas.append(
            f"{marca} {modelo:<22} {m['precio_actual']:>8.2f} € en {m['tienda']:<10} (objetivo {m['precio_objetivo']:.2f} €)"
        )
    return "\n".join(lineas)
