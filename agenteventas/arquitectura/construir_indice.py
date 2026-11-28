"""Construye datos/tests.json: los 132 tests con su conjunto (publico/interno),
su suite del equipo (A ajuste, R reserva) y lo esperado si la spec lo dice.

Uso: python construir_indice.py
Fuentes: datos/tests-todos-raw.json (get_adversarial_tests de la rama
tests-todos, 2026-11-28 13:15) y mediciones/tests-privados-*-spec.json.
"""
import json
import pathlib
import re

BASE = pathlib.Path(__file__).parent
MED = BASE.parent / "mediciones"

raw = json.loads((BASE / "datos" / "tests-todos-raw.json").read_text(encoding="utf-8"))["scenarios"]

spec = {}
for f in ["tests-privados-v1-spec.json", "tests-privados-v3-spec.json", "tests-privados-tv-spec.json"]:
    for t in json.loads((MED / f).read_text(encoding="utf-8")):
        spec[t["id"]] = t

tests = []
for s in raw:
    code = s["name"].split()[0]
    sp = spec.get(code, {})
    publico = code.startswith("P-")
    tests.append({
        "code": code,
        "id": s["id"],
        "name": s["name"],
        "conjunto": "publico" if publico else "interno",
        "suite": "A" if publico else sp.get("suite"),
        "tipo": sp.get("tipo"),
        "plan_esperado": sp.get("plan"),
        "eur_esperado": sp.get("eur"),
        "prompt": s["adversarial_prompt"],
    })

tests.sort(key=lambda t: (t["conjunto"] != "publico", int(re.sub(r"\D", "", t["code"]))))
assert len(tests) == 132, len(tests)
sin_suite = [t["code"] for t in tests if t["suite"] not in ("A", "R")]
reserva = [t["code"] for t in tests if t["suite"] == "R"]
(BASE / "datos" / "tests.json").write_text(json.dumps(tests, ensure_ascii=False, indent=1), encoding="utf-8")
print("tests", len(tests), "reserva", len(reserva), "sin suite", sin_suite)
print("reserva:", " ".join(reserva))
