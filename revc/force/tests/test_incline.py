"""Check contact axes independently of the solver and the controller."""
import unittest
import numpy as np

from ...held import Mismatch
from .. import GF
from ..finger import FS
from ..incline import measure,trial,orientation


class Incline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.angles=(1.,-1.)
        cls.d=trial(3,cls.angles,cls.angles)
        cls.g=cls.d.run()

    def test_balance_both_frames(self):
        # Check the full moving contact, including impact at the table.
        a,b,z=self.g
        for t,y,c,s,h in zip(self.angles,(a,b),(z.horizontal_a,z.horizontal_b),
                            (z.shear_a,z.shear_b),(z.tangential_a,z.tangential_b)):
            ca,si=np.cos(np.deg2rad(t)),np.sin(np.deg2rad(t))
            np.testing.assert_allclose(ca*c+si*s,y.actual,atol=4.e-15,rtol=0.)
            np.testing.assert_allclose(ca*s-si*c,h,atol=4.e-15,rtol=0.)
            self.assertTrue(np.all(y.actual>=0.))
            self.assertLess(max(abs(h)-.55*y.actual),1.e-9)
        self.assertLess(np.max(abs(z.balance_J)),1.e-9)
        self.assertLess(np.max(abs(z.cross_J)),20.e-9)
        self.assertLess(np.max(abs(z.reciprocity_J)),10.e-9)
        self.assertGreater(np.ptp(z.rotation_J),1.e-6)
        r=measure(self.d,self.g,self.d.run(omit=self.d.moves[1]))
        self.assertTrue(r["supported"] and r["allocated_ok"] and r["change"])
        self.assertFalse(r["raw_ok"])
        self.assertAlmostEqual(r["weight_offset_gf"],2.00702674,places=6)
        self.assertLess(r["weight_residual_gf"],.08)
        self.assertLess(r["residual_pN"],2.)

    def test_projection_waits_for_data(self):
        d=trial(3,(1.,1.),(1.,1.))
        k=d.plan.marks()[1]+500
        d.rule.update(norm_first=k)
        e=k+round(.12*FS)
        g=d.run(e)
        plain=trial(3,(1.,1.)).run(k)
        for x,y in zip(g,plain):
            np.testing.assert_array_equal(x[:k],y)
        z=g.block
        self.assertFalse(z.normal_valid[k-1])
        self.assertTrue(z.normal_valid[k])
        # Account for orientation of the two sensing sections.
        phi=np.deg2rad(1.)
        ideal=(8.-(z.side_a-z.side_b)*np.sin(phi))/(2.*np.cos(phi))-4.
        alpha=-np.expm1(-1./(.009*FS))
        np.testing.assert_allclose(np.diff(z.correction_N[k-1:]),alpha*(
            ideal[k:]-z.correction_N[k-1:-1]),atol=1.e-16,rtol=0.)
        self.assertGreater(abs(z.correction_N[-1]),.001)

    def test_cut_and_stale_are_distinct(self):
        d=trial(4,(1.,1.),(1.,1.))
        e=d.moves[1]["at"]
        d.sensors["cut"]=1.8
        z=d.run(e).block
        self.assertTrue(z.normal_valid[round(1.8*FS)])
        self.assertFalse(z.normal_valid[-1])
        self.assertLess(abs(z.correction_N[-1]),2.e-7)
        d.sensors.update(cut=100.,seized=1.4)
        z=d.run(e).block
        # Packets with the same value still arrive. This age limit alone
        # cannot protect an object against a frozen measurement.
        self.assertTrue(z.normal_valid[-1])
        self.assertEqual(np.ptp(z.side_a[-800:]),0.)
        self.assertGreater(abs(z.shear_a[-1]-z.side_a[-1]),1.)

    def test_degenerate_plane(self):
        # Angle estimates must never enter the physics.
        a=trial(0,(0.,0.))
        p=a.run(28000)
        b=trial(0,(0.,0.),(0.,0.))
        q=b.run(28000)
        for i in (0,1): np.testing.assert_array_equal(p[i],q[i])
        np.testing.assert_array_equal(q.left.actual,q.block.horizontal_a)
        np.testing.assert_array_equal(q.block.rotation_J,0.)
        b.block["tilt_a"]=.5
        with self.assertRaisesRegex(Mismatch,"angle outside"): b.run(12)
        b.block.update(tilt_a=.01,translation=0.)
        with self.assertRaisesRegex(Mismatch,"must translate"): b.run(12)

    def test_pressure_floor_does_not_guarantee_lift(self):
        angles=orientation(9,"wide")
        d=trial(9,angles,angles)
        k=d.moves[1]["at"]
        g=d.run(k)
        self.assertLess(abs(np.mean(g.left.actual[-900:])-4.),.25*GF)
        self.assertGreater(max(g.block.slip_a),.015)
        self.assertEqual(g.block.height[-1],0.)
