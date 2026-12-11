# Guía del profesorado

## Origen y narrativa

Basado en el episodio 813 de atareao, *«Implementé un CAZADOR DE OFERTAS con IA»*. La narrativa del
vídeo se convierte en la narrativa del reto:

| Capítulo del vídeo | Dónde aparece en el reto |
|---|---|
| Para qué sirve extraer datos (zapatillas cada 800 km) | Historia del enunciado y datos (5 modelos de running) |
| El talón de Aquiles del scraping tradicional | Interludio: `clasico.py` + `runshop_v2.html` (mismas ofertas, otras clases CSS) |
| La revolución de la IA: entender la web sin saber HTML | Todo el pipeline; el LLM no sabe de selectores |
| Selectores rotos y webs dinámicas | Tres webs con estructuras distintas (tarjetas, tabla, precio partido en `span`) |
| Cuándo clásico vs. IA; comparación de costes | `informe.md` §6 y `coste_paginas.py` |
| Llama, Qwen, Mistral, DeepSeek | Reto Ollama; grabación con `<think>` (estilo R1) |
| Limpieza del HTML antes del modelo | Misión 2 (99 % de reducción) |
| El prompt perfecto para un JSON estructurado | Misión 3 |
| Comparativa en paralelo entre tiendas | Misión 6 |
| Vigilante 24/7 con systemd timers | Misión 7–8 y `deploy/` |
| Mejoras para evitar bloqueos | Informe §8 (ética) y reto «tiendas cambiantes» |

Lo que el vídeo **no** cuenta y el reto añade: validar al LLM (alucinaciones), inyección de prompt,
estado/antispam del vigilante, tests automáticos, y una versión offline reproducible en clase.

## Temporización sugerida (6 h)

| Bloque | Min | Contenido |
|---|---:|---|
| Presentación | 20 | Historia + demo `python -m cazaofertas` con la solución; ver el rediseño |
| M1 Precios | 40 | Debate: ¿es `1.234` mil o uno coma doscientos? |
| Interludio | 20 | Ejecutar `demo_clasico.py`; discusión del fallo silencioso |
| M2 Limpieza | 45 | Pedir que predigan la reducción antes de medirla |
| M3 Prompt | 30 | Comparar prompts de distintos grupos con Ollama si hay |
| M4–M5 | 70 | El momento «¡el LLM se inventó un precio!» |
| M6 Comparador | 40 | |
| M7–M8 | 50 | Discutir el spam; mostrar systemd/Actions |
| Retos / informe | 45+ | |

## Cómo usar la solución

```bash
make test-solucion      # 49 tests contra profesor/solucion
make test               # contra el esqueleto (deben fallar hasta que el alumnado programe)
make alumnado           # ZIP sin profesor/
make esqueleto          # regenera src/ desde la solución (marcas "SOLUCION")
```

**Importante:** `src/` se **genera** desde `profesor/solucion/src` (bloques `# >>> SOLUCION` / `# <<< SOLUCION`).
Si cambias algo en la solución, ejecuta `make esqueleto` (el CI lo comprueba).

## Para publicar al alumnado

Opciones: (a) `make alumnado` y subir el ZIP al aula virtual; (b) crear un repositorio de clase sin la carpeta
`profesor/`; (c) usar *template repository* con una rama `alumnado` sin esa carpeta.

## Respuestas orientativas del informe

- **Interludio a/b:** 0 productos y ningún error. Un fallo silencioso es peor: se confunde «no hay ofertas» con «el scraper está ciego».
- **4a:** `NIKE PEGASUS 41` en `corremas.txt`: 99.00 €, que no está en la página (112,00 €). Se detecta en `validar_producto`.
- **4b:** Cuotas («o 3 cuotas de 46,63 €»), envío («3,99 €») o el precio del pack aparecen en el texto y colarían como precio de un producto equivocado. Defensas: prompt explícito, comparar con `precio_anterior`, límites de cordura (p. ej. ±50 % de la mediana), validar contra un segundo extractor.
- **4c:** Instrucciones ocultas en datos que el modelo trata como órdenes. Defensas: eliminar contenido oculto (M2) y delimitar la página como *datos* (M3); además la validación (M5) rechazaría un `0.01` que no aparece en el texto.
- **5:** Respuestas abiertas; esperable: Nimbus 26 en CorreMás (144,50 €); ojo con los gastos de envío de 3,99 € (RunShop/MaratonIA no los muestran).
- **6:** Clásico: barato y rápido pero frágil; LLM local: gratis, privado, más lento y con peor precisión; LLM nube: mejor calidad, coste por token y datos que salen de tu máquina.

## Ollama real (opcional)

```bash
ollama pull llama3.2
python -m cazaofertas --ollama llama3.2 --estado /tmp/e.json
```

Con modelos pequeños es normal que algún producto se rechace: es el objetivo didáctico (la validación funciona).
Si el modelo no devuelve JSON, el ciclo continúa y la tienda queda registrada como «no se pudo procesar».

## Trampas deliberadas en los datos

| Dónde | Trampa |
|---|---|
| `runshop` | `Gel-Nimbus 25` (modelo anterior, más barato), `Ghost 16 GTX` (variante más barata) |
| `runshop_v2` | Rediseño total + instrucción oculta `display:none` para asistentes de IA |
| `maratonia` | `149.90 EUR` (punto decimal), Pegasus agotado a 99,99 €, tabla en vez de tarjetas, grabación con `<think>` y precios como texto |
| `corremas` | Precio partido en dos `span`, cuotas y envío como distractores, pack de 2 pares, grabación con alucinación |

## Cambiar precios o añadir tiendas

Edita `herramientas/generar_tiendas.py` y ejecútalo; si cambian los resultados esperados, actualiza `tests/test_m8_integracion.py`.
