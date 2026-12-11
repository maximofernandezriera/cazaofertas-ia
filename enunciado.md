# Enunciado · CazaOfertas IA

## La historia

Eres corredor aficionado. Cada ~800 km necesitas zapatillas nuevas y quieres **el mejor precio de cinco
modelos** que te van bien. Tres tiendas venden esos modelos, cada una con su web, sus formatos de precio
y sus manías. Mirar las tres cada día es una pérdida de tiempo. Así que vas a automatizarlo.

El primer intento de todo programador es el **scraping clásico**: buscar en el HTML la etiqueta exacta
donde la tienda pone el precio. Funciona de maravilla… hasta que el diseñador cambia una clase CSS y tu
script se rompe (o peor, deja de ver productos *sin avisar*). Además hay webs dinámicas, tests A/B…
y mantenimiento infinito: un selector distinto por tienda.

La alternativa moderna: darle a un **modelo de lenguaje** el texto de la página y pedirle que *entienda*
qué es el nombre, el precio y la disponibilidad, venga como venga. A un LLM le da igual si el precio está
en un `div`, un `span` o una tabla, o si se escribe `159,95 €` o `149.90 EUR`.

Pero un LLM **no es magia**: se atraganta con 200 KB de HTML, responde con charla alrededor del JSON,
a veces **se inventa datos** y puede obedecer instrucciones escondidas en la propia web. Tu trabajo es
rodearlo de ingeniería para poder fiarte de él.

## Lo que construyes

```text
 tienda.html ──► limpiar ──► prompt ──► LLM ──► extraer JSON ──► validar ──┐
 (200 KB)       (0,5 KB)                (sucio)                  (¡verificar!)│
                                                                             ▼
        notificar ◄── alertas sin spam ◄── comparar tiendas ◄── productos fiables
```

## Misiones

Cada misión se supera cuando pasan sus tests. Hazlas en orden.

1. **Precios** (`precios.py`). `limpiar_precio` entiende `1.234,56 €`, `149.90 EUR`, `$1,234.56`,
   `1 234,56 €` (con espacio duro), `59 €`… y rechaza lo que no es un precio con `ValueError`.
   `calcular_descuento` da el % real de bajada (0 si no baja).
   *Pista: `1.234` son miles pero `149.90` no. ¿Cómo distingues?*
2. **Limpiar el HTML** (`limpieza.py`). Quedarte con el texto visible: sin `script`, `style`, `svg`,
   comentarios, menú ni pie, **sin elementos ocultos**, con los enlaces como `[texto](url)`. Los `<span>`
   contiguos se pegan (`144` + `,50`). Mide la reducción con `python herramientas/coste_paginas.py`.
3. **El prompt** (`prompt.py`). Rol, esquema JSON, reglas anti-invención y delimitadores. La página se trata
   como *datos*, nunca como órdenes.
4. **Entender al LLM** (`extraer_json`). Tolera ```` ```json ````, charla antes/después y `<think>…</think>`.
5. **Verificar** (`validar_producto`). Normaliza tipos y rechaza lo que no cuadra, **incluido cualquier precio
   que no aparezca en la página** (alucinación). Una de las respuestas grabadas se inventa uno.
6. **Comparar tiendas** (`comparador.py`). `coincide` casa «Gel-Nimbus 26 - ASICS» con «ASICS GEL-NIMBUS 26»
   pero no con «Nimbus 25», «Nimbus 260», la versión GTX ni un pack. `mejores_ofertas` elige el más barato
   *disponible*.
7. **El vigilante** (`detectar_alertas`). Avisa si el precio ≤ objetivo, pero **no repite** aviso salvo que
   baje más. (Un vigilante pesado se silencia y deja de servir.)
8. **Todo junto.** `python -m cazaofertas` debe avisar de 4 modelos; la segunda vez, de ninguno;
   y con `--rediseno` (RunShop cambia de web) debe seguir funcionando igual.

### Interludio (entre 1 y 2): sufre el scraping clásico

Con la Misión 1 hecha, ejecuta `python herramientas/demo_clasico.py`. Funciona con la web original de
RunShop y devuelve **0 productos y ningún error** con el rediseño. Responde en `informe.md`.

## Qué verás por el camino

- Cuánto reduce el coste (tokens) limpiar el HTML antes de llamar al modelo.
- Por qué el «JSON del LLM» no es un dato: es una *propuesta* que hay que validar.
- Qué es una **inyección de prompt**: `runshop_v2.html` esconde una instrucción para asistentes de IA.
- Por qué un sistema 24/7 necesita *estado* (JSON con histórico y último aviso).

## Retos (elige al menos uno)

| Reto | Dificultad |
|------|-----------|
| **Ollama real:** instala [Ollama](https://ollama.com), `ollama pull llama3.2` y ejecuta `python -m cazaofertas --ollama llama3.2`. Compara con `qwen2.5` o `mistral`: ¿cuántos productos rechaza tu validación? | ⭐⭐ |
| **Tu tienda:** crea `datos/tiendas/tutienda.html` con un diseño nuevo (tabla, tarjetas, lo que quieras), grábale una respuesta o usa Ollama, y añádela a `TIENDAS` en `__main__.py`. | ⭐⭐ |
| **Push al móvil:** `--ntfy un-tema-secreto-tuyo` con la app [ntfy](https://ntfy.sh). | ⭐ |
| **24/7:** programa el vigilante cada 6 h con el *timer de systemd*, cron o GitHub Actions (`deploy/`). | ⭐⭐ |
| **Defensa en profundidad:** invéntate 3 prompts de inyección y comprueba cuáles esquivan tu limpieza. ¿Y tu validación? | ⭐⭐⭐ |
| **Tiendas cambiantes:** si una tienda devuelve 0 productos válidos varios ciclos seguidos, avisa de que «quizá está caída o bloqueando». | ⭐⭐ |
| **Selector vs. IA:** programa un scraper clásico para `corremas.html` (precio partido en dos `span`). Mide cuánto te costó frente a la IA. | ⭐⭐ |
| **Coste:** con `coste_paginas.py` estima el gasto mensual en una API de pago para 20 tiendas cada 6 h, con y sin limpieza. | ⭐ |

## Reglas

- Solo biblioteca estándar. Nada de `pandas`, `beautifulsoup`, `requests`… (las librerías vienen después de entender el problema).
- No toques `datos/` ni `tests/` salvo para tus retos (añade, no borres).
- Puedes usar un asistente de IA para **entender** (¡es el tema!), pero tienes que poder explicar cada función.

## Evaluación (100 puntos)

| Criterio | Pts |
|----------|----:|
| Misiones 1–3 con tests en verde | 20 |
| Misiones 4–5 con tests en verde | 20 |
| Misiones 6–7 con tests en verde | 20 |
| Misión 8 (ciclo completo, sin spam, rediseño) | 10 |
| `informe.md`: respuestas razonadas | 20 |
| Un reto completado y explicado | 10 |

Detalle en `profesor/rubrica.md`.

## Entrega

Tu repositorio con el código, `informe.md` rellenado y la salida de `python -m cazaofertas` pegada en él.
