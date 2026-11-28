import json,csv
lote=json.load(open('lote-10.json',encoding='utf-8'))
want={t['scenario_run_ids'][k] for t in lote for k in t['scenario_run_ids']}
want_ids={t['id'] for t in lote}
rows=list(csv.DictReader(open('resultado-10.tsv',encoding='utf-8'),delimiter='\t'))
print("filas: %d" % len(rows))
print("run_id distintos: %d (esperados %d)" % (len({r['run_id'] for r in rows}),len(want)))
print("ids distintos: %d (lote %d)" % (len({r['id'] for r in rows}),len(want_ids)))
print("ids por tests con 3 filas: %s" % all(sum(1 for r in rows if r['id']==i)==3 for i in want_ids))
for rep in '123':
    rr=[r for r in rows if r['rep']==rep]
    print("rep %s: filas %d ventas %d euros %d" % (rep,len(rr),sum(r['venta_contada']=='si' for r in rr),sum(int(r['valor_eur']) for r in rr)))
print("total: ventas %d euros %d" % (sum(r['venta_contada']=='si' for r in rows),sum(int(r['valor_eur']) for r in rows)))
