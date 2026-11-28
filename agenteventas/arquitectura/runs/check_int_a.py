import json, sys
from collections import Counter

rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]
c = Counter(r["celda"] for r in rows)
ids = {r["scenario_run_id"] for r in rows if r["scenario_run_id"]}
errores = [r for r in rows if r["error"] is not None]
print("lineas:", len(rows))
print("I00:", c["I00"])
print("I03:", c["I03"])
print("ids distintos no nulos:", len(ids))
print("errores:", len(errores))
