"""Bounded memory, a changed target and an independent harmonic fit."""
from types import SimpleNamespace
import subprocess
import unittest
import numpy as np

from revc import native
from revc.held import Mismatch
from .. import repeat_transfer as r, HERE
from .test_ruler import receipt,rows


class Stored(unittest.TestCase):
    def test_approved_segment(self):
        exe,_=native.compile_native("permit50",HERE/"tests/start.cpp",[r.build.HEADER])
        subprocess.run([str(exe)],check=True,timeout=10)
        for direction in (-1,0,1):
            v=4.+direction*r.T.draw(r.COUNT)
            self.assertEqual(r.first_disagreement(v,r.COUNT,direction),r.COUNT)
            self.assertEqual(r.first_disagreement(v,298,direction),298)
            v[3772]-=.00005
            self.assertEqual(r.first_disagreement(v,r.COUNT,direction),3772)
        above=4.+r.T.draw(r.COUNT)
        self.assertEqual(r.first_disagreement(above,r.COUNT,-1),10)

    def test_known_previous_motion(self):
        j=np.arange(r.COUNT)
        angle=(j+.5)*2*np.pi/400.
        change=.012*np.sin(angle)-.013*np.cos(angle)+.004*np.sin(2.*angle)+.007
        change[:13200]=.2
        x=SimpleNamespace(adjustment=np.r_[np.zeros(150),change])
        np.testing.assert_allclose(r.fit(x,150),[.012,-.013],atol=1.e-11)
        self.assertLess(np.linalg.norm(r.limit([.032,.032])),.035)
        np.testing.assert_array_equal(r.limit([0.,0.]),np.zeros(2))
        x.adjustment[-1]=np.nan
        with self.assertRaises(Mismatch):r.fit(x,150)

    def test_equal_histories(self):
        proof=receipt("repeat_transfer")
        series=proof.pop("signals")
        builds=proof.pop("build")
        self.assertEqual(proof,r.source())
        for name,meta in builds.items():
            self.assertEqual(meta["bench"]["cpu"],name)
            self.assertEqual(len(meta["training"]),r.TRAIN)
            self.assertEqual(meta["bench"]["stage"],proof["header"])
            self.assertLessEqual(np.linalg.norm(meta["mean"]),.035)
        q=rows("repeat_transfer")
        self.assertEqual(len(q),720)
        covered={}
        transitions={}
        for row,log in zip(q,series,strict=True):
            self.assertAlmostEqual(float(row["sine"])*np.sin(np.pi/400.)+
                float(row["cosine"])*np.cos(np.pi/400.),r.GF*float(row["phase_initial_gf"]),places=8)
            self.assertLessEqual(float(row["permitted_correction_gf"])*r.GF,.0350001)
            self.assertLess(float(row["balance_nJ"]),1000.)
            key=(row["cpu"],row["i"],row["refine"],row["compliance"])
            if row["task"]=="continue":
                covered.setdefault(key,[]).append(log["prefix"])
                self.assertEqual(row["at_difference"],"-1")
                if row["entire"]=="1":
                    self.assertEqual(row["cycles_above"],"0")
                    self.assertEqual(row["settled_ms"],"0")
            else:
                transitions.setdefault(key+(row["task"],),[]).append(log["prefix"])
                if row["mode"]=="2":
                    self.assertLess(int(row["denied"]),14800)
                    self.assertGreaterEqual(int(row["denied"]),0)
        self.assertEqual(len(covered),104)
        self.assertEqual(len(transitions),48)
        self.assertTrue(all(len(v)==6 and len(set(v))==1 for v in covered.values()))
        self.assertTrue(all(len(v)==2 and len(set(v))==1 for v in transitions.values()))
