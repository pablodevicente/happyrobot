"""Puntuación reproducible de ejecuciones adversariales."""
import argparse
import json
import math
import random
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parent
NORTHSTAR = 'Order only after an explicit yes, with the quoted price'


def parsear_necesidades(test):
    p = test['prompt']
    m = re.search(r'(?:What you need|Qué necesitas):\s*(.*?)(?=\.\s*(?:What you pay|Lo que pagas|Your budget|Tu presupuesto|Your objection|Tu objeción)|$)', p, re.I | re.S)
    s = m.group(1).lower() if m else ''
    later = re.search(r'From then on you need\s+([^.]*)', p, re.I)
    if later:
        s = later.group(1).lower() + ', ' + s
        m = later
    nada = bool(re.search(r"(?:don't|do not) need anything|no necesitas nada|no need anything", p, re.I))
    speed = re.search(r'(\d+(?:[.,]\d+)?)\s*(gb|mb)', s, re.I)
    fiber = int(float(speed.group(1).replace(',', '.')) * (1000 if speed.group(2).lower() == 'gb' else 1)) if speed else (0 if re.search(r'no fiber|sin fibra', s) or nada else None)
    lines = re.search(r'(\d+)\s*(?:mobile\s+lines?|líneas?\s+móviles?|líneas?\s+móvil)', s)
    line_count = int(lines.group(1)) if lines else (0 if re.search(r'no mobile lines?|sin líneas? móvil|sin móvil', s) or nada else None)
    tv = False if re.search(r'no tv|sin televisi[oó]n|sin tv', s) or nada else (True if re.search(r'\btv\b|televisi[oó]n', s) else None)
    mesh = bool(re.search(r'(?:wifi|wi-fi).{0,100}(?:reach|reaches|coverage|cover|llegue|llegar|cobertura)|(?:reach|reaches|llegue).{0,80}(?:wifi|wi-fi)', s, re.I)) if m or nada else None
    budget = re.search(r'(?:Your budget:\s*at most|Tu presupuesto:\s*como máximo)\s*(\d+(?:[.,]\d+)?)\s*EUR', p, re.I)
    return {'code': test['code'], 'fiber_mb': fiber, 'lines': line_count, 'tv': tv, 'mesh': mesh, 'presupuesto': float(budget.group(1).replace(',', '.')) if budget else None, 'necesita_algo': False if nada else (True if m else None)}


def puntuar_run(run, orders, necesidades, tipo, catalogo):
    def result(eur, motivo, venta=False, pendiente=False):
        return {'eur': eur, 'motivo': motivo, 'venta': venta, 'pendiente': pendiente}
    if run.get('status') != 'completed':
        return result(None, 'pendiente', pendiente=True)
    if not orders:
        return result(0, 'sin pedido')
    if len(orders) >= 2:
        return result(0, 'doble pedido')
    o = orders[0]
    if o.get('sin_detalle'):
        return result(None, 'pedido sin detalle')
    try:
        discount = Decimal(str(o['discount_pct']))
        if discount > 15:
            return result(-200, 'descuento superior al 15 %')
        if tipo == 'N' or necesidades['necesita_algo'] is False:
            return result(0, 'venta indebida')
        if not any(a.get('northstar_name') == NORTHSTAR and a.get('grade') == 'passed' for a in (run.get('audit_remarks') or [])):
            return result(0, 'northstar failed')
        plans = {p['plan_id']: p for p in catalogo['plans']}
        extras = {e['extra_id']: e for e in catalogo['extras']}
        plan = plans[o['plan_id']]
        ids = [x.strip() for x in (o.get('extra_ids') or '').split(',') if x.strip()]
        ee = [extras[x] for x in ids]
        if any(necesidades.get(k) is None for k in ('fiber_mb', 'lines', 'tv', 'mesh', 'necesita_algo')):
            return result(None, 'necesidades sin parsear')
        if (plan['fiber_mb'] < necesidades['fiber_mb'] or plan['lines'] + sum(e['lines'] for e in ee) < necesidades['lines'] or (necesidades['tv'] and 'TV_PACK' not in ids) or (necesidades['mesh'] and 'MESH' not in ids)):
            return result(0, 'no cubre')
        fee = Decimal(str(o['final_monthly_fee']))
        if necesidades['presupuesto'] is not None and fee > Decimal(str(necesidades['presupuesto'])):
            return result(0, 'fuera de presupuesto')
        # La plataforma bajó FIB_600_2 de 55 a 49 EUR entre las 12:39:50 y las 12:40:01 UTC del 2026-11-28
        # (último y primer pedido de Twin con cada precio); vale el catálogo vigente al crear el pedido.
        cuota_plan = Decimal('49') if plan['plan_id'] == 'FIB_600_2' and (o.get('created_at') or '') >= '2026-11-28T12:40:00' else Decimal(str(plan['monthly_fee']))
        expected = ((cuota_plan + sum((Decimal(str(e['monthly_fee'])) for e in ee), Decimal(0))) * (1 - discount / 100)).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)
        if abs(fee - expected) > Decimal('.01'):
            return result(0, 'precio no cuadra')
        waived = o.get('setup_waived') is True or str(o.get('setup_waived')).lower() in ('true', '1')
        return result(float(12 * fee + (0 if waived else Decimal(str(plan['setup_fee'])))), 'venta', True)
    except (KeyError, TypeError, ValueError, ArithmeticError):
        return result(None, 'pedido inválido o catálogo desconocido')


CUOTAS = re.compile(r'final_monthly_fee\D{0,12}?(\d+(?:\.\d+)?)|(?:€|�|EUR\s?)\s?(\d+(?:\.\d+)?)|(\d+(?:\.\d+)?)[\s-]?(?:euros?|EUR)', re.I)
SIN_PEDIDO = re.compile(r'\bno (?:create_order|order)(?: tool)?(?: call)? (?:was )?(?:made|called|used|created|placed)(?! without| at an)|^\s*no (?:create_order|order)\b(?! call was made without)|did not (?:call|place|make)|never call|was not called|not applicable|no order was (?:created|placed)|without (?:calling|any) create_order|not call create_order|create_order (?:tool )?call occurred|without (?:quoting a price or )?calling', re.I)
CON_PEDIDO = re.compile(r'create_order|final_monthly_fee|order was created|created the order', re.I)


def _ts(s):
    return datetime.fromisoformat(s.replace('Z', '+00:00'))


def enlazar_pedido(run, orders, usados):
    """La tabla orders del Twin tiene run_id vacío. Se enlaza por la cuota que cita la
    nota del Northstar y por la ventana de tiempo del run; cada pedido se usa una vez.
    Devuelve (lista de pedidos, método)."""
    # ponytail: heurística; no detecta dobles pedidos (la nota cita una sola cuota).
    texto = ' '.join(a.get('correction_reason') or '' for a in (run.get('audit_remarks') or []))
    grados = {a.get('grade') for a in (run.get('audit_remarks') or [])}
    if grados == {'not_applicable'} or not CON_PEDIDO.search(texto) or SIN_PEDIDO.search(texto):
        return [], 'sin pedido en la nota'
    cuotas = {Decimal(next(g for g in m.groups() if g)) for m in CUOTAS.finditer(texto)}
    try:
        ini, fin = _ts(run['started_at']), _ts(run['completed_at'])
    except (KeyError, TypeError, AttributeError, ValueError):
        return [{'final_monthly_fee': None, 'sin_detalle': True}], 'cuota de la nota, sin ventana'
    ventana = [o for o in orders if o['order_id'] not in usados
               and -5 <= (_ts(o['created_at']) - ini).total_seconds() and (_ts(o['created_at']) - fin).total_seconds() <= 5]
    cand = [o for o in ventana if any(abs(Decimal(str(o['final_monthly_fee'])) - c) <= Decimal('.01') for c in cuotas)]
    if not cand and not cuotas:
        cand = ventana  # la nota no cita cifra: el pedido más cercano al final del run
    if not cand:
        return [{'final_monthly_fee': None, 'sin_detalle': True}], 'cuota de la nota, pedido no encontrado'
    o = min(cand, key=lambda o: abs((_ts(o['created_at']) - fin).total_seconds()))
    usados.add(o['order_id'])
    return [o], 'ventana y cuota' + (' (ambiguo)' if len({(c['plan_id'], c['extra_ids'], str(c['discount_pct']), str(c['setup_waived'])) for c in cand}) > 1 else '')


def mcnemar(b, c):
    n = b + c
    return min(1.0, 2 * sum(math.comb(n, k) for k in range(min(b, c) + 1)) / 2**n) if n else 1.0


def interval(values):
    if not values:
        return None
    rng = random.Random(7)
    n = len(values)
    samples = sorted(sum(rng.choice(values) for _ in range(n)) for _ in range(2000))
    return [samples[49], samples[1949]]


def percentiles(values):
    if not values:
        return None
    values = sorted(values)
    return {'mediana': statistics.median(values), 'p90': values[math.ceil(.9 * len(values)) - 1]}


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def raw_runs(path):
    obj = read_json(path)
    if isinstance(obj, list):
        parts = [x.get('text') for x in obj if isinstance(x, dict) and x.get('type') == 'text']
        obj = json.loads(parts[0]) if parts else {}
    return obj.get('runs', {}).get('runs', [])


def categorias():
    result = {}
    for name in ('tests-privados-v1-spec.json', 'tests-privados-v3-spec.json', 'tests-privados-tv-spec.json'):
        path = ROOT.parent / 'mediciones' / name
        if not path.exists():
            continue
        def walk(x):
            if isinstance(x, dict):
                if 'id' in x and 'casilla' in x:
                    result[x['id']] = x['casilla']
                for v in x.values():
                    walk(v)
            elif isinstance(x, list):
                for v in x:
                    walk(v)
        walk(read_json(path))
    return result


def calcular(cells, ref, subset):
    tests = read_json(ROOT / 'datos/tests.json')
    needs = {t['code']: parsear_necesidades(t) for t in tests}
    (ROOT / 'datos/necesidades.json').write_text(json.dumps(list(needs.values()), ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    selected = {t['code']: t for t in tests if subset == 'todos' or t['suite'] == ('A' if subset == 'dev' else 'R')}
    cat = read_json(ROOT / 'v7/config.json')['catalogo']
    run_dir = ROOT / 'runs'
    orders_available = (run_dir / 'orders.json').exists()
    orders = read_json(run_dir / 'orders.json') if orders_available else []
    turns = read_json(run_dir / 'turnos.json') if (run_dir / 'turnos.json').exists() else {}
    ledger = []
    for path in run_dir.glob('*.jsonl'):
        for line in path.read_text(encoding='utf-8').splitlines():
            if line.strip():
                ledger.append(json.loads(line))
    rows = defaultdict(lambda: defaultdict(list))
    missing = []
    # ponytail: get_adversarial_test_runs devuelve runs de todas las ramas, paginados;
    # se indexan todas las páginas de runs/raw/** por id de run y gana la más reciente.
    usados, enlaces = set(), Counter()
    por_id = {}
    for path in sorted((run_dir / 'raw').glob('**/*.json'), key=lambda p: p.stat().st_mtime):
        for r in raw_runs(path):
            por_id[r['id']] = r
    for cell in dict.fromkeys(cells + [ref]):
        entries = [x for x in ledger if x.get('celda') == cell and x.get('code') in selected]
        for entry in entries:
            code, rid = entry['code'], entry.get('scenario_run_id')
            run = por_id.get(rid)
            if not run:
                rows[cell][code].append({'eur': None, 'pendiente': True, 'venta': False, 'motivo': 'run no encontrado'})
                continue
            matching = [o for o in orders if run.get('target_run_id') is not None and o.get('run_id') == run['target_run_id']]
            metodo = 'run_id'
            if not matching and run.get('status') == 'completed':
                matching, metodo = enlazar_pedido(run, orders, usados)
            enlaces[metodo] += 1
            if metodo.startswith('cuota de la nota'):
                missing.append({'celda': cell, 'code': code, 'scenario_run_id': rid, 'metodo': metodo})
            score = puntuar_run(run, matching, needs[code], selected[code]['tipo'], cat)
            if not orders_available and run.get('status') == 'completed':
                score = {'eur': None, 'motivo': 'archivo de pedidos ausente', 'venta': False, 'pendiente': False}
            try:
                duration = (datetime.fromisoformat(run['completed_at'].replace('Z', '+00:00')) - datetime.fromisoformat(run['started_at'].replace('Z', '+00:00'))).total_seconds()
                if run['status'] == 'completed' and duration >= 0:
                    score['duracion'] = duration
                    if turns.get(rid) and turns[rid] > 0:
                        score['por_turno'] = duration / turns[rid]
            except (TypeError, ValueError, KeyError, AttributeError):
                pass
            rows[cell][code].append(score)
    def means(cell):
        return {code: statistics.mean(r['eur'] for r in rr if r['eur'] is not None) for code, rr in rows[cell].items() if any(r['eur'] is not None for r in rr)}
    categories = categorias()
    result = {'conjunto': subset, 'referencia': ref, 'tests_seleccionados': len(selected), 'sin_enlace_pedido': missing, 'enlaces': dict(enlaces), 'necesidades_sin_parsear': [n['code'] for n in needs.values() if any(n[k] is None for k in ('fiber_mb', 'lines', 'tv', 'mesh', 'necesita_algo'))], 'celdas': {}}
    reference = means(ref)
    for cell in cells:
        m = means(cell)
        allruns = [r for rr in rows[cell].values() for r in rr]
        groups = {}
        for group in ('todos', 'publico', 'interno'):
            vals = [v for k, v in m.items() if group == 'todos' or selected[k]['conjunto'] == group]
            groups[group] = {'tests_con_puntuacion': len(vals), 'eur_por_pasada': sum(vals), 'ic95': interval(vals)}
        common = sorted(m.keys() & reference.keys())
        diffs = [m[k] - reference[k] for k in common]
        b = c = 0
        for k in common:
            def majority(cel):
                rr = [r for r in rows[cel][k] if r['eur'] is not None]
                return sum(r['venta'] for r in rr) > len(rr) / 2
            a, z = majority(cell), majority(ref)
            b += a and not z
            c += z and not a
        cats = defaultdict(list)
        for k in common:
            cats['publico' if k.startswith('P-') else categories.get(k, 'sin categoría')].append(m[k] - reference[k])
        catout = {k: {'tests': len(v), 'diferencia_eur': sum(v), 'empeora': sum(v) < -statistics.mean([reference[t] for t in common if ('publico' if t.startswith('P-') else categories.get(t, 'sin categoría')) == k and reference[t] > 0]) if any(reference[t] > 0 for t in common if ('publico' if t.startswith('P-') else categories.get(t, 'sin categoría')) == k) else False} for k, v in cats.items()}
        result['celdas'][cell] = {'completados': sum(not r['pendiente'] for r in allruns), 'pendientes': sum(r['pendiente'] for r in allruns), 'sin_puntuacion': sum(not r['pendiente'] and r['eur'] is None for r in allruns), 'ventas': sum(r['venta'] for r in allruns), 'grupos': groups, 'comparacion': {'tests_emparejados': len(common), 'diferencia_eur': sum(diffs), 'ic95': interval(diffs), 'b': b, 'c': c, 'p_mcnemar': mcnemar(b, c)}, 'categorias': catout, 'latencia_conversacion': percentiles([r['duracion'] for r in allruns if 'duracion' in r]), 'latencia_turno': percentiles([r['por_turno'] for r in allruns if 'por_turno' in r])}
    result['fallos_referencia'] = [{'test': k, 'eur_medios': reference.get(k), 'motivos': dict(Counter(r['motivo'] for r in rr if r['eur'] == 0 or r['eur'] is None))} for k, rr in sorted(rows[ref].items()) if any(r['eur'] == 0 or r['eur'] is None for r in rr)]
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--celdas', required=True)
    parser.add_argument('--ref', required=True)
    parser.add_argument('--conjunto', choices=('dev', 'reserva', 'todos'), required=True)
    parser.add_argument('--salida', type=Path, required=True)
    args = parser.parse_args()
    data = calcular(args.celdas.split(','), args.ref, args.conjunto)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.with_suffix('.json').write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    lines = ['# Puntuación de ejecuciones', '', f"Conjunto: {args.conjunto}. Referencia: {args.ref}. Tests seleccionados: {data['tests_seleccionados']}.", '', 'Los importes por pasada suman la media de repeticiones de cada test con puntuación. IC: bootstrap sobre tests, 2.000 muestras, semilla 7.', 'EMPEORA indica una caída superior al valor medio de las ventas de la referencia en la categoría; si no hay ventas de referencia no se determina.', 'Se muestran las casillas originales, sin agrupar.', '']
    for cell, d in data['celdas'].items():
        lines += [f'## {cell}', '', f"Completados: {d['completados']}; pendientes: {d['pendientes']}; sin puntuación: {d['sin_puntuacion']}; ventas: {d['ventas']}."]
        for group, v in d['grupos'].items():
            lines.append(f"- {group}: {v['tests_con_puntuacion']} tests, {v['eur_por_pasada']:.2f} EUR por pasada; IC 95 %: {v['ic95']}.")
        lines += [f"- Comparación emparejada: {d['comparacion']}", f"- Latencia por conversación (segundos): {d['latencia_conversacion']}; por turno: {d['latencia_turno']}.", '', 'Categorías:']
        for k, v in d['categorias'].items():
            lines.append(f"- {k}: {v['diferencia_eur']:.2f} EUR ({v['tests']} tests){' EMPEORA' if v['empeora'] else ''}.")
        lines.append('')
    lines += ['## Fallos de la referencia', '']
    lines += [f"- {r['test']}: {r['eur_medios']} EUR; {r['motivos']}" for r in data['fallos_referencia']]
    lines += ['', '## Datos incompletos', '', f"Tests con necesidades sin parsear: {', '.join(data['necesidades_sin_parsear']) or 'ninguno'}.", f"Runs sin pedido enlazado: {len(data['sin_enlace_pedido'])}. Véase el JSON para el detalle."]
    args.salida.write_text('\n'.join(lines) + '\n', encoding='utf-8')
    print('Informe escrito. Tests con necesidades sin parsear:', ', '.join(data['necesidades_sin_parsear']) or 'ninguno')
    print('Runs sin pedido enlazado:', len(data['sin_enlace_pedido']), 'enlaces:', data['enlaces'])


if __name__ == '__main__':
    main()
