# Rúbrica (100 puntos)

| Criterio | Insuficiente | Suficiente | Excelente | Pts |
|---|---|---|---|---:|
| M1–M3 | <50 % tests | Todos los tests, código difícil de leer | Tests + funciones cortas con nombres claros | 20 |
| M4–M5 | `extraer_json` frágil (solo `json.loads`) | Tests en verde | Tests + errores con motivo legible; sin falsos positivos | 20 |
| M6–M7 | Compara con `in` sobre cadenas | Tests en verde | Tests + casos límite razonados (empates, 0,01 €) | 20 |
| M8 | No ejecuta | Ejecuta, avisa 4 y 0 | Además funciona con `--rediseno` y explica por qué | 10 |
| Informe | Respuestas genéricas o copiadas | Responde con corrección | Razona con ejemplos de sus propias ejecuciones | 20 |
| Reto | No hecho | Funciona | Funciona y lo mide/compara (tokens, aciertos, tiempo) | 10 |

**Banderas rojas:** el alumno no sabe explicar su `limpiar_precio`; hay valores del test «hardcodeados»;
se modificaron los tests o los datos para que pasen.

**Descuentos:** −10 si usa librerías externas; −5 por commit de `estado.json` o credenciales (ntfy, tokens).
