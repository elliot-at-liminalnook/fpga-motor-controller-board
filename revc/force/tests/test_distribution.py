"""Use contact polygons in force space for an independent error test."""
import json
import unittest
from pathlib import Path
import numpy as np

from revc.held import digest,Mismatch
from .. import distribution as d,EVIDENCE,GF
from ..residual import read


def possible(angles,mu,goal,load,side,error):
    # A trapezoid per contact. Is the resultant inside their Minkowski
    # sum? Equivalently, does the first contact polygon touch the
    # translated reflection of the other? Test each candidate normal.
    polygons=[]
    for theta,sign in zip(angles,(1.,-1.),strict=True):
        t=np.deg2rad(theta)
        basis=np.array([[sign*np.cos(t),np.sin(t)],[-sign*np.sin(t),np.cos(t)]])
        points=[]
        for direction,level in ((-1,-1),(-1,1),(1,1),(1,-1)):
            n=max(0.,goal+level*error)
            points.append(np.array([n,n*mu*direction])@basis)
        polygons.append(np.array(points))
    u,v=polygons
    v=np.array([side,load])-v
    directions=np.vstack([np.roll(z,1,axis=0)-z for z in (u,v)])
    for x,y in directions:
        axis=[y,-x]
        if max(u@axis)<min(v@axis)-1.e-12 or max(v@axis)<min(u@axis)-1.e-12:
            return False
    return True


class Equality(unittest.TestCase):
    def test_optimum_is_between_touching_polygons(self):
        rng=np.random.default_rng(472961)
        count=0
        for _ in range(120):
            shape=tuple(rng.uniform(-10.,10.,2))
            mu=rng.uniform(.29,1.1)
            level=rng.uniform(2.,6.)
            weight=rng.uniform(.02,4.)
            side=rng.uniform(-.25,.25)
            args=shape,mu,level,weight,side
            best=d.smallest(*args)
            self.assertIsNotNone(best)
            self.assertTrue(possible(*args,best["error"]+1.e-6))
            if best["floor"]>2.e-6:
                self.assertFalse(possible(*args,best["floor"]-1.e-6))
                count+=1
        self.assertGreater(count,60)

    def test_parallel_and_degenerate_poses(self):
        for mass in (10.,70.,360.):
            for theta in (-3.,-.01,0.,2.):
                x=d.smallest((theta,-theta),.7,4.,GF*mass)
                self.assertAlmostEqual(x["error"]/GF,.5*mass*abs(np.sin(np.deg2rad(theta))),10)
        self.assertIsNone(d.smallest((-10.,-10.),.05,4.,3.))
        self.assertIsNone(d.smallest((0.,0.),.10,4.,3.,middle=True,bound=8.))
        self.assertAlmostEqual(d.smallest((0.,0.),.2,4.,3.)["error"],3.5,10)
        with self.assertRaises(Mismatch):d.smallest((0.,30.),.2,4.,3.)

    def test_panel_identity(self):
        rows=read("distribution")
        self.assertEqual(len(rows),48)
        self.assertEqual([sum(int(r[k]) for r in rows) for k in
            ("held","both","guide_allows","free_allows","aligned_allows")],[38,2,16,4,48])
        for r in rows:
            self.assertLess(float(r["proof_gap_pN"]),.01)
            self.assertLessEqual(float(r["guided_gf"]),float(r["free_gf"])+1.e-7)
        meta=json.loads((EVIDENCE/"distribution.json").read_text())
        self.assertEqual(meta["method"],digest(Path(d.__file__)))
        self.assertEqual(meta["trials"],digest(EVIDENCE/"take_precision_cases.csv"))
