import unittest

from tests import DATOS

PAGINA = "ASICS Gel-Nimbus\n144,50 €\n219,95 €\nPack\n1.299,00 €\nCuota 3 de 48,17 €\nOferta 20 €"


class Mision4ExtraerJson(unittest.TestCase):
    def setUp(self):
        from cazaofertas.extraccion import RespuestaInvalida, extraer_json

        self.f, self.Error = extraer_json, RespuestaInvalida

    def test_array_limpio(self):
        self.assertEqual(self.f('[{"a": 1}, {"a": 2}]'), [{"a": 1}, {"a": 2}])

    def test_bloque_markdown_y_charla(self):
        r = 'Claro, aquí tienes:\n```json\n[{"nombre": "x [raro]"}]\n```\n¿Algo más?'
        self.assertEqual(self.f(r), [{"nombre": "x [raro]"}])

    def test_think_de_deepseek(self):
        r = '<think>Quizá sea [esto] o {aquello}</think>\n[{"a": 1}]'
        self.assertEqual(self.f(r), [{"a": 1}])

    def test_objeto_suelto_se_convierte_en_lista(self):
        self.assertEqual(self.f('Resultado: {"a": 1} fin'), [{"a": 1}])

    def test_texto_antes_con_corchetes_falsos(self):
        self.assertEqual(self.f('Ver [nota 1] abajo\n[{"a": 1}]'), [{"a": 1}])

    def test_sin_json_lanza_error(self):
        for malo in ["", "Lo siento, no puedo ayudarte.", "[{roto", None]:
            with self.subTest(malo=malo), self.assertRaises(self.Error):
                self.f(malo)

    def test_grabaciones_reales(self):
        for nombre in ("runshop", "maratonia", "corremas"):
            texto = (DATOS / "respuestas_llm" / f"{nombre}.txt").read_text(encoding="utf-8")
            self.assertGreaterEqual(len(self.f(texto)), 5, nombre)


class Mision5Validacion(unittest.TestCase):
    def setUp(self):
        from cazaofertas.extraccion import ProductoInvalido, validar_producto

        self.v, self.Error = validar_producto, ProductoInvalido

    def test_producto_correcto_normalizado(self):
        r = self.v({"nombre": " ASICS Gel-Nimbus ", "precio_actual": 144.5, "precio_anterior": 219.95, "disponible": True, "url": "/a"}, PAGINA)
        self.assertEqual(r, {"nombre": "ASICS Gel-Nimbus", "precio_actual": 144.5, "precio_anterior": 219.95, "disponible": True, "url": "/a"})

    def test_precios_como_texto(self):
        r = self.v({"nombre": "x", "precio_actual": "144,50 €", "precio_anterior": "219,95 €"}, PAGINA)
        self.assertEqual((r["precio_actual"], r["precio_anterior"]), (144.5, 219.95))

    def test_alucinacion_rechazada(self):
        with self.assertRaisesRegex(self.Error, "alucina"):
            self.v({"nombre": "x", "precio_actual": 99.0}, PAGINA)

    def test_numero_parcial_no_vale(self):
        # 44,50 está dentro de "144,50" pero NO es un precio de la página
        with self.assertRaises(self.Error):
            self.v({"nombre": "x", "precio_actual": 44.5}, PAGINA)
        with self.assertRaises(self.Error):
            self.v({"nombre": "x", "precio_actual": 299.0}, PAGINA)

    def test_miles_y_enteros(self):
        self.assertEqual(self.v({"nombre": "x", "precio_actual": 1299.0}, PAGINA)["precio_actual"], 1299.0)
        self.assertEqual(self.v({"nombre": "x", "precio_actual": 20}, PAGINA)["precio_actual"], 20.0)

    def test_campos_obligatorios_y_tipos(self):
        malos = [
            {"precio_actual": 144.5},
            {"nombre": "", "precio_actual": 144.5},
            {"nombre": "x"},
            {"nombre": "x", "precio_actual": "gratis"},
            {"nombre": "x", "precio_actual": -144.5},
            {"nombre": "x", "precio_actual": 0},
            {"nombre": "x", "precio_actual": 144.5, "precio_anterior": "??"},
            {"nombre": "x", "precio_actual": True},
            "no soy un dict",
            None,
        ]
        for m in malos:
            with self.subTest(m=m), self.assertRaises(self.Error):
                self.v(m, PAGINA)

    def test_disponible(self):
        base = {"nombre": "x", "precio_actual": 144.5}
        self.assertTrue(self.v(base, PAGINA)["disponible"])
        self.assertFalse(self.v({**base, "disponible": "no"}, PAGINA)["disponible"])
        self.assertTrue(self.v({**base, "disponible": "Sí"}, PAGINA)["disponible"])
        self.assertFalse(self.v({**base, "disponible": False}, PAGINA)["disponible"])


class Mision45Pipeline(unittest.TestCase):
    def test_pipeline_con_llm_grabado(self):
        from cazaofertas.extraccion import extraer_productos
        from cazaofertas.llm import LLMGrabado

        llm = LLMGrabado(DATOS / "respuestas_llm")
        casos = {"runshop": (6, 0), "maratonia": (5, 0), "corremas": (5, 1)}
        for tienda, (validos, rechazados) in casos.items():
            html = (DATOS / "tiendas" / f"{tienda}.html").read_text(encoding="utf-8")
            v, r = extraer_productos(html, tienda, llm)
            with self.subTest(tienda=tienda):
                self.assertEqual((len(v), len(r)), (validos, rechazados))
        self.assertIn("alucina", r[0][1])
        self.assertIn("PEGASUS", r[0][0]["nombre"])


if __name__ == "__main__":
    unittest.main()
