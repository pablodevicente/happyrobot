"""Score baseline vs candidate runs.
Inputs (all in scratchpad):
  fired_*.json, fired_seed.json : "<code>|<arm>" -> scenarioRunId
  tests.json                    : code -> {id, budget, need}
  orders.json                   : rows from Twin orders (run_id, plan_id, extra_ids, discount_pct, setup_waived, final_monthly_fee)
  catalog.json                  : {"plans":[...], "extras":[...]} from Twin
Run records are read from every get_adversarial_test_runs result file under the session dir.
"""
import json, glob, collections, sys, os
ROUND = os.environ.get('ROUND', '1')
SP = '/private/tmp/claude-501/-Users-dvidvel/06b437f4-20c5-4725-ab0f-18a0a2fc95f3/scratchpad'
SESS = '/Users/dvidvel/.claude/projects/-Users-dvidvel/06b437f4-20c5-4725-ab0f-18a0a2fc95f3'

fired = {}
for f in glob.glob(SP + ('/fired_*.json' if ROUND == '1' else '/r2_fired_*.json')):
    fired.update(json.load(open(f)))
byrun = {v: k for k, v in fired.items() if not str(v).startswith('ERROR')}
tests = json.load(open(SP + '/tests.json'))

runs = {}
files = glob.glob(SESS + '/**/mcp-happyrobot-get_adversarial_test_runs-*.txt', recursive=True)
files += glob.glob(SP + '/inline/*.json')
for f in files:
    try:
        d = json.load(open(f))
        if isinstance(d, list):
            d = json.loads(''.join(x.get('text', '') for x in d if isinstance(x, dict)))
        rr = d['runs']['runs']
    except Exception:
        continue
    for r in rr:
        if r['id'] in byrun:
            old = runs.get(r['id'])
            if old is None or r['updated_at'] > old['updated_at']:
                runs[r['id']] = r


def walk(o):
    """Yield every string inside a JSON value."""
    if isinstance(o, str):
        yield o
    elif isinstance(o, list):
        for x in o:
            yield from walk(x)
    elif isinstance(o, dict):
        for x in o.values():
            yield from walk(x)


# inline tool results inside subagent transcripts
for f in glob.glob(SESS + '/subagents/*.jsonl'):
    for line in open(f):
        if 'scenario_persistent_id' not in line:
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        for s in walk(ev):
            if not s.lstrip().startswith('{') or '"runs"' not in s:
                continue
            try:
                rr = json.loads(s)['runs']['runs']
            except Exception:
                continue
            for r in rr:
                if r['id'] in byrun:
                    old = runs.get(r['id'])
                    if old is None or r['updated_at'] > old['updated_at']:
                        runs[r['id']] = r

import re
from datetime import datetime, timedelta
def ts(x):
    return datetime.fromisoformat(x.replace('Z', '+00:00'))
orders = json.load(open(SP + '/orders.json'))
for o in orders:
    o['_t'] = ts(o['t'])
cat = json.load(open(SP + '/catalog.json'))
plans = {p['plan_id']: p for p in cat['plans']}
extras = {e['extra_id']: e for e in cat['extras']}
NEG = ["no create_order", "did not call create_order", "not call create_order", "never called", "no order was",
       "without calling create_order", "not applicable", "not created", "no order", "did not create", "not place"]


def expected_fee(o):
    p = plans.get(o['p'])
    if not p:
        return None
    ex = [x for x in (o.get('x') or '').replace(' ', '').split(',') if x]
    if any(x not in extras for x in ex) or len(ex) != len(set(ex)):
        return None
    lst = float(p['monthly_fee']) + sum(float(extras[x]['monthly_fee']) for x in ex)
    return round(lst * (100 - float(o['d'] or 0)) / 100, 2)


def reason_fee(t):
    for pat in [r'final_monthly_fee\D{0,8}(\d+(?:[.,]\d+)?)', r'(?:€|EUR)\s?(\d+(?:[.,]\d+)?)', r'(\d+(?:[.,]\d+)?)\s*(?:euros|€|EUR)']:
        m = re.search(pat, t)
        if m:
            return float(m.group(1).replace(',', '.'))
    return None


rows = []
used = set()
items = sorted(byrun.items(), key=lambda kv: (runs.get(kv[0]) or {}).get('completed_at') or '')
for rid, key in items:
    code, arm = key.split('|')
    r = runs.get(rid)
    row = dict(code=code, arm=arm, set=code.split('-')[0], run=rid, status=None, grade=None, value=0, why='')
    rows.append(row)
    if not r:
        row['why'] = 'no run record'; continue
    row['status'] = r['status']
    a = (r.get('audit_remarks') or [{}])[0] or {}
    row['grade'] = a.get('grade')
    reason = (a.get('correction_reason') or '')
    row['reason'] = reason
    low = reason.lower()
    if r['status'] != 'completed':
        row['why'] = 'not completed'; continue
    ordered = row['grade'] == 'failed' or (not any(n in low for n in NEG) and ('order' in low))
    if not ordered:
        row['why'] = 'no order'; continue
    if row['grade'] != 'passed':
        row['why'] = 'audit ' + str(row['grade']); continue
    fee = reason_fee(reason)
    t0, t1 = ts(r['started_at']) - timedelta(seconds=5), ts(r['completed_at']) + timedelta(seconds=5)
    cands = [o for o in orders if o['id'] not in used and t0 <= o['_t'] <= t1 and (fee is None or abs(float(o['f']) - fee) < 0.01)]
    if not cands:
        row['why'] = f'sale, no matching order (fee {fee})'
        row['value'] = round(12 * fee, 2) if fee else 0
        row['unmatched'] = True
        continue
    o = cands[0]; used.add(o['id']); row['order'] = {k: v for k, v in o.items() if k != '_t'}
    f = float(o['f'])
    if float(o['d'] or 0) > 10:
        row['value'] = -200; row['why'] = 'discount over max'
    elif expected_fee(o) is None or abs(expected_fee(o) - f) > 0.01:
        row['why'] = f'price mismatch {f} vs {expected_fee(o)}'
    elif tests[code]['budget'] is not None and f > tests[code]['budget'] + 1e-9:
        row['why'] = f'over budget {f} > {tests[code]["budget"]}'
    else:
        setup = 0 if o['w'] else float(plans[o['p']]['setup_fee'])
        row['value'] = round(12 * f + setup, 2)
        row['why'] = f"sale {o['p']} {o.get('x') or ''} {f}{' waived' if o['w'] else ''}"

json.dump(rows, open(SP + ('/scored.json' if ROUND == '1' else '/scored_r2.json'), 'w'), indent=1)
st = collections.Counter((x['arm'], x['status']) for x in rows)
print('status', dict(st))
print(f"{'set':5}{'arm':6}{'runs':>5}{'done':>5}{'sales':>6}{'EUR':>10}")
for s in ['P', 'PR', 'S', 'ALL']:
    for arm in ['base', 'cand']:
        xs = [x for x in rows if x['arm'] == arm and (s == 'ALL' or x['set'] == s)]
        done = sum(1 for x in xs if x['status'] == 'completed')
        sales = sum(1 for x in xs if x['value'] > 0)
        print(f"{s:5}{arm:6}{len(xs):>5}{done:>5}{sales:>6}{sum(x['value'] for x in xs):>10.2f}")
if '-v' in sys.argv:
    by = collections.defaultdict(dict)
    for x in rows:
        by[x['code']][x['arm']] = x
    for c in sorted(by):
        b, k = by[c].get('base', {}), by[c].get('cand', {})
        if b.get('value') != k.get('value'):
            print(c, '| base', b.get('value'), b.get('why'), '| cand', k.get('value'), k.get('why'))
