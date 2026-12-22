"""Recomputes every derived number in studies/needs by a second route, and checks the tables are complete.

    independent/commercial/bin/light python3 -B -m unittest independent.commercial.tests.test_needs
"""
import csv
import json
import math
import re
import unittest

from independent.commercial.studies.needs import acceptance as a, copy_patched, needs as n, physics as p

ROWS = {r['id']: r for r in n.acceptance()}
CONTRACT = json.loads(n.pinned('reve/reference/contract.json'))
D = {k: r['derived'] for k, r in ROWS.items()}
D.update({r['id']: r['derived'] for r in a.missing()})

# Every derived value again, written out as arithmetic on literals. No call into physics.py.
HAND = {
    'A01': .0047 / 3 / .14 * 1e3,
    'A02': .39 / 3 / .576 * 1e3,
    'A03': .107 * 40 / 3,
    'A04': .025 * .035 / 3 / .14 * 1e3,
    'A05': .39 / 1.96 / 3 / .576 * 1e3,
    'A06': .1 * .035 / .14 * 1e3,
    'A07': .39 / .576 * 1e3,
    'A09': 1.5 / (31.2 / 360 / 998.749) / 1e3,                       # 31.2 deg of lag at 998.7 Hz is 86.8 us, one and a half periods
    'A10': 31.2 / 360 / 998.749 / 1.5 * 1e6,
    'A11': .2256944 / ((.08 / 1.5 * 12 * 8 + .044 * 30) / 16e-6) * 1e6,
    'A12': 50 * 19.974984,                                           # sqrt(1/0.05**2 - 1)
    'A13': 90 - 60 * .52,
    'A14': 20.,
    'A16': 2.5 * 19.974984,                                          # sqrt(1/0.05**2 - 1)
    'A18': 1.,
    'A19': 1 / 11400 * 1e6,
    'A23': 100 + 28 + 12 * .2 / (30 - 17.28) * 1e3,
    'A24': 10 * 900e-6 / .365 * 1e3,
    'A28': .5 / 2.4256937,                                           # v = sqrt(2*9.80665*0.3)
    'A29': .5 / 2.4256937,
    'A30': 2.4256937 / .2,
    'A31': 2.4256937 / .2,
    'A32': 4.7,
    'N01': math.sqrt(2 * .0125 / 172.8) * 1e3,                       # 34.56 N.m on 0.2 kg.m2, 5 mm at 0.4 m
    'N02': .25 * 470e-6 * (54 ** 2 - 50.4 ** 2) / 250.2 * 1e6,
    'N03': 50.,
}


def crash(mass, wall, speed, retreat, delay, trigger=2., dt=2e-7):
    """Time-stepped version of physics.contact_peak."""
    x = peak = t = 0.
    v, start = speed, None
    while x >= 0 and (v > 0 or t == 0):
        f = wall * x
        peak = max(peak, f)
        if start is None and f >= trigger:
            start = t + delay
        v -= dt * (f + (retreat if start is not None and t >= start else 0)) / mass
        x += dt * v
        t += dt
    return peak


def rings(delay, k, kd, inertia, dt=2e-6, seconds=.25):
    """Joint spring and damper acting late on a bare rotor. True if the motion grows."""
    lag = round(delay / dt)
    th, w, old = 1., 0., [0.] * lag
    early = late = 0.
    steps = round(seconds / dt)
    for i in range(steps):
        torque = -k * th - kd * w
        old.append(torque)
        w += dt * old[i] / inertia
        th += dt * w
        if abs(th) > 1e3:
            return True
        if i < steps // 4:
            early = max(early, abs(th))
        if i > 3 * steps // 4:
            late = max(late, abs(th))
    return late > .5 * early


class Numbers(unittest.TestCase):
    def test_every_derived_number_by_hand(self):
        special = {'A15', 'A17'}                                     # checked by simulation below
        self.assertEqual(set(HAND) | special, {k for k, v in D.items() if v is not None})
        for k, v in HAND.items():
            with self.subTest(k):
                self.assertAlmostEqual(D[k] / v, 1, delta=2e-3)

    def test_values_under_the_other_choice(self):
        hand = dict(A01=.14 * .16279 / 3 / .14 * 1e3, A32=.14 * .16279 * 1e3,          # 14 % loss is .14/.86 = 16.3 % extra motor torque
                    A02=20., A05=8.64 * .004 / 1.96 / 3 / .576 * 1e3, A07=60., A09=24 * 8 * 20 / 6.283185 * 10 / 1e3, A10=45 / 360 / 497.494 / 1.5 * 1e6,
                    A12=50 * 9.949874, A16=2.5 * 9.949874, A18=.25)
        self.assertEqual(set(hand) | {'A15', 'A17'}, {k for k, r in ROWS.items() if r['other']})
        for k, v in hand.items():
            self.assertAlmostEqual(ROWS[k]['other'] / v, 1, delta=1e-3)

    def test_one_miss_and_one_margin_everywhere(self):
        """Review: the current loop was allowed to miss 10 % and keep 45 deg while A16 and A13 asked for 5 % and 58.8 deg."""
        self.assertAlmostEqual(50 / math.hypot(50, D['A12']), 2.5 / math.hypot(2.5, D['A16']), places=9)
        lag = 360 * D['A12'] * 1.5 * D['A10'] / 1e6
        self.assertAlmostEqual(90 - lag, D['A13'], places=6)
        self.assertAlmostEqual(D['A09'] * D['A10'], 1e3, places=6)     # one period to compute, both ways round

    def test_stated_numbers_match_the_pinned_contract(self):
        scale = {'mA': 1e3, '%': 100, '% of reading': 100, 'mA RMS': 1e3, 'kHz': 1e-3, 'mN.m': 1e3}
        for k, r in ROWS.items():
            path, key = r['where'].split(' ')
            self.assertEqual(path, a.CON)
            v = CONTRACT
            for part in re.findall(r'[^.\[\]]+', key):
                v = v[int(part)] if part.isdigit() else v[part]
            want = 1e3 / v if k == 'A18' else v / 1e3 if k == 'A17' else v * scale.get(r['unit'], 1)
            with self.subTest(k):
                self.assertAlmostEqual(r['stated'], want)

    def test_reaction_time_against_a_stepped_collision(self):
        for j, mass, retreat in (('arm', .3125, 24.), ('H', 1.25, 86.4)):
            for wall in (2500., 25000.):
                for delay in (0., .001, .004):
                    with self.subTest((j, wall, delay)):
                        self.assertAlmostEqual(p.contact_peak(mass, wall, .12, retreat, delay) / crash(mass, wall, .12, retreat, delay), 1, delta=5e-3)
        lag = 1 / (2 * math.pi * 998.749)
        self.assertAlmostEqual(crash(1.25, 25000., .12, 86.4, D['A17'] / 1e3 + lag), 10, delta=.05)
        self.assertGreater(crash(1.25, 25000., .12, 86.4, D['A17'] / 1e3 + lag + .0005), 10.5)

    def test_stiffness_rate_against_a_late_spring(self):
        inertia, k = .005, 5000 * .16
        kd = 2 * .7 * math.sqrt(k * inertia)
        delay = 1.5 / (D['A15'] * 1e3) + 1 / (2 * math.pi * 998.749)
        self.assertFalse(rings(delay, k, kd, inertia))
        self.assertTrue(rings(2.1 * delay, k, kd, inertia))

    def test_ripple_against_one_hand_case(self):
        """One carrier, phase A at its voltage peak, stepped in plain Python."""
        bus, l, f, v, m = 42., 16e-6, 15e3, 6.4, 3000
        d = [.5 + v / bus * math.cos(q * 2 * math.pi / 3) for q in range(3)]
        i, trace = 0., []
        for s in range(m):
            tri = abs(2 * (s + .5) / m - 1)
            leg = [bus * (tri < x) for x in d]
            i += (leg[0] - sum(leg) / 3 - v) / l / f / m
            trace.append(i)
        mean = sum(trace) / m
        one = math.sqrt(sum((x - mean) ** 2 for x in trace) / m)
        self.assertAlmostEqual(p.ripple(bus, l, f, v, n=1) / one, 1, delta=5e-3)         # n=1 puts phase A at its negative peak, same ripple
        self.assertAlmostEqual(p.ripple(bus, l, 2 * f, v) / p.ripple(bus, l, f, v), .5, delta=1e-6)

    def test_balance_screen(self):
        self.assertTrue(p.balances(.08))
        self.assertFalse(p.balances(.1))
        self.assertFalse(p.balances(0., gains=(0, 0, 0, 0)))         # it must fall when nothing pushes back

    def test_statistics(self):
        self.assertAlmostEqual(p.binomial_lower(30, 30), .05 ** (1 / 30), places=9)
        low = p.binomial_lower(29, 30)
        self.assertAlmostEqual(low ** 30 + 30 * low ** 29 * (1 - low), .05, places=9)
        self.assertEqual((p.passes_needed(128, .9), p.passes_needed(24, .75)), (122, 22))
        self.assertAlmostEqual(p.misses_not_excluded(1e6) * 1e6, 3, delta=.01)            # rule of three
        self.assertEqual(p.epochs_for(.01), 299)

    def test_whole_travel_by_stepping(self):
        for speed, load in ((0., 0.), (12., 0.), (0., 17.28), (4., 5.)):
            off, brake_on, dt, w, x, t = .008, .028, 1e-6, speed, 0., 0.
            while t < brake_on or w > 0:
                w += dt * (load + (34.56 if t < off else 0 if t < brake_on else -30.)) / .2
                x += .4 * w * dt
                t += dt
            with self.subTest((speed, load)):
                self.assertAlmostEqual(p.stuck_travel(off, brake_on, speed=speed, load=load) / x, 1, delta=2e-3)
        self.assertAlmostEqual(p.stuck_travel(0., .028, speed=12.), .4 * (12 * .028 + 144 / 300), places=9)
        self.assertAlmostEqual(p.stuck_travel(0., .028, load=17.28), .4 * p.power_off_drop(), places=9)

    def test_stop_limit_depends_on_load_and_start_speed(self):
        """Review: 12 ms was stated for any fault. It holds only from rest and unloaded."""
        for v, load, ms in ((0, 0, 12.03), (0, 17.28, 9.82), (1, 0, 7.56), (4, 0, 2.94)):
            t, x, w = 0., 0., v                                       # stepped, not the square root in physics.py
            while x < .0125:
                w += 1e-6 * (34.56 + load) / .2
                x += 1e-6 * w
                t += 1e-6
            self.assertAlmostEqual(1e3 * t, ms, delta=.01)
            self.assertAlmostEqual(1e3 * p.cutoff_time(speed=v, load=load), ms, delta=.01)

    def test_extra_travel_over_a_healthy_joint_does_not_depend_on_speed_until_the_brake(self):
        a, t = 172.8, p.cutoff_time()
        for v in (0., 4., 12.):
            self.assertAlmostEqual(.4 * ((v * t + a * t * t / 2) - v * t), .005, places=9)
        self.assertAlmostEqual(p.extra_travel(t, .028, speed=12.) - p.extra_travel(t, .028), .4 * 12 * a * t / 150, places=9)     # braking makes up the rest

    def test_a_hung_processor_is_not_full_torque(self):
        """Review: the report said 'unlimited'. A standing voltage pulls the rotor to one place. Second route: rotor frame, fourth-order steps."""
        def rotor_frame(pairs, amps, speed, load, seconds, dt=2e-5):
            flux, n = .08 / 1.5 / pairs, pairs * 8
            size, lead = math.hypot(.044 * amps + n * speed * flux, n * speed * 16e-6 * amps), math.atan2(n * speed * 16e-6 * amps, .044 * amps + n * speed * flux)
            def f(y):
                d, q, th, w = y
                turn = lead - n * th                                  # voltage direction as the rotor sees it
                return ((-size * math.sin(turn) - .044 * d + n * w * 16e-6 * q) / 16e-6, (size * math.cos(turn) - .044 * q - n * w * (16e-6 * d + flux)) / 16e-6,
                        w, (.576 * q + load) / .2)
            y, far = (0., amps, 0., speed), 0.
            for _ in range(round(seconds / dt)):
                k1 = f(y); k2 = f([u + dt / 2 * k for u, k in zip(y, k1)]); k3 = f([u + dt / 2 * k for u, k in zip(y, k2)]); k4 = f([u + dt * k for u, k in zip(y, k3)])
                y = [u + dt / 6 * (b + 2 * c + 2 * d + e) for u, b, c, d, e in zip(y, k1, k2, k3, k4)]
                far = max(far, abs(y[2]))
            return 400 * far
        for pairs, amps, speed, load in ((7, 60., 0., 0.), (20, 60., 0., 0.), (7, 60., 12., 0.), (20, 60., 12., 0.), (7, 60., 0., 17.28), (20, 30., 0., -15.552)):
            with self.subTest((pairs, amps, speed, load)):
                self.assertAlmostEqual(p.frozen(pairs, amps, speed, load, seconds=.5)['farthest_mm'] / rotor_frame(pairs, amps, speed, load, .5), 1, delta=.01)
        for pairs in (7, 20):
            z = p.frozen(pairs)
            self.assertTrue(z['settled'])
            self.assertTrue(.5 * p.frozen_bound(pairs) < z['farthest_mm'] < p.frozen_bound(pairs))
        self.assertFalse(p.frozen(20, load=17.28)['settled'])         # not safe with a load: it slips and keeps going

    def test_planted_mistakes_are_caught(self):
        self.assertGreater(abs(.39 / 3 / .64 * 1e3 / HAND['A02'] - 1), .05)               # gear loss forgotten
        self.assertGreater(abs(2 * HAND['N02'] / HAND['N02'] - 1), .5)
        self.assertGreater(abs(crash(.3125, 25000., .12, 86.4, .001) / p.contact_peak(1.25, 25000., .12, 86.4, .001) - 1), .1)


class Verdicts(unittest.TestCase):
    def test_rule(self):
        self.assertEqual([a.verdict(x) for x in (None, 1.49, 1.51, .67, .66)],
                         ['unprovable', 'physically derived', 'tighter than needed', 'physically derived', 'looser than needed'])
        self.assertEqual(a.tightness('max', 2, 10), 5)               # 2 allowed, 10 would do
        self.assertEqual(a.tightness('min', 1000, 500), 2)           # 1000 asked, 500 would do

    def test_meets(self):
        self.assertEqual([a.meets('max', 10, x) for x in (9, 11, (5, 50), None)], ['yes', 'no', 'unknown', 'unknown'])
        self.assertEqual([a.meets('max', x, (5, 50)) for x in (5, 60)], ['no', 'yes'])
        self.assertEqual(a.meets('min', 10, 9.8), 'no')               # no rounding allowance: an unstated 3 % one hid a miss
        self.assertEqual([a.meets('max', 12, ('after', t)) for t in (8, 15)], ['unknown', 'no'])
        self.assertEqual([a.meets('max', t, ('range', 1, 3)) for t in (.5, 2, 4)], ['no', 'unknown', 'yes'])

    def test_contract_numbers_are_all_covered(self):
        """Fails if the pinned contract holds an acceptance group nobody has judged."""
        used = ' '.join(r['where'] for r in ROWS.values())
        for group in ('current', 'local', 'coordination', 'history', 'compute'):
            self.assertIn(group, used)
        for key in CONTRACT['local']:
            self.assertIn(key, used)
        for task in ('grip', 'joint', 'heavy', 'brushed'):
            self.assertIn(f'tasks.{task}', used)


class Review(unittest.TestCase):
    """One small case for each mistake an independent reviewer found."""
    CELL = {(x['id'], x['system']): x for x in n.delivered(n.acceptance())}

    def test_burst_is_judged_at_the_gear_the_study_uses(self):
        rows = list(csv.DictReader(n.pinned('reve/evidence/reduction-detail.csv').splitlines()))
        at = lambda gear: next(x for x in rows if (x['cells'], x['air_C'], x['test'], x['hz']) == ('9', '40', 'nominal', '15000') and float(x['ratio']) == gear)
        self.assertEqual((at(8.)['state'], float(at(8.)['cut_ms']) / 1e3), ('reduced', a.DELIVERED['A28']['stock'][0]))
        self.assertEqual(at(8.5)['full'], '1')
        self.assertEqual({self.CELL[i, 'settings']['meets_derived'] for i in ('A28', 'A29')}, {'no'})

    def test_a_message_size_is_not_task_physics(self):
        self.assertIsNone(ROWS['A20']['derived'])
        self.assertNotIn('A20', n.DERIVED)

    def test_margin_and_bandwidth_come_from_one_controller(self):
        """A13 is a nominal margin that must leave 30 deg at 52 % inductance. Compare nominal with nominal, then check the 52 % case itself."""
        rows = {(x['method'], x['kind']): x for x in csv.DictReader(n.pinned('reve/evidence/returns-checks.csv').splitlines())}
        low = lambda m, k: min(float(rows[m, k][c]) for c in ('issue_margin', 'stage_margin'))
        for m in ('pi', 'quarter_slow'):
            self.assertAlmostEqual(float(rows[m, 'corner']['band']), a.DELIVERED['A12']['reve'][0], delta=1)
            self.assertAlmostEqual(100 * float(rows[m, 'corner']['overshoot']), a.DELIVERED['A14']['reve'][0], delta=.1)
        self.assertAlmostEqual(low('quarter_slow', 'nominal'), a.DELIVERED['A13']['reve'][0], delta=.01)
        self.assertGreater(low('quarter_slow', 'nominal'), D['A13'])
        self.assertGreater(low('quarter_slow', 'outside'), 30)       # 45.9 deg: the purpose of A13 is met
        self.assertLess(low('quarter_slow', 'corner'), D['A13'])      # 57.0 deg, but this case already includes inductance down to 72 %

    def test_grasp_closed_by_the_host_sets_the_rate(self):
        rows = [x for x in json.loads((n.BASE / 'studies/fleet/results/need.json').read_text())['host_closed_grasp'] if 'skew_us' not in x]
        ok = {f: not any(x.get('unstable') for x in rows if x['rate'] == f) for f in {x['rate'] for x in rows}}
        self.assertEqual(min(f for f in ok if ok[f]) / 1e3, D['A18'])
        self.assertTrue(all(x.get('unstable') for x in rows if x['rate'] == 250))

    def test_stop_times_leave_out_noticing(self):
        q = n.stops()
        for s in ('supervisor', 'certified'):
            self.assertEqual(a.DELIVERED['N01'][s][0][0], 'after')
            self.assertEqual(self.CELL['N01', s]['meets_derived'], 'unknown')
        self.assertAlmostEqual(q['card_only_below_rad_s'], 12 * 5.4 / (.08 * 12 * 8 * 2 / 3 * math.sqrt(3)), delta=.01)
        self.assertLess(q['card_only_below_rad_s'], D['A30'])
        self.assertAlmostEqual(q['card_only_if_fault_starts_below_rad_s'], 7.307 - 172.8 * .012028, delta=.01)
        self.assertGreater(q['four_arm_card_ms'], q['limit_arm_ms'])
        self.assertAlmostEqual(q['limit_arm_ms'], math.sqrt(2 * .0125 / (30 * .32 / .05)) * 1e3, places=6)

    def test_n1_at_its_makers_noise(self):
        """Failure seen: every stored moteus cell used 0.6 or 4.5 codes, and the maker shows about 2 to 3 for the n1."""
        x = json.loads((n.BASE / 'evidence/moteus/current_n1_measured.json').read_text())
        noise = json.loads((n.BASE / 'external/drives/noise.json').read_text())['boards']['n1']
        for name in ('quiet', 'at_zero'):
            z = noise[name]['equal_phase_codes']
            cell = x[f'n1 noise {z:.2f} codes, 0.5 A']                    # hand: white noise through sqrt(2/3) and the 10-100 Hz share of 10 kHz
            hand = z * 80.566 * math.sqrt(2 / 3) * math.sqrt(90 / 1e4)
            self.assertAlmostEqual(hand, noise[name]['band_ma_if_white'], delta=.02 * hand)
            self.assertAlmostEqual(cell['band_rms_ma'] / hand, 1, delta=.1)
        err, band = ([v[k] for v in x.values()] for k in ('worst_ma', 'band_rms_ma'))
        text = (n.REPO / 'docs/independent-commercial/topics/NEEDS.md').read_text()
        self.assertIn(f'was {min(err):.0f}–{max(err):.0f} mA and wander {min(band):.0f}–{max(band):.0f} mA', text)
        self.assertTrue(max(err) < ROWS['A02']['derived'] and max(band) < ROWS['A05']['derived'] and min(err) > ROWS['A02']['stated'])

    def test_the_priced_certified_drive_and_the_reset_wire(self):
        """Failure seen: 4.8 ms was the NET version, the price was the XCR's, and the reset wire was missing from the table."""
        q = {x['stop'].split(',')[0]: x for x in n.stops()['stops'][:3]}
        a_ = 172.8
        for name, t in (('Reset wire on a moteus board', 44e-6), ('Certified drive', 6.3e-3)):
            v = a_ * t
            self.assertAlmostEqual(q[name]['torque_ends_ms'], 1e3 * t, places=9)
            self.assertAlmostEqual(q[name]['travel_if_noticed_at_once_mm'], 400 * (v * t / 2 + v * .02 + v * v / 300), delta=1e-6)
        fails = n.stops()['supply_cut_fails_when_lowering_above_rad_s']
        self.assertLess(max(fails.values()), n.stops()['card_only_below_rad_s'])               # lowering is worse than the motor's own voltage
        text = (n.REPO / 'docs/independent-commercial/topics/NEEDS.md').read_text()
        self.assertIn('above %.1f rad/s on x1 and r4.11 and %.1f on' % (max(fails.values()), min(fails.values())), text)
        self.assertIn('No maximum can be guaranteed', text)

    def test_a_low_tendon_figure_does_not_make_the_verdict(self):
        """The projection counts two pulleys. With the loss measured on a real finger both limits are easier still."""
        for k in ('A01', 'A32'):
            self.assertGreater(ROWS[k]['other'], 4 * ROWS[k]['derived'])
            self.assertEqual(ROWS[k]['other_verdict'], ROWS[k]['verdict'])
        self.assertLess(a.DELIVERED['A01']['stock'][0], ROWS['A01']['derived'])

    def test_finger_noise_is_undecided_for_both(self):
        """moteus was run at 4.5 codes of converter noise and Revision E at 0.6. At 0.6 moteus passes. With part spread at 60 C Revision E fails."""
        self.assertEqual({self.CELL['A04', s]['meets_derived'] for s in ('stock', 'settings', 'reve')}, {'unknown'})

    def test_side_by_side_counts_use_only_shared_rows(self):
        x = n.shared(self.CELL.values())
        for i in x['rows']:
            for s in ('stock', 'settings', 'reve'):
                self.assertNotEqual(self.CELL[i, s]['meets_derived'], 'unknown')
        self.assertFalse({'A28', 'A29', 'A30', 'A31'} & set(x['rows']))      # all four rest on one assumed jump

    def test_a_shorter_delay_does_the_job_of_a_faster_loop(self):
        """moteus x1 misses A09 at 15 kHz, yet its whole delay is inside the budget A09 stands for."""
        whole = a.DELIVERED['A10']['stock'][0] + .5e3 / 15
        self.assertLess(whole, 1.5 * D['A10'])
        self.assertEqual(self.CELL['A09', 'stock']['meets_derived'], 'no')

    def test_a_held_load_falls_further_than_the_brake_delay_alone(self):
        self.assertAlmostEqual(math.degrees(.5 * 86.4 * .028 ** 2), 1.94, delta=.01)       # the first version stopped here
        self.assertAlmostEqual(math.degrees(p.power_off_drop()), 4.58, delta=.01)


class Tables(unittest.TestCase):
    def test_files_match_the_code(self):
        t, d, f, o, r = n.build()
        for name, rows in (('acceptance.csv', t), ('delivered.csv', d), ('owner.csv', o)):
            saved = list(csv.DictReader((n.HERE / name).read_text().splitlines()))
            self.assertEqual(len(saved), len(rows))
            for s, x in zip(saved, rows):
                for k, v in x.items():
                    if isinstance(v, (int, float)) and not math.isinf(v):
                        self.assertAlmostEqual(float(s[k]), v, delta=abs(v) * 1e-3 + 1e-12)
                    elif isinstance(v, str):
                        self.assertEqual(s[k], v)
        self.assertEqual(json.loads((n.HERE / 'results.json').read_text()), json.loads(json.dumps(r)))

    def test_every_challenge_and_stable_requirement_has_a_row(self):
        self.assertEqual([r['id'] for r in n.tsv('functions.tsv')], [f'E{i:02}' for i in range(1, 30)])
        ids = re.findall(r'^\| ((?:SAF|ELE|SEN|CTL|COM|REC|EXT|FAB|REP|FUT)\d) \|', n.pinned('REQUIREMENTS.md'), re.M)
        self.assertEqual({r['requirement'] for r in n.owner(n.tsv('functions.tsv'))}, set(ids))
        self.assertEqual(len(set(ids)), 21)

    def test_cells_are_labelled_and_sources_exist(self):
        labels = {'executed', 'documented', 'simulated', 'calculated'}
        src = {r['key']: r['path'] for r in n.tsv('sources.tsv')}
        for path in src.values():
            self.assertTrue(n.exists(path), path)
        for r in n.tsv('functions.tsv'):
            for s in a.SYSTEMS:
                w = r[s].split()
                with self.subTest((r['id'], s)):
                    if w[0] in ('unknown', 'outside'):
                        self.assertEqual(len(w), 1)
                    else:
                        self.assertIn(w[0], ('yes', 'partly', 'no'))
                        self.assertIn(w[1], labels)
                        self.assertIn(w[2], src)
        for i, cells in a.DELIVERED.items():
            for s, (v, label, path) in cells.items():
                self.assertIn(label, labels)
                self.assertTrue(n.exists(path), (i, s, path))
                self.assertFalse(s == 'reve' and label == 'executed', 'no Revision E board exists')

    def test_delivered_numbers_match_their_evidence(self):
        load = lambda q: json.loads((n.BASE / q).read_text())
        cur, bw = load('evidence/moteus/current.json'), load('evidence/moteus/bandwidth.json')
        worst = lambda board, key: max(v[key] for k, v in cur.items() if k.startswith(board) and '5.0 A' not in k)
        got = lambda i, s='stock': a.DELIVERED[i][s][0]
        self.assertAlmostEqual(got('A01'), worst('c1', 'worst_ma'), delta=.01)
        self.assertAlmostEqual(got('A02'), worst('x1', 'worst_ma'), delta=.05)
        self.assertAlmostEqual(got('A04')[2], worst('c1', 'band_rms_ma'), delta=.02)
        self.assertAlmostEqual(got('A04')[1], worst('c1 noise 0.6', 'band_rms_ma'), delta=.01)
        hot = [1e3 * x['worst_band_a'] for x in load('bench/baseline.json')['devices'] if x['motor'] == 'P']
        self.assertAlmostEqual(got('A04', 'reve')[1], min(hot), delta=.001)
        self.assertAlmostEqual(got('A04', 'reve')[2], max(hot), delta=.001)
        self.assertAlmostEqual(got('A05'), worst('x1', 'band_rms_ma'), delta=.05)
        self.assertAlmostEqual(got('A12'), bw['c1 200 Hz']['bw_3db_hz'], delta=1)
        self.assertAlmostEqual(got('A12', 'settings'), bw['x1 500 Hz']['bw_3db_hz'], delta=1)
        base = {(s['motor'], s['condition']): s for s in load('bench/baseline.json')['screens']}
        for i, m, key in (('A01', 'P', 'worst_error_a'), ('A02', 'H', 'worst_error_a'), ('A05', 'H', 'worst_band_a')):
            self.assertAlmostEqual(got(i, 'reve') / 1e3, base[m, '400 ns dead time'][key], delta=1e-5)
        self.assertAlmostEqual(got('N01', 'supervisor')[1] / 1e3, load('architecture/supervisor.json')['joint_stop']['time_s'], delta=1e-6)
        self.assertAlmostEqual(got('N01', 'certified')[1] / 1e3, load('architecture/supervisor.json')['facts']['sto_s']['value'], delta=1e-6)
        rows = [json.loads(x) for x in (n.HERE / 'patched.jsonl').read_text().splitlines()[1:]]
        gaps = [abs(r['a_minus_b_us'][k]) for r in rows if r['kind'] == 'sync' for k in ('min', 'max')]
        self.assertAlmostEqual(got('A19', 'patched'), max(gaps), delta=.05)
        self.assertEqual({r['samples'] for r in rows if r['kind'] == 'recorder'}, {200})           # 2 kHz, so 100 ms
        lease = [r['half_torque_at_ms'] for r in rows if r.get('case') == 'lease' and 'supervisor' not in r['features'] and r['image'] == 'reflex']
        self.assertEqual({round(x, 2) for x in lease}, {got('N03', 'patched')})
        for i, board in (('A06', 'c1'), ('A07', 'x1')):
            steps = load(f'evidence/moteus/increments_{board}.json')
            five, fifty = ([all(v['passed']) for k, v in steps.items() if k.endswith(f'step {s} mA')] for s in (5, 50))
            self.assertTrue(all(fifty))
            self.assertFalse(all(five))


    def test_the_patched_copy_is_the_current_firmware_result(self):
        """Failure seen: the copy was hours old and still said the reflex never tripped and the full build stopped at startup."""
        self.assertEqual((n.HERE / 'patched.jsonl').read_text(), copy_patched.fresh())
        rows = [json.loads(x) for x in copy_patched.fresh().splitlines()[1:]]
        self.assertFalse([r for r in rows if r['kind'] == 'error'])
        force = [r for r in rows if r['kind'] == 'reflex' and r['case'] == 'force']
        self.assertIn('all', {r['image'] for r in force})
        self.assertEqual({(r['trips'], r['n']) for r in force}, {(60, 60)})
        cell = {r['id']: r for r in n.tsv('functions.tsv')}
        for i in ('E20', 'E24', 'E25'):
            self.assertEqual(cell[i]['patched'], 'partly executed PATC')
        lo, hi = min(r['duty_effect_us']['min'] for r in force), max(r['duty_effect_us']['max'] for r in force)
        late = {(r['board'][-2:], r['pwm_arg']): r['late'] for r in rows if r['kind'] == 'queries' and r['image'] == 'all' and not r['lease_and_clock']}
        self.assertEqual((late['n1', 0], late['x1', 0], late['c1', 30000]), (0, 0, 34))
        text = (n.REPO / 'docs/independent-commercial/topics/NEEDS.md').read_text()
        self.assertIn(f'cut the drive voltage {lo:.0f}–{hi:.0f} µs after', text)
        self.assertIn('late 34 times in 500', text)
        self.assertNotIn('did not react', text)


class Proposal(unittest.TestCase):
    def test_values_follow_from_the_derivations(self):
        """Each rounded value is within 12 % of its calculation. Safety ones round to within 5 %."""
        exact = n.proposal_values()
        for r in n.tsv('proposed.tsv'):
            if r['from'] != 'none':
                with self.subTest(r['id']):
                    self.assertAlmostEqual(float(r['value']) / exact[r['from']], 1, delta=.05 if r['id'] <= 'R06' else .12)

    def test_it_is_marked_and_neutral(self):
        text = (n.REPO / 'docs/independent-commercial/topics/NEEDS.md').read_text()
        self.assertIn('PROPOSAL. The owner has not accepted it', text)
        for r in n.tsv('proposed.tsv'):
            self.assertNotRegex(' '.join(r.values()).lower(), r'moteus|fpga|everest|odrive|vesc|stm32|board')
            self.assertTrue(r['who provides it'] and r['how to check'])

    def test_report_tables_are_generated(self):
        text = (n.REPO / 'docs/independent-commercial/topics/NEEDS.md').read_text()
        for line in n.tables():
            if not re.match(r'\| (E\d\d|\| Challenge)', line) and not line.startswith('|---|---|---|---|---|---|---|---|'):
                self.assertIn(line, text)                            # the challenge table stays in functions.tsv
        x = json.loads((n.HERE / 'results.json').read_text())['shared']
        for name, k in (('moteus as calibrated', 'stock'), ('moteus with settings changed', 'settings'), ('Revision E proposal', 'reve')):
            self.assertIn(f"| {name} | {x[k]['meets']} of {len(x['rows'])} | {', '.join(x[k]['misses'])} |", text)

    def test_headline_counts(self):
        text = (n.REPO / 'docs/independent-commercial/topics/NEEDS.md').read_text()
        r = json.loads((n.HERE / 'results.json').read_text())
        v, flips = r['verdicts'], r['sensitivity']['verdict_flips_with_other_choice']
        self.assertEqual((v['tighter than needed'], v['physically derived'], v['looser than needed'], v['unprovable'], len(flips)), (14, 10, 1, 10, 9))
        self.assertEqual(sum(x['verdict'] == 'tighter than needed' and k not in flips for k, x in ROWS.items()), 10)
        self.assertIn('14 are tighter than the task needs, 10 follow from it, 1 is too loose and 10 cannot be derived.** Only 10 of the 14', text)
        self.assertEqual([r['functions'][s]['no'] for s in ('stock', 'settings', 'supervisor', 'reve')], [9, 4, 2, 2])

    def test_every_stable_requirement_is_kept_or_explained(self):
        kept = set(re.findall(r'\b[A-Z]{3}\d\b', ' '.join(r['replaces'] for r in n.tsv('proposed.tsv'))))
        text = (n.REPO / 'docs/independent-commercial/topics/NEEDS.md').read_text()
        for r in n.owner(n.tsv('functions.tsv')):
            self.assertTrue(r['requirement'] in kept or r['requirement'] in text, r['requirement'])


if __name__ == '__main__':
    unittest.main()
