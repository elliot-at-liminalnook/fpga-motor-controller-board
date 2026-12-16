"""Independent acceleration clock and response, missing and corrupt readings."""
import unittest
from dataclasses import replace
import numpy as np

from ...held import Mismatch
from ..distal import SCOPE,BEAM,USE,LIGHT,test as examine,take,bench,Tone,NEW,FS,G,INPUT,GF
from ..finger import run


class FootMotion(unittest.TestCase):
    def setUp(self):
        t=Tone(80)
        x,self.w,self.c,self.z,m=bench(6,t,adjust=SCOPE.apply(6,NEW,t))
        self.x=x[:1000].copy()

    def test_first_order_delay_and_hold(self):
        w=self.w
        for hz in (4000.,8000.,19997.,20000.):
            for phase in (0.,.37,.99):
                w.update(foot_rate=hz,foot_phase=phase,foot_gain=0.,foot_noise=0.,
                         foot_bias=.6*G,foot_us=117.32,foot_bw=560.)
                y=run(self.x,w,self.c,self.z)
                t=np.arange(len(y))/FS
                last=np.floor((t-w["foot_us"]*1.e-6)*hz-phase+1.e-11)
                read=np.maximum(0.,(last+phase)/hz)
                seen=.6*(1.-np.exp(-2.*np.pi*560.*read))
                np.testing.assert_array_equal(y.acc_number,np.maximum(0,last+1))
                np.testing.assert_allclose(y.acc_foot,G*np.rint(seen*4096.)/4096.,atol=1.e-11)

    def test_no_peeking_flag_and_clamp(self):
        w=self.w
        w.update(foot_noise=0.,foot_us=140.,foot_phase=.24,foot_gain=1.)
        self.c.update(belief=1.,bounds=.018)
        x=self.x
        k=list(INPUT).index
        quiet=run(x,w,self.c,self.z)
        x[100:270,k("foot_extra")]=.55*G
        x[300:500,k("foot_extra")]=12.*G
        x[750:,k("omit")]=1.
        y=run(x,w,self.c,self.z)
        np.testing.assert_array_equal(quiet.acc_foot[:104],y.acc_foot[:104])
        np.testing.assert_array_equal(quiet.amps[:104],y.amps[:104])
        self.assertNotEqual(quiet.acc_foot[104],y.acc_foot[104])
        self.assertAlmostEqual(max(y.compensate),.018)
        self.assertTrue(any(y.acc_rail[300:500]))
        self.assertTrue(all(y.acc_peak[300:500]>8.*G))
        self.assertFalse(y.acc_ready[-1])
        self.assertFalse(any(y.compensate[~y.acc_ready.astype(bool)]))
        self.assertTrue(any(y.acc_ready[550:750]))
        self.assertTrue(np.all(y.acc_number[770:]==y.acc_number[-1]))
        self.assertFalse(any(y.acc_ready[770:]))

    def test_measurement_only_is_passive(self):
        t=Tone(80)
        a,b=take(6,t,BEAM)
        d,e=take(6,t,SCOPE)
        for sign in (1,-1):
            np.testing.assert_array_equal(b[sign].actual,e[sign].actual)
            np.testing.assert_array_equal(b[sign].corrected,e[sign].corrected)
            self.assertLess(np.std((e[sign].recovered[-1600:]-e[sign].actual[-1606:-6])/GF),.17)

    def test_invalid_attachment(self):
        with self.assertRaisesRegex(Mismatch,"attachment"):
            run(self.x,self.w|dict(foot_rate=0.),self.c,self.z)
        with self.assertRaisesRegex(Mismatch,"accelerometer"):
            run(self.x,self.w|dict(foot_phase=1.),self.c,self.z)

    def test_visibility_and_tracking_are_different(self):
        r=examine(6,a=SCOPE)
        self.assertLess(r["measured_gf"],.06)
        self.assertGreater(r["actual_gf"],5.)
        self.assertLess(abs(r["actual_gf"]-r["recovered_gf"]),.14)
        a=examine(6,a=LIGHT)
        self.assertGreater(a["min_hz"],400.)
        self.assertGreater(a["real_rms_gf"],2.)
        b=examine(6,a=USE)
        self.assertLess(b["real_rms_gf"],r["real_rms_gf"])
        self.assertGreater(b["real_rms_gf"],1.)
        d=examine(6,a=replace(USE,cutoff=True))
        self.assertTrue(d["missing"])
