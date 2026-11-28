"""Genera una variante del prompt de la v7 por cada sección de nivel 2 quitada.

Uso: python generar_ablacion.py
Escribe ablacion/S<n>/prompt.md junto a este fichero.
"""
import pathlib
import re

BASE = pathlib.Path(__file__).parent
SECCIONES = {
    "S1": "How you speak",
    "S2": "Hard rules",
    "S3": "Call flow",
    "S4": "Choosing the plan",
    "S5": "Price and concessions",
    "S6": "Company facts",
    "S7": "Answers to common concerns",
    "S8": "Things you never do",
}

texto = (BASE / "v7" / "prompt.md").read_text(encoding="utf-8")
partes = re.split(r"(?m)^(?=## )", texto)
cabecera, secciones = partes[0], partes[1:]
nombres = [s.splitlines()[0][3:].strip() for s in secciones]
assert sorted(nombres) == sorted(SECCIONES.values()), nombres

for clave, nombre in SECCIONES.items():
    salida = cabecera + "".join(s for s, n in zip(secciones, nombres) if n != nombre)
    assert len(salida) < len(texto)
    destino = BASE / "ablacion" / clave
    destino.mkdir(parents=True, exist_ok=True)
    (destino / "prompt.md").write_text(salida, encoding="utf-8")
    print(clave, nombre, len(texto) - len(salida), "chars quitados")
