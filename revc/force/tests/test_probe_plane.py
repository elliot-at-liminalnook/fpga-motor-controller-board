"""Recover known stiffness axes from a separate mechanical construction."""
from dataclasses import replace
import unittest
import numpy as np

from ..probe_plane import Read,REF,Scan,identify,pick,probe,replay
from ..incline import orientation


def instrument(theta,p,compliance=90.e-6,tangential=200.e-6,shift=1.):
    # Rotate principal-axis deformations back into the sensor frame.
    # Hold the commanded horizontal force constant while solving for
    # the vertical reaction required at the table.
    f=np.array([p.middle,p.middle,4.,4.])
    dy=np.array([0.,-p.start,-p.start,-p.start-p.depth])
    mounting=np.array([-3.,7.,-40.,26.])*1.e-6*shift
    col=[]
    for k,t in enumerate(theta):
        a=np.deg2rad(t)
        c=np.cos(a)
        s=np.sin(a)
        R=np.array([[c,-s],[s,c]])
        H=(.31 if k else -.25)*1.e-6
        D=R@np.diag([compliance,tangential])@R.T
        D[0,1]+=H
        D[1,0]+=H
        # Solve for the four x,z force pairs together.
        F=np.linalg.solve(np.vstack(([1.,0.],D[1])),np.stack([f,dy]))
        dx=(D@F)[0]
        motor=dx+f**.51*.00185+(-1)**k*mounting
        col.append((F[0],F[1],motor))
    return Read(*(np.stack(x) for x in zip(*col)),True)


class Plane(unittest.TestCase):
    def test_principal_axes(self):
        p=Scan()
        flat=instrument((0.,0.),p,REF,180.e-6,.3)
        for t in ((1.,1.),(1.,-1.),(-5.,-5.),(2.6,-2.6)):
            for k in (33.e-6,100.e-6,500.e-6):
                r=instrument(t,p,k)
                m=identify(r,flat,p)
                np.testing.assert_allclose(pick(m),t,atol=1.e-11,rtol=0.)
                self.assertLess(m["miss"],1.e-15)
                no_cal=identify(r,replace(flat,side=flat.side*0.+[0.,-.1,-.1,-.3]),p)
                self.assertGreater(min(abs(no_cal["theta"]-t)),.02)
        # With equal directional stiffness all orientations look alike.
        for t in ((1.,-1.),(-5.,-5.)):
            self.assertIsNone(pick(identify(instrument(t,p,200.e-6),flat,p)))
        self.assertIsNone(identify(replace(r,timely=False),flat,p))
        self.assertIsNone(identify(replace(r,side=0.*r.side),flat,p))
        self.assertIsNone(pick(identify(replace(r,side=-r.side),flat,p)))

    def test_grip_uses_the_readings_causally(self):
        t=orientation(3,"taper")
        s,e,g,r,m=probe(3,t)
        self.assertEqual(max(g.block.height),0.)
        self.assertLess(m["miss"],.2e-6)
        np.testing.assert_allclose(pick(m),t,atol=.03,rtol=0.)
        a=replay(s,e,g,pick(m))
        b=replay(s,e,g,None)
        self.assertTrue(a["mean_ok"] and b["change"])
        self.assertFalse(b["mean_ok"])
        self.assertGreater(b["mean_error_gf"],1.8)

    def test_error_in_fixed_height_can_evade_the_check(self):
        p=Scan(droop=1.e-6)
        t=orientation(4,"taper")
        s,e,g,r,m=probe(4,t,p=p)
        self.assertIsNotNone(pick(m))
        self.assertGreater(abs(np.mean(m["theta"]-t)),.19)
        a=replay(s,e,g,pick(m))
        self.assertFalse(a["mean_ok"])
