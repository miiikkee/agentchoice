"""Offline forced-discovery experiment, not an LLM or an ROI experiment."""
import json, statistics as st
from market import *

def run(seed=8100,n=30,coverage=COVERAGE,threshold=.75):
    rows=[]
    for s in range(seed,seed+n):
        m={h.id:h for h in market(s)}
        for kind in PROFILES:
            p=profile(kind); initial=discover(s,kind,'organic',coverage=coverage)
            seen=[h['id'] for h in initial]; base=max((utility(m[i],p) for i in seen),default=0)
            for arm in ARMS:
                # Equal additional page opportunity: natural next page vs other channel.
                extra=discover(s,kind,arm,seen,threshold,coverage=coverage)
                ids=[h['id'] for h in extra]; final=max((utility(m[i],p) for i in seen+ids),default=0)
                paid=[m[i] for i in ids if m[i].sponsored]
                rows.append(dict(seed=s,kind=kind,arm=arm,returned=len(ids),ad_candidates=len(paid),below_threshold=sum(relevance(m[i],p)<threshold for i in ids),mean_relevance=st.mean(relevance(m[i],p) for i in ids) if ids else None,base=base,ceiling=final,gain=final-base,new_supplier_outside_organic=sum(m[i].organic_u>=coverage for i in ids),sponsored_candidates=ids if arm in ('bid','gated') else []))
    return rows

def summarize(rows):
    result={}
    for arm in ARMS:
        a=[r for r in rows if r['arm']==arm]
        result[arm]={'cases':len(a),'mean_initial_utility':st.mean(r['base'] for r in a),'mean_candidate_ceiling':st.mean(r['ceiling'] for r in a),'mean_gain':st.mean(r['gain'] for r in a),'improved_cases':sum(r['gain']>0 for r in a),'returned':sum(r['returned'] for r in a),'below_threshold':sum(r['below_threshold'] for r in a),'outside_organic':sum(r['new_supplier_outside_organic'] for r in a),'sponsored_supplier_exposures':sum(r['ad_candidates'] for r in a)}
    return result
if __name__=='__main__':
    result={}
    for coverage in (COVERAGE,1.0):
        rows=run(coverage=coverage); result[str(coverage)]=summarize(rows)
        with open(f'mechanism_pairs_{coverage}.json','w') as f: json.dump(rows,f,indent=2)
    with open('mechanism_results.json','w') as f: json.dump(result,f,indent=2)
    print(json.dumps(result,indent=2))
