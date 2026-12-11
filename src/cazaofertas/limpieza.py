"""Misión 2 · Limpieza: que la IA no se atragante con 2 MB de HTML."""

import re
from html.parser import HTMLParser

# Etiquetas cuyo contenido jamás aporta información de producto.
IGNORAR = {"script", "style", "svg", "noscript", "head", "iframe", "template", "canvas", "nav", "footer"}
VACIAS = {"br", "img", "input", "meta", "link", "hr", "source", "area", "base", "col", "embed", "wbr"}
BLOQUES = {
    "p", "div", "li", "ul", "ol", "tr", "table", "article", "section", "main", "header",
    "aside", "form", "h1", "h2", "h3", "h4", "h5", "h6", "br", "button", "dl", "dt", "dd",
}


def limpiar_html(html):
    """Devuelve el texto visible de la página, una idea por línea, sin ruido.

    Debe: quitar script/style/svg/comentarios/nav/footer, descartar elementos ocultos
    (display:none, hidden, aria-hidden), conservar los enlaces como [texto](url),
    separar bloques con saltos de línea, y colapsar espacios y líneas vacías.
    NO debe separar con espacios los <span> contiguos (precios partidos '144' + ',50').
    """
    # PISTA: HTMLParser + pila de etiquetas; ignora lo oculto; colapsa espacios
    raise NotImplementedError("Completa limpiar_html")


def estimar_tokens(texto):
    """Estimación burda: ~4 caracteres por token. Suficiente para comparar costes."""
    return max(1, len(texto) // 4)


def porcentaje_reduccion(original, limpio):
    """Qué porcentaje de caracteres hemos eliminado (0-100, 1 decimal)."""
    if not original:
        return 0.0
    return round((1 - len(limpio) / len(original)) * 100, 1)
