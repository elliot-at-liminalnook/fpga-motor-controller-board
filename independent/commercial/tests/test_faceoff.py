"""Face-off study: hand calculations, wrapper honesty, and every failure met on the way. SPDX-License-Identifier: MIT
    bin/light python3 -B -m unittest tests.test_faceoff"""
import json
import math
import unittest
from pathlib import Path

from bench import bm
from studies.faceoff import build, joints, measure as ms, run, setups as su, timing as tm

TOP = Path(__file__).resolve().parents[1]
if not (build.OUT / 'fo_new_heavy.so').exists() or any((build.OUT / 'fo_c1.so').stat().st_mtime < (build.HERE / f).stat().st_mtime for f in ('layer.c',)):
    build.build()


def lib(name):
    return str(build.OUT / f'{name}.so')


class Layer(unittest.TestCase):
    """The wrapper must be invisible until asked, and do what its name says when asked."""

    def test_transparent(self):
        for name, raw, opt in (('fo_vesc6', 'libvesc', {'tc_us': 145}), ('fo_n1', 'libmoteus_n1', {}), ('fo_new_heavy', build.OUT / 'new_heavy.so', {}), ('fo_reve_heavy', 'reve_heavy', {})):
            more = bm.merge(su.TICKS, {'options': opt, 'sense': {'noise_codes': 1}})
            a, b = (bm.run(bm.case(str(so), 'H', iq=5, duration=.02, more=more), trace=True) for so in (lib(name), raw))
            self.assertTrue(a.ok and b.ok, (a.err, b.err))
            self.assertEqual(list(a.tr['iq']), list(b.tr['iq']), name)

    def test_zero_error_by_hand(self):
        """A zero error of z amperes on phase a alone turns into (2/3) z cos(theta) of q current; no controller can see it."""
        so, more = su.native('vesc6', 'H', {'tc_us': 145, 'cc_min_current': 0}, noise=.2)
        apc = su.scale('vesc6', 'H')[0]
        got = []
        for z in (4., -4.):
            e = [bm.current(so, 'H', 2., 0., more=bm.merge(more, {'motor': {'theta_e0_rad': th}, 'options': {'fx_zero_a': z, 'fx_zero_t': .02}})) for th in (0., math.pi / 2)]
            got.append(math.hypot(e[0]['error_a'] - 0, e[1]['error_a'] - 0))
        for g in got:
            self.assertAlmostEqual(g, 2 / 3 * 4 * apc, delta=.15 * 2 / 3 * 4 * apc)

    def test_fractional_zero(self):
        """moteus rounds its zero down to a whole code. Shifted to code + one half, all three phases round alike and the errors cancel. (Code + 0.1 failed: one phase still fell a whole code.)"""
        opt, err = {'servo.pid_dq_hz': 1000, 'csa_gain': 20, 'pwm_hz': 30000}, {}
        for f in ((), ('fraction',)):
            so, more = su.native('n1', 'mj5208', opt, noise=1., fixes=f)
            e = [bm.current(so, 'mj5208', .5, 0, more=bm.merge(more, {'motor': {'theta_e0_rad': th}, 'sense': {'offset_a': [.07, -.05, -.01]}}))['error_a'] for th in (0., math.pi / 2)]
            err[f] = math.hypot(*e)
        self.assertGreater(err[()], .02)
        self.assertLess(err['fraction',], .012)

    def test_dead_time_correction_restores_response_at_zero_current(self):
        """Lost pulse width looks like extra resistance near zero current, so the loop slows. The correction must undo most of it."""
        bw = {}
        for f in ((), ('deadtime',)):
            so, more = su.native('vesc6', 'mj5208', {'tc_us': 145, 'f_zv': 60000, 'cc_min_current': 0}, fixes=f)
            bw[f] = ms.dynamics(so, 'mj5208', more, freqs=ms.QUICK)['bw_rest']
        self.assertGreater(bw['deadtime',], 1.5 * bw[()])


class Hand(unittest.TestCase):
    def test_wander_formula(self):
        """White converter noise through an ideal loop: band = code x noise x sqrt(2/3) x sqrt(90 Hz / half the loop rate)."""
        for b, opt, fs in (('vesc6', {'tc_us': 145, 'f_zv': 60000, 'cc_min_current': 0}, 30000), ('n1', {'servo.pid_dq_hz': 1000, 'pwm_hz': 30000}, 30000), ('c1', {'servo.pid_dq_hz': 1000, 'csa_gain': 40}, 30000)):
            so, more = su.native(b, 'mj5208', opt, noise=4.)
            got = [bm.current(so, 'mj5208', 6, 0, window=.4, more=bm.merge(more, {'seed': s}))['band_a'] for s in (1, 2, 3)]
            hand = su.scale(b, 'mj5208', opt)[0] * 4 * math.sqrt(2 / 3) * math.sqrt(90 / (fs / 2))
            self.assertLess(abs(sum(got) / 3 / hand - 1), .3, (b, got, hand))

    def test_scales(self):
        """Amperes per code = reference / 4096 / (shunt x gain)."""
        for b, want in dict(c1=.02014, n1=.08057, vesc6=.08057, edu=.03223, odrive=.04028, sfoc=.02938, reve=.04883).items():
            self.assertAlmostEqual(su.scale(b, 'H')[0], want, delta=2e-5)

    def test_joint_conversion(self):
        nm, fr = joints.convert('planetary', 'M83', .05, 10.)
        self.assertAlmostEqual(nm, .05 * .083 * 9, delta=.002)
        self.assertAlmostEqual(fr, .4057 + .965, delta=1e-3)

    def test_saturation_table(self):
        """The bench joins torque values by straight lines; our first inversion joined the shares and missed by 5 %."""
        self.assertAlmostEqual(run.keep(40), .845)
        self.assertAlmostEqual(run.keep(45), (.5 * 40 * .845 + .5 * 50 * .79) / 45)
        self.assertEqual(run.CURVE[0][0] > 0, True)            # the bench refuses a point at zero current
        r = run.big('n1', 'M83', 1, 0)
        self.assertAlmostEqual(r['torque_frac'], 1, delta=.01)

    def test_newer_revision_e(self):
        """Its pinned regulator: about 1 kHz or more at rest and loaded, and no loss of mean at 200 ns-class dead time."""
        so, more = su.native('reve_new', 'mj5208', {})
        d = ms.dynamics(so, 'mj5208', more, freqs=ms.QUICK)
        self.assertGreater(min(d['bw_load'], d['bw_rest']), 1000)
        self.assertGreater(d['pm_load'], 45)
        self.assertLess(abs(bm.current(so, 'mj5208', .05, 0, more=more)['error_a']), .002)

    def test_ranking(self):
        good = dict(bw_load=1200, pm_load=60, over=.05, bw_rest=900)
        rows = [dict(k=0, band=.001, **{**good, 'pm_load': 20}), dict(k=1, band=.009, **good), dict(k=2, band=.004, **good)]
        self.assertEqual(run.rank(rows), [2, 1, 0])


def slope(motor, w):
    """Ripple slope in the zero vector, amperes per ns: back-EMF / inductance."""
    p = bm.MOTORS[motor]
    return w * p['kt_nm_a'] / 1.5 / (p.get('l_h') or p['lq_h']) * 1e-9


class Timing(unittest.TestCase):
    """An outside review found that the first version put every bought board's reading exactly at the PWM centre, gave all of
    them one invented lag, and then 'fixed' it with the same invented number. Each part of that is a test here."""
    OPT = {'servo.pid_dq_hz': 1500, 'csa_gain': 40, 'pwm_hz': 30000}

    def err(self, b, opt, w=96, amps=.05, motor='M83', **kw):
        so, more = su.native(b, motor, opt, unit=2, **kw)
        r = ms.one(so, motor, amps, w, more)
        self.assertTrue(r['ok'] and r['live'], r)
        return r['err']

    def test_no_board_reads_at_the_centre(self):
        """moteus by hand: 45 + 35.3 (3 clocks) + 94.1 (2 counts of 4 clocks) + 55.9 (latency and sampling) = 230 ns.
        VESC 24 + 17 / 42 MHz = 429. ODrive 12 + 6 / 21 MHz = 298. Lag at the gains we chose: 150 + 261 + 22 = 433, 45 + 637 + 1000 = 1682, 45 + 521 + 312 = 878."""
        for b, g, cap, lag in (('n1', 40, 230, 433), ('vesc6', 20, 429, 1682), ('odrive', 80, 298, 878)):
            self.assertAlmostEqual(tm.CAPTURE[b][1], cap, delta=1)
            self.assertAlmostEqual(tm.lag_ns(b, g), lag, delta=1)
            _, more = su.native(b, 'M83', {'csa_gain': g} if b != 'vesc6' else {})
            self.assertAlmostEqual(more['board']['sample_offset_s'] * 1e9, cap, delta=1)
        self.assertNotAlmostEqual(tm.lag_ns('n1', 20), tm.lag_ns('n1', 40), delta=100)   # lag must depend on gain

    def test_slope_by_hand(self):
        """Error = -slope x how old the reading is. Without shunt inductance it is negative; with 0.35 us of lead it turns positive."""
        for lead in (0, 350):
            hand = -slope('M83', 96) * tm.late_ns('n1', 40, lead_ns=lead)
            self.assertAlmostEqual(self.err('n1', self.OPT, lead_ns=lead), hand, delta=.02)

    def test_a_fixed_delay_can_make_it_worse(self):
        """235 ns is five counts of the moteus trigger timer. Good if the reading is late, harmful if the shunt leads."""
        self.assertLess(abs(self.err('n1', self.OPT, wait_ns=235)), .04)
        self.assertGreater(self.err('n1', self.OPT, wait_ns=235, lead_ns=350), .15)

    def test_delay_found_without_being_told(self):
        """The coast test sees only the encoder. First with a made-up motor whose answer is 300 ns, then on the bench."""
        self.assertAlmostEqual(tm.find(lambda x: 90 + .2 * (300 - x) * (1 + 3e-4 * x), 90, 1.), 300, delta=2)
        so, more = su.native('vesc6', 'M83', {'tc_us': 106.1, 'f_zv': 60000, 'cc_min_current': 0, 'cc_decoupling': 3}, unit=2)
        off = tm.slowing(so, 'M83', more, False, 200)
        move = lambda x: tm.slowing(so, 'M83', bm.merge(more, {'board': {'sample_offset_s': more['board']['sample_offset_s'] + x * 1e-9}}), True, 200)
        self.assertAlmostEqual(tm.find(move, off, 12.), tm.late_ns('vesc6', 20), delta=120)

    def test_dead_time_moves_the_centre_under_load(self):
        """Dead time delays only one edge of each loaded pulse, so the pulse centre moves by half of it: 178 ns x slope = 96 mA on VESC 6."""
        opt = {'tc_us': 106.1, 'f_zv': 60000, 'cc_min_current': 0, 'cc_decoupling': 3}
        so, more = su.native('vesc6', 'M83', opt, unit=2, wait_ns=1190)
        got = [ms.one(so, 'M83', 12, 96, bm.merge(more, {'bridge': {'deadtime_s': d}}))['err'] for d in (357e-9, 20e-9)]
        self.assertAlmostEqual(got[1] - got[0], slope('M83', 96) * (357 - 20) / 2, delta=.02)

    def test_channels_read_one_after_another(self):
        """SimpleFOC on G431 reads lead 1 after the others by 15 clocks, 1.41 us. One lead in three late by d errs like all late by d / 3."""
        hand = slope('mj5208', 96) * (tm.SECOND_NS / 3 - tm.late_ns('sfoc', 64 / 7))
        self.assertAlmostEqual(self.err('sfoc', {'current_bw_hz': 750}, motor='mj5208'), hand, delta=.012)

    def test_whole_period_average_needs_no_delay(self):
        so, more = su.native('reve_new', 'M83', {}, unit=2)
        for s in ({'bandwidth_hz': 250e3}, {'bandwidth_hz': 1.06e6, 'shunt_lead_s': 1e-6}):
            self.assertLess(abs(ms.one(so, 'M83', .05, 96, bm.merge(more, {'sense': s}))['err']), .003)

    def test_uneven_gate_delays_cost_current_at_rest(self):
        """Leads switching -8, +8 and 0 ns off the average leave a step of current between edges. A reading in one zero vector sees the
        step, the average is half of it: 37.8 V / 9.9 uH x 9.24 ns / 2 = 17.6 mA as a vector. Averaging a whole period removes it."""
        for b, opt, want in (('n1', self.OPT, .0176), ('reve_new', {}, 0.)):
            so, more = su.native(b, 'M83', opt)
            p = [100e-9 + x for x in (-8e-9, 8e-9, 0.)]
            even, odd = (ms.one(so, 'M83', .05, 0, bm.merge(more, {'bridge': {'prop_on_s': q, 'prop_off_s': q}})) for q in ([100e-9] * 3, p))
            self.assertAlmostEqual(math.hypot(odd['err'] - even['err'], odd['id'] - even['id']), want, delta=.004)

    def test_moteus_loaded_gap_was_our_encoder(self):
        """moteus turns its angle one update ahead because its encoder answers one read late. Given a fresh angle it is 1 / 20 kHz x 1920 rad/s
        = 0.096 rad off, which costs 12 A x 0.096^2 / 2 = 55 mA. We first reported that as a worse control law."""
        e = {}
        for n in ('Revision E law', 'moteus', 'moteus, angle not late'):
            so, more = su.matched(n, 'M83', unit=2)
            e[n] = abs(ms.one(so, 'M83', 12, 96, more)['err'])
        self.assertLess(abs(e['moteus'] - e['Revision E law']), .015)
        self.assertAlmostEqual(e['moteus, angle not late'] - e['moteus'], .055, delta=.02)

    def test_voltage_cost_of_gain(self):
        """Usable share of the bus, fw/bldc_servo_control.h:171-173: 1 - 4 x settling time x switching rate."""
        ratio = lambda settle, hz: ((1 - settle / (.5 / hz)) - .5) * 2
        self.assertAlmostEqual(ratio(1.5e-6, 20e3), .88)
        self.assertAlmostEqual(ratio(1.5e-6, 30e3), .82)
        self.assertAlmostEqual(ratio(2.5e-6, 30e3), .70)


class Regressions(unittest.TestCase):
    def test_joining_a_turning_motor(self):
        """VESC trips on overcurrent if the first command arrives before it has watched the back-EMF. We gave it 60 ms; so does everyone get."""
        so, more = su.native('vesc6', 'M83', su.grid('vesc6')[1])
        self.assertFalse(bm.current(so, 'M83', 12, 192, more=more)['live'])
        self.assertTrue(ms.one(so, 'M83', 12, 192, more)['live'])

    def test_c1_start_up_throttle(self):
        """Without the start-up heat setting c1 gives far less than 12 A; the study must not report that as a control error."""
        so, more = su.native('c1', 'M83', {'servo.pid_dq_hz': 700})
        self.assertLess(abs(bm.current(so, 'M83', 12, 0, more=more)['error_a']), .1)
        hot = bm.merge(more, {'options': {'servo.fet_junction_hot_start': 1}})
        self.assertGreater(abs(bm.current(so, 'M83', 12, 0, more=hot)['error_a']), 1)

    def test_output_must_be_free_for_a_gear(self):
        """An imposed shaft speed bypasses the gear. By hand the planetary preset gives 7.8 N.m rising and 10.4 falling at 12 A."""
        old, run.picks = run.picks, lambda: {'reve_new': {'M83': {}}}
        try:
            r = joints.held('reve_new')
        finally:
            run.picks = old
        self.assertAlmostEqual(r['tout_up'], (12 * .083 * 9 - .4057) / 1.0965, delta=.5)
        self.assertAlmostEqual(r['tout_down'], (12 * .083 * 9 + .4057) / .9035, delta=.5)


class Report(unittest.TestCase):
    def test_tables_match_results(self):
        """Every generated table in CONTROLLERS.md is what the tracked results give today."""
        doc = TOP.parents[1] / 'docs' / 'independent-commercial' / 'CONTROLLERS.md'
        if not (doc.exists() and (run.RES / 'confirm.json').exists()):
            self.skipTest('no report yet')
        from studies.faceoff import report
        text = doc.read_text()
        for name, table in report.tables().items():
            self.assertIn(table, text, name)


if __name__ == '__main__':
    unittest.main()
