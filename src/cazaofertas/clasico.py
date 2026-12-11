"""Scraping CLÁSICO por selectores de clase CSS (lo que se hacía "de toda la vida").

Está aquí para que sufras sus límites: funciona hasta que la tienda cambia una clase.
"""

from html.parser import HTMLParser

from .precios import limpiar_precio

# Un diccionario por tienda: ¡esto es el "mantenimiento infinito"!
SELECTORES = {
    "runshop": {
        "producto": "product-card",
        "nombre": "product-title",
        "precio": "precio-final",
        "anterior": "precio-anterior",
    },
    "maratonia": {
        "producto": "fila",
        "nombre": "modelo",
        "precio": "pvp",
        "anterior": "pvp-old",
    },
}

VACIAS = {"br", "img", "input", "meta", "link", "hr"}


class _ParserClases(HTMLParser):
    def __init__(self, selectores):
        super().__init__(convert_charrefs=True)
        self.sel = selectores
        self.productos = []
        self.pila = []
        self.actual = None
        self.profundidad_producto = None
        self.campo = None
        self.profundidad_campo = None

    def handle_starttag(self, tag, attrs):
        if tag in VACIAS:
            return
        clases = (dict(attrs).get("class") or "").split()
        self.pila.append(tag)
        if self.sel["producto"] in clases:
            self.actual = {"nombre": "", "precio": "", "anterior": ""}
            self.profundidad_producto = len(self.pila)
        elif self.actual is not None and self.campo is None:
            for campo in ("nombre", "precio", "anterior"):
                if self.sel[campo] in clases:
                    self.campo, self.profundidad_campo = campo, len(self.pila)
                    break

    def handle_endtag(self, tag):
        if tag in VACIAS or not self.pila:
            return
        if self.campo and len(self.pila) == self.profundidad_campo:
            self.campo = None
        if self.actual is not None and len(self.pila) == self.profundidad_producto:
            self.productos.append(self.actual)
            self.actual = None
        self.pila.pop()

    def handle_data(self, data):
        if self.actual is not None and self.campo:
            self.actual[self.campo] += data


def extraer_clasico(html, tienda):
    """Extrae productos usando los selectores de SELECTORES[tienda].

    Devuelve lista de dicts {nombre, precio_actual, precio_anterior}. Si la web cambia de
    clases devuelve [] (o, peor, datos a medias) SIN avisar: ese es el problema.
    """
    parser = _ParserClases(SELECTORES[tienda])
    parser.feed(html)
    resultado = []
    for p in parser.productos:
        try:
            actual = limpiar_precio(p["precio"])
        except ValueError:
            continue
        try:
            anterior = limpiar_precio(p["anterior"]) if p["anterior"].strip() else None
        except ValueError:
            anterior = None
        resultado.append(
            {"nombre": p["nombre"].strip(), "precio_actual": actual, "precio_anterior": anterior}
        )
    return resultado
