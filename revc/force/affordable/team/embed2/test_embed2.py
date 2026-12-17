"""embed2 tests: hand calculations against simulation, with stated tolerances.

Run: revc/force/affordable/team/run python3 -B -m unittest revc.force.affordable.team.embed2.test_embed2
Needs the embed2 snapshot built (team/q python3 -B -m revc.force.affordable.team.embed2.bench).
What these do NOT cover: hardware timing (no MCU was used), real gears, real
relaxing objects, slips produced by the plant (the slip fault is injected into
the fit input), and any family outside 1-5 and 10.
"""
from __future__ import annotations
import math, unittest
import numpy as np
from ... import jobs as J
from .... import finger as f
from ..final import candidates as K, bench as FB
from . import bench as B, hand as H
from .evalx import candidate, ARMS

GF = 0.00980665


def dev(i=0):
    return J.sample(J.POP["development"], i)


class Hand(unittest.TestCase):
    def test_frozen_counts(self):
        """Frozen fit: 12 pow + 12 exp per 4 kHz tick for 601 ticks; 29 doubles."""
        fz = H.frozen_counts()
        self.assertEqual(fz["fit_tick"]["pow"], 12)
        self.assertEqual(fz["fit_tick"]["exp"], 12)
        self.assertEqual(fz["fit_tick"]["div"], 24)
        self.assertEqual(fz["fit_ticks"], 601)
        self.assertEqual(fz["memory_doubles"], 29)
        self.assertEqual(fz["transcendentals_per_contact"], 601 * 24)

    def test_cycle_budget(self):
        """Frozen fit ~3.76 kcyc/tick = 15.0 Mcyc/s at 4 kHz (+-2 %); MCU K12 at 1 kHz
        is < 2 % of that; prediction in the MCU form is < 25 cycles."""
        b = H.budget()
        self.assertAlmostEqual(b["frozen_cycles"]["fit_Mcyc_s"], 15.02, delta=.3)
        self.assertLess(b["mcu_K12_dec4"]["fit_Mcyc_s"], .02 * b["frozen_cycles"]["fit_Mcyc_s"])
        self.assertLess(b["mcu_K12_dec4"]["predict"], 25)
        self.assertEqual(H.mcu_counts(12, 4)["ram_bytes"], 180)

    def test_dither_numbers(self):
        """3 N / 19.99 N/A = 0.150 A; 0.5*I^2*4 ohm = 45.1 mW; peak 0.375 A = 25.0 % of 1.5 A."""
        d = H.dither()
        self.assertAlmostEqual(d["I_amp_A"], .1501, delta=2e-4)
        self.assertAlmostEqual(d["copper_W"], .04506, delta=2e-4)
        self.assertAlmostEqual(d["peak_fraction_of_stall"], .2502, delta=1e-3)
        self.assertEqual(d["cycles_per_hour"], 860400.)
        self.assertLess(d["gearbox_fraction"], .05)

    def test_held_error(self):
        """2 mm/s against omega 78 /s and comp(4.5 N) 8.14e-4 m/N -> 3.21 gf (calc)."""
        e = H.held_error(.002)
        self.assertAlmostEqual(e["error_gf"], 3.21, delta=.02)


class Snapshot(unittest.TestCase):
    def test_identity_default_fields(self):
        """embed2 snapshot with default fields is bit-identical to team/final 'sim'."""
        q, _ = K.P_priced(dev(0))
        e = B.from_final(q)
        for job, ch in ((3, 1), (4, 0)):
            a = FB.run(q, q.device.inputs(job, ch))
            b = B.run(e, e.device.inputs(job, ch))
            for k in a.dtype.names:
                self.assertTrue(np.array_equal(a[k], b[k]), k)

    def test_float32_forms_reproduce(self):
        """Hand: float32 rounding (~6e-8 relative) and a 4x coarser fit sampling of a
        smooth exponential change A by << 1 %, so the force trace should move by
        << 1 gf. Tolerance: f32 K12 at 4 kHz and 1 kHz within 0.5 mN of the frozen
        double trace; K6 at 1 kHz within 5 mN (0.5 gf) (dev 0-1, One gram +1, Hold)."""
        for i in (0, 1):
            q, _ = K.P_priced(dev(i))
            e = B.from_final(q)
            for job, ch in ((3, 1), (4, 0)):
                a = B.run(e, e.device.inputs(job, ch)).actual
                for arm, tol in (("f32_12_4k", 5e-4), ("f32_12_1k", 5e-4), ("f32_6_1k", 5e-3)):
                    b = B.run(e.modify(law=ARMS[arm]), e.device.inputs(job, ch)).actual
                    self.assertLess(float(np.max(np.abs(a - b))), tol, (i, job, arm))


class Authority(unittest.TestCase):
    def test_nan_guard_is_plain_mode4(self):
        """A NaN fit with the guard on must leave exactly plain mode 4 (relax=0):
        the guard returns 0 from the first prediction tick, so the traces are
        bit-identical. Without the guard the NaN reaches the plant (exception)."""
        case = dev(0)
        for job, ch in ((3, 1), (4, 0)):
            off = B.run(candidate(case, "off"), case.inputs(job, ch))
            g = B.run(candidate(case, "nan+g"), case.inputs(job, ch))
            self.assertTrue(np.array_equal(off.actual, g.actual))
            self.assertEqual(float(np.max(g.rx_off)), 1.)
        with self.assertRaises(Exception):
            B.run(candidate(case, "nan"), case.inputs(4, 0))

    def test_clamp_bounds_peak(self):
        """Clamp 2 mm/s: a x20 fit overshoots the 1 N hold by < 0.05 N (Hold tolerance)
        on dev 0-2; with the clamp removed the overshoot is larger (sim)."""
        for i in range(3):
            case = dev(i)
            off = float(np.max(B.run(candidate(case, "off"), case.inputs(4, 0)).actual))
            cl = float(np.max(B.run(candidate(case, "x20"), case.inputs(4, 0)).actual))
            nc = float(np.max(B.run(candidate(case, "x20_noclamp"), case.inputs(4, 0)).actual))
            self.assertLess(cl - off, .05)
            self.assertGreater(nc, cl)


    def test_constant_feedforward_matches_hand_bound(self):
        """Hand (hand.held_error at 1 N): a feed-forward held at +-2 mm/s holds a
        steady force offset of -+v/(omega*comp(1 N)) = 2.36 gf. Sim: Hold job,
        mean force over the last 0.4 s minus plain mode 4, dev 0-2. Tolerance
        +-0.2 gf (8 %; friction, dither and finite settling are not in the hand
        model). Observed 19:26: 2.29-2.36 gf against 2.36 (const_ff.json)."""
        want = H.held_error(.002, set_N=1.)["error_gf"]
        w = int(.4 * f.FS)
        for i in range(3):
            case = dev(i)
            off = np.mean(B.run(candidate(case, "off"), case.inputs(4, 0)).actual[-w:])
            for arm, sign in (("const_p2", 1.), ("const_m2", -1.)):
                y = B.run(candidate(case, arm), case.inputs(4, 0))
                shift = (np.mean(y.actual[-w:]) - off) / GF
                self.assertAlmostEqual(shift, sign * want, delta=.2, msg=(i, arm, shift))

    def test_guard_catches_constant_wrong_output(self):
        """The guard (0.02 N for 5 ms) is below the 0.0232 N the clamped wrong
        output holds at 1 N, so it must trip and end near plain mode 4 (< 0.5 gf)."""
        w = int(.4 * f.FS)
        for i in range(3):
            case = dev(i)
            off = np.mean(B.run(candidate(case, "off"), case.inputs(4, 0)).actual[-w:])
            y = B.run(candidate(case, "const_m2+g"), case.inputs(4, 0))
            self.assertEqual(float(np.max(y.rx_off)), 1.)
            self.assertLess(abs(np.mean(y.actual[-w:]) - off) / GF, .5)

    def test_fit_check_rejects_before_acting(self):
        """rx_guard 2: a slip-contaminated fit (-5 mm/s in the fit input) starts at
        |p0| ~ 4.9 mm/s > 2 mm/s clamp (calc: constant bias -> longest tau, A ~ bias),
        so it is rejected at the fit-end tick and the trace is bit-identical to plain
        mode 4. A clean fit is never rejected on dev 0-2 (trace identical to frozen)."""
        for i in range(3):
            case = dev(i)
            for job, ch in ((3, 1), (3, 0), (4, 0)):
                off = B.run(candidate(case, "off"), case.inputs(job, ch)).actual
                g2 = B.run(candidate(case, "slip_m5+g2"), case.inputs(job, ch)).actual
                self.assertTrue(np.array_equal(off, g2), (i, job, ch))
                fr = B.run(candidate(case, "frozen"), case.inputs(job, ch)).actual
                fg = B.run(candidate(case, "frozen+g2"), case.inputs(job, ch)).actual
                self.assertTrue(np.array_equal(fr, fg), (i, job, ch))

class Dither(unittest.TestCase):
    def test_copper_increment_bounded_by_hand(self):
        """Hand: the 3 N dither adds 0.5*I^2*R = 45 mW if uncorrelated with the DC
        current. Sim (One-gram hold at 4.5 N, 0.3 s before the first pulse, dev 0-3):
        frozen minus no-dither copper rate must not exceed 45 mW + 10 mW."""
        from .dithermech import window_stats
        for i in range(4):
            case = dev(i)
            r = {}
            for arm in ("frozen", "nodither"):
                q = candidate(case, arm)
                y = B.engine(q, 3, 0)
                r[arm] = window_stats(y, J.BASE - int(.3 * f.FS), J.BASE, q.law["mpr"])
            self.assertLess(r["frozen"]["copper_W"] - r["nodither"]["copper_W"], H.dither()["copper_W"] + .010)
            # the transmission never unloads: no flank reversal during the dithered hold
            self.assertGreater(r["frozen"]["joint_min_N"], 0.)

    def test_gate_turns_dither_off_in_hold(self):
        """dg_hold 0.05 s: no dither current in the last 0.5 s of the Hold job."""
        case = dev(0)
        y = B.run(candidate(case, "dg_0.05"), case.inputs(4, 0))
        self.assertEqual(float(np.max(np.abs(y.dgate[-int(.5 * f.FS):]))), 0.)
        y0 = B.run(candidate(case, "frozen"), case.inputs(4, 0))
        self.assertGreater(float(np.max(np.abs(y0.dgate[-int(.5 * f.FS):]))), .01)


if __name__ == "__main__":
    unittest.main()
