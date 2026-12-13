"""Independent overlap and conservation checks for current-density images."""
import unittest
import numpy as np
import shapely as s
from tests_field import top,two_holes
from sheets import Network
from mapping import Grid,overlap,project


class Projection(unittest.TestCase):
    def test_triangle(self):
        # Unit grid cuts a 2 mm right triangle into 1, .5, .5 and 0.
        tri=np.array([[(0,0),(2,0),(0,2)]],float)
        a=Grid(0,0,2,2).flat(tri,np.array([2.]))
        np.testing.assert_allclose(a.toarray().ravel(),[1.,.5,.5,0.],atol=1.e-12)
        self.assertRaises(AssertionError,Grid(0,0,1,1).flat,tri,np.array([2.]))
        a=Grid(.25,.25,1.25,1.25).flat(tri,np.array([2.]),False)
        self.assertAlmostEqual(a.sum(),.875)

    def test_oblique(self):
        rng=np.random.default_rng(93)
        tri=rng.normal(.5,1.25,(8000,3,2))
        tri[:1000,1,0]=tri[:1000,0,0]+1.e-13
        tri[1000:2000,1,1]=tri[1000:2000,0,1]+1.e-13
        tri[2000:2500,0]=0
        tri[2500:3000,1]=1
        neg=~s.is_ccw(s.linearrings(tri))
        tri[neg]=tri[neg,::-1]
        expected=s.area(s.intersection(s.polygons(tri),s.box(0,0,1,1)))
        np.testing.assert_allclose(overlap(tri),expected,atol=2.e-10,rtol=1.e-10)

    def test_strip(self):
        m=top(s.box(-1,0,21,4),{'l':s.box(-1,0,0,4),'r':s.box(20,0,21,4)})
        sol=Network(m,{'a':['l'],'b':['r']},.17).compile().solve(dict(a=10,b=-10))
        got=project(sol,Grid(0,0,20,4,.5))
        np.testing.assert_allclose(got['J_Amm2'][0],10/(4*.035),atol=1.e-7)
        np.testing.assert_allclose(got['loss_W'][0],sol.watts/320,atol=1.e-10)
        self.assertAlmostEqual(got['drop_mV'][0].mean(),sol.drop/2,places=6)
        self.assertAlmostEqual(got['area'].sum(),80.)
        crop=project(sol,Grid(2,0,7,4,.25),False)
        self.assertAlmostEqual(crop['loss_W'].sum(),sol.watts/4.,places=8)

    def test_barrel(self):
        sol=Network(two_holes(),{'a':['@0/0'],'b':['@1/5']},.2).compile().solve(dict(a=10,b=-10))
        got=project(sol,Grid(0,0,6,4,.5))
        self.assertAlmostEqual(got['barrel_W'].sum(),sol.barrel_w.sum(),places=10)
        self.assertAlmostEqual(got['loss_W'].sum()+got['barrel_W'].sum(),sol.watts,places=9)


if __name__=='__main__':
    unittest.main()
