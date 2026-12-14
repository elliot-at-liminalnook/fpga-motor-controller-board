"""Keep thermal alternatives conservative, connected and traceable."""
import unittest
import numpy as np
from cooling_options import RECTS,LOGIC,POWER,footprint,surface,temperatures
from thermal_ports import solve_probes,values,transfer_map


class CoolingTrials(unittest.TestCase):
    def test_area_and_holes(self):
        for h in (1.,.5):
            np.testing.assert_array_equal(footprint(h,RECTS),surface(h))
            areas=[(13952.,RECTS),(16804.,RECTS+LOGIC+POWER)]
            for a,r in areas:
                self.assertEqual(a,footprint(h,r).sum()*h*h)
            for rect in ((189,100,195,142),(160,-10,175,60),(21.25,0,32,24)):
                with self.assertRaises(ValueError):
                    footprint(h,RECTS+LOGIC+(rect,))

    def test_sample_excludes_gap(self):
        x=np.array([[[68.,90.],[46.,52.]]])
        w=np.array([[.5,0.],[.25,.25]])
        probe=((slice(0,2),slice(0,2)),w)
        mean,hot=dict(temperatures(x,{'U1':probe}))['U1']
        self.assertAlmostEqual(mean,45.+58.5)
        self.assertAlmostEqual(hot,45.+68.)
        self.assertAlmostEqual(values([probe],x)[0],mean-45.)
        self.assertAlmostEqual(transfer_map([probe],[(x,0.)])[0,0],58.5)

    def test_two_equal_connectors_and_external(self):
        # 2 K/W on the PCB and 4 K/W per header. Two paths of 6 K/W
        # plus 3 K/W to air give 1.5 K/W, or a 6 K rise with 4 W.
        board=np.zeros(2)
        links=np.full(2,4.)
        thermal=np.eye(2)*2.
        flow,rise,direct=solve_probes(board,thermal,links,3.,4.)
        np.testing.assert_allclose(flow,[1.,1.])
        self.assertAlmostEqual(rise,6.)
        self.assertAlmostEqual(direct,2.)
        flow,rise,direct=solve_probes(board,thermal,links,None,4.)
        np.testing.assert_allclose(flow,[2.,2.])
        self.assertAlmostEqual(rise,12.)
        self.assertEqual(direct,0.)

    def test_backflow(self):
        # With an unpowered part a hot board can still dump heat through it.
        f,t,d=solve_probes(np.array([10.,10.]),np.eye(2)*2.,np.full(2,4.),3.,0.)
        np.testing.assert_allclose(f,[-5/6,-5/6])
        self.assertAlmostEqual(t,5.)
        self.assertAlmostEqual(d,5/3)

    def test_reciprocal_and_passive(self):
        for a in [np.array([[2.,.8],[.5,2.]]),np.array([[2.,3.],[3.,2.]]),np.eye(1)]:
            with self.assertRaises(ValueError):
                solve_probes(np.zeros(2),a,np.ones(2),3.,2.)
        with self.assertRaises(ValueError):
            solve_probes(np.zeros(2),np.eye(2),np.ones(2),-1.,2.)


if __name__=='__main__':
    unittest.main()
