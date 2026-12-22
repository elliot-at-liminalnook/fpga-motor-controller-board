"""Grid scaling and paired step regressions for the coarse timer comparison."""
from .test_hot import match,rows,unittest
from .test_feed import chosen,number
from ..lab import resolution as r


class Resolution(unittest.TestCase):
    def test_model_scale(self):
        match('resolution')
        self.assertAlmostEqual(1.e9/60000/r.TIMER['parts'][0],20.008,places=4)
        self.assertAlmostEqual(1.e9/60000/r.TIMER['exact'][0],4.166667,places=5)
        self.assertEqual(len(r.IDS),8)

    def test_baseline_preserved(self):
        x=chosen(rows('resolution-prior-raw'),mode='exact')
        y=chosen(rows('held_cpu-raw'),mode='split_mid')
        self.assertEqual(len(x),54)
        self.assertEqual([dict(t,mode='split_mid') for t in x],y)
        a=chosen(rows('resolution-prior-cases'),mode='exact')
        b=[x for x in rows('held_cpu-cases')if x['mode']=='split_mid'and x['condition']in r.comp.TRIALS]
        self.assertEqual(len(a),1008)
        self.assertEqual([dict(t,mode='split_mid')for t in a],b)

    def test_preserve_each_case(self):
        x=rows('resolution-new-raw')
        self.assertEqual(number(x,fraction=.25,valid=0),32)
        y=chosen(x,fraction=1.0)
        self.assertEqual((number(y,mode='exact',both=1),number(y,mode='parts',both=1)),(42,20))
        losses=set()
        for u,v in zip(chosen(y,mode='exact'),chosen(y,mode='parts'),strict=True):
            for key in ('motor','index','stage','reader','step','valid'):self.assertEqual(u[key],v[key])
            if v['both']!=u['both']:
                self.assertEqual(u['both'],'1')
                losses.add(u['motor'])
        self.assertEqual(losses,{'MAD','M83','D50','D63'})
        for m in rows('resolution-new-modes'):
            self.assertEqual(m['attempts'],'1344')
            self.assertEqual(int(m['meets']),dict(exact=1294,parts=1286,exact_raw=1293,parts_raw=1269)[m['mode']])
