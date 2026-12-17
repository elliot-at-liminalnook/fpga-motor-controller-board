from dataclasses import replace
import unittest
import numpy as np
from scipy.linalg import expm
from revd import sample as s


class Current(unittest.TestCase):
    def test_voltage(self):
        # Independent continuous equations on [current, pickup, 1].
        rng=np.random.default_rng(72134)
        rows=rng.uniform([.05,-2.,0.,-.5,-.4],[2.,2.,1.,.5,.4],(24,5))
        for phase in (0.,.07,.5,.85,.999):
            for freq in (35000.,400000.):
                cfg=s.Acquisition(mode=1,phase=phase,pole=freq)
                got=np.zeros(len(rows))
                with s.route(cfg) as lib: lib.d_sample(len(rows),rows,got)
                last=0.
                for (scale,H,duty,current,e),y in zip(rows,got):
                    a=.5*(1.-duty)
                    v=np.array([current,last,1.])
                    k=2.*np.pi*freq/80000.
                    for start,end,volts in [(0.,a,0.),(a,a+duty,H),(a+duty,1.,0.)]:
                        m=np.array([[-scale,0.,scale*(volts-e)],[k,-k,0.],[0.,0.,0.]])
                        if start<=phase<end:
                            target=(expm(m*(phase-start))@v)[1]
                            self.assertAlmostEqual(y,target,places=11)
                        v=expm(m*(end-start))@v
                    last=v[1]

    def test_identity(self):
        p=s.C.unit(s.SEED,0)[0]
        old=s.B.engine(p,3)
        before=s.B.native
        with s.route(s.Acquisition()):
            y=s.B.engine(p,3)
        self.assertIs(s.B.native,before)
        np.testing.assert_array_equal(old,y)
        with s.route(s.Acquisition(mode=1,phase=.13)):
            v=s.B.engine(p,3)
        self.assertFalse(np.array_equal(y.actual,v.actual))
        self.assertLess(np.max(abs(s.C.M.I.finger.balance(v))),1.e-5)

    def test_noleak(self):
        old=s.B.native
        with self.assertRaises(RuntimeError):
            with s.route(s.Acquisition()): raise RuntimeError()
        self.assertIs(old,s.B.native)
        with self.assertRaises(ValueError): s.validate(replace(s.Acquisition(),phase=1.))

    def test_control(self):
        x=s.experiment(1,'archived')
        self.assertTrue(np.isfinite(x['step_gf']))
        self.assertEqual(set(x['wins']),set('123458')|{'10'})
        self.assertEqual(len(s.options()),21)
