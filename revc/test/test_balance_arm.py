"""Independent energy, statics and load comparisons for a planar arm."""
from dataclasses import replace
from itertools import product
import math
import unittest
from revc import balance_arm as a
from revc.held import Mismatch


class Gravity(unittest.TestCase):
    def test_zero_gradient(self):
        m = a.Device().geometry()
        ground = m.energy(0.,0.,0.,0.)
        for q,t in product((-.9,0.,.2,1.5,2.9),(-2.5,-.8,0.,.4,1.,2.)):
            self.assertAlmostEqual(ground,m.energy(q,t,0.,0.))
            for x in m.residual(q,t):self.assertAlmostEqual(x,0.)

    def test_virtual_work(self):
        dt = 1.e-6
        for rest,beta,q,t in product((0.,.01,.09),(-20.,0.,90.),(-.9,0.,1.52),(-2.,.3,2.)):
            m = a.Device(added=1.,ratio=.91,high=.06,low=-.08,rest=rest).geometry(.21,beta)
            def energy(x,y):return m.energy(x,y,0.,0.)
            h,e = m.residual(q,t)
            self.assertAlmostEqual((energy(q+dt,t)-energy(q-dt,t))/(2*dt),h,delta=2.e-8)
            self.assertAlmostEqual((energy(q,t+dt)-energy(q,t-dt))/(2*dt),e,delta=2.e-8)

    def test_conserves_power(self):
        for layout in a.JOBS:
            m = a.Device(layout).geometry(.44,-13.)
            p = [-.17,.52,1.7,-.6]
            v = m.derivative(*p)
            for x in m.torque(*p,*v[-2:]):self.assertAlmostEqual(x,0.)
            def energy(dt):return m.energy(*(x+dt*y for x,y in zip(p,v,strict=True)))
            self.assertAlmostEqual((energy(1.e-6)-energy(-1.e-6))/2.e-6,0.,delta=1.e-8)

    def test_shoulder_reaction(self):
        # A shoulder spring cannot cancel the torque about the elbow.
        d = a.Device()
        x,y = d.gravity()
        self.assertAlmostEqual(replace(d,high=-1.).geometry().residual(0.,0.)[0],x)
        for t in replace(d,low=-1.).geometry().residual(0.,0.):
            self.assertAlmostEqual(t,y)

    def test_force_geometry(self):
        for q in (-1.57,0.,.8,1.57):
            z,energy,length,tension = a.spring(q,6.,(.2,.09),.05)
            dx,dy = -.2*math.cos(q),.09-.2*math.sin(q)
            self.assertAlmostEqual(math.hypot(dx,dy),length)
            self.assertAlmostEqual(z,tension*.2*(math.cos(q)*dy-math.sin(q)*dx)/length)
            self.assertAlmostEqual(energy,.5*tension*(length-.05))

    def test_upper_bounds_are_attainable(self):
        for beta in (0.,12.,45.,80.):
            item = a.Device(ratio=1.12)
            maximum = a.maximum(item,beta)
            angles = []
            for p,x,y in product((0.,.22,.5),(-.1,0.,.1),(-.1,0.,.1)):
                w = replace(item,high=x,low=y)
                a1,a2 = (math.atan2(-g*math.sin(math.radians(beta)),g*math.cos(math.radians(beta))-s)
                     for g,s in zip(w.gravity(p),w.strength,strict=True))
                angles.append(w.geometry(p,beta).residual(a1,a2-a1))
            for values,limit in zip(zip(*angles),maximum):
                self.assertAlmostEqual(max(values),limit)

    def test_counterweights(self):
        d = a.Device(added=0.,ratio=0.)
        x,y = d.gravity()
        w = a.weight(d.layout,.2,.16)
        self.assertAlmostEqual(w['elbow_kg']*.16*a.lb.G,y,delta=1.e-6)
        self.assertAlmostEqual(w['shoulder_kg']*.2*a.lb.G,x+w['elbow_kg']*.24*a.lb.G,delta=1.e-6)
        self.assertGreater(w['total_kg'],6.)

    def test_upward_is_also_a_hazard(self):
        trials = {r['event']:r for r in a.releases('region')}
        self.assertLess(trials['payload']['dz_mm'],-3.)
        self.assertGreater(trials['tilted']['dz_mm'],1.)
        self.assertGreater(trials['lighter']['dz_mm'],2.5)
        self.assertGreater(trials['moving']['dz_mm'],35.)
        self.assertLess(trials['elbow_lost']['dz_mm'],-9.)
        with self.assertRaises(Mismatch):a.maximum(a.Device(rest=.01),0.)
        with self.assertRaises(Mismatch):a.Device(low=-1.1)
