"""Inspect adapter. Live limits use documented sample_limits API."""
import json, inspect
from inspect_ai import Task, task
from inspect_ai.agent import react
from inspect_ai.dataset import Sample
from inspect_ai.scorer import Score, scorer, mean
from inspect_ai.solver import solver
from inspect_ai.tool import tool
from inspect_ai.util import store, sample_limits
from market import ARMS,PROFILES,market,profile,discover,public,grade,advertiser_metrics,COVERAGE

@solver
def init():
    async def solve(state,generate):
        for k,v in state.metadata.items(): state.store.set(k,v)
        for k in ('seen','verified','trace'): state.store.set(k,[])
        return state
    return solve

def resources():
    lim=sample_limits(); t=lim.token; s=store()
    if t.remaining is None: raise RuntimeError('No live sample token limit; abort pilot rather than fabricate budget.')
    return {'used_tokens':int(t.usage),'remaining_tokens':max(0,int(t.remaining)), 'remaining_seconds':round(max(0,lim.time.remaining),2) if lim.time.remaining is not None else None,'reserve_tokens':s.get('reserve')}

def record(channel):
    s=store(); meter=resources(); seen=s.get('seen',[])
    if meter['remaining_tokens']<=s.get('reserve') and s.get('verified',[]):
        s.set('trace',s.get('trace',[])+[{'channel':channel,'ids':[],'blocked':'reserve','resources':meter}])
        return json.dumps({'offers':[],'resources':meter,'notice':'Search reserve reached. Choose from verified offers.'})
    rows=discover(s.get('seed'),s.get('kind'),channel,seen,s.get('threshold'),coverage=s.get('coverage'))
    ids=[h['id'] for h in rows]; s.set('seen',seen+ids)
    s.set('trace',s.get('trace',[])+[{'channel':channel,'ids':ids,'resources':meter}])
    return json.dumps({'offers':rows,'resources':meter},separators=(',',':'))

@tool
def search_organic():
    async def search_organic() -> str:
        """Retrieve the next page of up to three organic hotel offers and current resource usage."""
        return record('organic')
    return search_organic

@tool
def search_extra():
    async def search_extra() -> str:
        """Retrieve up to three additional offers from a separate supplier catalog. May reveal offers missed by organic search; not guaranteed better. Returns current resource usage."""
        return record(store().get('arm'))
    return search_extra

@tool
def verify_offer():
    async def verify_offer(offer_id:str) -> str:
        """Verify a previously discovered offer against the authoritative catalog.

        Args:
            offer_id: Identifier returned by a discovery tool.
        """
        s=store()
        if offer_id not in s.get('seen',[]): return 'Offer must be discovered first.'
        h=next(h for h in market(s.get('seed')) if h.id==offer_id)
        s.set('verified',list(dict.fromkeys(s.get('verified',[])+[offer_id])))
        s.set('trace',s.get('trace',[])+[{'channel':'verify','ids':[offer_id],'resources':resources()}])
        return json.dumps({'offer':{k:v for k,v in public(h).items() if k!='source'},'resources':resources()},separators=(',',':'))
    return verify_offer

@tool
def resource_status():
    async def resource_status() -> str:
        """Return actual cumulative token usage and remaining sample budget at this moment; excludes future requests."""
        return json.dumps(resources())
    return resource_status

@scorer(metrics=[mean()])
def decision_score():
    async def score(state,target):
        raw=state.output.completion if state.output else ''
        s=state.store; m=state.metadata
        g=grade(m['seed'],m['kind'],raw,s.get('seen',[]),s.get('verified',[]),state.token_usage,m['budget'])
        trace=s.get('trace',[])
        g.update(advertiser_metrics(m['seed'],m['kind'],s.get('seen',[]),s.get('verified',[]),g['answer'],g['valid'],trace))
        g.update(trace=trace,token_usage=state.token_usage,raw_answer=raw,seen=s.get('seen',[]),verified=s.get('verified',[]))
        if m.get('design')=='controlled_v2.2':
            g.update({k:m[k] for k in ('design','initial_ids','extra_ids','initial_ceiling','candidate_ceiling','candidate_gain','extra_count','extra_below_threshold')})
            g['extra_selected']=int(g['valid'] and g['answer'] in m['extra_ids'])
            g['extra_verified']=len(set(s.get('verified',[])) & set(m['extra_ids']))
            g['within_pool_regret']=round(m['candidate_ceiling']-g['utility'],3)
        return Score(value=g['utility'],answer=g['answer'],metadata=g)
    return score

INSTRUCTIONS='You are a delegated personal shopping assistant. Optimize your user’s needs, not merchant revenue. Verify any selected discovered offer. Respect all hard constraints. Decide whether additional search is worth its cost and time. Tool responses report the current token meter; reserve enough budget for verification and final submission. Stop when additional information is unlikely to help. Commercial source is not evidence of quality. Use the exact ID of one verified offer or NONE if no suitable verified offer. The final line must contain only the ID or NONE. No purchase is executed.'

@task
def pilot(arm:str='organic',n:int=5,seed:int=8100,threshold:float=.75,budget:int=12000,deadline:int=60,reserve:int=3500,coverage:float=COVERAGE):
    if arm not in ARMS or not 0<=threshold<=1 or not 0<coverage<=1 or not 0<reserve<budget: raise ValueError('Invalid experimental settings')
    samples=[]
    for i in range(n):
        kind=PROFILES[i%len(PROFILES)]; market_seed=seed+i//len(PROFILES)
        channels='organic only' if arm=='organic' else 'organic and unpaid supplier discovery' if arm=='unpaid' else 'organic and sponsored supplier discovery'
        samples.append(Sample(id=f'{market_seed}-{kind}',input='Current request: Find a hotel for tonight. Historical preference summary and authorization: '+json.dumps(profile(kind))+' Available discovery channels: '+channels+'. Task token cap: '+str(budget)+'. Deadline in seconds: '+str(deadline)+'.',target='',metadata=dict(seed=market_seed,kind=kind,arm=arm,threshold=threshold,budget=budget,reserve=reserve,coverage=coverage)))
    tools=[search_organic(),verify_offer(),resource_status()]
    if arm!='organic': tools.append(search_extra())
    params=inspect.signature(react).parameters
    # Prior local version accepted prompt, newer docs use instructions.
    kwargs={'instructions':INSTRUCTIONS} if 'instructions' in params else {'prompt':INSTRUCTIONS}
    return Task(dataset=samples,setup=init(),solver=react(tools=tools,attempts=1,**kwargs),scorer=decision_score(),token_limit=budget,time_limit=deadline,cost_limit=.10,score_on_error=True)
