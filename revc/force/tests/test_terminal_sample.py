"""Check sampled voltage response, converter boundaries and causal warnings."""
from dataclasses import replace
import unittest
import numpy as np
from scipy.linalg import expm
from scipy.signal import lfilter

from .. import terminal_sample as s
from ...held import Mismatch
from .test_ruler import rows,receipt


class Terminal(unittest.TestCase):
    def test_continuous_ladder(self):
        # Cascade two continuous RC sections. Include the constant input as
        # a state so both exact fractional-time updates use a matrix exponential.
        rng=np.random.default_rng(7100)
        signal=np.r_[np.ones(7),np.zeros(13),rng.uniform(-3.,3.,197)]
        for hz in (12000.,15000.,18000.):
            pole=2.*np.pi*hz/np.sqrt(np.sqrt(2.)-1.)
            A=pole*np.array([[-1.,0.,1.],[1.,-1.,0.],[0.,0.,0.]])
            whole=expm(s.RATE*A)
            for us in (1.,23.,47.):
                phase=expm(us*1.e-6*A)
                wanted=[]
                states=np.zeros(3)
                for voltage in signal:
                    states[-1]=voltage
                    wanted.append((phase@states)[1])
                    states=whole@states
                num,den=s.response(us,hz)
                np.testing.assert_allclose(lfilter(num,den,signal),wanted,rtol=1.e-11,atol=1.e-12)
        for us,hz in ((0.,15000.),(50.,12000.),(20.,0.)):
            with self.assertRaises(Mismatch):s.response(us,hz)

    def test_range_and_scale(self):
        opt=s.Sensor(temp=0.,lsb=0.)
        t=np.arange(120)*s.RATE
        quiet=t*0.
        self.assertAlmostEqual(s.QUANTUM,.0003125,places=12)
        with self.assertRaises(Mismatch):s.convert(t*0.+11.,t,opt,quiet,1)
        for sign in (-1,1):
            for value in (-3.,0.,3.):
                words=s.convert(quiet+value,t,opt,quiet,sign)
                expected=value*(1.+sign*.00025)+sign*.001
                self.assertAlmostEqual(words[-1],expected,delta=.5001*s.QUANTUM)
                np.testing.assert_allclose(words/s.QUANTUM,np.rint(words/s.QUANTUM),atol=1.e-9)
                inverse=s.convert(quiet+value,t,replace(opt,phase=23.,compensate=True),quiet,sign)
                self.assertAlmostEqual(inverse[-1],words[-1],places=10)

    def test_receipt_and_scoring(self):
        self.assertEqual(receipt("terminal_sample"),s.identity())
        table=rows("terminal_sample")
        self.assertEqual(len(table),195*len(s.conditions()))
        priors=rows("coil_review")
        expected={(r["suite"],r["case"]):r for r in priors if "1" in (r["accepted"],r["earlier"])}
        for name in s.conditions():
            select=[r for r in table if r["sensor"]==name]
            self.assertEqual(len(select),len(expected))
            self.assertEqual({(r["suite"],r["case"]) for r in select},set(expected))
            for row in select:
                old=expected[row["suite"],row["case"]]
                self.assertEqual(row["regime"]=="passed",old["accepted"]=="1")
                self.assertEqual(row["first"],old["first"])
                for method in ("fixed","corrected"):
                    hits=0<=int(row["injected"])<=int(row[method])<int(row["over"])
                    self.assertEqual(row[method+"_before"]=="1",hits and row["ready"]=="1")
        early=[r for r in table if r["regime"]=="fault" and 0<=int(r["fixed"])<int(r["injected"])]
        self.assertTrue(early)
        self.assertTrue(all(r["fixed_before"]=="0" for r in early))
