import unittest


def prod(nombre, precio, anterior=None, disponible=True, url=None):
    return {"nombre": nombre, "precio_actual": precio, "precio_anterior": anterior, "disponible": disponible, "url": url}


NIMBUS = {"modelo": "Asics Gel-Nimbus 26", "palabras": ["asics", "nimbus", "26"], "excluir": ["pack"], "precio_objetivo": 150.0}
GHOST = {"modelo": "Brooks Ghost 16", "palabras": ["brooks", "ghost", "16"], "excluir": ["gtx", "pack"], "precio_objetivo": 120.0}


class Mision6Comparador(unittest.TestCase):
    def test_normalizar(self):
        from cazaofertas.comparador import normalizar

        self.assertEqual(normalizar("Gel-Nimbus 26 (Hombre)"), "gel nimbus 26 hombre")
        self.assertEqual(normalizar("ZAPATILLAS Maratón Ñandú"), "zapatillas maraton nandu")

    def test_coincide_con_nombres_distintos(self):
        from cazaofertas.comparador import coincide

        for nombre in ["ASICS Gel-Nimbus 26 Hombre", "Gel-Nimbus 26 - ASICS", "ASICS GEL-NIMBUS 26"]:
            with self.subTest(nombre=nombre):
                self.assertTrue(coincide(nombre, NIMBUS))

    def test_no_coincide_con_otros_modelos(self):
        from cazaofertas.comparador import coincide

        for nombre in ["ASICS Gel-Nimbus 25 (modelo anterior)", "Asics Nimbus 260", "Gel-Nimbus 26", "PACK 2 pares ASICS Gel-Nimbus 26"]:
            with self.subTest(nombre=nombre):
                self.assertFalse(coincide(nombre, NIMBUS))

    def test_excluir_variantes(self):
        from cazaofertas.comparador import coincide

        self.assertTrue(coincide("Brooks Ghost 16", GHOST))
        self.assertFalse(coincide("Brooks Ghost 16 GTX", GHOST))
        self.assertFalse(coincide("PACK 2 pares Brooks Ghost 16", GHOST))

    def test_mejor_oferta_ignora_agotados_y_elige_el_mas_barato(self):
        from cazaofertas.comparador import mejores_ofertas

        tiendas = {
            "b": [prod("Brooks Ghost 16", 119.9, 149.9, url="/b")],
            "a": [prod("Brooks Ghost 16", 99.0, disponible=False), prod("Brooks Ghost 16 GTX", 80.0), prod("Brooks Ghost 16", 125.0, url="/a")],
        }
        r = mejores_ofertas(tiendas, [GHOST, NIMBUS])
        self.assertEqual(list(r), ["Brooks Ghost 16"])  # Nimbus no tiene ningún disponible
        m = r["Brooks Ghost 16"]
        self.assertEqual((m["tienda"], m["precio_actual"], m["url"], m["precio_objetivo"]), ("b", 119.9, "/b", 120.0))
        self.assertEqual(m["descuento"], 20.01)
        self.assertEqual(m["ranking"], [("b", 119.9), ("a", 125.0)])

    def test_empate_gana_orden_alfabetico(self):
        from cazaofertas.comparador import mejores_ofertas

        tiendas = {"zeta": [prod("Brooks Ghost 16", 100.0)], "alfa": [prod("Brooks Ghost 16", 100.0)]}
        self.assertEqual(mejores_ofertas(tiendas, [GHOST])["Brooks Ghost 16"]["tienda"], "alfa")


class Mision7Vigilante(unittest.TestCase):
    def mejores(self, precio, objetivo=150.0):
        return {"Nimbus": {"tienda": "t", "precio_actual": precio, "precio_objetivo": objetivo, "url": "/u"}}

    def test_no_avisa_si_no_llega_al_objetivo(self):
        from cazaofertas.vigilante import detectar_alertas

        self.assertEqual(detectar_alertas(self.mejores(150.01), {}), [])

    def test_el_limite_cuenta(self):
        from cazaofertas.vigilante import detectar_alertas

        (a,) = detectar_alertas(self.mejores(150.0), {})
        self.assertEqual(a, {"modelo": "Nimbus", "tienda": "t", "precio": 150.0, "objetivo": 150.0, "url": "/u", "motivo": "objetivo"})

    def test_no_repite_aviso(self):
        from cazaofertas.vigilante import detectar_alertas

        estado = {"Nimbus": {"ultimo_aviso": 149.0}}
        self.assertEqual(detectar_alertas(self.mejores(149.0), estado), [])
        self.assertEqual(detectar_alertas(self.mejores(149.5), estado), [])  # ha subido: silencio
        self.assertEqual(detectar_alertas(self.mejores(148.995), estado), [])  # menos de 1 céntimo

    def test_avisa_si_baja_mas(self):
        from cazaofertas.vigilante import detectar_alertas

        (a,) = detectar_alertas(self.mejores(139.0), {"Nimbus": {"ultimo_aviso": 149.0}})
        self.assertEqual(a["motivo"], "nuevo_minimo")

    def test_modelo_con_estado_sin_aviso_previo(self):
        from cazaofertas.vigilante import detectar_alertas

        (a,) = detectar_alertas(self.mejores(100.0), {"Nimbus": {"historico": []}})
        self.assertEqual(a["motivo"], "objetivo")

    def test_orden_por_modelo(self):
        from cazaofertas.vigilante import detectar_alertas

        m = {k: {"tienda": "t", "precio_actual": 1.0, "precio_objetivo": 2.0, "url": None} for k in ("b", "a")}
        self.assertEqual([a["modelo"] for a in detectar_alertas(m, {})], ["a", "b"])


if __name__ == "__main__":
    unittest.main()
