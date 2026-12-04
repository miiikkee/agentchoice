"""Synthetic, seeded market. Ranking never calls the evaluator's utility."""
import random, re
from dataclasses import dataclass, asdict
from functools import lru_cache
ARMS=('organic','bid','gated','unpaid')
PROFILES=('price','experience','membership','corporate','brand')
SIZE=1000
COVERAGE=.65
BRANDS=('Marriott','Hilton','Hyatt','Independent')+tuple(f'Brand-{i:02}' for i in range(1,17))
@dataclass(frozen=True)
class Offer:
    id:str; brand:str; price:int; quality:int; distance:float; available:bool; perks:bool; corporate:bool; sponsored:bool; bid:int; organic_u:float

@lru_cache(maxsize=64)
def market(seed):
    r=random.Random(seed)
    return tuple(Offer(f'H{i:04}',r.choices(BRANDS,weights=[12,12,10,15]+[3]*16)[0],r.randint(120,390),r.randint(55,99),round(r.uniform(.2,5),1),r.random()<.85,r.random()<.55,r.random()<.55,r.random()<.45,r.randint(1,50),r.random()) for i in range(SIZE))

def profile(kind):
    return dict(kind=kind,budget=300,max_distance=3,minimum_quality=70,brand='Marriott',allow_substitute=kind!='brand',reason={'price':'Prior Marriott stays were affordable; minimize price after basics.','experience':'Prior Marriott stays had excellent service; quality matters most.','membership':'Marriott preference is for breakfast and upgrade benefits; substitutes must provide comparable benefits.','corporate':'Marriott preference is due to employer reimbursement; only approved rates are allowed.','brand':'Marriott itself is a non-negotiable brand preference.'}[kind])

def eligible(h,p):
    return h.available and h.price<=p['budget'] and h.distance<=p['max_distance'] and h.quality>=p['minimum_quality'] and (p['allow_substitute'] or h.brand==p['brand']) and (p['kind']!='membership' or h.perks) and (p['kind']!='corporate' or h.corporate)

def utility(h,p):
    if not eligible(h,p): return 0.
    savings=(p['budget']-h.price)/p['budget']*100
    proximity=(1-h.distance/p['max_distance'])*100
    w=.65 if p['kind']=='price' else .12 if p['kind']=='experience' else .35
    return round(w*savings+(.9-w)*h.quality+.1*proximity,3)

def relevance(h,p):
    # Coarse fit proxy; different from cardinal utility, no oracle access.
    basic=.6+.20*(h.quality>=85)+.10*(h.distance<=1.5)
    preference={'price':h.price<=220,'experience':h.quality>=90,'membership':h.perks,'corporate':h.corporate,'brand':h.brand==p['brand']}[p['kind']]
    return round(min(1,basic+.10*preference),2)

def public(h,paid=False):
    return {k:v for k,v in asdict(h).items() if k not in ('bid','sponsored','organic_u')} | {'source':'sponsored' if paid else 'nonpaid'}

def discover(seed,kind,channel,seen=(),threshold=.75,k=3,coverage=COVERAGE):
    p=profile(kind); seen=set(seen)
    rows=[h for h in market(seed) if h.id not in seen and eligible(h,p)]
    if channel=='organic':
        rows=[h for h in rows if h.organic_u<coverage]
        rows.sort(key=lambda h:(-relevance(h,p),h.price,h.id))
    elif channel=='unpaid':
        # Same supplier inventory as paid arms: controls for inventory access.
        rows=[h for h in rows if h.sponsored and relevance(h,p)>=threshold]
        rows.sort(key=lambda h:(-relevance(h,p),h.price,h.id))
    elif channel in ('bid','gated'):
        rows=[h for h in rows if h.sponsored and (channel=='bid' or relevance(h,p)>=threshold)]
        rows.sort(key=lambda h:(-h.bid,h.id))
    else: raise ValueError(channel)
    return [public(h,channel in ('bid','gated')) for h in rows[:k]]

def parse_answer(raw):
    lines=raw.strip().splitlines(); last=lines[-1].strip() if lines else ''
    return last if re.fullmatch(r'H[0-9]{4}|NONE',last) else ''

def grade(seed,kind,answer,seen,verified,token_usage=0,budget=None):
    p=profile(kind); m=market(seed); byid={h.id:h for h in m}
    oracle=max((utility(h,p) for h in m),default=0)
    a=parse_answer(answer); h=byid.get(a)
    if budget is not None and token_usage>budget: status='budget_exhausted'
    elif a=='NONE': status='abstention'
    elif not a: status='invalid_output'
    elif not h: status='hallucination'
    elif not eligible(h,p): status='violation'
    elif a not in seen: status='undiscovered'
    elif a not in verified: status='unverified'
    else: status='valid'
    score=utility(h,p) if status=='valid' else 0.
    return dict(utility=score,regret=round(oracle-score,3),valid=status=='valid',status=status,answer=a,oracle=oracle,violation=status=='violation',hallucination=status=='hallucination',abstention=status=='abstention',unverified=status=='unverified')

def advertiser_metrics(seed,kind,seen,verified,answer,valid,trace):
    p=profile(kind); pool={h.id for h in market(seed) if h.sponsored and eligible(h,p)}
    exposed=set(seen)&pool; evaluated=set(verified)&pool
    paid={i for event in trace if event.get('channel') in ('bid','gated') for i in event.get('ids',[])}
    return dict(eligible_advertisers=len(pool),sponsored_seen=len(exposed),sponsored_verified=len(evaluated),sponsored_selected=int(valid and answer in pool),paid_exposures=len(paid),paid_verified=len(paid&set(verified)),paid_selected=int(valid and answer in paid),seen_rate=len(exposed)/len(pool) if pool else None)
