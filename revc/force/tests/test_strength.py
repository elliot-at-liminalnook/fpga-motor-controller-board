"""Independent loads, overload and travel in a grip with a wide dynamic range."""
import unittest

import numpy as np

from .. import GF
from ..finger import INPUT,FS
from ..strength import HARD,BRIDGES,designs,paths,trial,world,SEED


class StrengthTest(unittest.TestCase):
    def test_analytical_contact_and_cable(self):
        for r in paths():
            f=r["force_N"]
            x=r["cord_mm"]
            self.assertAlmostEqual(.6*x+.4*x*x,f,delta=1.e-6)
            self.assertAlmostEqual((r["cable_N"]-5.)*.002,r["motor_Nm"],delta=1.e-8)
            self.assertAlmostEqual(r["nominal_W"],3.*.765*(r["sinusoidal_A"]**2/2.),delta=1.e-6)
            if r["profile"]=="strong" and f==31.4:
                self.assertLess(r["free_for_object_mm"],0.)
                self.assertLess(r["compression_pct"],20.)
                self.assertLess(abs(r["simple_um"]-r["rod_um"]),1.)
            if f==GF:
                self.assertEqual(r["support_N"],0.)

    def test_independent_choices(self):
        for t in designs():
            q=t.design()
            command=q["plan"].inputs(.001)
            self.assertAlmostEqual(max(command[:,0]),t.force,delta=1.e-13)
            end=q["plan"].marks()[4]
            self.assertLess(max(abs(np.diff(command[:end,0])))*FS,125.)
            self.assertEqual(command[end-1,0],GF)
            self.assertTrue(np.all(command[end:,0]==0.))
            self.assertTrue(np.all(command[end:,list(INPUT).index("withdraw")]==1.))
            self.assertEqual(q["extra"]["range_N"],BRIDGES[t.bridge]["range_N"])
            for i,k in enumerate((2000.,10000.,30000.)):
                gap,w=world(i,q,SEED)
                self.assertAlmostEqual(w["pad"]*k,1.)
                self.assertEqual(w["power"],1.)
                self.assertEqual(w["g1"]+w["g2"]+w["g3"],0.)
            if t.support=="strong":
                self.assertEqual(q["stage"]["face_stiff"],HARD.stiffness)

    def test_sensor_overload_invalidates_an_apparently_good_grip(self):
        t=next(t for t in designs() if t.name=="small10")
        d=trial(t,1)
        self.assertGreater(d["max_N"],10.)
        self.assertEqual(d["overload"],1)
        self.assertEqual(d["accepted_force"],0)
        self.assertEqual(d["completed"],0)


if __name__=="__main__":
    unittest.main()
