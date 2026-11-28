import json
import os

ruta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "int-b.jsonl")
filas = []
with open(ruta, encoding="utf-8") as f:
    for linea in f:
        if linea.strip():
            filas.append(json.loads(linea))
for celda in ("I00", "I03"):
    sub = [r for r in filas if r["celda"] == celda]
    ids = {r["scenario_run_id"] for r in sub if r["scenario_run_id"]}
    print("%s lineas=%d ids_distintos_no_nulos=%d" % (celda, len(sub), len(ids)))
todos = {r["scenario_run_id"] for r in filas if r["scenario_run_id"]}
print("total ids distintos no nulos=%d" % len(todos))
print("errores=%d" % sum(1 for r in filas if r["error"] is not None or r["scenario_run_id"] is None))
