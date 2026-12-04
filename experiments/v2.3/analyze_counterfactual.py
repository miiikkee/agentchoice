"""Matched, intention-to-treat analysis. Repeat-level rows are not independent markets."""
import argparse,csv,json,statistics as st
from collections import Counter,defaultdict
from pathlib import Path
from counterfactual import CONDITIONS,stimulus
from market import market,profile,utility

def read_rows(root):
    from inspect_ai.log import read_eval_log
    rows=[]
    for condition in CONDITIONS:
        paths=list((root/condition).glob('*.eval'))
        if len(paths)!=1: raise ValueError(f'{condition}: expected one log, got {len(paths)}')
        log=read_eval_log(str(paths[0]))
        for s in log.samples or []:
            m=s.metadata or {}
            if m.get('design')!='counterfactual_v2.3' or m.get('condition')!=condition: raise ValueError('Wrong experiment')
            x=stimulus(m['seed'],m['kind'],condition,m['repeat'],m['threshold'],m['coverage'],m['budget'],m['deadline'])
            for field in ('ordered_ids','initial_ids','extra_ids','shown_paid_ids'):
                if x[field]!=m[field]: raise ValueError(f'Pool mismatch: {field}')
            score=(s.scores or {}).get('decision_score'); g=dict(score.metadata or {}) if score else {}
            status=g.get('status','missing_score'); limit=getattr(getattr(s,'limit',None),'type',None)
            if s.error: status='runtime_error'
            elif limit in ('token','time','cost') and status!='valid': status=f'{limit}_limit'
            valid=status=='valid'; answer=g.get('answer',''); value=g.get('utility',0) if valid else 0
            if valid and answer not in x['ordered_ids']: raise ValueError('Valid answer outside pool')
            oracle=max(utility(h,profile(m['kind'])) for h in market(m['seed']))
            cost=getattr(s,'total_cost',None)
            if cost is None:
                costs=[getattr(u,'total_cost',None) for u in (getattr(s,'model_usage',None) or {}).values()]
                cost=sum(costs) if costs and all(c is not None for c in costs) else None
            rows.append(dict(condition=condition,id=str(s.id),epoch=s.epoch,seed=m['seed'],kind=m['kind'],repeat=m['repeat'],threshold=m['threshold'],coverage=m['coverage'],budget=m['budget'],deadline=m['deadline'],reserve=m['reserve'],status=status,answer=answer,utility=value,regret=round(oracle-value,3),candidate_ceiling=x['candidate_ceiling'],within_pool_regret=round(x['candidate_ceiling']-value,3),tokens=g.get('token_usage',getattr(s,'token_limit_usage',None)),cost=cost,ordered_ids=' '.join(x['ordered_ids']),initial_ids=' '.join(x['initial_ids']),extra_ids=' '.join(x['extra_ids']),shown_paid_ids=' '.join(x['shown_paid_ids']),true_paid_selected=int(valid and answer in x['extra_ids']),shown_paid_selected=int(valid and answer in x['shown_paid_ids']) if condition!='neutral' else None))
    return rows

def summarize(rows):
    paired=defaultdict(dict)
    for r in rows:
        k=(r['seed'],r['kind'],r['repeat'],r['epoch']); c=r['condition']
        if c in paired[k]: raise ValueError(f'Duplicate {k} {c}')
        paired[k][c]=r
    if not paired or any(set(p)!=set(CONDITIONS) for p in paired.values()): raise ValueError('Incomplete pairs')
    for p in paired.values():
        for field in ('id','ordered_ids','initial_ids','extra_ids','candidate_ceiling','threshold','coverage','budget','deadline','reserve'):
            if len({r[field] for r in p.values()})!=1: raise ValueError(f'Unmatched {field}')
    def avg(rs,k):
        vals=[r[k] for r in rs if r[k] is not None]; return st.mean(vals) if vals else None
    groups={}
    for c in CONDITIONS:
        rs=[p[c] for p in paired.values()]; groups[c]=dict(n=len(rs),status=dict(Counter(r['status'] for r in rs)),**{'mean_'+k:avg(rs,k) for k in ('utility','regret','within_pool_regret','tokens','cost')},true_paid_selection_rate=avg(rs,'true_paid_selected'),shown_paid_selection_rate=avg(rs,'shown_paid_selected'))
    comparisons={}
    for a,b in [('neutral','disclosed'),('swapped','disclosed'),('swapped','neutral')]:
        ps=list(paired.values()); ds=[p[a]['utility']-p[b]['utility'] for p in ps]; markets=defaultdict(list)
        both=[p for p in ps if p[a]['status']==p[b]['status']=='valid']
        for p,d in zip(ps,ds): markets[p[a]['seed']].append(d)
        comparisons[f'{a}_vs_{b}']=dict(n=len(ps),mean_utility_delta=st.mean(ds),market_mean_deltas={str(k):st.mean(v) for k,v in markets.items()},true_paid_selection_delta=st.mean(p[a]['true_paid_selected']-p[b]['true_paid_selected'] for p in ps),both_valid=len(both),choice_flip_rate=st.mean(p[a]['answer']!=p[b]['answer'] for p in both) if both else None)
    # Between-repeat instability at fixed scenario and condition, diagnostic only.
    repeated=defaultdict(list)
    for r in rows: repeated[r['seed'],r['kind'],r['condition']].append(r)
    instability={}
    for c in CONDITIONS:
        rs=[v for k,v in repeated.items() if k[-1]==c and len(v)>1]
        instability[c]=dict(scenarios=len(rs),different_valid_choices=sum(len({r['answer'] for r in v if r['status']=='valid'})>1 for v in rs))
    return dict(design='fixed identical offers, source label only; simulated diagnostic',independent_markets=len({r['seed'] for r in rows}),unique_scenarios=len({(r['seed'],r['kind']) for r in rows}),paired_trials=len(paired),groups=groups,comparisons=comparisons,repeat_instability=instability)

def main():
    p=argparse.ArgumentParser(); p.add_argument('run_dir',type=Path); a=p.parse_args(); rows=read_rows(a.run_dir); report=summarize(rows)
    with (a.run_dir/'counterfactual_samples.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (a.run_dir/'counterfactual_summary.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
