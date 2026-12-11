"""Genera src/ (esqueleto del alumnado) a partir de profesor/solucion/src.

Cada bloque
    # >>> SOLUCION: pista opcional
    ...código...
    # <<< SOLUCION
dentro de una función se sustituye por la pista y `raise NotImplementedError`.
Si el bloque está a nivel de módulo (sin sangría) se elimina por completo.

Uso:
    python herramientas/generar_alumno.py            # regenera src/
    python herramientas/generar_alumno.py --check    # falla si src/ está desactualizado
"""

import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = RAIZ / "profesor" / "solucion" / "src" / "cazaofertas"
DESTINO = RAIZ / "src" / "cazaofertas"
INICIO = re.compile(r"^(\s*)# >>> SOLUCION(?::\s*(.*))?$")
FIN = re.compile(r"^\s*# <<< SOLUCION\s*$")


def esqueleto(texto):
    salida, funcion, dentro = [], "la función", False
    for linea in texto.splitlines():
        d = re.match(r"\s*def (\w+)", linea)
        if d and not dentro:
            funcion = d.group(1)
        m = INICIO.match(linea)
        if m and not dentro:
            dentro, sangria, pista = True, m.group(1), m.group(2)
            if sangria:
                if pista:
                    salida.append(f"{sangria}# PISTA: {pista}")
                salida.append(f'{sangria}raise NotImplementedError("Completa {funcion}")')
            continue
        if dentro:
            if FIN.match(linea):
                dentro = False
            continue
        salida.append(linea)
    resultado = "\n".join(salida) + "\n"
    return re.sub(r"\n{4,}", "\n\n\n", resultado)


def generar():
    return {f.name: esqueleto(f.read_text(encoding="utf-8")) for f in sorted(ORIGEN.glob("*.py"))}


def main():
    archivos = generar()
    if "--check" in sys.argv:
        actuales = {f.name: f.read_text(encoding="utf-8") for f in DESTINO.glob("*.py")}
        if actuales != archivos:
            print("src/ está desactualizado: ejecuta python herramientas/generar_alumno.py")
            return 1
        return 0
    if DESTINO.exists():
        shutil.rmtree(DESTINO)
    DESTINO.mkdir(parents=True)
    for nombre, contenido in archivos.items():
        (DESTINO / nombre).write_text(contenido, encoding="utf-8")
    print(f"Esqueleto generado en {DESTINO.relative_to(RAIZ)} ({len(archivos)} módulos)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
