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


# >>> SOLUCION
def _esta_oculto(atributos):
    attrs = dict(atributos)
    estilo = (attrs.get("style") or "").replace(" ", "").lower()
    return (
        "hidden" in attrs
        or attrs.get("aria-hidden") == "true"
        or "display:none" in estilo
        or "visibility:hidden" in estilo
    )


class _Conversor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.partes = []
        self.pila = []  # (etiqueta, ignorada)
        self.ignorados = 0

    def handle_starttag(self, tag, attrs):
        if tag in VACIAS:
            if tag == "br" and not self.ignorados:
                self.partes.append("\n")
            return
        ignorada = tag in IGNORAR or _esta_oculto(attrs)
        self.pila.append((tag, ignorada))
        if ignorada:
            self.ignorados += 1
            return
        if self.ignorados:
            return
        if tag in BLOQUES:
            self.partes.append("\n")
        if tag in ("td", "th"):
            self.partes.append(" | ")
        if tag == "a" and dict(attrs).get("href"):
            self.partes.append("[")
            self.pila[-1] = (tag, False, dict(attrs)["href"])

    def handle_endtag(self, tag):
        if tag in VACIAS:
            return
        # Tolera HTML mal formado: cierra hasta la etiqueta que coincide.
        for i in range(len(self.pila) - 1, -1, -1):
            if self.pila[i][0] == tag:
                while len(self.pila) > i:
                    entrada = self.pila.pop()
                    if entrada[1]:
                        self.ignorados -= 1
                    elif not self.ignorados and len(entrada) == 3:
                        self.partes.append(f"]({entrada[2]})")
                break
        if not self.ignorados and tag in BLOQUES:
            self.partes.append("\n")

    def handle_data(self, data):
        if not self.ignorados:
            self.partes.append(data)

# <<< SOLUCION


def limpiar_html(html):
    """Devuelve el texto visible de la página, una idea por línea, sin ruido.

    Debe: quitar script/style/svg/comentarios/nav/footer, descartar elementos ocultos
    (display:none, hidden, aria-hidden), conservar los enlaces como [texto](url),
    separar bloques con saltos de línea, y colapsar espacios y líneas vacías.
    NO debe separar con espacios los <span> contiguos (precios partidos '144' + ',50').
    """
    # >>> SOLUCION: HTMLParser + pila de etiquetas; ignora lo oculto; colapsa espacios
    conversor = _Conversor()
    conversor.feed(html)
    conversor.close()
    texto = "".join(conversor.partes).replace("\u00a0", " ")
    lineas = (re.sub(r"[ \t]+", " ", linea).strip() for linea in texto.splitlines())
    return "\n".join(linea for linea in lineas if linea)
    # <<< SOLUCION


def estimar_tokens(texto):
    """Estimación burda: ~4 caracteres por token. Suficiente para comparar costes."""
    return max(1, len(texto) // 4)


def porcentaje_reduccion(original, limpio):
    """Qué porcentaje de caracteres hemos eliminado (0-100, 1 decimal)."""
    if not original:
        return 0.0
    return round((1 - len(limpio) / len(original)) * 100, 1)
