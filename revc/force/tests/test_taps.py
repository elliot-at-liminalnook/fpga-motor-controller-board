"""Keep the static measurement and its counterexamples separate from control."""
import csv
import unittest
import numpy as np

from .. import EVIDENCE,GF
from ..ladder import adjacent,correlation
from ..fingertip import validation
from ..air_gap import split,retrieve,C,screen


class Converter(unittest.TestCase):
    def test_direct_noise(self):
        kernel=np.array([1.,2.,4.,3.,3.,2.,1.])
        scale=np.linalg.norm(kernel)
        for r in [1,2,3,5,10]:
            for n in (1,2,3,17,59):
                samples=np.zeros((n-1)*r+1)
                samples[::r]=1.
                result=np.linalg.norm(np.convolve(samples,kernel))/scale/np.sqrt(n)
                self.assertAlmostEqual(result,float(adjacent(kernel,r,n)))
        np.testing.assert_allclose(correlation(np.ones(7)),1.)
        self.assertTrue(np.all(correlation(np.full(7,72))>1.01))

    def test_shear_force_and_arm_are_held_fixed(self):
        a,b,c=validation()
        self.assertEqual(len(a.where),96)
        self.assertEqual(len(c.where),144)
        np.testing.assert_array_equal(b.where,c.where)
        np.testing.assert_array_equal(b.push[:,:2],c.push[:,:2])
        np.testing.assert_allclose((c.answer[:,0]-b.answer[:,0])/GF,1.)

    def test_sensitivity_is_not_load_accuracy(self):
        with (EVIDENCE/"fingertip.csv").open() as f:
            cases={(d["readout"],d["method"],d["condition"]):d for d in csv.DictReader(f)}
        def q(mode,case,k="force95_gf"):
            return float(cases[mode,"six",case][k])
        self.assertLess(q("overlap","stable","step95_gf"),.06)
        self.assertGreater(q("mixed","one_m"),.7)
        self.assertLess(q("mixed","short"),.1)
        self.assertGreater(q("overlap","ratio","side95_gf"),250.)
        self.assertLess(q("overlap","reference","side95_gf"),10.)
        for d in cases.values():
            self.assertLess(float(d["tap_V"]),1.3)
            self.assertLess(float(d["peak_mV"]),18.)
            self.assertLess(float(d["main_mV"]),32.8)


class Gap(unittest.TestCase):
    def test_direct_integration(self):
        x,w=np.polynomial.legendre.leggauss(32)
        for d in [38.,60.]:
            for u in [-.84,-.09,0.,.41,.84]:
                a,b=split(d,u)
                for region,found in [(-1.,a),(1.,b)]:
                    self.assertAlmostEqual(found,C*.25/d*(w@(1./(1.-(x+region)*.5*u))))
                self.assertAlmostEqual(retrieve(a,b),d)
        worst=screen()[-1]
        self.assertGreater(worst["flat_error_gf"],100.)
        self.assertGreater(worst["corrected_gf"],.7)
        self.assertLess(worst["two_rms_gf"],.1)
