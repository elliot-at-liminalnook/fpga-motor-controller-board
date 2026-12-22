"""Level 2 of the drive twin against hand calculations, against the maker's code on the bench, and mistakes planted on purpose. SPDX-License-Identifier: MIT
OUR SIMULATION throughout; level "switch" and "chip" execute vendor code. No hardware."""
import copy, json, math, time, unittest
import numpy as np
from independent.commercial.openstack import twin
from independent.commercial.openstack.twin import BOARDS, HERE, arm, chip, example, fit, study, table
TAU = 2 * math.pi; KT = .0273026316; CLEAN = dict(ratio=9., k_nm_rad=1614., d_nm_s_rad=1., backlash_rad=0., fric_fixed_nm=0., fric_load=0.)
CONF = {'servo.pid_position.kp': 40., 'servo.pid_position.kd': .15}


def clamped(ff, T, every=2, set=CLEAN, h=50e-6, **k):
    """Link held still, position and damping gains scaled to zero, joint-side torque ff(t)."""
    j = example(gear='planetary', conf=CONF, set=set, **k); t = np.arange(.001, T, .002); c = np.zeros((len(t), 9)); c[:, 0] = t; c[:, 1] = 10; c[:, 2] = np.nan; c[:, 4] = [ff(x) for x in t]; c[:, 7] = 99.; c[:, 8] = .1
    return j, arm.run(j, arm.link(j=1e6, gravity=0.), c, T, level='joint', every=every, h=h)
def at(r, k, t): return float(r[k][np.searchsorted(r['t'], t)])


class Hand(unittest.TestCase):
    def test_torque_from_current(self):
        """1 A peak gives kt = 27.3 mN.m at the rotor and 9 times that at a friction-free gear."""
        _, r = clamped(lambda t: 9 * KT, .2); self.assertAlmostEqual(at(r, 'iq_a', .19), 1., delta=.02); self.assertAlmostEqual(at(r, 'tau', .19), 9 * KT * at(r, 'iq_a', .19), delta=2e-3)

    def test_reported_gear_torque_is_the_torque_delivered(self):
        """By hand: 0.05 N.m at the rotor of a friction-free 9:1 gear is 0.45 N.m at the joint. Level "joint" once reported it times the 50 us step, 20,000 times too small."""
        for level in ('joint', 'switch'):
            for s in (1, -1):
                j = dict(example(conf=CONF, set=CLEAN, level=level), sign=s); q, qd, tau = np.zeros(1), np.zeros(1), np.zeros(1)
                with twin.open([j]) as t:
                    for i in range(2000):
                        if i % 40 == 0: t.command(0, i * 50e-6, dict(mode='position', pos_rad=math.nan, ff_nm=.05, kp_scale=0., kd_scale=0.))
                        t.advance((i + 1) * 50e-6, q, qd, tau)
                    g = t.truth()[0, twin.TRUTH.index('gear_nm')]; self.assertAlmostEqual(g, tau[0], places=12); self.assertAlmostEqual(g, s * .45, delta=.03, msg=(level, s))

    def test_level_switch_does_not_claim_to_watch_itself(self):
        """It keeps no count, so it must be absent. Zeros would read as "never at the limit"."""
        with twin.open([example('a', level='switch'), example('b', level='joint')]) as t: self.assertEqual(list(t.limits_hit()), ['b'])

    def test_gear_remembers_its_direction(self):
        """Raised slowly to 2 N.m the gear passes (2 - f0)/(1 + f1). Lowered from 3.5 to 1 N.m it passes (1 + f0)/(1 - f1): more, from half the motor torque.
        Ramps, not steps: a step overshoots and the gear keeps the overshoot. On the way down it first creeps, so only the end is compared."""
        f0, f1 = .4057, .0965; _, r = clamped(lambda t: float(np.interp(t, [.05, .25, .3, .45, .5, .8], [0., 2., 2., 3.5, 3.5, 1.])), .9, set=None); a, b = at(r, 'tau', .29), at(r, 'tau', .89); self.assertAlmostEqual(a, (2 - f0) / (1 + f1), delta=.05); self.assertAlmostEqual(b, (1 + f0) / (1 - f1), delta=.08); self.assertGreater(b, a)

    def test_holds_inside_the_friction_band(self):
        """0.3 N.m from the motor is less than the 0.41 N.m of fixed friction: the rotor does not cross the play."""
        _, r = clamped(lambda t: .3, .3, set=None); self.assertEqual(at(r, 'tau', .29), 0.); _, r = clamped(lambda t: .6, .3, set=None); self.assertGreater(at(r, 'tau', .29), .1)

    def test_play_and_spring(self):
        """+-3 N.m on a still link: the rotor moves N x (play + 2 x torque / stiffness)."""
        _, r = clamped(lambda t: 3. if t < .3 else -3., .6, set=dict(CLEAN, backlash_rad=.01)); self.assertAlmostEqual(at(r, 'rotor_rad', .29) - at(r, 'rotor_rad', .59), 9 * (.01 + 2 * 3 / 1614), delta=2e-3)

    def test_speed_ceiling_climbs_from_power_up(self):
        """Found by a hand calculation: the first version was 591 rad/s where the maker's code made 444. The drive allows 0.88 x 12 V / (kt / 1.5) = 580 rad/s,
        0.88 being the duty left by two 1.5 us measuring windows, times (1 - exp(-5 t))^2 after power-up. Speed trails the ceiling by torque / kd."""
        j = example(conf=CONF, set=dict(CLEAN, ratio=1., k_nm_rad=50., d_nm_s_rad=.01)); c = np.array([[.001 + .002 * k, 10, np.nan, 5000., 0., 0., 1., 9., .1] for k in range(700)]); lk = arm.link(j=2e-5, damp=0., gravity=0.); kd = .15 / TAU
        for level, T in (('joint', 1.4), ('switch', .4)):
            r = arm.run(j, lk, c, T, level=level)
            for t in (.2, .39, 1.39):
                if t < T: self.assertAlmostEqual((at(r, 'qd', t) + KT * at(r, 'told_iq_a', t) / kd) / (.88 * at(r, 'bus_v', t) / 2 / (KT / 1.5) * (1 - math.exp(-5 * t))**2), 1., delta=.02, msg=f'{level} {t}')

    def test_winding_heat(self):
        """20 A for 0.4 s: 1.5 R I^2 t / C, joules over 30 J/K. Resistance rise ignored."""
        j, r = clamped(lambda t: 9 * KT * 20, .5); i = r['iq_a'][(r['t'] > .05)]; e = 1.5 * j['motor']['r_ohm'] * float((r['iq_a']**2).sum()) * (r['t'][1] - r['t'][0]); self.assertAlmostEqual((r['winding_c'][-1] - 25) * 30 / e, 1., delta=.05, msg=f'{i.mean()} A')

    def test_dead_time_loss(self):
        """fit.py's law by hand: volts lost = dead time x rate x supply, all of it once the current swings a node within the dead time."""
        for b, x in twin.fitted().items(): self.assertAlmostEqual(x['dead_scale'], 1., delta=.15, msg=b); self.assertAlmostEqual(x['dead_i_scale'], 1., delta=.25, msg=b); self.assertAlmostEqual(x['delay_halves'], BOARDS[b]['halves'], delta=.35, msg=b)

    def test_time_out(self):
        """One command with a 0.1 s time-out: mode 10 until 0.1 s after it, then 11, and no position hold left."""
        j = example(conf=CONF); c = np.array([[t, 10, 0., 0., 0., 1., 1., 9., .1] for t in np.arange(.001, .2, .002)]); r = arm.run(j, arm.link(free_t=.05), c, .4, level='joint', every=1); late = r['t'][np.argmax(r['told_mode'] == 11)] - c[-1, 0]; self.assertAlmostEqual(late, .1, delta=2e-4); self.assertLess(r['q'][-1], -.02)

    def test_mirrored_joint(self):
        """sign = -1 turns the motor round: same speeds and torques, other way."""
        out = []
        for s in (1, -1):
            j = dict(example(conf=CONF, set=CLEAN), sign=s); q, qd, tau = np.zeros(1), np.zeros(1), np.zeros(1)
            with twin.open([j]) as t:
                for i in range(2000):
                    if i % 40 == 0: t.command(0, i * 50e-6, dict(mode='position', pos_rad=math.nan, ff_nm=.05, kp_scale=0., kd_scale=0.))
                    t.advance((i + 1) * 50e-6, q, qd, tau)
                out.append((tau[0], t.truth()[0, 3]))
        self.assertAlmostEqual(out[0][0], .45, delta=.02); self.assertAlmostEqual(out[0][0], -out[1][0], delta=.01); self.assertAlmostEqual(out[0][1], out[1][1], delta=2e-3)


class ExchangeStep(unittest.TestCase):
    def test_damping_times_step_over_inertia_must_stay_below_2(self):
        """Found by the speed test's first set-up: gear damping D acts through the exchange step h on link inertia J, and D h / J = 2.5 blows up. The rule is in README.md."""
        j = example(conf=CONF, set=dict(CLEAN, ratio=1., k_nm_rad=50.)); c = arm.stream(arm.swing(.3, 5.), .2)
        with self.assertRaises(RuntimeError): arm.run(j, arm.link(j=2e-5, damp=0., gravity=0.), c, .2, level='joint')
        arm.run(j, arm.link(j=2e-4, damp=0., gravity=0.), c, .2, level='joint')                       # 0.25


class AgainstVendorCode(unittest.TestCase):
    """Limits are gates G2 and G4 of SPEC.md, set before the first result."""
    def check(self, name, i=0, stream='nominal'):
        o = study.one(name, stream, i); self.assertTrue(o['passed'], study.line(o)); return o
    def test_swing(self): self.check('swing')
    def test_hit(self): self.check('hit')
    def test_guarded_slip_on_a_varied_unit(self): self.assertEqual(self.check('enc_jump_guard', 0, 'development')['event2']['code'], 50)

    def test_ring_and_quiet(self):
        """Known answers from level 0 (SPEC.md, appendix): rings at 162 Hz with damping 0.6, quiet with 0.15."""
        f, x = {}, {}
        for kd in (.6, .15):
            j = example(gear='cable', set=CLEAN, conf={**CONF, 'servo.pid_position.kd': kd}); lk = arm.link(free_t=.07); r = arm.run(j, lk, arm.stream(arm.swing(.3, 1.), 1., gravity=1., inertia=.02), 1., level='joint'); f[kd], x[kd] = study.ripple(r, 'tau')
        self.assertAlmostEqual(f[.6] / 162, 1., delta=.15); self.assertGreater(x[.6], 1.); self.assertLess(x[.15], .05)

    def test_refit_gives_the_file(self):
        a, b = fit.fit('moteus_n1', verbose=False), twin.fitted()['moteus_n1']
        for k in fit.NAMES: self.assertAlmostEqual(a[k], b[k], delta=.02, msg=k)

    def test_command_never_on_a_control_tick(self):
        """Found while fitting: commands landing exactly on a control tick are taken one period later or not by rounding, and the fitted delay came out 1.7 half-periods too long."""
        for b in BOARDS: c, pwm = fit.bench(b, fit.CONFS[0], 2., 1)[2], BOARDS[b]['pwm']; x = c[10:, 0] * pwm % 1; self.assertTrue(((x > .1) & (x < .9)).all(), b)

    def test_frozen_drive_may_stop_one_pole_away(self):
        """Known miss, kept: with the outputs frozen the rotor falls into one of the magnet poles 2 pi / 7 / 9 = 0.0997 rad apart at the joint, and level 2 picked the next one on one unit of four."""
        d = json.loads((HERE / 'validity.json').read_text())['confirmation']['hang']['units']; miss = [abs(u['event1']['travel_rad'] - u['event2']['travel_rad']) for u in d]; self.assertEqual(sum(m > .02 for m in miss), 1); self.assertLess(max(miss), TAU / 7 / 9)


@unittest.skipUnless(chip.ready(), 'level 0 is not built: python3 -B -m independent.commercial.openstack.twin.chip')
class Firmware(unittest.TestCase):
    def test_frames_in_torque_out(self):
        """The compiled image takes the maker's frames, enables, and makes 0.5 N.m at the gear from 0.0556 N.m asked at the rotor."""
        from independent.commercial.openstack.twin import gates
        j = gates.joint(); c = np.array([[t, 10, 0., 0., .5, 0., 0., 9., .1] for t in np.arange(.005, .05, .002)]); r = gates.level0(j, arm.link(j=1e6, gravity=0.), c, .05); self.assertEqual(r['told_mode'][-1], 10); self.assertAlmostEqual(r['tau'][-200:].mean(), .5, delta=.02); self.assertEqual(len(r['reply']), len(c) + 1)

    def test_other_motors_refused(self):
        with self.assertRaises(ValueError): twin.open([dict(example(motor='H', set=CLEAN, v=36.), level='chip')])
        with self.assertRaises(ValueError): twin.open([dict(example(), level='chip')])                 # gear friction


class Refusals(unittest.TestCase):
    def test_unknown_gear_key(self):
        with self.assertRaises(ValueError): twin.open([example(gear='planetary_ripple')])
    def test_fault_it_cannot_do(self):
        with twin.open([example()]) as t:
            with self.assertRaises(KeyError): t.fault(0, 'phase_sensor_dead')
            with self.assertRaises(KeyError): t.fault(0, 'gremlins')
    def test_switching_rate_never_checked(self):
        with self.assertRaises(ValueError): twin.open([example(conf={'servo.pwm_rate_hz': 45e3})])
    def test_zero_gain_at_level_switch(self):
        """Found by gates.py: the adapter sends gains as shares of these settings, and 0/0 silently gave no torque at all."""
        with self.assertRaises(ValueError): twin.open([example(level='switch', conf={'servo.pid_position.kp': 0.})])
    def test_ignored_settings_are_listed(self):
        with twin.open([example('knee', conf={'servo.flux_brake_margin_voltage': 3.})]) as t: self.assertIn('servo.flux_brake_margin_voltage', t.ignored['knee'])


class Honest(unittest.TestCase):
    def test_it_says_when_not_to_trust_it(self):
        """A motion beyond the motor must raise the model's own warning. A slow swing must not."""
        w = {}
        for n in ('sprint', 'swing', 'hot_board'): j, lk, c, s, _ = study.make(n); w[n] = arm.run(j, lk, c, s['T'], level='joint')['limited']
        self.assertGreater(w['sprint']['at_ceiling'], .5); self.assertLess(w['swing']['at_ceiling'], .05); self.assertGreater(w['hot_board']['heat_cutback'], .5)

    def test_every_other_failure_was_flagged(self):
        d = json.loads((HERE / 'validity.json').read_text())['confirmation']; miss = {n for n, s in d.items() for u in s['units'] if not u['passed'] and 'warned' in u and u['warned']['at_ceiling'] < .05 and u['warned']['heat_cutback'] < .02}; self.assertEqual(miss, {'tiny_current'})

    def test_results_belong_to_this_model(self):
        self.assertEqual(json.loads((HERE / 'validity.json').read_text())['model'], study.model()); self.assertIn(table.table(), (HERE / 'README.md').read_text())

    def test_24_joints_faster_than_real_time(self):
        """0.23 processor seconds per simulated second when measured (speed.json); fails above 1."""
        n = 24; q, qd, tau = np.zeros(n), np.zeros(n), np.zeros(n)
        with twin.open([example(f'j{i}', conf=CONF) for i in range(n)]) as t:
            for k in range(n): t.command(k, 0., dict(mode='position', pos_rad=0., ff_nm=.05, timeout_s=1.))
            a = time.process_time()
            for i in range(4000): t.advance((i + 1) * 50e-6, q, qd, tau)
            self.assertLess((time.process_time() - a) / .2, 1.)


if __name__ == '__main__': unittest.main()
