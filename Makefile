PY ?= python3

.PHONY: test test-solucion esqueleto alumnado notebook tiendas demo

test:             ## tests contra src/ (esqueleto del alumnado)
	$(PY) -m unittest discover -s tests -t .

test-solucion:    ## tests contra la solución de referencia
	CAZA_SOLUCION=1 $(PY) -m unittest discover -s tests -t .

esqueleto:        ## regenera src/ desde la solución
	$(PY) herramientas/generar_alumno.py

alumnado:         ## ZIP sin la carpeta profesor/
	$(PY) herramientas/exportar_alumno.py

notebook:
	$(PY) herramientas/generar_notebook.py

tiendas:          ## regenera tiendas HTML y respuestas LLM grabadas
	$(PY) herramientas/generar_tiendas.py

demo:             ## ejecuta el vigilante con la solución
	CAZA_SOLUCION=1 PYTHONPATH=profesor/solucion/src $(PY) -m cazaofertas --estado /tmp/cazaofertas-demo.json
