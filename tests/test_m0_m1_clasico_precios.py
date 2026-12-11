import unittest

from tests import DATOS


class Mision0Clasico(unittest.TestCase):
    """Misión 0 (sin programar): comprueba cuánto dura el scraping clásico cuando la web cambia."""

    def test_clasico_funciona_con_el_diseno_original(self):
        from cazaofertas.clasico import extraer_clasico

        html = (DATOS / "tiendas" / "runshop.html").read_text(encoding="utf-8")
        productos = extraer_clasico(html, "runshop")
        self.assertEqual(len(productos), 6)
        self.assertEqual(productos[0]["precio_actual"], 159.95)

    def test_clasico_se_rompe_con_el_rediseno(self):
        from cazaofertas.clasico import extraer_clasico

        html = (DATOS / "tiendas" / "runshop_v2.html").read_text(encoding="utf-8")
        self.assertEqual(extraer_clasico(html, "runshop"), [], "¡el scraper no avisa de que está ciego!")


class Mision1Precios(unittest.TestCase):
    def test_limpiar_precio_formatos(self):
        from cazaofertas.precios import limpiar_precio

        casos = {
            "1.234,56 €": 1234.56,
            "149.90 EUR": 149.9,
            "129,90 EUR": 129.9,
            "$1,234.56": 1234.56,
            "1 234,56 €": 1234.56,
            "1\u00a0234,56\u00a0€": 1234.56,
            "59 €": 59.0,
            "€ 59,5": 59.5,
            "  45,50 €  ": 45.5,
            "1.234 €": 1234.0,
            "1.234.567,89": 1234567.89,
            "0,99": 0.99,
        }
        for texto, esperado in casos.items():
            with self.subTest(texto=texto):
                self.assertEqual(limpiar_precio(texto), esperado)

    def test_limpiar_precio_invalidos(self):
        from cazaofertas.precios import limpiar_precio

        for malo in ["", "gratis", "abc €", "-5,00 €", None, 12.5, "1,2,3x", "€"]:
            with self.subTest(malo=malo), self.assertRaises(ValueError):
                limpiar_precio(malo)

    def test_calcular_descuento(self):
        from cazaofertas.precios import calcular_descuento

        self.assertEqual(calcular_descuento(80, 100), 20.0)
        self.assertEqual(calcular_descuento(159.95, 219.95), 27.28)
        self.assertEqual(calcular_descuento(100, 100), 0.0)
        self.assertEqual(calcular_descuento(120, 100), 0.0)
        self.assertEqual(calcular_descuento(50, None), 0.0)
        self.assertEqual(calcular_descuento(50, 0), 0.0)


if __name__ == "__main__":
    unittest.main()
