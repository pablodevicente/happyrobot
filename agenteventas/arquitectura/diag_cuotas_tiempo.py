"""Cuota de FIB_600_2 sin extras ni descuento en los pedidos de Twin, por tramo de 5 minutos.

Uso: python diag_cuotas_tiempo.py
"""
import json
import pathlib
from collections import Counter, defaultdict

BASE = pathlib.Path(__file__).parent
orders = json.loads((BASE / 'runs/orders.json').read_text(encoding='utf-8'))
tramos = defaultdict(Counter)
for o in orders:
    if o.get('plan_id') == 'FIB_600_2' and not (o.get('extra_ids') or '').strip() and float(o.get('discount_pct') or 0) == 0:
        c = o['created_at']
        tramos[c[:15] + ('0' if int(c[15]) < 5 else '5')][str(o['final_monthly_fee'])] += 1
for k in sorted(tramos):
    print(k, dict(tramos[k]))
