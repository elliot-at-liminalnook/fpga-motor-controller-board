"""The inexpensive demonstration must preserve counterexamples."""
import unittest
import numpy as np
from .. import jobs as j,lab,prototype as p,oscillate as o
from ... import finger


class Touch(unittest.TestCase):
    def test_integral(self):
        a=j.sample(j.POP["development"],5)
        q=p.configuration(a,"gm28")
        self.assertGreater(np.max(lab.engine(q,1).peak),20*j.GF)
        self.assertLess(np.max(lab.engine(q.modify(law=dict(mode=2)),1).peak),2*j.GF)

    def test_cap(self):
        a=j.sample(j.POP["development"],5)
        q=p.respond(p.configuration(a,"gm28"))
        self.assertLess(np.max(lab.engine(q,2).peak),.15)
        self.assertGreater(np.max(lab.engine(q.modify(law=dict(near_speed=.013)),2).peak),.15)

    def test_invalid_friction(self):
        q=o.basic(2).modify(world=dict(pre=1.e-6,hard_share=1.))
        with self.assertRaisesRegex(ValueError,"elastic friction"):
            lab.engine(q,1)

    def test_oscillation(self):
        q=o.basic(5).modify(law=dict(dither=.1,dither_hz=200))
        self.assertEqual(o.score(q)["success"],1)
        low=o.score(q.modify(law=dict(dither_hz=100)))
        self.assertGreater(low["ripple_gf"],2)
        self.assertEqual(low["success"],0)

    def test_clock(self):
        q=o.basic(5).modify(world=dict(sigma_deg=0.),rig=dict(regular=1,encoder_hz=5000.,
                  read_delay=0,resolution=1e-11))
        y=lab.engine(q,1)
        k=np.flatnonzero(np.diff(y.raw_angle))
        self.assertTrue(len(k)>5)
        # Readings from the end of tick 3 reach the controller at tick 4.
        self.assertTrue(np.all((k+1)%4==0))

    def test_command_only(self):
        q=o.basic(4)
        x=q.device.inputs(3)
        # Check that the embedded excitation is equivalent to a
        # prescribed command. No plant force, angle or friction input.
        t=np.arange(len(x))*finger.FS**-1
        x[:,list(finger.INPUT).index("current")]=.1*np.clip((x[:,0]-.1)/2.9,0,1)*np.sin(
                                             2*np.pi*200.*t+.3)
        r=lab.run(q,x)
        v=lab.engine(q.modify(law=dict(dither=.1,dither_hz=200)),3)
        np.testing.assert_allclose(r.amps,v.amps,atol=1e-10,rtol=0.)
        np.testing.assert_allclose(r.actual,v.actual,atol=1e-11,rtol=0.)
