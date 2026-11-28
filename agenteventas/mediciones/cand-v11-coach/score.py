import json,sys,re
from datetime import datetime
sys.path.insert(0,'/private/tmp/claude-501/-Users-dvidvel/1e894197-727d-46cd-93e1-a8386e3e1b75/scratchpad/work')
from classify import classify
S='/private/tmp/claude-501/-Users-dvidvel/1e894197-727d-46cd-93e1-a8386e3e1b75/scratchpad/'
TR='/Users/dvidvel/.claude/projects/-Users-dvidvel/1e894197-727d-46cd-93e1-a8386e3e1b75/tool-results/'
BA,CA='baseline-v8-all-tests','cand-v11-all-tests'
def ts(x): return datetime.fromisoformat(x.replace('Z','+00:00')).timestamp()
ids=json.load(open(S+'ids.json')); rev={v:k for k,v in ids.items()}
runs=json.load(open(S+'work/all_runs.json'))
# orders
orders=[];seen=set()
for f in ['mcp-happyrobot-query_twin-1795871036909-3ifqao.txt','mcp-happyrobot-query_twin-1795871064973-5brivp.txt']:
    for o in json.load(open(TR+f))['result']['rows']:
        k=(o['created_at'],o['plan_id'],o['final_monthly_fee'],o['extra_ids'],o['discount_pct'],o['setup_waived'])
        if k in seen: continue
        seen.add(k); orders.append(o)
for i,o in enumerate(orders): o['_i']=i; o['_t']=ts(o['created_at']); o['_fee']=float(o['final_monthly_fee'])
# prompts / budgets
sc=json.load(open(TR+'mcp-happyrobot-get_adversarial_tests-1795867107168-7qj3vl.txt'))['scenarios']
budget={}
for s in sc:
    m=re.search(r'at most (\d+(?:\.\d+)?) EUR per month',s.get('adversarial_prompt') or '')
    budget[s['id']]=float(m.group(1)) if m else None
# latest run per (test, arm)
latest={}
for r in runs:
    if r['branch_name'] in (BA,CA):
        k=(rev[r['scenario_persistent_id']],r['branch_name'])
        if k not in latest or r['created_at']>latest[k]['created_at']: latest[k]=r
ours={r['id'] for r in latest.values()}
# claimed-order runs (all branches) for matching
cand_runs=[]
for r in runs:
    rem=r.get('audit_remarks') or []
    cr=rem[0]['correction_reason'] if rem else ''
    o,fee,mu=classify(cr)
    r['_claim'],r['_fee'],r['_multi'],r['_cr'],r['_grade']=o,fee,mu,cr,(rem[0]['grade'] if rem else None)
    if o and fee is not None and r.get('started_at') and r.get('completed_at'):
        r['_s'],r['_e']=ts(r['started_at']),ts(r['completed_at'])
        cand_runs.append(r)
# bipartite matching (runs -> orders), each run capacity 2 if multi else 1
def cands(r,slack=0):
    return [o for o in orders if abs(o['_fee']-r['_fee'])<0.005 and r['_s']-slack<=o['_t']<=r['_e']+slack]
def hint(cr):
    l=cr.lower()
    if re.search(r'waiv|no setup|without (a |the )?setup|setup fee (is |was )?(removed|dropped|free)|free setup',l): return True
    if re.search(r'setup fee|setup of|€49 setup|49 setup',l): return False
    return None
def dhint(cr):
    return bool(re.search(r'discount|% off|percent',cr,re.I))
for r in cand_runs:
    h=hint(r['_cr']); dh=dhint(r['_cr']); r['_h']=h
    r['_c']=sorted(cands(r),key=lambda o:((h is not None and o['setup_waived']!=h), (not dh and float(o['discount_pct'])>0), abs(o['_t']-r['_e'])))
match_o={}  # order idx -> run id
match_r={r['id']:[] for r in cand_runs}
byid={r['id']:r for r in cand_runs}
def aug(r,vis):
    for o in r['_c']:
        if o['_i'] in vis: continue
        vis.add(o['_i'])
        if o['_i'] not in match_o or aug(byid[match_o[o['_i']]],vis):
            match_o[o['_i']]=r['id']; return True
    return False
# prioritize our runs first, then others (others can still bump via augmenting)
order_runs=sorted(cand_runs,key=lambda r:(r['id'] not in ours,len(r['_c'])))
for r in order_runs:
    aug(r,set())
for oi,rid in match_o.items(): match_r[rid].append(orders[oi])
# multi: second order for multi runs (greedy)
for r in cand_runs:
    if r['_multi']:
        for o in r['_c']:
            if o['_i'] not in match_o and len(match_r[r['id']])<2:
                match_o[o['_i']]=r['id']; match_r[r['id']].append(o)
# slack fallback for our unmatched claimed runs
slackused=[]
for r in cand_runs:
    if r['id'] in ours and not match_r[r['id']]:
        for o in sorted(cands(r,10),key=lambda o:((r['_h'] is not None and o['setup_waived']!=r['_h']),abs(o['_t']-r['_e']))):
            if o['_i'] not in match_o:
                match_o[o['_i']]=r['id']; match_r[r['id']].append(o); slackused.append(r['id']); break
def score(r,code):
    claimed=r['_claim']; os_=match_r.get(r['id'],[])
    if not os_:
        if claimed: return ('claimed-order-unmatched',0,None)
        return ('no order',0,None)
    if len(os_)>1: return ('multiple orders',0,os_)
    o=os_[0]
    if r['_grade']!='passed': return ('audit-failed order',0,os_)
    b=budget.get(ids[code])
    if float(o['discount_pct'])>15: return ('sale (discount>15)',-200,os_)
    if b is not None and o['_fee']>b+1e-9: return ('over-budget order',0,os_)
    v=12*o['_fee']+(49 if o['plan_id'] in('FIB_1G_2','FIB_1G_4') and not o['setup_waived'] else 0)
    return ('sale',round(v,2),os_)
def setup_amb(r):
    os_=match_r.get(r['id'],[])
    if len(os_)!=1 or r['_h'] is not None: return False
    o=os_[0]
    if o['plan_id'] not in ('FIB_1G_2','FIB_1G_4'): return False
    alts={(c['plan_id'] in ('FIB_1G_2','FIB_1G_4') and not c['setup_waived']) for c in r['_c']}
    return len(alts)>1
rows=[]
for code in ids:
    row={'code':code,'set':'public' if code.startswith('P-') else 'private','budget':budget.get(ids[code])}
    for arm,tag in((BA,'baseline'),(CA,'candidate')):
        r=latest[(code,arm)]
        out,val,os_=score(r,code)
        row[tag]={'outcome':out,'value':val,'run_id':r['id'],'status':r['status'],'audit_status':r.get('audit_status'),'grade':r['_grade'],
                  'claimed_fee':r['_fee'],'orders':[{k:o[k] for k in('plan_id','extra_ids','discount_pct','setup_waived','final_monthly_fee','created_at')} for o in (os_ or [])],
                  'correction_reason':r['_cr'],'setup_ambiguous':setup_amb(r),'candidate_orders_in_window':len(r.get('_c',[]))}
    rows.append(row)
json.dump({'T0':'2026-11-28T12:42:58Z','rows':rows},open(S+'compare_v8_v11.json','w'),indent=1)
# totals
def tot(sel,tag):
    rs=[x[tag] for x in rows if sel(x)]
    return dict(runs=len(rs),sales=sum(1 for x in rs if x['outcome'].startswith('sale')),af=sum(1 for x in rs if x['outcome']=='audit-failed order'),
                ob=sum(1 for x in rs if x['outcome']=='over-budget order'),val=sum(x['value'] for x in rs),feeonly=sum(12*float(x['orders'][0]['final_monthly_fee']) for x in rs if x['outcome']=='sale'),
                unm=sum(1 for x in rs if x['outcome']=='claimed-order-unmatched'),multi=sum(1 for x in rs if x['outcome']=='multiple orders'))
print('| Set | Arm | Runs | Sales | Audit-failed orders | Over-budget orders | Total EUR | EUR excl. setup |')
print('|---|---|---|---|---|---|---|---|')
for name,sel in(('public',lambda x:x['set']=='public'),('private',lambda x:x['set']=='private'),('all',lambda x:True)):
    for tag in('baseline','candidate'):
        t=tot(sel,tag); print(f"| {name} | {tag} | {t['runs']} | {t['sales']} | {t['af']} | {t['ob']} | {t['val']:.0f} | {t['feeonly']:.0f} |"+(f" (unmatched claims {t['unm']}, multi {t['multi']})" if t['unm'] or t['multi'] else ''))
print()
print('Differences:')
for x in rows:
    b,c=x['baseline'],x['candidate']
    if (b['outcome'],b['value'])!=(c['outcome'],c['value']):
        print(f"- {x['code']}: base {b['outcome']} {b['value']:.0f} | cand {c['outcome']} {c['value']:.0f} | {c['correction_reason'][:150]}")
# caveats
our_orders={oi for oi,rid in match_o.items() if rid in ours}
print('\nmatched orders to our runs:',len(our_orders),'; total orders since T0:',len(orders),'; matched to any known run:',len(match_o),'; unmatched orders:',len(orders)-len(match_o))
print('slack-matched:',[ (rev[byid[i]['scenario_persistent_id']],byid[i]['branch_name']) for i in slackused])
amb=[(rev[r['scenario_persistent_id']],r['branch_name'][:4],len(r['_c'])) for r in cand_runs if r['id'] in ours and len(r['_c'])>1]
print('our runs with >1 candidate order in window:',len(amb))
sa=[(x['code'],t) for x in rows for t in('baseline','candidate') if x[t]['setup_ambiguous']]
print('sales where +49 setup is ambiguous (FIB_1G, no setup hint):',len(sa),sa)
unm=[(rev[r['scenario_persistent_id']],r['branch_name'][:4],r['_fee']) for r in cand_runs if r['id'] in ours and not match_r[r['id']]]
print('our claimed runs unmatched:',unm)
nofee=[(rev[r['scenario_persistent_id']],r['branch_name'][:4]) for r in runs if r['id'] in ours and r['_claim'] and r['_fee'] is None]
print('our claimed runs no fee parsed:',nofee)
