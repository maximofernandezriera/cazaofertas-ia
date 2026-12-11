"""Misiones 4 y 5 · Del texto del LLM a datos validados (el LLM propone, tú verificas)."""

import json
import re

from .limpieza import limpiar_html
from .precios import limpiar_precio
from .prompt import construir_prompt


class RespuestaInvalida(ValueError):
    """La respuesta del LLM no contiene un JSON utilizable."""


class ProductoInvalido(ValueError):
    """El producto propuesto por el LLM no supera la validación."""


def extraer_json(respuesta):
    """Saca la lista de productos de la respuesta (a menudo sucia) de un LLM.

    Debe tolerar: bloques ```json ... ```, texto antes/después, razonamientos <think>...</think>
    (DeepSeek R1) y un único objeto en lugar de un array (se devuelve como lista de uno).
    Lanza RespuestaInvalida si no hay JSON válido o si no es lista/objeto.
    """
    # >>> SOLUCION: quita <think>, busca el primer '[' o '{' y usa json.JSONDecoder().raw_decode
    texto = re.sub(r"<think>.*?</think>", "", respuesta or "", flags=re.DOTALL | re.IGNORECASE)
    decodificador = json.JSONDecoder()
    for m in re.finditer(r"[\[{]", texto):
        try:
            datos, _ = decodificador.raw_decode(texto[m.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(datos, dict):
            return [datos]
        if isinstance(datos, list):
            return datos
    raise RespuestaInvalida("No se encontró ningún JSON válido en la respuesta del modelo")
    # <<< SOLUCION


# >>> SOLUCION
def _formas_del_numero(valor):
    """Formas en las que un número puede aparecer escrito en una página."""
    entero, dec = f"{valor:.2f}".split(".")
    miles_en = f"{int(entero):,}"
    formas = {
        f"{entero},{dec}",
        f"{entero}.{dec}",
        f"{miles_en.replace(',', '.')},{dec}",
        f"{miles_en}.{dec}",
    }
    if dec == "00":
        formas.update({entero, miles_en, miles_en.replace(",", ".")})
    return formas


def _aparece(valor, texto):
    return any(re.search(rf"(?<![\d.,]){re.escape(f)}(?!\d)", texto) for f in _formas_del_numero(valor))


def _precio(valor, campo, obligatorio):
    if valor is None or valor == "":
        if obligatorio:
            raise ProductoInvalido(f"Falta {campo}")
        return None
    try:
        if isinstance(valor, (int, float)) and not isinstance(valor, bool):
            numero = float(valor)
        else:
            numero = limpiar_precio(valor)
    except ValueError:
        raise ProductoInvalido(f"{campo} no válido: {valor!r}") from None
    if numero <= 0:
        raise ProductoInvalido(f"{campo} debe ser positivo: {valor!r}")
    return round(numero, 2)
# <<< SOLUCION


def validar_producto(producto, texto_pagina):
    """Valida y normaliza un producto propuesto por el LLM. Devuelve un dict nuevo.

    Reglas:
      - 'nombre' obligatorio (texto no vacío).
      - 'precio_actual' obligatorio, > 0; si llega como texto ('129,90 €') se convierte con limpiar_precio.
      - 'precio_anterior' opcional (None); si existe debe ser > 0.
      - ANTI-ALUCINACIÓN: precio_actual debe aparecer realmente en texto_pagina
        (en formato '119,95', '119.95', '1.234,56'...). Si no, ProductoInvalido.
      - 'disponible' se interpreta como bool (acepta True/False, 'si'/'no', 'true'/'false'); por defecto True.
      - 'url' opcional.
    Cualquier problema se comunica lanzando ProductoInvalido con un motivo legible.
    """
    # >>> SOLUCION: normaliza tipos con limpiar_precio y comprueba que el precio sale en la página
    if not isinstance(producto, dict):
        raise ProductoInvalido("El producto no es un objeto JSON")
    nombre = producto.get("nombre")
    if not isinstance(nombre, str) or not nombre.strip():
        raise ProductoInvalido("Falta el nombre")

    actual = _precio(producto.get("precio_actual"), "precio_actual", True)
    anterior = _precio(producto.get("precio_anterior"), "precio_anterior", False)
    if not _aparece(actual, texto_pagina):
        raise ProductoInvalido(f"Posible alucinación: {actual} no aparece en la página")

    disp = producto.get("disponible", True)
    if isinstance(disp, str):
        disp = disp.strip().lower() in ("si", "sí", "true", "1", "yes")
    return {
        "nombre": nombre.strip(),
        "precio_actual": actual,
        "precio_anterior": anterior,
        "disponible": bool(disp),
        "url": producto.get("url"),
    }
    # <<< SOLUCION


def extraer_productos(html, tienda, llm):
    """Pipeline completo: limpia -> prompt -> LLM -> JSON -> validación.

    Devuelve (productos_validos, rechazados) donde rechazados es una lista de (producto_bruto, motivo).
    """
    texto = limpiar_html(html)
    respuesta = llm.generar(construir_prompt(tienda, texto))
    validos, rechazados = [], []
    for bruto in extraer_json(respuesta):
        try:
            validos.append(validar_producto(bruto, texto))
        except ProductoInvalido as error:
            rechazados.append((bruto, str(error)))
    return validos, rechazados
