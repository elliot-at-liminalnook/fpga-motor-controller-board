"""Electrical work, counterforces, stiffness and causal drive tests."""
import unittest
import numpy as np
from revc.held import Mismatch
from ..voice import OPTIONS,PMT,SPRING,CARRIED,INERTIA,PLATE,BOTH,fixture,locked,compare
from ..finger import INPUT,FS,run,balance,schedule


EMPTY=np.zeros((3,512))


class Secondary(unittest.TestCase):
    def test_passive(self):
        for p in OPTIONS:
            w,c=fixture(p)
            z=locked(w,0.)
            if p==INERTIA:
                self.assertLess(abs(z["force"]),1.e-12)
                continue
            # Common force at static equilibrium. Only the two soft
            # springs receive a parallel effort, in the ratio g.
            a=0. if p.path in (4,6) else p.g
            b=p.g if p.path in (4,6) else p.pad
            D=1./w["series"]+1./w["face_spring"]+1./w["beam_k"]+w["pad"]
            u=a/w["series"]+b/w["face_spring"]
            v=a*a/w["series"]+b*b/w["face_spring"]+1./w["rod_k"]
            ratio=u/D/(1.+p.voice.k*(v-u*u/D))
            self.assertAlmostEqual(z["force"],p.voice.BL/p.voice.R*ratio,places=11)
            self.assertAlmostEqual(z["beam"],z["force"],places=11)

    def test_tone(self):
        for p in (SPRING,PLATE,INERTIA,BOTH):
            q=compare(p)
            self.assertLess(q["relative"],.0005)
            self.assertLess(q["balance_nJ"],.001)

    def test_no_external_impulse(self):
        x=schedule(.006,surface=.041)
        x[:32,list(INPUT).index("voice_V")]=.17
        for p in (CARRIED,INERTIA,OPTIONS[5],BOTH):
            w,c=fixture(p)
            w.update(dry=0.,viscous=0.)
            y=run(x,w,c,EMPTY)
            self.assertGreater(np.ptp(y.speed),1.e-6)
            self.assertLess(max(abs(balance(y))),2.e-13)
            q=y.v*w["inertia"]*(w["ratio"]/w["radius"])**2
            q+=y.carrier_speed*(w["load_mass"]-w["tip_mass"])
            q+=y.foot_speed*w["tip_mass"]+y.speed*w["face_mass"]
            # On a frame-fixed differential the base supplies the
            # armature's impulse, with zero net effort on the finger.
            if p!=BOTH:q+=y.aux_speed*p.voice.m
            self.assertLess(max(abs(q)),1.e-13)

    def test_fine_inhibit(self):
        w,c=fixture(SPRING)
        c.update(fine_gain=18.,fine_bound=.55,fine_trip=.15,fine_lag=1)
        x=schedule(.015,target=.05)
        x[100:,list(INPUT).index("fine")]=1.
        x[100:120,0]=.06
        x[120:135,0]=.18
        y=run(x,w,c,EMPTY)
        self.assertEqual(y.aux_volts[100],0.)
        self.assertGreater(y.aux_volts[101],0.)
        self.assertTrue(np.all(y.fine_block[120:]))
        self.assertTrue(np.all(y.aux_volts[120:]==0.))
        self.assertGreater(y.aux_current[120],0.)
        x[130:,list(INPUT).index("voice_fault")]=.20
        z=run(x,w,c,EMPTY)
        np.testing.assert_array_equal(y.actual[:130],z.actual[:130])
        self.assertTrue(np.all(z.aux_volts[120:]==0.))
        self.assertGreater(z.aux_heat[-1],y.aux_heat[-1])
        self.assertGreater(z.aux_current[-1],.04)
        self.assertLess(max(abs(balance(z))),1.e-12)

    def test_reject_unmodeled(self):
        w,c=fixture(PLATE)
        for patch in (dict(voice_H=0.),dict(voice_ratio=0.),dict(voice=0.),
                      dict(voice_pad=.75),dict(voice_k=-1.),dict(voice=2.5)):
            with self.assertRaises(Mismatch):run(schedule(.001),w|patch,c,EMPTY)
        with self.assertRaises(Mismatch):run(schedule(.001,base_accel=1.),w,c,EMPTY)
        with self.assertRaises(Mismatch):run(schedule(.001,voice_V=.50),lookup=EMPTY)
        self.assertAlmostEqual(np.sqrt(PMT.k/PMT.m)/(2.*np.pi),378.1)


if __name__=="__main__":
    unittest.main()
