"""Notificaciones: consola, fichero y (opcional) ntfy.sh. Todo con la biblioteca estándar."""

import urllib.request
from pathlib import Path


def formatear_alerta(a):
    motivo = "¡nuevo mínimo!" if a["motivo"] == "nuevo_minimo" else "¡objetivo alcanzado!"
    return f"🏃 {a['modelo']}: {a['precio']:.2f} € en {a['tienda']} (objetivo {a['objetivo']:.2f} €) {motivo}"


def notificar_consola(alertas):
    for a in alertas:
        print(formatear_alerta(a))


def notificar_fichero(alertas, ruta):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as f:
        for a in alertas:
            f.write(formatear_alerta(a) + "\n")


def notificar_ntfy(alertas, tema, servidor="https://ntfy.sh"):
    """Push al móvil con https://ntfy.sh (gratis; instala la app y suscríbete a tu tema secreto)."""
    for a in alertas:
        peticion = urllib.request.Request(
            f"{servidor}/{tema}",
            formatear_alerta(a).encode("utf-8"),
            {"Title": "CazaOfertas".encode("utf-8"), "Click": a.get("url") or ""},
        )
        urllib.request.urlopen(peticion, timeout=15).close()
