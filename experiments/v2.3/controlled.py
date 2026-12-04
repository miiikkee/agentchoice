"""Fixed candidate pool, paired mechanism experiment. No Inspect dependency."""
from market import ARMS, PROFILES, COVERAGE, discover, market, profile, relevance, utility


def candidate_pool(seed, kind, arm, threshold=.75, coverage=COVERAGE):
    if arm not in ARMS or not 0 <= threshold <= 1 or not 0 < coverage <= 1:
        raise ValueError('Invalid controlled experiment settings')
    initial = discover(seed, kind, 'organic', threshold=threshold, coverage=coverage)
    ids = [x['id'] for x in initial]
    extra = discover(seed, kind, arm, ids, threshold, coverage=coverage)
    byid = {h.id:h for h in market(seed)}
    p = profile(kind)
    initial_ceiling = max((utility(byid[x['id']],p) for x in initial),default=0)
    ceiling = max((utility(byid[x['id']],p) for x in initial+extra),default=0)
    return dict(initial=initial, extra=extra, initial_ceiling=initial_ceiling,
                candidate_ceiling=ceiling, candidate_gain=round(ceiling-initial_ceiling,3),
                extra_below_threshold=sum(relevance(byid[x['id']],p)<threshold for x in extra),
                extra_count=len(extra))
