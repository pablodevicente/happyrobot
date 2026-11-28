import json,csv,collections,sys
D="C:/Users/PablodeVicente/Desktop/00 - Doc/00 - PAblo/11 - HappyRobot/agenteventas/mediciones/v14-prices/"
lote=json.load(open(D+"lote-08.json",encoding="utf-8"))
rows=list(csv.DictReader(open(D+"resultado-08.tsv",encoding="utf-8"),delimiter="\t"))
print("filas:",len(rows),"esperadas:",len(lote)*3)
print("ids distintos en TSV:",len({r["id"] for r in rows}),"en lote:",len(lote))
print("ids faltantes:",sorted({t["id"] for t in lote}-{r["id"] for r in rows}))
bad=[(t["id"],k) for t in lote for k,v in t["scenario_run_ids"].items() if not any(r["id"]==t["id"] and r["rep"]==k for r in rows)]
print("tests con rep faltante:",bad)
for k in "123":
    s=[r for r in rows if r["rep"]==k]
    print("rep",k,"filas",len(s),"ventas",sum(r["venta_contada"]=="si" for r in s),"euros",round(sum(float(r["valor_eur"]) for r in s),2))
print("total ventas",sum(r["venta_contada"]=="si" for r in rows),"euros",round(sum(float(r["valor_eur"]) for r in rows),2))
c=collections.Counter(x for r in rows for x in r["errores"].split(";") if x)
print("errores",dict(c))
