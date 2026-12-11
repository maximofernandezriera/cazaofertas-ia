"""Misión 1 · Precios: de texto sucio a números fiables."""

import re

_MONEDAS = re.compile(r"(€|eur(?:os?)?|\$|usd|£|gbp)", re.IGNORECASE)


def limpiar_precio(texto):
    """Convierte un precio escrito en cualquier formato habitual en un float.

    Ejemplos: '1.234,56 €' -> 1234.56 · '149.90 EUR' -> 149.9 · '$1,234.56' -> 1234.56
              '1 234,56 €' -> 1234.56 · '59 €' -> 59.0
    Lanza ValueError si no hay un precio válido (vacío, negativo, texto, None...).
    """
    # PISTA: quita moneda y espacios (también \xa0); decide cuál es el separador decimal
    raise NotImplementedError("Completa limpiar_precio")


def calcular_descuento(precio_actual, precio_anterior):
    """Porcentaje REAL de bajada (2 decimales). 0.0 si no ha bajado o falta el precio anterior."""
    # PISTA: si anterior es None/<=0 o actual >= anterior devuelve 0.0
    raise NotImplementedError("Completa calcular_descuento")
