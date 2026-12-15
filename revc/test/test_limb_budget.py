from dataclasses import replace
import math
import unittest

from revc import limb_budget as l
from revc.held import Mismatch


class LimbBudget(unittest.TestCase):
    def test_installed_mass(self):
        for layout in l.FAMILY:
            r = l.reconcile(layout)
            self.assertAlmostEqual(r['branches_g']+r['shared_g'],r['total_g'])
            self.assertEqual(l.kit(layout,'arm').end,950+690+55+38+8+19)
            self.assertEqual(l.kit(layout,'P').end,150+20+38+8+9.5)
        self.assertAlmostEqual(l.reconcile('region')['total_g'],57652.6152)

    def test_uniform_member(self):
        # From 0 to 2 with the pivot in the middle.
        a,b,j,k,t = l.moments(0.,2.,1.)
        self.assertEqual(a,1.)
        self.assertEqual(b,.25)
        self.assertAlmostEqual(j,4./3.)
        self.assertAlmostEqual(t,1./6.)
        self.assertAlmostEqual(k,5./12.)
        self.assertEqual(l.moments(1.,1.,1.),(1.,0.,1.,0.,0.))

    def test_work_by_direct_accelerations(self):
        # Compare independent sums of force times lever arm. Split uniform
        # line masses at their ends and pivot with composite midpoint samples.
        for name in l.FAMILY:
            a = l.Arm(name,fingers=4)
            h,e = 0.,0.
            for _,mass,r,s in a.parts():
                for i in range(1000):
                    x = r+(s-r)*(i+.5)/1000.
                    y = max(0.,x-.24)
                    force = .001*mass*(l.G+49.*x+25.*y)
                    h += force*x
                    e += force*y
            h += 49.*(.045+57.081e-6*144+35.992e-6*100)
            m = (.005/64.+(6.132+13.727)*1.e-6)*(49.+8.*25.)
            h += m
            e += m*8.
            torque = l.load(a,49.,25.)
            self.assertAlmostEqual(h,torque[0],delta=1.e-5)
            self.assertAlmostEqual(e,torque[1],delta=1.e-5)

    def test_remote_mass_is_not_free(self):
        a = l.Arm('region',fingers=4)
        b = replace(a,name='local')
        self.assertLess(l.reconcile('local')['total_g'],l.reconcile('region')['total_g'])
        self.assertGreater(l.model(b)['HH'],l.model(a)['HH'])
        self.assertGreater(l.payload(a,49.,25.)['screen40_kg'],.43)
        self.assertLess(l.payload(b,49.,25.)['screen40_kg'],0.)
        self.assertLess(l.payload(replace(a,name='central-mcu',distal_slack=True),49.,25.)['screen40_kg'],.12)

    def test_envelope_reverses(self):
        a = l.Arm(fingers=4)
        spec = l.payload(a,49.,25.)
        test = replace(a,payload=spec['screen40_kg'])
        self.assertAlmostEqual(l.load(test,49.,25.)[0],34.56)
        self.assertGreater(l.load(replace(test,payload=test.payload+.001),49.,25.)[0],34.56)
        self.assertLess(l.load(test,49.,25.)[1],9.6)
        self.assertEqual(l.residual(.25,.0625,.25),('minimum mass',1.))
        self.assertEqual(l.residual(.25,.0625,.24)[1],'')

    def test_same_gear_inertia(self):
        a = l.Arm(fingers=4)
        u = l.model(a)
        self.assertGreater(u['body_H_kgm2'],.18)
        self.assertGreater(u['HH']*u['EE'],u['HE']**2)
        self.assertAlmostEqual(l.model(a,(80,20))['HH']-u['HH'],(25.609*400.-35.992*100.)*1.e-6)
        self.assertGreater(l.load(a,49.,25.)[1]-l.load(a,0.,25.)[1],3.)

    def test_insufficient_route(self):
        with self.assertRaises(Mismatch):l.Arm('local',reach=.41)
        with self.assertRaises(Mismatch):l.Arm('region',reach=.51)
        with self.assertRaises(Mismatch):l.Arm('region',card_floor=.16)
        with self.assertRaises(Mismatch):l.payload(l.Arm(payload=.1),49.,25.)
