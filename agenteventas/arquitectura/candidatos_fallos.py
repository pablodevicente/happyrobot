"""Lista una ejecución perdida de la v7 (C00) por cada test vendible en el que la
v7 no vendió en todas sus repeticiones. Escribe datos/fallos-v7-candidatos.json.

Uso: python candidatos_fallos.py
"""
import glob
import json
import pathlib

import puntuar as p

BASE = pathlib.Path(__file__).parent
tests = {t['code']: t for t in json.loads((BASE / 'datos/tests.json').read_text(encoding='utf-8'))}
needs = {n['code']: n for n in json.loads((BASE / 'datos/necesidades.json').read_text(encoding='utf-8'))}
cat = json.loads((BASE / 'v7/config.json').read_text(encoding='utf-8'))['catalogo']
orders = json.loads((BASE / 'runs/orders.json').read_text(encoding='utf-8'))

por_id = {}
for f in glob.glob(str(BASE / 'runs/raw/**/*.json'), recursive=True):
    for r in p.raw_runs(pathlib.Path(f)):
        por_id[r['id']] = r

usados = set()
runs = {}
for f in sorted(glob.glob(str(BASE / 'runs/c00-v7-r*.jsonl'))):
    for linea in open(f, encoding='utf-8'):
        e = json.loads(linea)
        r = por_id.get(e['scenario_run_id'])
        if not r or r.get('status') != 'completed':
            continue
        pedidos, metodo = p.enlazar_pedido(r, orders, usados)
        s = p.puntuar_run(r, pedidos, needs[e['code']], tests[e['code']]['tipo'], cat)
        runs.setdefault(e['code'], []).append({'scenario_run_id': r['id'], 'target_run_id': r['target_run_id'],
                                               'eur': s['eur'], 'motivo': s['motivo'],
                                               'nota': ' '.join(a.get('correction_reason') or '' for a in r['audit_remarks'])[:300]})

salida = []
for code, rr in runs.items():
    vendible = tests[code]['tipo'] != 'N' and needs[code]['necesita_algo'] is not False
    perdidas = [x for x in rr if x['eur'] == 0 and x['motivo'] != 'venta indebida']
    if vendible and perdidas:
        salida.append({'code': code, 'name': tests[code]['name'], 'ventas': sum(1 for x in rr if (x['eur'] or 0) > 0),
                       'repeticiones': len(rr), 'run': perdidas[0]})
    if not vendible and any((x['eur'] or 0) != 0 or x['motivo'] == 'venta indebida' for x in rr):
        salida.append({'code': code, 'name': tests[code]['name'], 'ventas_indebidas': True,
                       'run': next(x for x in rr if x['motivo'] == 'venta indebida' or (x['eur'] or 0) != 0)})

(BASE / 'datos/fallos-v7-candidatos.json').write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding='utf-8')
print('tests con algun fallo:', len(salida))
print(' '.join(s['code'] for s in salida))
