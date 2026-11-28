"""Comparación de control frente a dos sesgos de la matriz:
1. C00 tiene 3 repeticiones y las celdas 2: se compara con C00 r1+r2 (mismas 2).
2. Las ventas de FIB_600_2 tras el cambio de precio valen 12 x 49 en vez de 12 x 55: se revaloran a 55
   para que el importe no castigue a las celdas lanzadas después de las 12:40 UTC.
Cuenta tests donde la tasa de venta de la celda supera o queda por debajo de la de C00.

Uso: python diag_justo.py
"""
import glob
import json
import pathlib
import random
import statistics
from collections import defaultdict

import puntuar as p

BASE = pathlib.Path(__file__).parent
tests = {t['code']: t for t in json.loads((BASE / 'datos/tests.json').read_text(encoding='utf-8'))}
needs = {n['code']: n for n in json.loads((BASE / 'datos/necesidades.json').read_text(encoding='utf-8'))}
cat = json.loads((BASE / 'v7/config.json').read_text(encoding='utf-8'))['catalogo']
orders = json.loads((BASE / 'runs/orders.json').read_text(encoding='utf-8'))
por_id = {}
for f in sorted(glob.glob(str(BASE / 'runs/raw/**/*.json'), recursive=True), key=lambda x: pathlib.Path(x).stat().st_mtime):
    for r in p.raw_runs(pathlib.Path(f)):
        por_id[r['id']] = r
dev = {c for c, t in tests.items() if t.get('suite') != 'R'}



def cargar(patron):
    usados = set()
    eur, venta = defaultdict(list), defaultdict(list)
    for f in sorted(glob.glob(str(BASE / 'runs' / patron))):
        for l in open(f, encoding='utf-8'):
            e = json.loads(l)
            r = por_id.get(e['scenario_run_id'])
            if e['code'] not in dev or not r or r.get('status') != 'completed':
                continue
            ped, _ = p.enlazar_pedido(r, orders, usados)
            s = p.puntuar_run(r, ped, needs[e['code']], tests[e['code']]['tipo'], cat)
            if s['eur'] is None:
                continue
            v = s['eur']
            if s['venta'] and ped[0].get('plan_id') == 'FIB_600_2' and float(ped[0]['final_monthly_fee']) < 55:
                v += 12 * 6 * (1 - float(ped[0].get('discount_pct') or 0) / 100)  # ponytail: revaloración aproximada a 55
            eur[e['code']].append(v)
            venta[e['code']].append(s['venta'])
    return eur, venta


def ic(d):
    rng = random.Random(7)
    b = sorted(sum(rng.choice(d) for _ in d) for _ in range(2000))
    return round(b[50]), round(b[1949])


ref_e, ref_v = cargar('c00-v7-r[12].jsonl')
for c in ['C01', 'C02', 'C03', 'C04', 'C05', 'C06']:
    e, v = cargar(f'{c}-r*.jsonl')
    com = sorted(e.keys() & ref_e.keys())
    d = [statistics.mean(e[k]) - statistics.mean(ref_e[k]) for k in com]
    mas = sum(statistics.mean(v[k]) > statistics.mean(ref_v[k]) for k in com)
    menos = sum(statistics.mean(v[k]) < statistics.mean(ref_v[k]) for k in com)
    print(f'{c}: tests={len(com)} dif={sum(d):8.0f} IC95={ic(d)} tests_mejor={mas} tests_peor={menos}')

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        e, v = cargar(f'{sys.argv[1]}-r*.jsonl')
        for k in sorted(v.keys() & ref_v.keys()):
            if statistics.mean(v[k]) != statistics.mean(ref_v[k]):
                print(k, 'celda', v[k], 'c00', ref_v[k])
