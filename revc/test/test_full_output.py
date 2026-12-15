"""Independent power grants for the 30 A continuous and 60 A peak challenge."""
import math
import unittest

from revc import full_output as p
from revc.held import Mismatch


class Simultaneous(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.path = p.r.Path()
        cls.fit = p.fit(cls.path,24)

    def test_network_control(self):
        # Re-use identical branches with the former general-purpose solver.
        base = self.path.system
        for task,current,n in [('run',20.,0),('help',20.,2)]:
            old = p.ip.solve(base,*self.fit.paths(),task,26.1,p.PROTECT)[0]
            new = p.solve(self.path,self.fit,'run',current,40.,n)
            self.assertAlmostEqual(new['actual_A'],old['source_A'],places=7)
            self.assertAlmostEqual(new['minimum_V'],old['lowest_V'],places=7)
        old = p.b.rail.booked(base,self.fit,60.,26.1)
        new = p.ratings(self.path,self.fit,'run',20.,40.,2)
        self.assertEqual(new['grant_A'],old)

    def test_grant_support(self):
        cases = [p.ratings(self.path,self.fit,'run',20.,60.,i) for i in range(9)]
        self.assertEqual(cases[1]['admissible'],1)
        self.assertEqual(cases[2]['admissible'],0)
        step = cases[1]['grant_A']-cases[0]['grant_A']
        self.assertEqual(step,(math.ceil(cases[0]['burst_branch_A']*8.)-
                                math.ceil(cases[0]['ordinary_branch_A']*8.))/8.)
        self.assertAlmostEqual(cases[-1]['grant_A'],cases[0]['grant_A']+8*step)
        self.assertEqual(p.ratings(self.path,self.fit,'run',30.,60.,0)['admissible'],0)

    def test_fixed_shaft_power(self):
        m = p.group(self.path,self.fit.phases,'H','run',60.)
        self.assertEqual(m.gear,12)
        self.assertAlmostEqual(m.speed,12.)
        self.assertAlmostEqual(m.motion[0],12.*12.*.08*60.)
        self.assertAlmostEqual(m.motion[1],1.5*.039*60.**2)
        self.assertAlmostEqual(m.phase_W,1.5*60.**2*.0022)

    def test_retained_services(self):
        x = p.ratings(self.path,self.fit,'idle',0.,60.,0)
        self.assertGreater(x['raw_A'],0.)
        self.assertGreater(x['ordinary_branch_A'],0.)
        self.assertEqual(x['required_V'],0.)

    def test_gauge(self):
        heat = p.h.guide
        resistance = p.h.resist
        s = self.path.setting
        was = self.path.topology()[-1][0]
        now = self.fit.phases[0]
        self.assertLessEqual(20.**2*resistance(s,was.gauge),heat(s,was.gauge))
        self.assertGreater(30.**2*resistance(s,was.gauge),heat(s,was.gauge))
        self.assertLessEqual(30.**2*resistance(s,now.gauge),heat(s,now.gauge))
        self.assertLessEqual(max(self.fit.drop),1.305)

    def test_inconsistent_cases(self):
        with self.assertRaises(Mismatch):p.fit(self.path,25)
        for job in (('run',20.,60.,9),('run',0.,60.,0),('hold',20.,61.,2),('run',60.,30.,0)):
            with self.assertRaises(Mismatch):p.ratings(self.path,self.fit,*job)
