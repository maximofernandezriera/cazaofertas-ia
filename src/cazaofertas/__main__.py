"""Uso:  python -m cazaofertas [--offline | --ollama MODELO] [--rediseno] [--estado estado.json]"""

import argparse
import functools
import sys
from pathlib import Path

from .ciclo import cargar_objetivos, ejecutar_ciclo
from .llm import LLMGrabado, LLMOllama
from .notificar import notificar_consola, notificar_fichero, notificar_ntfy

TIENDAS = {
    "runshop": "runshop.html",
    "maratonia": "maratonia.html",
    "corremas": "corremas.html",
}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="cazaofertas", description="Vigilante de ofertas con IA")
    modo = ap.add_mutually_exclusive_group()
    modo.add_argument("--offline", action="store_true", help="usa respuestas LLM grabadas (por defecto)")
    modo.add_argument("--ollama", metavar="MODELO", help="usa un Ollama local, p. ej. llama3.2")
    ap.add_argument("--datos", default="datos", help="carpeta de datos (por defecto: datos)")
    ap.add_argument("--rediseno", action="store_true", help="RunShop estrena diseño web (runshop_v2.html)")
    ap.add_argument("--estado", default="estado.json", help="fichero de estado/histórico")
    ap.add_argument("--log-avisos", metavar="FICHERO", help="añade los avisos a este fichero")
    ap.add_argument("--ntfy", metavar="TEMA", help="envía los avisos al móvil con ntfy.sh")
    args = ap.parse_args(argv)

    datos = Path(args.datos)
    llm = LLMOllama(args.ollama) if args.ollama else LLMGrabado(datos / "respuestas_llm")
    tiendas = {n: datos / "tiendas" / f for n, f in TIENDAS.items()}
    if args.rediseno:
        tiendas["runshop"] = datos / "tiendas" / "runshop_v2.html"

    notificadores = [notificar_consola]
    if args.log_avisos:
        notificadores.append(functools.partial(notificar_fichero, ruta=args.log_avisos))
    if args.ntfy:
        notificadores.append(functools.partial(notificar_ntfy, tema=args.ntfy))

    ejecutar_ciclo(llm, tiendas, cargar_objetivos(datos / "objetivos.json"), args.estado, notificadores)
    return 0


if __name__ == "__main__":
    sys.exit(main())
