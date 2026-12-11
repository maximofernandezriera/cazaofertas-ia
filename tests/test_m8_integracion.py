import json
import tempfile
import unittest
from pathlib import Path

from tests import DATOS


class Mision8Integracion(unittest.TestCase):
    """El gran final: tiendas reales (de práctica) + IA grabada + estado entre ejecuciones."""

    def ejecutar(self, estado, extra=()):
        import contextlib
        import io

        from cazaofertas.__main__ import main

        salida = io.StringIO()
        with contextlib.redirect_stdout(salida):
            codigo = main(["--offline", "--datos", str(DATOS), "--estado", str(estado), *extra])
        self.assertEqual(codigo, 0)
        return salida.getvalue()

    def test_primera_ejecucion_avisa_de_4_modelos(self):
        with tempfile.TemporaryDirectory() as d:
            out = self.ejecutar(Path(d) / "estado.json")
        self.assertIn("rechazado 'NIKE PEGASUS 41'", out)
        self.assertEqual(out.count("objetivo alcanzado"), 4)
        for linea in (
            "Asics Gel-Nimbus 26: 144.50 € en corremas",
            "Brooks Ghost 16: 119.90 € en runshop",
            "Hoka Clifton 9: 129.95 € en maratonia",
            "Saucony Ride 17: 134.90 € en maratonia",
        ):
            self.assertIn(linea, out)
        self.assertNotRegex(out, r"🏃 Nike Pegasus")

    def test_segunda_ejecucion_no_hace_spam(self):
        with tempfile.TemporaryDirectory() as d:
            ruta = Path(d) / "estado.json"
            self.ejecutar(ruta)
            out = self.ejecutar(ruta)
            estado = json.loads(ruta.read_text())
        self.assertIn("0 aviso(s)", out)
        self.assertEqual(len(estado["Brooks Ghost 16"]["historico"]), 2)
        self.assertEqual(estado["Brooks Ghost 16"]["ultimo_aviso"], 119.9)

    def test_rediseno_de_runshop_no_rompe_nada(self):
        with tempfile.TemporaryDirectory() as d:
            out = self.ejecutar(Path(d) / "estado.json", ["--rediseno"])
        self.assertIn("runshop: 6 productos válidos, 0 rechazados", out)
        self.assertEqual(out.count("objetivo alcanzado"), 4)

    def test_una_tienda_caida_no_tumba_el_ciclo(self):
        from cazaofertas.ciclo import cargar_objetivos, ejecutar_ciclo
        from cazaofertas.llm import LLMGrabado

        tiendas = {
            "runshop": DATOS / "tiendas" / "runshop.html",
            "fantasma": DATOS / "tiendas" / "no_existe.html",
        }
        with tempfile.TemporaryDirectory() as d:
            logs = []
            alertas, _ = ejecutar_ciclo(
                LLMGrabado(DATOS / "respuestas_llm"), tiendas, cargar_objetivos(DATOS / "objetivos.json"),
                Path(d) / "e.json", notificadores=(), log=logs.append,
            )
        self.assertTrue(any("fantasma" in l and "no se pudo" in l for l in logs))
        self.assertTrue(alertas)


if __name__ == "__main__":
    unittest.main()
