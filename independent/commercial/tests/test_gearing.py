"""Hand calculations and planted faults for studies/gearing."""
import sys, unittest
from math import hypot, inf, pi, sqrt
from pathlib import Path
import numpy as np
D = Path(__file__).resolve().parents[1]/'studies'/'gearing'
sys.path.insert(0, str(D))
import front as f
import landing as l
from catalog import CELLS, CUSTOM, DRIVES, FRAME, IDEAL, MOTORS, PLE, UNITS

M = MOTORS['M8325s']
DRV = {d['name']: d for d in DRIVES}
RS04 = next(u for u in UNITS if u['name'] == 'RobStride 04')
RS03 = next(u for u in UNITS if u['name'] == 'RobStride 03')


class Joint(unittest.TestCase):
    def test_hand_current_8325_at_12(self):
        # (17.28*1.0965+0.4057)/12 = 1.6128 N.m; /0.083 = 19.43 A before saturation, which adds I^2/258^2 = 0.57 %
        r = f.joint('leg', M, FRAME, 12., 9, DRV['ODrive S1'])
        self.assertAlmostEqual(r['hold_A'], 19.43*1.0057, delta=.03)
        self.assertEqual(r['fault'], '')
        # 1.5*0.024*19.54^2 = 13.75 W cold. Rth 1.516*(.646/.84)^(2/3) = 1.273; one phase holds the full peak, 2.0
        k = 13.75*2.0*1.273
        hot = 40+k*(1+.0039*15)/(1-.0039*k)
        self.assertAlmostEqual(r['winding_C'], hot, delta=.5)

    def test_inertia_is_square_of_ratio(self):
        a, b = (f.joint('leg', M, FRAME, n, 9, IDEAL)['inertia'] for n in (8., 12.))
        self.assertAlmostEqual(b/a, 2.25)

    def test_dyno_fit(self):
        self.assertAlmostEqual(f.torque(MOTORS['MAD8318'], 60)/(MOTORS['MAD8318']['kt']*60), 1.0, delta=.02)
        self.assertLess(f.torque(MOTORS['mj5208'], 57)/(MOTORS['mj5208']['kt']*57), .85)

    def test_voltage_against_maker_curve(self):
        # RobStride 04 and 03 printed torque-speed points at 48 V: our voltage at that point should use what is there within 10 %
        for u, pts in ((RS04, ((40, 184), (60, 160), (80, 148), (120, 95))), (RS03, ((20, 187), (30, 178), (50, 145), (60, 120)))):
            for t, rpm in pts:
                w = rpm*2*pi/60
                v = f.volts(u['r']*1.21, u['l'], u['l'], u['kt'], u['pp']*u['n']*w, w, t/u['kt'])
                self.assertTrue(.90 < v/(48*.9/sqrt(3)) < 1.10, (u['name'], t, v/(48*.9/sqrt(3))))

    def test_planted_faults(self):
        S1, X1 = DRV['ODrive S1'], DRV['moteus-x1 fan']
        self.assertEqual(f.joint('leg', M, FRAME, 5., 9, IDEAL)['fault'], 'motor peak torque')
        self.assertEqual(f.joint('leg', MOTORS['D6374'], FRAME, 14., 9, IDEAL)['fault'], 'motor winding heat')
        self.assertEqual(f.joint('leg', M, FRAME, 20., 7, IDEAL)['fault'], 'supply too low for speed')
        self.assertEqual(f.joint('leg', M, FRAME, 12., 12, S1)['fault'], 'supply too high for drive')
        low = dict(f.NOMINAL, stall=f.LOW)
        self.assertEqual(f.joint('leg', M, FRAME, 9., 10, S1, low)['fault'], 'drive peak current')
        self.assertEqual(f.joint('leg', M, FRAME, 12., 9, DRV['moteus-n1'])['fault'], 'drive heat')
        self.assertIn(f.joint('leg', M, FRAME, 9., 12, X1, low)['fault'], ('drive heat',))
        self.assertEqual(f.joint('leg', M, FRAME, 10., 12, X1)['fault'], 'drive power limit')
        self.assertTrue(all(g['rated'] < g['peak'] < g['stop'] for g in PLE))
        self.assertEqual(f.joint('leg', M, dict(FRAME, rated=10, peak=20), 12., 9, S1)['fault'], 'gear strength')

    def test_eight_to_one(self):
        # 71.7 A needed at 8:1. With a cooled motor the ODrive Pro (100 A) passes and a 60 A board cannot.
        c = dict(f.NOMINAL, rth=.6)
        self.assertEqual(f.joint('leg', M, FRAME, 8., 9, DRV['ODrive Pro'], c)['fault'], '')
        self.assertEqual(f.joint('leg', M, FRAME, 8., 9, CUSTOM, c)['fault'], 'drive peak current')
        self.assertEqual(f.joint('leg', M, FRAME, 8., 9, IDEAL)['fault'], 'motor winding heat')

    def test_locked_heat_factor(self):
        # Review found: 1.414 is the current ratio, not the heat ratio. Worst angle: phases at 1, -.5, -.5 of the peak.
        phases = [np.cos(np.linspace(0, 2*pi, 3601)+k*2*pi/3)**2 for k in range(3)]
        self.assertAlmostEqual(max(p.max() for p in phases)/phases[0][:-1].mean(), f.STALL, delta=.01)
        self.assertAlmostEqual(np.max(phases, axis=0).min()/.5, 1.5, delta=.01)       # kindest locked angle
        self.assertAlmostEqual((40/28.5)**2, f.STALL, delta=.05)                      # RobStride 04 turning and locked ratings
        # The factor changes the verdict: 12:1 on a bad day passed at 1.414 and fails at 2.0.
        for stall, want in ((f.LOW, ''), (f.STALL, 'motor winding heat')):
            self.assertEqual(f.joint('leg', M, FRAME, 12., 9, DRV['ODrive S1'], dict(f.STRESS, stall=stall))['fault'], want)

    def test_drive_uses_its_own_voltage_limit(self):
        # ODrive S1 prints 78 % of the battery voltage. 9 cells at 2.9 V less 5 % = 24.795 V: loses (.90-.78)/sqrt(3)*24.795 = 1.718 V
        a, b = (f.joint('leg', M, FRAME, 12., 9, d) for d in (DRV['ODrive S1'], dict(DRV['ODrive S1'], mod=.9)))
        self.assertAlmostEqual(b['spare_V']-a['spare_V'], 1.718, delta=.002)
        self.assertEqual(f.joint('leg', M, FRAME, 14., 9, DRV['ODrive S1'], f.STRESS)['fault'], 'supply too low for speed')
        self.assertEqual(f.joint('leg', M, FRAME, 14., 9, DRV['ODrive Pro'], f.STRESS)['fault'], '')

    def test_drive_rating_is_cut_for_warm_air(self):
        self.assertAlmostEqual(f.stage(DRV['ODrive S1'], 37.8, 40*.866*.71-.01, 0, 0)[1], inf)
        self.assertEqual(f.stage(DRV['ODrive S1'], 37.8, 40*.866*.71-.01, 0, 0)[0], '')
        self.assertEqual(f.stage(DRV['ODrive S1'], 37.8, 40*.71, 0, 0)[0], 'drive heat')    # passed before the review

    def test_units(self):
        self.assertEqual(f.unit('leg', RS04, 12)['fault'], '')
        self.assertEqual(f.unit('leg', RS04, 12, high_inertia=True)['fault'], '')
        # Same 110 C limit as the bare motors: 28.5*sqrt(70/120) = 21.77 N.m, on the smaller plate 35/40 of that = 19.05
        self.assertAlmostEqual(f.unit('leg', RS04, 13)['stall_Nm'], 21.77, delta=.01)
        self.assertAlmostEqual(f.unit('leg', RS04, 13, plate=35/40)['stall_Nm'], 19.05, delta=.01)

    def test_unit_inertia_range(self):
        # The free-shaft test of the RobStride 03 gave 5.95 times the printed inertia. Review found we had left it out.
        self.assertEqual(f.unit('leg', RS04, 12, times=5.95)['fault'], 'supply too low for speed')
        self.assertEqual(f.unit('leg', RS04, 13, times=5.95)['fault'], '')
        self.assertEqual(f.unit('leg', RS04, 13, tmax=145., bad=True, times=3.7)['fault'], 'supply too low for speed')
        self.assertEqual(f.unit('leg', RS04, 13, bad=True)['fault'], 'standing heat')        # 17.18 against 17.28
        self.assertEqual(f.unit('leg', RS03, 12)['fault'], 'standing heat')        # 13 N.m printed locked rating against 17.28


class Front(unittest.TestCase):
    def test_pareto_and_gap(self):
        ax = ('a', 'b')
        rows = [dict(a=1, b=3, fault=''), dict(a=2, b=2, fault=''), dict(a=2, b=3, fault=''), dict(a=.1, b=.1, fault='x')]
        self.assertEqual(len(f.pareto(rows, ax)), 2)
        self.assertAlmostEqual(f.gap(dict(a=1, b=2), rows[:2], ax)[0], 1.5)

    def test_answer_and_that_it_can_fail(self):
        def missing(drives):
            out = []
            for name in ('MAD8318', 'M8325s', 'D6374', 'RI115-PH'):
                for n in [x/2 for x in range(8, 49)]:
                    ok = lambda ds: any(not f.joint('leg', MOTORS[name], FRAME, n, b, d)['fault'] for b in CELLS for d in ds)
                    if ok([IDEAL]) and not ok(drives):
                        out.append((name, n))
            return out
        self.assertEqual(missing(DRIVES), [])
        # Review found no motor could use more than a small bought drive gives, so the check could hardly fail. This one can:
        big, small = MOTORS['U15II'], [d for d in DRIVES if d['name'] != 'VESC 75/300']
        reach = lambda ds, n: any(not f.joint('leg', big, FRAME, n, b, d)['fault'] for b in CELLS for d in ds)
        self.assertEqual([reach(ds, 4.) for ds in ([IDEAL], small, DRIVES)], [True, False, True])
        self.assertTrue(missing([DRV['moteus-n1 fan']]))          # a weak drive must leave holes, or the check is empty


class Landing(unittest.TestCase):
    def test_spike_matches_hand(self):
        # No friction, damping, play or motor push; gear 100 times stiffer than real. Rigid result v*sqrt(k*m).
        h, pad = .05, 2e4
        for jr in (.02, .045, .12):
            r = l.drop(h, pad, jr, 3e6, 0., friction=0., T=.025, dt=2e-6, control=False, pad_damp=0.)
            self.assertAlmostEqual(float(r['first_peak_N'])/l.spike_bounds(h, pad, jr, push=0.)[1], 1., delta=.06)

    def test_soft_gear_hides_rotor(self):
        r = l.drop(.05, 6e4, np.array([.02, .12]), 30., 0., friction=0., T=.01, control=False, pad_damp=0.)['first_peak_N']
        self.assertLess(r[1]/r[0], 1.02)
        self.assertAlmostEqual(r[0]/l.spike_bounds(.05, 6e4, .02, push=0.)[0], 1., delta=.05)

    def test_cost_of_gearing_depends_on_push(self):
        # Review found the constant push hid part of the rise. Hand: motor off, rigid gear, F = m g + sqrt((m g)^2 + v^2 pad m).
        two = 3.125e-4*np.array([64., 144.])
        on, off = (l.drop(.05, 6e4, two, 21762., .00576, T=.025, control=c)['first_peak_N'] for c in (True, False))
        self.assertAlmostEqual(on[1]/on[0], 1.17, delta=.02)
        self.assertAlmostEqual(off[1]/off[0], 1.36, delta=.02)
        hand = [l.spike_bounds(.05, 6e4, j, push=0.)[1] for j in two]
        self.assertAlmostEqual(off[1]/off[0], hand[1]/hand[0], delta=.10)

    def test_strike_momentum(self):
        # rigid gear and stop spring: lever*F = w*sqrt(kc*(JL+jr))
        r = l.strike(4., 6e4, .045, 3e6, 0., dt=2e-6, T=.02)
        self.assertAlmostEqual(float(r['force_N'])/(4*sqrt(6e4*.09*(.18+.045))/.3), 1., delta=.06)

    def test_stroke(self):
        t = np.linspace(0, .068, 20001)
        a = l.stroke(t)[2]
        self.assertAlmostEqual(a.max(), 100, delta=.1)          # 5.7735*0.08009/0.068^2
        self.assertAlmostEqual(np.gradient(l.stroke(t)[0], t)[1:-1].max(), l.stroke(.034)[1], delta=.01)

    def test_push_against_hand(self):
        # A push held for 0.4 s with a steady motor spring: x = T/Kp + T/k, no friction or play. Here 40 ms covers many periods.
        jr, k, fn = .045, 21762., 30.
        kp = (jr+l.JL)*(2*pi*fn)**2
        r = l.servo(fn, jr, k, 0., load=0., rubbed=0., push=3.456, move=False, step=6e-5)['peak_mrad']
        self.assertTrue(.95 < float(r)/(1e3*3.456*(1/kp+1/k)) < 1.35, float(r))      # 0.9 damping: small overshoot

    def test_unstable_loop_is_seen(self):
        jr, k = .02, 21762.
        top = l.best_fn(jr, k, 5e-4)
        self.assertTrue(3 <= top <= 8, top)
        tap = dict(load=0., rubbed=0., push=.01, move=False)       # a tiny tap: a stable loop stays tiny, an unstable one grows to its torque limit
        good, bad = (float(l.servo(x*top, jr, k, 0., **tap)['peak_mrad']) for x in (1, 8))
        self.assertGreater(bad, 20*good)

    def test_first_peak_window(self):
        # Found by the hand check: a 10 ms window cut off the first bounce of a heavy rotor. Quarter period: pi/2*sqrt(m/k)
        b = .136/l.ARM**2
        m = l.FOOT+b*l.BODY/(b+l.BODY)
        self.assertLess(pi/2*sqrt(m/2e4), .025)
        self.assertGreater(pi/2*sqrt(m/6e4), .010)


if __name__ == '__main__':
    unittest.main()
