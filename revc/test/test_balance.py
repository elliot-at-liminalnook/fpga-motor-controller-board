import unittest
from revc import balance as b


class PowerConsistency(unittest.TestCase):
    def test_meter_positions(self):
        # A hypothetical 0.3 A discrepancy cannot be distinguished
        # reliably if storage and a shared meter absorb the difference.
        a=b.interval(.6,[.3],80.,1,.03,.001,False)
        c=b.interval(.6,[.3,0.],80.,2,.06,.001,True)
        self.assertGreater(a[1][0],0)
        self.assertLess(max(c[1]),0)

    def test_interval_domination(self):
        # Enumerate offset, gain and accumulated charge errors independently.
        for amps in (-10.,-.01,0.,.02,10.):
            target=[3.,-1.]
            margin=b.interval(amps,target,80.,2,.05,.0002,True)
            storage=2*.00047*.1/.0002
            zero=160*.0005
            for i in (-1.,0.,1.):
                for j in (-1.,0.,1.):
                    for k in (-1.,0.,1.):
                        measured=(amps+i*storage)*(1.+j*.01)+k*zero
                        delta=measured-sum(target)
                        uncertainty=(4*.01+zero)+(.01*abs(measured)+zero)/.99+storage
                        for key,m in enumerate((delta-uncertainty-.05,-delta-uncertainty)):
                            self.assertGreaterEqual(m+1e-12,margin[1][key])
                            self.assertLessEqual(m-1e-12,margin[2][key])

    def test_signed_zero(self):
        # Two motors with equal opposite measurement errors can draw
        # the expected total even if each meter is badly wrong.
        a=b.interval(-5.,[-2.5],80.,1,.031,.001,False)
        joint=b.interval(0.,[-2.5,2.5],80.,2,.062,.001,False)
        self.assertGreater(a[1][1],2.)
        self.assertLess(max(joint[2]),0.)

    def test_post_fault_only(self):
        case=b.Case('H','known',10.,0.,scale=.5)
        def trace(until,off=False):
            series=[]
            for j in range(1,b.FRAMES):
                active=b.START<=j<until
                entry=dict(dc=8. if active else 4.,estimate=4.,physical=8. if active else 4.)
                series.append((2 if active and off else 3,0,entry,entry))
            return b.score(case,series,20,'separate')
        self.assertEqual(trace(b.START+20)['nominal_ms'],'')
        self.assertEqual(trace(b.FRAMES,True)['post_checks'],0)
        self.assertAlmostEqual(trace(b.FRAMES)['all_meter_errors_ms'],(40+1680/1800)*.05)

    def test_inputs(self):
        jobs=list(b.cases())
        self.assertEqual(len(set(c.tag for c in jobs)),len(jobs))
        for c in jobs:
            self.assertEqual(len(c.line().split()),35)
            self.assertGreater(c.cap(),0)
