"""What level 0 must keep true. Run by tests/test_joint_core.py, skipped with a message when the emulator is not built. SPDX-License-Identifier: MIT"""
import struct, unittest
import numpy as np
from . import chip, short
READY = chip.ready()


class Frames(unittest.TestCase):
    def test_the_makers_layout(self):
        """Against openstack/interface/regs.py, which was compared byte for byte with the real firmware's answers."""
        from ...openstack.interface import regs
        w, ask = regs.decode(chip.position(dict(pos_rad=chip.TAU, vel_rad_s=0., ff_nm=.5), .05)); self.assertAlmostEqual(w['timeout'], .05); self.assertEqual(w['mode'], 10); self.assertAlmostEqual(w['pos'], 1.); self.assertAlmostEqual(w['vel'], 0.)
        v = chip.decode(bytes([0x2c, 4, 1]) + struct.pack('<4f', 1, 2, 3, 4) + bytes([0x2d, 0x0d]) + struct.pack('<f', 37.) + bytes([0x21, 0, 10, 0x21, 15, 0, 0x50])); self.assertEqual(v, {1: 1., 2: 2., 3: 3., 4: 4., 13: 37., 0: 10, 15: 0})


@unittest.skipUnless(READY, 'level 0 is not built: python3 -B -m independent.commercial.joint.image.prepare')
class Level0(unittest.TestCase):
    @classmethod
    def setUpClass(cls): (cls.a, _), (cls.b, _) = short.both(); (cls.fa, _), (cls.fb, _) = short.both(fault='drive program frozen', t=.19)

    def test_it_holds_still_with_gear_friction(self):
        """The old level 0 joint could not. From 0.10 to 0.12 s the plan stands still: the rotor must too, to 1 mrad, with the motor inside the band that friction allows.
        By hand at q = 0.089: load 17.28 cos q = 17.21 N.m, friction 0.4057 + 0.0965 x 17.2 = 2.07, so (17.21 -+ 2.07) / 15 / 0.083 = 12.2 to 15.5 A."""
        T = self.a.trace; k = (T['t'] > .105) & (T['t'] < .118); self.assertLess(np.ptp(T['j0.rotor_rad'][k]), 1e-3); i = T['j0.iq_a'][k].mean(); self.assertTrue(12.2 < i < 15.5, i)

    def test_both_levels_do_the_same_motion(self): d = short.differ(self.a, self.b, .15); self.assertLess(d['hand_mm'], 1.5); self.assertLess(d['mean_iq_a'], 1.)      # before that the levels differ by up to 2.5 mm: how the drive takes the load over when the brake opens

    def test_a_frozen_program_ends_the_same_way(self):
        x, y = short.score(self.fa), short.score(self.fb); self.assertAlmostEqual(x['moved_mm'], y['moved_mm'], delta=1.5); self.assertLess(x['push_ended_ms'], .5); self.assertEqual([q[2] for q in self.fa.log], [q[2] for q in self.fb.log])

    def test_energy(self):
        for r in (self.a, self.fa): self.assertLess(abs(r.audit['drive'][0]), 1e-4 * r.audit['moved'])
