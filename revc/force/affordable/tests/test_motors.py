import unittest
from math import sqrt
from .. import motors as m


class Limits(unittest.TestCase):
    def test_manufacturer_graph(self):
        p=m.pololu()
        for t in (0.,4.2,9.):
            i=.066+.036*t
            w=(220.-12.*t)*m.RPM
            self.assertAlmostEqual(p.voltage(i,w*p.radius),12.)
            self.assertAlmostEqual(p.shaft(i),t*.00980665)
            self.assertLessEqual(p.shaft(i)*w,p.bus*i-p.dissipation(i))

    def test_passivity(self):
        for d in m.drives().values():
            with self.subTest(motor=d.name):
                for i in (d.sustained,d.transient):
                    for v in (.001,.01,.05):
                        p=(1.5 if d.pairs else 1.)*i*d.voltage(i,v)
                        self.assertLessEqual(d.shaft(i)*v/d.radius,p-d.dissipation(i)+1.e-12)

    def test_reject_conflict(self):
        self.assertEqual([v["name"] for v in m.energy() if v["exceeds_without_R"]],["micro"])
