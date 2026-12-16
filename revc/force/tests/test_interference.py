"""Fast commands do not imply fast recovery from unanticipated motion."""
import unittest
import numpy as np
from ..interference import SOFT,RISK,SMALL,HIT,play,check


class Unknown(unittest.TestCase):
    def test_self_excitation(self):
        r=check(0,SMALL[0],RISK)
        self.assertTrue(r["before"])
        self.assertGreater(r["pre_gf"],2.)
        q=check(0,SMALL[0],SOFT)
        self.assertLess(q["pre_gf"],.2)
        self.assertFalse(q["blocked"])

    def test_no_preview(self):
        a,y,_=play(1,SMALL[0],SOFT)
        b,z,_=play(1,SMALL[2],SOFT)
        k=a[-1]["first"]+SMALL[0].start
        self.assertEqual(k,b[-1]["first"]+SMALL[2].start)
        for key in ("actual","corrected","aux_current","aux_volts"):
            np.testing.assert_array_equal(y[key][:k],z[key][:k])
        self.assertGreater(np.max(abs(y.actual[k:k+1200]-z.actual[k:k+1200])),.002)

    def test_pulse(self):
        x=check(2,HIT,SOFT,refine=2)
        self.assertTrue(x["blocked"] and not x["before"])
        self.assertLess(x["first_ms"],1.)
        self.assertGreater(x["highest_gf"],18.)
        self.assertLess(x["work_error_pJ"],10.)
        self.assertLess(x["balance_nJ"],1.)


if __name__=="__main__":
    unittest.main()
