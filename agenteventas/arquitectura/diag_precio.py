"""Muestra los pedidos marcados 'precio no cuadra' de una celda: plan, extras, descuento, cuota y la esperada.

Uso: python diag_precio.py C06
"""
import glob
import json
import pathlib
import sys
from collections import Counter

import puntuar as p

BASE = pathlib.Path(__file__).parent
celda = sys.argv[1]
tests = {t['code']: t for t in json.loads((BASE / 'datos/tests.json').read_text(encoding='utf-8'))}
needs = {n['code']: n for n in json.loads((BASE / 'datos/necesidades.json').read_text(encoding='utf-8'))}
cat = json.loads((BASE / 'v7/config.json').read_text(encoding='utf-8'))['catalogo']
orders = json.loads((BASE / 'runs/orders.json').read_text(encoding='utf-8'))
por_id = {}
for f in sorted(glob.glob(str(BASE / 'runs/raw/**/*.json'), recursive=True), key=lambda x: pathlib.Path(x).stat().st_mtime):
    for r in p.raw_runs(pathlib.Path(f)):
        por_id[r['id']] = r
usados = set()
desc = Counter()
for f in sorted(glob.glob(str(BASE / f'runs/{celda}-r*.jsonl'))):
    for l in open(f, encoding='utf-8'):
        e = json.loads(l)
        r = por_id.get(e['scenario_run_id'])
        if not r or r.get('status') != 'completed':
            continue
        ped, m = p.enlazar_pedido(r, orders, usados)
        s = p.puntuar_run(r, ped, needs[e['code']], tests[e['code']]['tipo'], cat)
        if s['motivo'] == 'precio no cuadra':
            o = ped[0]
            desc[str(o.get('discount_pct'))] += 1
            print(e['code'], m, o.get('plan_id'), o.get('extra_ids'), 'desc', o.get('discount_pct'), 'cuota', o.get('final_monthly_fee'), 'run', r['target_run_id'])
print('descuentos:', dict(desc))
