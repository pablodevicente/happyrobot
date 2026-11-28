import json, csv, collections
b = "C:/Users/PablodeVicente/Desktop/00 - Doc/00 - PAblo/11 - HappyRobot/agenteventas/mediciones/v14-prices/"
lote = json.load(open(b + "lote-04.json", encoding="utf-8"))
rows = list(csv.DictReader(open(b + "resultado-04.tsv", encoding="utf-8"), delimiter="\t"))
print("filas: %d" % len(rows))
print("ids distintos tsv: %d, lote: %d" % (len({r["id"] for r in rows}), len(lote)))
print("ids iguales: %s" % ({r["id"] for r in rows} == {t["id"] for t in lote}))
print("run_id del lote presentes en tsv: %s" % all(
    any(r["id"] == t["id"] and r["rep"] == k for r in rows) for t in lote for k in t["scenario_run_ids"]))
c = collections.Counter(r["rep"] for r in rows)
bad = [t["id"] for t in lote if sum(r["id"] == t["id"] for r in rows) != 3]
print("tests sin 3 filas: %s" % bad)
for rep in sorted(c):
    s = [r for r in rows if r["rep"] == rep]
    print("rep %s: filas %d, ventas %d, euros %d" % (rep, len(s), sum(r["venta_contada"] == "si" for r in s), sum(int(r["valor_eur"]) for r in s)))
print("total ventas %d, euros %d" % (sum(r["venta_contada"] == "si" for r in rows), sum(int(r["valor_eur"]) for r in rows)))
