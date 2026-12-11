# Informe de entrega

**Nombre:** …  **Grupo:** …  **Retos realizados:** …

## 1. Tests

Pega la salida de `python -m unittest discover -s tests -t . 2>&1 | tail -5`:

```text

```

## 2. Interludio: scraping clásico

a) Con el rediseño de RunShop, ¿cuántos productos devolvió el scraper clásico? ¿Dio algún error?

b) ¿Por qué es peor un scraper que falla *en silencio* que uno que lanza una excepción?

c) Si tuvieras 30 tiendas, ¿cuántos diccionarios de selectores tendrías que mantener?

## 3. Limpieza y coste

Pega la salida de `python herramientas/coste_paginas.py`. ¿Qué porcentaje de contenido eliminaste y qué
ventajas tiene hacerlo antes de llamar a un LLM (tiempo, coste, alucinaciones)?

## 4. Confiar en un LLM

a) ¿Qué precio se inventó la respuesta grabada de CorreMás y cómo lo detectó tu validación?

b) Tu validación comprueba que el precio *aparece* en la página. Pon un caso en que un precio falso **sí**
   aparece en la página y la validación no lo cazaría (pista: cuotas, envíos, packs…).

c) Explica con tus palabras qué es una inyección de prompt y qué dos defensas de este proyecto la frenan.

## 5. Decisión de compra

Mira la salida del vigilante. ¿Qué zapatillas comprarías hoy y por qué? ¿Qué falta por mirar además del
precio (envío, devoluciones, fecha de fabricación…)?

## 6. Clásico vs. IA

Rellena la tabla con tu opinión argumentada (1–3 líneas por celda):

| | Scraping clásico | Scraping con LLM local | Scraping con LLM en la nube |
|---|---|---|---|
| Coste | | | |
| Velocidad | | | |
| Robustez ante rediseños | | | |
| Privacidad | | | |
| Cuándo lo elegiría | | | |

## 7. Reto realizado

Qué reto elegiste, qué problemas encontraste y qué aprendiste.

## 8. Ética y buenas maneras

¿Qué debes comprobar antes de hacer scraping de una tienda real (`robots.txt`, condiciones de uso,
frecuencia de peticiones)? ¿Por qué ejecutarlo cada 6 horas y no cada segundo?
