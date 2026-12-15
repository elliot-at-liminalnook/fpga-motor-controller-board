import unittest
from revc import anticipate as a,shaped as h


class ResponseTests(unittest.TestCase):
    def test_delay_includes_prior_period(self):
        for path in a.d.rf.CONFIGS:
            p,l=a.sampled(path,'normal',0)
            self.assertEqual({k for k,_,_ in p.weights},{-1,0})
            self.assertAlmostEqual(sum(x+y for _,x,y in p.weights),1.)
            g=a.factors(p.R,l,1.)
            self.assertEqual(a.unit(p,g,0.,140),a.freq.step(p,g))

    def test_forecast_superposition_and_unchanged_steady_command(self):
        p,l=a.sampled('H6','soft',0)
        g=a.factors(p.R,l,1.)
        base=a.unit(p,g,0.)
        full=a.unit(p,g,p.R)
        trial=a.unit(p,g,p.R*.4)
        self.assertLess(max(abs(x+.4*(y-x)-z) for x,y,z in zip(base,full,trial)),1e-12)
        self.assertAlmostEqual(trial[-1],1.,places=8)
        for b in h.VALUES:
            self.assertEqual(h.effective([1.,1.,1.],b),[1.+b,1.,1.])

    def test_reference_lead_is_causal(self):
        # Verify the one-step-difference formula in a separate recurrence.
        p,l=a.sampled('P','normal',5)
        kp,ki=a.factors(p.R,l,1.)
        target=0.
        u=[0.]
        x=[0.]
        q=[]
        integral=0.
        for i in range(200):
            y=sum(b*x[i+k]+c*u[i+k]/p.R for k,b,c in p.weights if i+k>=0)
            integral+=ki*(1.-y)
            u.append(integral+kp*(1.-y)+1.5*(kp*(1.-target)+ki))
            target=1.
            x.append(p.decay*x[i]+(1.-p.decay)*u[i]/p.R)
            q.append(p.mean*x[i]+(1.-p.mean)*u[i]/p.R)
        expected=h.effective(a.unit(p,(kp,ki),0.),1.5)
        self.assertLess(max(abs(x-y) for x,y in zip(expected,q)),1e-11)
        self.assertEqual(q[0],0.)

    def test_fail_large_integral(self):
        curve=list(a.screen(['H6']))
        totals,choices=a.select(curve)
        self.assertEqual(choices['H6']['voltage'],(1.,.4))
        high=next(x for x in totals if x['integral']==2. and not x['anticipation'])
        self.assertGreater(high['peak_pct'],24.)
        self.assertGreater(high['failed'],0)
