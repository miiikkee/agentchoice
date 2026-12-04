import unittest
from market import ARMS, PROFILES, market, profile, eligible, relevance
from controlled import candidate_pool
from analyze_controlled import summarize

class ControlledTests(unittest.TestCase):
    def test_fixed_pools(self):
        for seed in range(8300,8305):
            for kind in PROFILES:
                pools=[candidate_pool(seed,kind,a) for a in ARMS]
                self.assertTrue(all(p['initial']==pools[0]['initial'] for p in pools))
                m={h.id:h for h in market(seed)}
                for a,p in zip(ARMS,pools):
                    ids=[x['id'] for x in p['initial']+p['extra']]
                    self.assertEqual(len(ids),len(set(ids)))
                    self.assertLessEqual(p['extra_count'],3)
                    self.assertGreaterEqual(p['candidate_ceiling'],p['initial_ceiling'])
                    for x in p['extra']:
                        self.assertTrue(eligible(m[x['id']],profile(kind)))
                        self.assertEqual(x['source']=='sponsored',a in ('bid','gated'))
                        if a in ('gated','unpaid'): self.assertGreaterEqual(relevance(m[x['id']],profile(kind)),.75)
                self.assertEqual(pools[2]['extra_below_threshold'],0)
    def test_empty_extra_not_padded(self):
        p=candidate_pool(8300,'brand','gated',threshold=1)
        self.assertLessEqual(p['extra_count'],3)
    def test_aggregate(self):
        rows=[]
        for a in ARMS:
            rows.append(dict(arm=a,id='8300-price',epoch=1,seed=8300,kind='price',threshold=.75,coverage=.65,budget=12000,initial_ids='H0001',status='valid',utility=70 if a=='gated' else 60,regret=10,candidate_ceiling=80,candidate_gain=5,within_pool_regret=10,tokens=1000,cost=.001,extra_count=3,extra_below_threshold=0,extra_verified=1,extra_selected=1,paid_exposures=3 if a in ('bid','gated') else 0,paid_verified=1 if a in ('bid','gated') else 0,paid_selected=1 if a in ('bid','gated') else 0))
        x=summarize(rows); self.assertEqual(x['comparisons']['gated_vs_bid']['mean_utility_delta'],10)
        self.assertIsNone(x['groups']['organic']['paid_exposure_to_selection'])
        with self.assertRaises(ValueError): summarize(rows[:-1])
        with self.assertRaises(ValueError): summarize(rows+rows[:1])
        rows[0]['initial_ids']='different'
        with self.assertRaises(ValueError): summarize(rows)
