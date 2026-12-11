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
    # PISTA: quita <think>, busca el primer '[' o '{' y usa json.JSONDecoder().raw_decode
    raise NotImplementedError("Completa extraer_json")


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
    # PISTA: normaliza tipos con limpiar_precio y comprueba que el precio sale en la página
    raise NotImplementedError("Completa validar_producto")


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
