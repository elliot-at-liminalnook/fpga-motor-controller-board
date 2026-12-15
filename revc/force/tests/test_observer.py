"""Check the causal travel signal, guide scaling and explicit limits."""
import unittest

import numpy as np

from ...held import Mismatch
from ..adaptive import LOCAL,WIRE
from ..angle import Route
from ..delicate import sequence,TRIAL
from ..finger import run,schedule
from ..observer import conditions,design,read,approach
from ..routing import pair
from ..unseen import spectrum


class ObserverTest(unittest.TestCase):
    def test_guides_scale_physical_terms_only(self):
        for name in ("small","medium","large"):
            w=pair()|dict(transfer=1.2,pre=7.e-6,hard_share=.3)
            Route(name).physical(w)
            for k,v in pair(name).items(): self.assertAlmostEqual(w[k],v)
            self.assertEqual(w["pre"],7.e-6)
            self.assertEqual(w["transfer"],1.2)
        Route("free").physical(w)
        self.assertEqual(sum(w[k] for k in ("dry","per_load","pre","hard_share")),0.)
        self.assertEqual(LOCAL.rate,20000)
        self.assertAlmostEqual(WIRE.delay,16.+31.25+6.+2.+35.)
        self.assertAlmostEqual(WIRE.rate,1.e6/62.5)

    def test_causal_stroke_and_retreat(self):
        i=0
        q=design(4.,"motion")
        gap,w,k=conditions(i,"range",TRIAL,q)
        u,_,plan=sequence(q,gap)
        a,b,c,d,e,n=plan.marks()
        lookup=spectrum(i,True,TRIAL)
        y=run(u,w,q["law"],lookup)
        self.assertEqual(k,"wu_a")
        self.assertGreater(y.follow[b:c].mean(),.6)
        self.assertLess(y.follow[b:c].max(),1.0001)
        self.assertFalse(np.any(y.follow[:a]))
        self.assertFalse(np.any(y.follow[e:]))
        # Change the unobserved future, leaving every earlier answer identical.
        t=b+1300
        u[t:c,0]*=.9
        z=run(u[:t+5],w,q["law"],lookup)
        for field in ("amps","actual","follow","yielding"):
            np.testing.assert_array_equal(y[field][:t],z[field][:t])
        self.assertFalse(np.any(y.digital))

    def test_hard_object_is_not_yielding(self):
        for law in ("motion","creep"):
            q=design(10.5,law)
            r=read(1,q,"fixtures",law)
            self.assertLess(r["fraction"],1.e-6)

    def test_invalid_motion_detector(self):
        q=design(4.,"motion")
        for param in (dict(follow_gate=-1.),dict(follow_gate=4.),
                      dict(follow_time=0.),dict(follow_motion=0.),
                      dict(follow_hz=0.),dict(plan_pause=0.)):
            with self.assertRaises(Mismatch):
                run(schedule(.005),loop=q["law"]|param)
        with self.assertRaises(ValueError): approach(q,"unknown")


if __name__=="__main__":
    unittest.main()
