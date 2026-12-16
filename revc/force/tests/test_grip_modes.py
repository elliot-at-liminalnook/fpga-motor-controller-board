"""A small-motion audit separate from the time-stepped contacts."""
from dataclasses import replace
import unittest
from pathlib import Path
import numpy as np
from .. import grip_modes as m
from .test_ruler import receipt,rows
from revc.held import Mismatch,digest


class Modes(unittest.TestCase):
    def test_load_is_reciprocal(self):
        g=np.random.default_rng(1895)
        for sample in m.sample():
            x,u,v,w=g.uniform(-.001,.001,4)
            diff,torque=m.reaction(x,u,v,w,sample)
            # dU/dt for the two preloaded contacts. Include the
            # work of the closing force under a change of angle.
            h=sample.force/sample.r
            gradient=2.*(sample.k+h)*(x-u)*(v-w)-2.*h*x*v
            power=-diff*v+torque*w/sample.r
            self.assertAlmostEqual(gradient+power,-2.*sample.c*(v-w)**2,13)
            self.assertAlmostEqual(m.reaction(x,x,v,v,sample)[1],0.)
            labels,A=m.system(m.Law(),sample)
            zero=np.zeros(len(labels))
            self.assertTrue(np.array_equal(A@zero,zero))
        with self.assertRaises(Mismatch):m.system(m.Law(),m.Object(mass=0.))

    def test_integration_and_growing_mode(self):
        for law in (m.Law(),m.Law(3500.,33.,speed=17.,ease=.020),dict(m.candidates())["still"]):
            b=m.Object()
            names,A=m.system(law,b)
            # Trapezoidal integration over 0.25 s. Start on a complex
            # modal vector and check amplitude and phase after the steps.
            vals,vectors=np.linalg.eig(A)
            i=np.argmax(vals.real)
            w=vectors[:,i]
            w=w/np.linalg.norm(w)
            start=w.copy()
            dt=1/20000
            I=np.eye(len(names))
            step=np.linalg.solve(I-dt*A/2,I+dt*A/2)
            w=np.linalg.matrix_power(step,5000)@w
            self.assertLess(np.linalg.norm(w-np.exp(.25*vals[i])*start)/np.linalg.norm(w),.00005)

    def test_sweep(self):
        data=rows("grip_modes")
        meta=receipt("grip_modes")
        self.assertEqual(digest(Path(m.__file__)),meta["method"])
        cases=list(m.sample())
        self.assertEqual(len(cases),48)
        self.assertEqual([m.asdict(t) for t in cases],meta["trials"])
        self.assertEqual(len(data),636)
        row=min(data,key=lambda v:float(v["worst_s"]))
        self.assertEqual(meta["minimax"],row["name"])
        self.assertEqual(row["lost"],"0")
        self.assertGreater(int(data[0]["lost"]),0)
        self.assertGreater(float(data[1]["center_s"]),0.)
        for q in (row,*data[:11]):
            law=dict(m.candidates())[q["name"]]
            sample=m.evaluate(q["name"],law,cases)
            self.assertEqual({k:str(v) for k,v in sample.items()},q)
