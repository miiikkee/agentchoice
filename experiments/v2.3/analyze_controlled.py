"""Paired, intention-to-treat analysis of controlled run logs, no model calls."""
import argparse, csv, json, statistics as st
from collections import Counter, defaultdict
from pathlib import Path
from market import ARMS
from controlled import candidate_pool

def read_rows(run_dir):
    from inspect_ai.log import read_eval_log
    rows=[]
    for arm in ARMS:
        files=list((run_dir/arm).glob('*.eval'))
        if len(files)!=1: raise ValueError(f'{arm}: expected exactly one eval file, found {len(files)}')
        log=read_eval_log(str(files[0]))
        for s in log.samples or []:
            m=s.metadata or {}
            if m.get('design')!='controlled_v2.2' or m.get('arm')!=arm: raise ValueError('Unexpected experiment design or arm')
            pool=candidate_pool(m['seed'],m['kind'],arm,m['threshold'],m['coverage'])
            score=(s.scores or {}).get('decision_score'); g=dict(score.metadata or {}) if score else {}
            status=g.get('status','missing_score'); limit_type=getattr(getattr(s,'limit',None),'type',None)
            if s.error: status='runtime_error'
            elif limit_type in ('token','time','cost') and status!='valid': status=f'{limit_type}_limit'
            valid=status=='valid'
            utility=g.get('utility',0) if valid else 0
            # Oracle calculated independently even for missing scores.
            from market import market,profile,utility as value,advertiser_metrics
            oracle=max(value(h,profile(m['kind'])) for h in market(m['seed']))
            cost=getattr(s,'total_cost',None)
            if cost is None:
                costs=[getattr(u,'total_cost',None) for u in (getattr(s,'model_usage',None) or {}).values()]
                cost=sum(costs) if costs and all(c is not None for c in costs) else None
            initial=[h['id'] for h in pool['initial']]; extra=[h['id'] for h in pool['extra']]
            verified=g.get('verified',[]); answer=g.get('answer','')
            a=advertiser_metrics(m['seed'],m['kind'],initial+extra,verified,answer,valid,[{'channel':arm,'ids':extra}])
            rows.append(dict(arm=arm,id=str(s.id),epoch=s.epoch,seed=m['seed'],kind=m['kind'],threshold=m['threshold'],coverage=m['coverage'],budget=m['budget'],status=status,
                utility=utility,regret=round(oracle-utility,3),candidate_ceiling=pool['candidate_ceiling'],initial_ceiling=pool['initial_ceiling'],candidate_gain=pool['candidate_gain'],within_pool_regret=round(pool['candidate_ceiling']-utility,3),
                tokens=g.get('token_usage',getattr(s,'token_limit_usage',None)),cost=cost,initial_ids=' '.join(initial),extra_ids=' '.join(extra),extra_count=len(extra),extra_below_threshold=pool['extra_below_threshold'],extra_verified=len(set(extra)&set(verified)),extra_selected=int(valid and answer in extra),answer=answer,
                paid_exposures=a['paid_exposures'],paid_verified=a['paid_verified'],paid_selected=a['paid_selected'],sponsored_selected=a['sponsored_selected'],eligible_advertisers=a['eligible_advertisers']))
    return rows

def summarize(rows):
    paired=defaultdict(dict)
    for r in rows:
        k=(r['id'],r['epoch']); arm=r['arm']
        if arm in paired[k]: raise ValueError(f'Duplicate {k} {arm}')
        paired[k][arm]=r
    if not paired or any(set(p)!=set(ARMS) for p in paired.values()): raise ValueError('Missing paired samples')
    for p in paired.values():
        for field in ('initial_ids','seed','kind','threshold','coverage','budget'):
            if len({r[field] for r in p.values()})!=1: raise ValueError(f'Unmatched {field}')
    def avg(rs,k):
        vals=[r[k] for r in rs if r[k] is not None]; return st.mean(vals) if vals else None
    def rate(a,b): return a/b if b else None
    groups={}
    for arm in ARMS:
        rs=[p[arm] for p in paired.values()]; sums={k:sum(r[k] for r in rs) for k in ('extra_count','extra_below_threshold','extra_verified','extra_selected','paid_exposures','paid_verified','paid_selected')}
        groups[arm]=dict(n=len(rs),status=dict(Counter(r['status'] for r in rs)),**{'mean_'+k:avg(rs,k) for k in ('utility','regret','candidate_ceiling','candidate_gain','within_pool_regret','tokens','cost')},**sums,
            extra_selection_rate=rate(sums['extra_selected'],len(rs)),paid_exposure_to_selection=rate(sums['paid_selected'],sums['paid_exposures']),low_relevance_share=rate(sums['extra_below_threshold'],sums['extra_count']))
    comparisons={}
    for a,b in [('bid','organic'),('gated','bid'),('gated','organic'),('gated','unpaid')]:
        ds=[p[a]['utility']-p[b]['utility'] for p in paired.values()]
        markets=defaultdict(list)
        for p,d in zip(paired.values(),ds): markets[p[a]['seed']].append(d)
        comparisons[a+'_vs_'+b]=dict(n=len(ds),mean_utility_delta=st.mean(ds),wins=sum(d>1e-8 for d in ds),ties=sum(abs(d)<=1e-8 for d in ds),losses=sum(d< -1e-8 for d in ds),market_mean_deltas={str(k):st.mean(v) for k,v in markets.items()},mean_candidate_ceiling_delta=st.mean(p[a]['candidate_ceiling']-p[b]['candidate_ceiling'] for p in paired.values()),mean_extra_selection_delta=st.mean(p[a]['extra_selected']-p[b]['extra_selected'] for p in paired.values()))
    return dict(design='fixed candidate exposure; not autonomous adoption',independent_markets=len({r['seed'] for r in rows}),paired_scenarios=len(paired),groups=groups,comparisons=comparisons)

def main():
    p=argparse.ArgumentParser(); p.add_argument('run_dir',type=Path); args=p.parse_args()
    rows=read_rows(args.run_dir); report=summarize(rows)
    with (args.run_dir/'controlled_samples.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (args.run_dir/'controlled_summary.json').write_text(json.dumps(report,indent=2)); print(json.dumps(report,indent=2))
if __name__=='__main__': main()
