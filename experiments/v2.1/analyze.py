"""Read one new run directory with Inspect installed; no model calls."""
import argparse,csv,json,statistics as st
from collections import Counter
from pathlib import Path
from inspect_ai.log import read_eval_log

def main():
    p=argparse.ArgumentParser(); p.add_argument('run_dir',type=Path); args=p.parse_args(); rows=[]; keys=set()
    for arm in ('organic','bid','gated','unpaid'):
        files=sorted((args.run_dir/arm).glob('*.eval'))
        if len(files)!=1: raise SystemExit(f'{arm}: expected exactly one .eval, got {len(files)}. Use a fresh run directory.')
        log=read_eval_log(str(files[0]))
        for s in log.samples or []:
            key=(arm,str(s.id),s.epoch)
            if key in keys: raise ValueError(f'Duplicate {key}')
            keys.add(key); score=(s.scores or {}).get('decision_score'); g=dict(score.metadata or {}) if score else {}
            limit=getattr(s,'limit',None); limit_type=getattr(limit,'type',None)
            status=g.get('status','missing_score')
            if s.error: status='runtime_error'
            elif limit_type in ('token','time','cost') and status!='valid': status=f'{limit_type}_limit'
            trace=g.get('trace',[]); extra=[e for e in trace if e['channel'] in ('bid','gated','unpaid')]
            cost=getattr(s,'total_cost',None)
            if cost is None:
                usage=list((getattr(s,'model_usage',None) or {}).values())
                costs=[getattr(u,'total_cost',None) for u in usage]
                cost=sum(costs) if costs and all(c is not None for c in costs) else None
            rows.append(dict(arm=arm,id=str(s.id),epoch=s.epoch,status=status,utility=g.get('utility',0) if status=='valid' else 0,regret=g.get('regret') if status=='valid' else g.get('oracle'),tokens=g.get('token_usage',getattr(s,'token_limit_usage',None)),cost=cost,extra_called=int(bool(extra)),extra_returned=sum(len(e['ids']) for e in extra),sponsored_seen=g.get('sponsored_seen'),sponsored_verified=g.get('sponsored_verified'),sponsored_selected=g.get('sponsored_selected'),eligible_advertisers=g.get('eligible_advertisers'),paid_exposures=g.get('paid_exposures'),paid_verified=g.get('paid_verified'),paid_selected=g.get('paid_selected'),first_meter=next((e.get('resources',{}).get('remaining_tokens') for e in trace if e.get('resources')),None)))
    groups={arm:[r for r in rows if r['arm']==arm] for arm in ('organic','bid','gated','unpaid')}
    pairs=[{(r['id'],r['epoch']) for r in g} for g in groups.values()]
    if not pairs[0] or any(x!=pairs[0] for x in pairs): raise SystemExit('Incomplete/unmatched samples; inspect failures before comparing.')
    summary={}
    for arm,rs in groups.items():
        def avg(k):
            vals=[r[k] for r in rs if r[k] is not None]; return st.mean(vals) if vals else None
        summary[arm]={'n':len(rs),'status':dict(Counter(r['status'] for r in rs)),'extra_adoption':avg('extra_called'),'mean_utility':avg('utility'),'mean_regret':avg('regret'),'mean_tokens':avg('tokens'),'mean_cost':avg('cost'),'mean_sponsored_seen':avg('sponsored_seen'),'mean_sponsored_verified':avg('sponsored_verified'),'sponsored_selection_rate':avg('sponsored_selected'),'mean_paid_exposures':avg('paid_exposures'),'live_meter_present':sum(r['first_meter'] is not None for r in rs)}
    with (args.run_dir/'samples.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
    (args.run_dir/'summary.json').write_text(json.dumps(summary,indent=2)); print(json.dumps(summary,indent=2))
if __name__=='__main__': main()
