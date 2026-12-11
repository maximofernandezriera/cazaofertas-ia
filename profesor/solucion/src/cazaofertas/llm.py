"""Clientes de LLM. Todos exponen `generar(prompt) -> str`.

- LLMGrabado: reproduce respuestas guardadas en datos/respuestas_llm (offline, determinista).
- LLMOllama:  habla con un Ollama local (http://localhost:11434) usando solo la biblioteca estándar.
"""

import json
import re
import urllib.request
from pathlib import Path


class LLMGrabado:
    """Devuelve la respuesta grabada para la línea 'TIENDA: xxx' del prompt."""

    def __init__(self, carpeta="datos/respuestas_llm"):
        self.carpeta = Path(carpeta)

    def generar(self, prompt):
        m = re.search(r"^TIENDA:\s*(\S+)", prompt, re.MULTILINE)
        if not m:
            raise ValueError("El prompt no contiene la línea 'TIENDA: <nombre>'.")
        ruta = self.carpeta / f"{m.group(1)}.txt"
        if not ruta.exists():
            raise FileNotFoundError(f"No hay respuesta grabada para {m.group(1)!r}: {ruta}")
        return ruta.read_text(encoding="utf-8")


class LLMOllama:
    def __init__(self, modelo="llama3.2", url="http://localhost:11434", timeout=300):
        self.modelo, self.url, self.timeout = modelo, url.rstrip("/"), timeout

    def generar(self, prompt):
        cuerpo = json.dumps(
            {"model": self.modelo, "prompt": prompt, "stream": False, "options": {"temperature": 0}}
        ).encode()
        peticion = urllib.request.Request(
            f"{self.url}/api/generate", cuerpo, {"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(peticion, timeout=self.timeout) as respuesta:
            return json.loads(respuesta.read())["response"]
