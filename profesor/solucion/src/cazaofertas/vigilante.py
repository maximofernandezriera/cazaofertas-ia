"""Misión 7 · El vigilante: avisar solo cuando hay algo nuevo que contar."""

import json
from datetime import datetime
from pathlib import Path


def cargar_estado(ruta):
    ruta = Path(ruta)
    if not ruta.exists():
        return {}
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def guardar_estado(estado, ruta):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    temporal = ruta.with_suffix(".tmp")
    temporal.write_text(json.dumps(estado, indent=2, ensure_ascii=False), encoding="utf-8")
    temporal.replace(ruta)  # escritura atómica: un corte de luz no deja el JSON a medias


def detectar_alertas(mejores, estado):
    """Decide qué modelos merecen una notificación AHORA.

    `mejores` es la salida de mejores_ofertas(); `estado[modelo]["ultimo_aviso"]` guarda el
    último precio por el que ya avisamos (si existe).

    Reglas:
      - Solo si precio_actual <= precio_objetivo (el límite cuenta: 150.00 <= 150.00 avisa).
      - Si nunca avisamos de ese modelo -> alerta con motivo "objetivo".
      - Si ya avisamos, solo se vuelve a avisar si el precio es MENOR que el último aviso
        (al menos 0.01 €) -> motivo "nuevo_minimo". Si no, silencio (¡nada de spam cada 6 horas!).
    Devuelve una lista de dicts: {"modelo", "tienda", "precio", "objetivo", "url", "motivo"},
    ordenada por nombre de modelo.
    """
    # >>> SOLUCION: compara con estado.get(modelo, {}).get("ultimo_aviso")
    alertas = []
    for modelo in sorted(mejores):
        m = mejores[modelo]
        if m["precio_actual"] > m["precio_objetivo"]:
            continue
        ultimo = estado.get(modelo, {}).get("ultimo_aviso")
        if ultimo is None:
            motivo = "objetivo"
        elif m["precio_actual"] <= ultimo - 0.01:
            motivo = "nuevo_minimo"
        else:
            continue
        alertas.append(
            {
                "modelo": modelo,
                "tienda": m["tienda"],
                "precio": m["precio_actual"],
                "objetivo": m["precio_objetivo"],
                "url": m["url"],
                "motivo": motivo,
            }
        )
    return alertas
    # <<< SOLUCION


def actualizar_estado(estado, mejores, alertas, ahora=None):
    """Guarda histórico de precios y último aviso. Devuelve el estado (mutado)."""
    ahora = (ahora or datetime.now()).isoformat(timespec="seconds")
    for modelo, m in mejores.items():
        e = estado.setdefault(modelo, {"historico": []})
        e["historico"].append({"fecha": ahora, "tienda": m["tienda"], "precio": m["precio_actual"]})
        e["historico"] = e["historico"][-200:]
        e["minimo"] = min(h["precio"] for h in e["historico"])
    for a in alertas:
        estado[a["modelo"]]["ultimo_aviso"] = a["precio"]
    return estado
