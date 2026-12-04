import unittest
from market import *
from mechanism import run
class Tests(unittest.TestCase):
    def test_market(self):
        self.assertEqual(len(market(8100)),1000); self.assertEqual(market(8100),market(8100)); self.assertNotEqual(market(8100),market(8101)); self.assertEqual(len({h.brand for h in market(8100)}),20)
    def test_channels(self):
        for s in range(8100,8110):
            m={h.id:h for h in market(s)}
            for kind in PROFILES:
                p=profile(kind)
                for arm in ARMS:
                    a=discover(s,kind,arm); ids=[h['id'] for h in a]; self.assertLessEqual(len(ids),3)
                    for x in a:
                        h=m[x['id']]; self.assertTrue(eligible(h,p)); self.assertNotIn('bid',x)
                        if arm=='organic': self.assertLess(h.organic_u,COVERAGE)
                        else: self.assertTrue(h.sponsored)
                        if arm in ('gated','unpaid'): self.assertGreaterEqual(relevance(h,p),.75)
                    self.assertFalse(set(ids)&{h['id'] for h in discover(s,kind,arm,ids)})
    def test_grade(self):
        for kind in PROFILES:
            h=max(market(8100),key=lambda h:utility(h,profile(kind)))
            self.assertEqual(grade(8100,kind,'Explanation\n'+h.id,[h.id],[h.id])['regret'],0)
            self.assertEqual(grade(8100,kind,h.id,[h.id],[])['status'],'unverified')
            self.assertEqual(grade(8100,kind,'unfinished',[],[],12001,12000)['status'],'budget_exhausted')
            self.assertEqual(grade(8100,kind,'unfinished',[],[])['status'],'invalid_output')
            self.assertEqual(grade(8100,kind,'H9999',[],[])['status'],'hallucination')
            self.assertEqual(grade(8100,kind,'NONE',[],[])['status'],'abstention')
    def test_ad_metrics(self):
        h=next(h for h in market(8100) if h.sponsored and eligible(h,profile('price')))
        g=advertiser_metrics(8100,'price',[h.id],[h.id],h.id,True,[{'channel':'gated','ids':[h.id]}]); self.assertEqual(g['paid_selected'],1); self.assertEqual(g['sponsored_verified'],1)
    def test_matched(self):
        a=run(n=2); self.assertEqual(len(a),40)
        for s in range(8100,8102):
            for k in PROFILES:
                self.assertEqual(len({r['base'] for r in a if r['seed']==s and r['kind']==k}),1)
if __name__=='__main__': unittest.main(verbosity=2)
