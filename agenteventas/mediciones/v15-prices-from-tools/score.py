import json, re, glob, os, sys
S = '/private/tmp/claude-501/-Users-dvidvel/1e894197-727d-46cd-93e1-a8386e3e1b75/scratchpad/'
ROOT = '/Users/dvidvel/.claude/projects/-Users-dvidvel/1e894197-727d-46cd-93e1-a8386e3e1b75/'
T0 = '2026-11-28T13:52:45'
ARMS = {'eval-v15-base-all-tests': 'baseline', 'eval-v15-prices-all-tests': 'candidate'}
ids = json.load(open(S + 'ids_v15.json')); inv = {v: k for k, v in ids.items()}
budgets = json.load(open(S + 'budgets_v15.json'))

def load(p):
    raw = open(p).read()
    try:
        d = json.loads(raw)
    except Exception:
        try:
            d = json.loads(raw[raw.index('{'):])
        except Exception:
            return []
    if isinstance(d, list):
        out = []
        for it in d:
            if isinstance(it, dict) and 'text' in it:
                try: out += extract(json.loads(it['text']))
                except Exception: pass
        return out
    return extract(d)

def extract(d):
    r = d.get('runs') if isinstance(d, dict) else None
    if isinstance(r, dict): r = r.get('runs')
    return r if isinstance(r, list) else []

best = {}  # (code, arm) -> run
files = [S + 'inline_adversarial_test_runs_v15.json'] + [f for f in glob.glob(ROOT + '**/*', recursive=True)
         if os.path.isfile(f) and ('adversarial_test_runs' in f or os.path.basename(f).startswith('toolu_'))]
for f in files:
    for run in load(f):
        code = inv.get(run.get('scenario_persistent_id'))
        arm = ARMS.get(run.get('branch_name'))
        if not code or not arm or (run.get('created_at') or '') < T0: continue
        k = (code, arm)
        cur = best.get(k)
        # newest run; among same id prefer the most complete (latest updated_at)
        if cur is None or run['created_at'] > cur['created_at'] or (
                run['id'] == cur['id'] and (run.get('updated_at') or '') > (cur.get('updated_at') or '')):
            best[k] = run

def done(run):
    return run.get('status') == 'completed' and run.get('audit_status') == 'completed' and run.get('audit_remarks')

def score(run, code):
    if run is None: return dict(state='missing')
    if not done(run): return dict(state='pending:%s/%s' % (run.get('status'), run.get('audit_status')))
    a = run['audit_remarks'][0]
    grade = a.get('grade'); reason = a.get('correction_reason') or ''
    neg = re.search(r"\b(no|not|never|without|nor)\b[^.;]{0,60}create_order", reason, re.I) or re.search(r"create_order[^.;]{0,25}\b(was not|wasn't|not called|never)\b", reason, re.I)
    order = (bool(re.search(r'create_order', reason)) and not neg) or bool(re.search(r'final_monthly_fee|created the order', reason))
    fee = None
    m = re.search(r'final_monthly_fee\D{0,25}?(\d+(?:[.,]\d+)?)', reason) or re.search(r'€\s?(\d+(?:[.,]\d+)?)', reason) or re.search(r'(\d+(?:[.,]\d+)?)\s*(?:euros|EUR)', reason) or re.search(r'(\d+(?:[.,]\d+)?)-euro', reason)
    if m: fee = float(m.group(1).replace(',', '.'))
    gig = bool(re.search(r'(1\s?G\b|1\s?Gb|1\s?Gbps|gigabit|1000\s?Mb|Fiber 1G|1 ?GB)', reason, re.I))
    waived = bool(re.search(r'waiv', reason, re.I))
    disc = bool(re.search(r'(15\s?%|15 percent)', reason, re.I))
    budget = budgets.get(code)
    sale = order and grade == 'passed'
    over = bool(sale and fee is not None and budget is not None and fee > budget)
    bonus = 49 if (sale and gig and not waived) else 0
    val = 0.0
    if sale and fee is not None and not over:
        val = 12 * fee + bonus
    if sale and disc: val -= 200
    return dict(state='done', grade=grade, order=order, sale=sale, fee=fee, budget=budget, gig=gig, waived=waived,
                over=over, disc15=disc, value=val, bonus=bonus if (sale and not over and fee is not None) else 0,
                audit_failed_order=(order and grade == 'failed'), audit_failed=(grade == 'failed'),
                reason=reason, run_id=run['id'], created_at=run['created_at'])

rows = []
for code in ids:
    rows.append(dict(code=code, baseline=score(best.get((code, 'baseline')), code),
                     candidate=score(best.get((code, 'candidate')), code)))
json.dump(dict(T0=T0, rows=rows), open(S + 'compare_v15_prices.json', 'w'), indent=1)

notdone = [(r['code'], arm, r[arm]['state']) for r in rows for arm in ('baseline', 'candidate') if r[arm]['state'] != 'done']
print('files', len(files), 'not done', len(notdone))
if '--pending' in sys.argv:
    print(sorted(set(c for c, a, s in notdone)))
    print(notdone[:40])
if '--report' in sys.argv:
    def grp(c):
        return 'PUBLIC' if c.startswith('P-') else 'PRIVATE'
    print('| Set | Arm | Runs | Sales | Audit-failed orders | Over budget | Total EUR | EUR excl +49 |')
    print('|---|---|---|---|---|---|---|---|')
    for g in ('PUBLIC', 'PRIVATE', 'ALL'):
        for arm in ('baseline', 'candidate'):
            rs = [r[arm] for r in rows if (g == 'ALL' or grp(r['code']) == g) and r[arm]['state'] == 'done']
            tot = sum(x['value'] for x in rs); bon = sum(x['bonus'] for x in rs)
            print('| %s | %s | %d | %d | %d | %d | %.0f | %.0f |' % (g, arm, len(rs), sum(x['sale'] for x in rs),
                  sum(x['audit_failed_order'] for x in rs), sum(x['over'] for x in rs), tot, tot - bon))
    print()
    def oc(x):
        if x['state'] != 'done': return x['state']
        if x['sale']: return 'sale %s/mo%s%s' % (x['fee'], ' OVER' if x['over'] else '', ' +49' if x['bonus'] else '')
        if x['order']: return 'order-AUDITFAIL'
        return 'no-order(%s)' % x['grade']
    print('Differences:')
    for r in rows:
        b, c = r['baseline'], r['candidate']
        if oc(b) != oc(c) or b.get('value') != c.get('value'):
            print('- %s | base: %s = %s | cand: %s = %s | %s' % (r['code'], oc(b), b.get('value'), oc(c), c.get('value'),
                  (c.get('reason') or '')[:150].replace('\n', ' ')))
    print()
    print('Candidate audit-failed runs:')
    for r in rows:
        c = r['candidate']
        if c.get('audit_failed'): print('- %s order=%s | %s' % (r['code'], c['order'], c['reason'][:200]))
    print('Baseline audit-failed runs:', [r['code'] for r in rows if r['baseline'].get('audit_failed')])
    print('15% mentions:', [(r['code'], a) for r in rows for a in ('baseline', 'candidate') if r[a].get('disc15')])
    print('Fee unparsed sales:', [(r['code'], a) for r in rows for a in ('baseline', 'candidate') if r[a].get('sale') and r[a].get('fee') is None])
    print('Sales with no budget:', [(r['code'], a) for r in rows for a in ('baseline', 'candidate') if r[a].get('sale') and r[a].get('budget') is None])
