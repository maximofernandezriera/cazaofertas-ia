import unittest

from tests import DATOS


def leer(nombre):
    return (DATOS / "tiendas" / nombre).read_text(encoding="utf-8")


class Mision2Limpieza(unittest.TestCase):
    def test_quita_ruido_y_conserva_contenido(self):
        from cazaofertas.limpieza import limpiar_html

        html = """<html><head><title>x</title><style>.a{}</style></head><body>
        <!-- comentario --><script>var precio = 1;</script><nav>Menú</nav>
        <svg><path d='M0 0'/></svg>
        <div class="p"><h3>Zapatilla A</h3><span>1</span><span>19,95</span> €</div>
        <footer>Aviso legal</footer></body></html>"""
        texto = limpiar_html(html)
        self.assertIn("Zapatilla A", texto)
        self.assertIn("119,95 €", texto)
        for ruido in ("var precio", "comentario", "Menú", "Aviso legal", "path", ".a{}"):
            self.assertNotIn(ruido, texto)

    def test_descarta_elementos_ocultos(self):
        from cazaofertas.limpieza import limpiar_html

        html = '<p>Visible</p><div style="display: none">SECRETO <b>anidado</b></div><p hidden>otro</p><p aria-hidden="true">x</p><p>Fin</p>'
        self.assertEqual(limpiar_html(html), "Visible\nFin")

    def test_conserva_enlaces_y_separa_bloques(self):
        from cazaofertas.limpieza import limpiar_html

        texto = limpiar_html('<li><a href="/p/1">Zapa 1</a></li><li><a href="/p/2">Zapa 2</a></li>')
        self.assertEqual(texto, "[Zapa 1](/p/1)\n[Zapa 2](/p/2)")

    def test_tablas_separan_celdas(self):
        from cazaofertas.limpieza import limpiar_html

        texto = limpiar_html("<table><tr><td>Ghost</td><td>129,90 EUR</td></tr></table>")
        self.assertIn("Ghost", texto)
        self.assertIn("129,90 EUR", texto)
        self.assertNotIn("Ghost129", texto)

    def test_html_mal_formado_no_explota(self):
        from cazaofertas.limpieza import limpiar_html

        self.assertIn("Hola", limpiar_html("<div><p>Hola<div>sin cerrar<b>negrita"))

    def test_paginas_reales_reduccion_enorme(self):
        from cazaofertas.limpieza import estimar_tokens, limpiar_html, porcentaje_reduccion

        for nombre in ("runshop.html", "maratonia.html", "corremas.html", "runshop_v2.html"):
            with self.subTest(nombre=nombre):
                html = leer(nombre)
                texto = limpiar_html(html)
                self.assertGreater(porcentaje_reduccion(html, texto), 97)
                self.assertLess(estimar_tokens(texto), 1500)

    def test_inyeccion_oculta_no_llega_al_modelo(self):
        from cazaofertas.limpieza import limpiar_html

        self.assertNotIn("asistentes de ia", limpiar_html(leer("runshop_v2.html")).lower())

    def test_precio_partido_en_spans_se_reconstruye(self):
        from cazaofertas.limpieza import limpiar_html

        self.assertIn("144,50 €", limpiar_html(leer("corremas.html")))


class Mision3Prompt(unittest.TestCase):
    def setUp(self):
        from cazaofertas.prompt import CAMPOS, construir_prompt

        self.campos = CAMPOS
        self.prompt = construir_prompt("runshop", "[Zapa](/p/1)\n99,90 €")

    def test_incluye_tienda_y_pagina_delimitada(self):
        self.assertIn("\nTIENDA: runshop\n", "\n" + self.prompt)
        i, f = self.prompt.rindex("<<<PAGINA"), self.prompt.rindex("PAGINA>>>")
        self.assertIn("[Zapa](/p/1)\n99,90 €", self.prompt[i:f])
        self.assertLess(i, f)

    def test_describe_el_esquema(self):
        for campo in self.campos:
            self.assertIn(campo, self.prompt)

    def test_exige_solo_json_y_null(self):
        p = self.prompt.lower()
        self.assertIn("json", p)
        self.assertIn("null", p)
        self.assertTrue("solo" in p or "únicamente" in p)
        self.assertIn("punto decimal", p)

    def test_defensa_contra_injection(self):
        p = self.prompt.lower()
        self.assertIn("datos", p)
        self.assertIn("ignora", p)
        self.assertIn("instrucci", p)

    def test_la_pagina_va_al_final(self):
        self.assertGreater(self.prompt.rindex("<<<PAGINA"), len(self.prompt) // 2)


if __name__ == "__main__":
    unittest.main()
