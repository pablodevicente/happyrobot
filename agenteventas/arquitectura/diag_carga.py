"""Diagnóstico de confusión por carga: ventas, duración y hora de inicio por fichero de lanzamiento.

Uso: python diag_carga.py
"""
import glob
import json
import pathlib
import statistics
from collections import Counter
from datetime import datetime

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
dev = {c for c, t in tests.items() if t['conjunto'] in ('publico', 'interno') and t.get('suite') != 'R'}
t = lambda s: datetime.fromisoformat(s.replace('Z', '+00:00'))
usados = set()
for f in sorted(glob.glob(str(BASE / 'runs/*.jsonl'))):
    filas = [json.loads(l) for l in open(f, encoding='utf-8')]
    ventas = n = 0
    dur, ini, motivos = [], [], Counter()
    for e in filas:
        if e['code'] not in dev:
            continue
        r = por_id.get(e['scenario_run_id'])
        if not r or r.get('status') != 'completed':
            continue
        ped, _ = p.enlazar_pedido(r, orders, usados)
        s = p.puntuar_run(r, ped, needs[e['code']], tests[e['code']]['tipo'], cat)
        n += 1
        ventas += bool(s['venta'])
        if not s['venta']:
            motivos[s['motivo']] += 1
        try:
            dur.append((t(r['completed_at']) - t(r['started_at'])).total_seconds())
            ini.append(t(r['started_at']))
        except Exception:
            pass
    if n:
        print(f"{pathlib.Path(f).stem:14} n={n:3} ventas={ventas:3} ({ventas/n:.0%}) dur_med={statistics.median(dur):5.0f}s "
              f"inicio {min(ini):%H:%M}-{max(ini):%H:%M} UTC  {dict(motivos.most_common(3))}")
