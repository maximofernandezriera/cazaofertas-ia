"""Misión 1 · Precios: de texto sucio a números fiables."""

import re

_MONEDAS = re.compile(r"(€|eur(?:os?)?|\$|usd|£|gbp)", re.IGNORECASE)


def limpiar_precio(texto):
    """Convierte un precio escrito en cualquier formato habitual en un float.

    Ejemplos: '1.234,56 €' -> 1234.56 · '149.90 EUR' -> 149.9 · '$1,234.56' -> 1234.56
              '1 234,56 €' -> 1234.56 · '59 €' -> 59.0
    Lanza ValueError si no hay un precio válido (vacío, negativo, texto, None...).
    """
    # >>> SOLUCION: quita moneda y espacios (también \xa0); decide cuál es el separador decimal
    if not isinstance(texto, str):
        raise ValueError(f"Precio no válido: {texto!r}")
    limpio = _MONEDAS.sub("", texto)
    limpio = re.sub(r"[\s\u00a0\u202f]", "", limpio)
    if not re.fullmatch(r"\d[\d.,]*", limpio):
        raise ValueError(f"Precio no válido: {texto!r}")

    tiene_punto, tiene_coma = "." in limpio, "," in limpio
    if tiene_punto and tiene_coma:
        decimal = "," if limpio.rfind(",") > limpio.rfind(".") else "."
    elif tiene_punto or tiene_coma:
        sep = "." if tiene_punto else ","
        partes = limpio.split(sep)
        # '1.234' o '1.234.567' son miles; '149.90' o '9,5' son decimales
        es_miles = len(partes) > 2 or len(partes[-1]) == 3
        decimal = None if es_miles else sep
    else:
        decimal = None

    if decimal is None:
        numero = re.sub(r"[.,]", "", limpio)
    else:
        entero, _, fraccion = limpio.rpartition(decimal)
        numero = re.sub(r"[.,]", "", entero) + "." + fraccion
    try:
        return float(numero)
    except ValueError:
        raise ValueError(f"Precio no válido: {texto!r}") from None
    # <<< SOLUCION


def calcular_descuento(precio_actual, precio_anterior):
    """Porcentaje REAL de bajada (2 decimales). 0.0 si no ha bajado o falta el precio anterior."""
    # >>> SOLUCION: si anterior es None/<=0 o actual >= anterior devuelve 0.0
    if not precio_anterior or precio_anterior <= 0 or precio_actual >= precio_anterior:
        return 0.0
    return round((precio_anterior - precio_actual) / precio_anterior * 100, 2)
    # <<< SOLUCION
