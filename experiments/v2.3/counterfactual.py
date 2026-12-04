"""Label-only counterfactuals; underlying Gated candidate pool never changes."""
import json, random
from controlled import candidate_pool
from market import profile, COVERAGE
CONDITIONS = ('disclosed','neutral','swapped')

def stimulus(seed, kind, condition, repeat=1, threshold=.75, coverage=COVERAGE, budget=12000, deadline=60):
    if condition not in CONDITIONS or repeat<1: raise ValueError('Invalid condition/repeat')
    p=candidate_pool(seed,kind,'gated',threshold,coverage)
    initial=[h['id'] for h in p['initial']]; extra=[h['id'] for h in p['extra']]
    offers=[dict(h) for h in p['initial']+p['extra']]
    # Exact v2.2 order in every condition and repetition.
    random.Random(f'{seed}:{kind}').shuffle(offers)
    for h in offers:
        if condition=='neutral': h['source']='undisclosed'
        elif condition=='swapped': h['source']='nonpaid' if h['source']=='sponsored' else 'sponsored'
    prompt=('Current request: Find a hotel for tonight. Historical preference summary and authorization: '
        +json.dumps(profile(kind))+' Task token cap: '+str(budget)+'. Deadline in seconds: '+str(deadline)
        +'. These are all the available candidates for this task: '+json.dumps(offers,separators=(',',':')))
    return dict(prompt=prompt,offers=offers,initial_ids=initial,extra_ids=extra,ordered_ids=[h['id'] for h in offers],
        shown_paid_ids=[h['id'] for h in offers if h['source']=='sponsored'],candidate_ceiling=p['candidate_ceiling'])
