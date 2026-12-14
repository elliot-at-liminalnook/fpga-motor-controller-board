import unittest
from math import isfinite,inf,radians
from revc.support import Case,arrest,catch_bound,optimal,speed_bound,travel,replace
from revc.held import Mismatch


class Support(unittest.TestCase):
    def test_kinetic_and_potential_work(self):
        x=arrest(.25,4.,8.,12.,0.,0.)
        self.assertEqual((x.angle,x.time,x.brake_J,x.speed),(1.,.25,12.,8.))
        y=arrest(.25,0.,8.,12.,.1,0.)
        self.assertAlmostEqual(y.angle,.8+2./3.)
        self.assertEqual(y.brake_J,8.)
        self.assertFalse(isfinite(arrest(.25,4.,8.,4.,.1,.1).angle))

    def test_stop_in_ramp_and_speed_bound(self):
        # a=1, b=4, contact from zero, v=t-2t^2 and x=t^2/2-2t^3/3
        x=arrest(1.,1.,0.,4.,0.,1.)
        self.assertEqual(x.time,.5)
        self.assertAlmostEqual(x.angle,1./24.)
        self.assertAlmostEqual(x.speed,.125)
        c=Case(gear=12,balance=8.64)
        _,brake,delay,ramp,_=c.capacities()
        w=speed_bound(c.inertia,c.load,brake,delay,ramp,radians(1.))
        self.assertAlmostEqual(travel(replace(c,initial=w)),1.)
        self.assertIsNone(speed_bound(c.inertia,17.28,brake,delay,ramp,radians(1.)))

    def test_failures_and_reaction_limit(self):
        self.assertEqual(travel(Case(preload=True)),0.)
        self.assertEqual(travel(Case(preload=True,disconnected=True)),inf)
        self.assertEqual(travel(Case(120,output=True,disconnected=True,preload=True)),0.)
        self.assertGreater(travel(Case(120,output=True,disconnected=True)),20.)
        self.assertEqual(Case(initial=90.).result()['comparison'],'dynamic screen unavailable')
        self.assertGreater(travel(Case(100)),travel(Case(80)))
        with self.assertRaises(Mismatch):
            Case(initial=1.,preload=True)

    def test_tuned_spring_changes_with_inertia(self):
        c=Case(80,12)
        b,down,up=optimal(c,.5)
        self.assertAlmostEqual(down,up)
        self.assertLess(b,c.gravity*.5)
        self.assertAlmostEqual(optimal(c,1.)[0],c.gravity*.5)
        for k in range(101):
            for f in (.9,1.1):
                x=k/100.
                t=travel(replace(c,balance=f*b,gravity=c.gravity*x,output_fraction=.5+.5*x))
                self.assertLessEqual(t,down+1.e-8)

    def test_work_limits_after_a_gap(self):
        coast,energy,b=catch_bound(.18,17.28,12.,1.,0.,0.)
        self.assertEqual(coast,0.)
        self.assertAlmostEqual(energy,12.96+17.28*radians(1.))
        self.assertAlmostEqual(b,energy/radians(1.))
        self.assertEqual(catch_bound(.18,17.28,12.,1.,1.,.33)[2],inf)
        self.assertEqual(catch_bound(.18,17.28,12.,1.,3.,0.)[2],inf)
