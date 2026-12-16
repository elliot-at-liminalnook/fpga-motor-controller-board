"""Hand calculations versus the independent reduced model (python3 -B -m unittest).

Each test states its hand calculation and tolerance. Run from the repository root:
python3 -B -m unittest revc.force.affordable.team.simaudit.test_indep
"""
import unittest
from dataclasses import replace
import numpy as np
from . import indep as I


def one(plant, law_over, seconds, dt=25e-6):
    law = I.nominal_law(plant, **law_over)
    b = I.Batch([plant], [law], dt)
    F, peak, rec = b.run(np.full(int(round(seconds / dt)), I.GF), record=True)
    return b, F, rec


class HandCalc(unittest.TestCase):
    def test_static_force_equals_torque_minus_guide(self):
        """Frictionless gear, fixed 30 mA, hard object 0.5 mm away.
        Hand: F = NA*I - guide_k*y_ss, NA = kt*ratio/radius = 90.36 N/A -> F ~ 2.68 N. Tolerance 1 %."""
        p = replace(I.Plant(), dry=1e-6, per_load=0., kinetic=1., viscous=300., wall=5e-4, pad=7e-5, power=1.)
        b, F, rec = one(p, dict(fixed_I=0.03), 1.5)
        y = b.state['y'][0]
        hand = p.NA * 0.03 - p.guide_k * y
        self.assertAlmostEqual(F[-1, 0] / hand, 1.0, delta=0.01)

    def test_static_travel(self):
        """Same case. Hand: motor travel = wall + object depth + tip compression + cable stretch + gap/2.
        Cable stretch o solves k_s o + curve o^2/2 = F. Tolerance 2 % of travel."""
        p = replace(I.Plant(), dry=1e-6, per_load=0., kinetic=1., viscous=300., wall=5e-4, pad=7e-5, power=1.)
        b, F, rec = one(p, dict(fixed_I=0.03), 1.5)
        f = F[-1, 0]
        obj = p.pad * f                      # power 1: depth = pad * F
        s = 3e-4
        for _ in range(50):
            ft, dft = I.tip_force(np.array(s), p)
            s = float(s - (ft - f) / dft)
        fcab = f + p.guide_k * b.state['y'][0]
        o = (-p.k_s + np.sqrt(p.k_s ** 2 + 2 * p.curve * fcab)) / p.curve
        hand = p.wall + obj + s + o + p.gap / 2
        self.assertAlmostEqual(b.state['xm'][0] / hand, 1.0, delta=0.02)

    def test_contact_series_balance(self):
        """Massless tip: tip force must equal object force at the solved split. Tolerance 1e-6 N."""
        p = replace(I.Plant(), dry=1e-6, per_load=0., kinetic=1., viscous=300., wall=5e-4, pad=1e-3, power=.5)
        b, F, rec = one(p, dict(fixed_I=0.02), 1.0)
        d = b.state['dobj'][0]; tot = b.state['y_contact'][0] - p.wall
        ft, _ = I.tip_force(np.array(tot - d), p)
        fo, _ = I.obj_force(np.array(d), p)
        self.assertLess(abs(float(ft) - float(fo)), 1e-6)

    def test_presliding_below_breakaway(self):
        """1 N motor force step < 2.82 N static friction, free air, no guide spring.
        Hand: the gear must not break away. LuGre bounds the elastic presliding between
        F/sigma0 = x_pre*F/dry = 0.709 um (quasi-static) and x_pre = 2 um (bristle saturation).
        The step overshoot leaves about 2x the quasi-static value (path-dependent presliding,
        a property of LuGre, not an error); the test asserts the bounds."""
        p = replace(I.Plant(), wall=1.0, guide_k=0.)
        I1 = 1.0 / p.NA
        b, F, rec = one(p, dict(fixed_I=I1), 0.3)
        x = b.state['xm'][0]
        self.assertGreaterEqual(x, p.x_pre * 1.0 / p.dry)
        self.assertLessEqual(x, p.x_pre)
        self.assertLess(abs(b.state['vm'][0]), 1e-5)

    def test_breakaway_velocity(self):
        """3.5 N > static 2.82 N. Hand: v(t) = (F - kinetic*dry)/b * (1 - exp(-t b / M)),
        b = 54.7 N s/m, M = J (ratio/radius)^2 = 3.858 kg; at 0.3 s v = 22.9 mm/s. Tolerance 3 %."""
        p = replace(I.Plant(), wall=1.0, guide_k=0.)
        b, F, rec = one(p, dict(fixed_I=3.5 / p.NA), 0.3)
        vinf = (3.5 - p.kinetic * p.dry) / p.viscous
        hand = vinf * (1 - np.exp(-0.3 * p.viscous / p.M))
        self.assertAlmostEqual(b.state['vm'][0] / hand, 1.0, delta=0.03)

    def test_encoder_cannot_see_one_gram_on_micro(self):
        """Calculation behind the one-gram failure: at 4.5 N the nominal chain compliance is
        cable 1/sqrt(600^2+2*7.5e5*4.5)=0.374 mm/N + tip 1/24000=0.042 mm/N + generic object
        0.00157*0.4*4.5^-0.6=0.254 mm/N = 0.67 mm/N, so 1 gf needs ~6.6 um of motor travel,
        well below one 16.2 um FIT0483 count referred to the tip (2*pi/1400*3.6 mm)."""
        law = I.nominal_law(I.Plant())
        comp = float(I.nominal_compliance(np.array([4.5]), law)[0])
        dx = comp * I.GF
        self.assertAlmostEqual(dx / 6.6e-6, 1.0, delta=0.03)
        self.assertAlmostEqual(I.Plant().enc / 16.16e-6, 1.0, delta=0.01)
        self.assertGreater(I.Plant().enc, 2 * dx)

    def test_timestep_convergence_touch(self):
        """Touch tail error at dt=25 us and 12.5 us agree within 0.05 gf on two objects (numerical check)."""
        pl = I.population()[3:5]
        a = I.evaluate(pl, families=("touch",), dt=25e-6)["touch"]["tail_gf"]
        b = I.evaluate(pl, families=("touch",), dt=12.5e-6)["touch"]["tail_gf"]
        self.assertLess(float(np.max(np.abs(a - b))), 0.05)

    def test_stuck_output_reads_zero(self):
        """Regression for a bug found 17:05: with the finger carrier held by 0.1 N output friction and
        no contact, the force sensor must read zero (hand: no contact force, no acceleration), not the
        cable tension scaled by the sensing-mass ratio. Tolerance 4 sigma of sensor noise."""
        p = replace(I.Plant(), wall=1.0, out_dry=0.1)
        b, F, rec = one(p, dict(fixed_I=0.0005), 0.2)   # cable pull < 0.1 N
        self.assertLess(abs(float(np.mean(rec['Fs'][-2000:, 0]))), 4 * p.noise)
        self.assertLess(abs(b.state['y'][0]), p.out_pre * 1.5)

    def test_sensor_rate_tracking_delay_bound(self):
        """Hand: tracking 0.1 N at 5 Hz with a pure delay tau gives RMS error 0.2*sin(pi*5*tau)/sqrt(2);
        RMS <= 0.025 N needs tau <= 11.3 ms. Sample-and-hold (0.5/fs) plus an anti-alias pole at fs/4
        (2/(pi*fs)) is about 1.14/fs: 14.2 ms at 80 SPS (must fail), 7.1 ms at 160 SPS (may pass).
        The closed loop adds lag, so only the two ends are asserted on the gimbal motor."""
        tau = lambda fs: 0.5 / fs + 2 / (np.pi * fs)
        self.assertGreater(tau(80.), 0.0113)
        self.assertLess(tau(160.), 0.0113)
        pl, lw = [], []
        for fs in (80., 160.):
            for o in I.OBJECTS[3:7]:
                pl.append(replace(I.Plant(**I.GM28), **o, fs_force=fs, f_aa=fs / 4))
                lw.append(I.nominal_law(replace(I.Plant(**I.GM28), **o), **I.GM28_LAW))
        ok = I.evaluate(pl, lw, families=("track",))["track"]["ok"]
        self.assertEqual(int(ok[:4].sum()), 0)
        self.assertEqual(int(ok[4:].sum()), 4)


if __name__ == "__main__":
    unittest.main()
