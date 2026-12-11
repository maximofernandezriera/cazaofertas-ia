# CazaOfertas IA: el vigilante que entiende las webs

> Cada 800 km hay que renovar las zapatillas de running. Y cada tres o cuatro meses toca visitar
> las mismas cuatro tiendas, día tras día, para ver cuál tiene el mejor precio. Un auténtico tostón.

Reto de Python para FP inspirado en el episodio *«Implementé un CAZADOR DE OFERTAS con IA»* de
[atareao](https://www.youtube.com/watch?v=fhPf4iYYo5Q). Construirás, paso a paso, un **vigilante de
ofertas** que lee tiendas online *entendiéndolas* (con un LLM) en lugar de depender de selectores CSS,
**comprueba lo que el LLM dice** y **te avisa solo cuando hay novedad**.

- ⏱️ 4–6 horas de clase (8 misiones + retos). Solo biblioteca estándar de Python 3.10+.
- ☁️ Funciona 100 % **offline** con tiendas de práctica y respuestas de LLM grabadas. Con Ollama es real.
- ✅ Cada misión tiene sus tests: sabes si vas bien sin esperar al profesor.

## La historia en 8 pasos

| # | Misión | Idea del vídeo | Archivo |
|---|--------|----------------|---------|
| 1 | Precios | `1.234,56 €`, `149.90 EUR`, `$1,234.56`: euros, dólares, puntos y comas | `precios.py` |
| – | Interludio | El scraping clásico se rompe cuando cambian una clase CSS (`precio-final` → `price--now`) | `clasico.py` (ya hecho) |
| 2 | Limpiar el HTML | No le pases 2 MB de código basura a un modelo local | `limpieza.py` |
| 3 | El prompt perfecto | Pedir un JSON estructurado, sin inventar | `prompt.py` |
| 4 | Entender al LLM | Los modelos hablan de más: markdown, `<think>`... | `extraccion.py` |
| 5 | Verificar | Los LLM alucinan: el modelo propone, tú compruebas | `extraccion.py` |
| 6 | Comparar tiendas | Mismo producto, nombres distintos; variantes y packs que no son lo mismo | `comparador.py` |
| 7 | El vigilante | Precio objetivo, estado entre ejecuciones y notificación sin spam | `vigilante.py` |
| 8 | Todo junto | Ejecución 24/7 (cada seis horas) | `python -m cazaofertas` |

## Empezar

**Google Colab (recomendado):** abre `notebooks/cazaofertas_ia_alumno.ipynb`
([abrir en Colab](https://colab.research.google.com/github/maximofernandezriera/cazaofertas-ia/blob/main/notebooks/cazaofertas_ia_alumno.ipynb)).

**En local (VS Code):**

```bash
git clone https://github.com/maximofernandezriera/cazaofertas-ia.git && cd cazaofertas-ia
python -m unittest discover -s tests -t .      # al principio fallan: ¡es lo esperado!
python -m unittest tests.test_m0_m1_clasico_precios.Mision1Precios -v
python -m cazaofertas                          # cuando termines todas las misiones
```

Lee `enunciado.md`, programa las funciones marcadas con `raise NotImplementedError` en `src/cazaofertas/`
y entrega `informe.md`.

## Mapa del repositorio

```text
enunciado.md        qué hay que hacer, criterios de evaluación y retos
informe.md          plantilla de entrega (preguntas de reflexión)
src/cazaofertas/    el paquete: esqueleto con las funciones que programas
datos/tiendas/      4 webs de práctica (≈150–220 KB cada una, con scripts, CSS y trampas)
datos/respuestas_llm/  respuestas grabadas de "LLMs" (sucias a propósito)
datos/objetivos.json   modelos vigilados y precio objetivo
tests/              un fichero de tests por misión
herramientas/       demos (scraping clásico, coste en tokens) y generadores
deploy/             systemd timer, cron y GitHub Actions para ejecutarlo cada 6 h
notebooks/          cuaderno guía para Colab
profesor/           soluciones, rúbrica y guía docente (¡no publicar al alumnado!)
```

## Para el profesorado

Lee `profesor/guia-profesorado.md`. Para publicar solo lo del alumnado: `python herramientas/exportar_alumno.py`
(crea un ZIP sin `profesor/`) o publica una copia del repositorio sin esa carpeta. Para verificar la
solución de referencia: `make test-solucion`.

## Licencia

MIT. Las tiendas, marcas y precios son ficticios y con fines didácticos.
