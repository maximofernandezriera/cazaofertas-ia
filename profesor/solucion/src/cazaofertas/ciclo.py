"""Ciclo completo del vigilante: tiendas -> IA -> comparar -> alertas -> notificar -> estado."""

import json
from pathlib import Path

from .comparador import mejores_ofertas, tabla_comparativa
from .extraccion import RespuestaInvalida, extraer_productos
from .notificar import notificar_consola, notificar_fichero, notificar_ntfy
from .vigilante import actualizar_estado, cargar_estado, detectar_alertas, guardar_estado


def cargar_objetivos(ruta):
    return json.loads(Path(ruta).read_text(encoding="utf-8"))["objetivos"]


def ejecutar_ciclo(llm, tiendas, objetivos, ruta_estado, notificadores=(notificar_consola,), log=print):
    """Una ejecución del vigilante (lo que lanzaría un timer cada 6 horas).

    `tiendas` es {nombre: ruta_html}. Si una tienda falla, el ciclo continúa con las demás.
    Devuelve (alertas, mejores).
    """
    productos_por_tienda = {}
    for nombre, ruta in tiendas.items():
        try:
            html = Path(ruta).read_text(encoding="utf-8")
            validos, rechazados = extraer_productos(html, nombre, llm)
        except (OSError, RespuestaInvalida, ValueError) as error:
            log(f"⚠️  {nombre}: no se pudo procesar ({error})")
            continue
        productos_por_tienda[nombre] = validos
        log(f"📦 {nombre}: {len(validos)} productos válidos, {len(rechazados)} rechazados")
        for bruto, motivo in rechazados:
            log(f"   ✋ rechazado {bruto.get('nombre')!r}: {motivo}")

    mejores = mejores_ofertas(productos_por_tienda, objetivos)
    log("\n" + tabla_comparativa(mejores) + "\n")

    estado = cargar_estado(ruta_estado)
    alertas = detectar_alertas(mejores, estado)
    for notificar in notificadores:
        notificar(alertas)
    guardar_estado(actualizar_estado(estado, mejores, alertas), ruta_estado)
    log(f"🔔 {len(alertas)} aviso(s) enviado(s)")
    return alertas, mejores
