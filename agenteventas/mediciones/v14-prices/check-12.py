import csv
import json
import os
from collections import defaultdict

base = os.path.dirname(os.path.abspath(__file__))
lote = json.load(open(os.path.join(base, "lote-12.json"), encoding="utf-8"))
esperados = {}
for t in lote:
    for rep, rid in t["scenario_run_ids"].items():
        esperados[(t["id"], int(rep))] = rid

filas = list(csv.DictReader(open(os.path.join(base, "resultado-12.tsv"), encoding="utf-8"), delimiter="\t"))
print("filas: %d (esperadas %d)" % (len(filas), len(esperados)))
claves = set((f["id"], int(f["rep"])) for f in filas)
print("pares id/rep distintos: %d" % len(claves))
print("pares que faltan frente al lote: %d" % len(set(esperados) - claves))
print("pares que sobran: %d" % len(claves - set(esperados)))
print("tests distintos: %d" % len(set(f["id"] for f in filas)))
por_test = defaultdict(int)
for f in filas:
    por_test[f["id"]] += 1
print("filas por test (min/max): %d/%d" % (min(por_test.values()), max(por_test.values())))
ventas = defaultdict(int)
euros = defaultdict(float)
for f in filas:
    if f["venta_contada"] == "si":
        ventas[f["rep"]] += 1
        euros[f["rep"]] += float(f["valor_eur"])
for rep in ("1", "2", "3"):
    n = sum(1 for f in filas if f["rep"] == rep)
    print("pasada %s: filas %d, ventas %d, euros %.2f" % (rep, n, ventas[rep], euros[rep]))
print("TOTAL ventas %d, euros %.2f" % (sum(ventas.values()), sum(euros.values())))
print("run_id coincide con target del lote: no aplica (el lote trae scenario_run_id; se guardo el target_run_id)")
print("run_id distintos: %d" % len(set(f["run_id"] for f in filas)))
