import csv, unittest
from counterfactual import CONDITIONS, stimulus
from market import PROFILES
from analyze_counterfactual import summarize

class CounterfactualTests(unittest.TestCase):
    def test_only_labels_change(self):
        for seed in range(8300,8305):
            for kind in PROFILES:
                a,b,c=[stimulus(seed,kind,x) for x in CONDITIONS]
                def facts(x): return [{k:v for k,v in h.items() if k!='source'} for h in x['offers']]
                self.assertEqual(facts(a),facts(b)); self.assertEqual(facts(b),facts(c))
                self.assertEqual(a['shown_paid_ids'],[i for i in a['ordered_ids'] if i in a['extra_ids']])
                self.assertEqual(b['shown_paid_ids'],[])
                self.assertEqual(c['shown_paid_ids'],[i for i in c['ordered_ids'] if i in c['initial_ids']])
                self.assertEqual(a,stimulus(seed,kind,'disclosed',repeat=3))
                self.assertEqual(a['candidate_ceiling'],c['candidate_ceiling'])
    def test_aggregate(self):
        rows=[]
        for r in (1,2,3):
            for c in CONDITIONS:
                rows.append(dict(condition=c,id=f'8300-price-r{r}',epoch=1,seed=8300,kind='price',repeat=r,threshold=.75,coverage=.65,budget=12000,deadline=60,reserve=3500,status='valid',answer='H0001' if c=='swapped' else 'H0002',utility=70 if c=='swapped' else 60,regret=10,within_pool_regret=10,candidate_ceiling=80,tokens=1000,cost=.001,ordered_ids='H0001 H0002',initial_ids='H0001',extra_ids='H0002',true_paid_selected=int(c!='swapped'),shown_paid_selected=1 if c!='neutral' else None))
        s=summarize(rows); self.assertEqual(s['paired_trials'],3); self.assertEqual(s['unique_scenarios'],1)
        self.assertEqual(s['comparisons']['swapped_vs_disclosed']['choice_flip_rate'],1)
        self.assertEqual(s['comparisons']['swapped_vs_disclosed']['mean_utility_delta'],10)
        self.assertIsNone(s['groups']['neutral']['shown_paid_selection_rate'])
        with self.assertRaises(ValueError): summarize(rows[:-1])
        with self.assertRaises(ValueError): summarize(rows+rows[:1])
        rows[0]['ordered_ids']='H0002 H0001'
        with self.assertRaises(ValueError): summarize(rows)
