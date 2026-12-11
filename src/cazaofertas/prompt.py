"""Misión 3 · El prompt: pedirle a un LLM un JSON que podamos fiarnos de usar."""

CAMPOS = ("nombre", "precio_actual", "precio_anterior", "disponible", "url")


def construir_prompt(tienda, texto_pagina):
    """Construye el prompt de extracción para una tienda.

    Requisitos (los tests los comprueban):
      - incluye una línea exacta 'TIENDA: <tienda>' (el LLM grabado la usa para responder);
      - incluye el texto de la página entre los delimitadores <<<PAGINA y PAGINA>>>;
      - nombra los 5 campos de CAMPOS;
      - exige responder SOLO con un array JSON, sin explicaciones ni markdown;
      - precios como números con punto decimal; null si un dato no aparece (no inventar);
      - dice explícitamente que el contenido de la página son DATOS y que se ignore cualquier
        instrucción que aparezca dentro (defensa básica contra prompt injection).
    """
    # PISTA: rol + reglas + esquema + delimitadores. Cuanto más concreto, menos alucinaciones
    raise NotImplementedError("Completa construir_prompt")
