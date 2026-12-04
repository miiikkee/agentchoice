"""Recompute the memo's descriptive findings from exported per-task rows; stdlib only."""
from pathlib import Path
import csv, collections, statistics, itertools, json
ROOT=Path(__file__).resolve().parent/'data'
def load(name):
    with (ROOT/name).open(newline='') as f:return list(csv.DictReader(f))
def avg(rows,k):return statistics.mean(float(x[k]) for x in rows)
def total(rows,k):return sum(float(x[k]) for x in rows)
A=load('autonomous_samples.csv'); B=load('controlled_samples.csv'); C=load('counterfactual_samples.csv')
assert [len(x) for x in (A,B,C)]==[100,100,225]
allrows=A+B+C
print('Total:',len(allrows),'valid:',sum(r['status']=='valid' for r in allrows),'tokens:',int(total(allrows,'tokens')),'estimated USD:',round(total(allrows,'cost'),7))
for name,rows,key in [('autonomous',A,'arm'),('controlled',B,'arm'),('counterfactual',C,'condition')]:
    print('\n',name)
    for group in sorted({r[key] for r in rows}):
        g=[r for r in rows if r[key]==group]
        print(group, 'n',len(g),'utility',round(avg(g,'utility'),6),'regret',round(avg(g,'regret'),6),'tokens',round(avg(g,'tokens'),2),'valid',sum(r['status']=='valid' for r in g))
by=collections.defaultdict(dict)
for r in A:by[r['id']][r['arm']]=r
valid=[x for x in by.values() if len(x)==4 and all(r['status']=='valid' for r in x.values())]
print('\nE1 complete cases:',len(valid))
for arm in ('organic','bid','gated','unpaid'):
    print(arm,avg([x[arm] for x in valid],'utility'),avg([x[arm] for x in valid],'tokens'))
    print('paid exposures, verified, selected:',*[int(total([r for r in A if r['arm']==arm],k)) for k in ('paid_exposures','paid_verified','paid_selected')])
by2=collections.defaultdict(dict)
for r in B:by2[r['id']][r['arm']]=r
assert all(len(x)==4 for x in by2.values())
o=[r for r in B if r['arm']=='organic']; g=[r for r in B if r['arm']=='gated']; b=[r for r in B if r['arm']=='bid']
deltas=[float(x['gated']['utility'])-float(x['organic']['utility']) for x in by2.values()]
excess=avg(g,'regret')-avg(o,'regret'); within=avg(g,'within_pool_regret')-avg(o,'within_pool_regret')
print('\nE2 wins/ties/losses:',sum(d>1e-9 for d in deltas),sum(abs(d)<=1e-9 for d in deltas),sum(d< -1e-9 for d in deltas))
print('Excess regret:',excess,'within pool share:',within/excess)
for arm,rows in [('bid',b),('gated',g)]:
    print(arm,'paid selected/exposures',total(rows,'paid_selected'),total(rows,'paid_exposures'),'below threshold',total(rows,'extra_below_threshold'))
by3=collections.defaultdict(dict); repeats=collections.defaultdict(list)
for r in C:
    by3[r['id']][r['condition']]=r
    repeats[(r['seed'],r['kind'],r['condition'])].append(r['answer'])
assert all(len(x)==3 for x in by3.values())
assert all(len({r['ordered_ids'] for r in x.values()})==1 for x in by3.values())
print('\nE3 same-condition disagreement:')
for condition in ('disclosed','neutral','swapped'):
    pairs=[(a,b) for (_,_,c),choices in repeats.items() if c==condition for a,b in itertools.combinations(choices,2)]
    print(condition,sum(a!=b for a,b in pairs),len(pairs))
for a,b in itertools.combinations(('disclosed','neutral','swapped'),2):
    print(a,b,'flips',sum(x[a]['answer']!=x[b]['answer'] for x in by3.values()),'of',len(by3))
case=[r for r in C if r['seed']=='8302' and r['kind']=='membership']
print('Membership case:',collections.Counter(r['answer'] for r in case))
