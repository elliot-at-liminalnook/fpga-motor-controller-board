"""Checks behind docs/independent-commercial/topics/RECOVER.md. SPDX-License-Identifier: MIT"""
import json, math, unittest
import numpy as np
from independent.commercial.studies.recover import report, robot as P, runs as R
from independent.commercial.studies.robotpack import pack as OLD
NEW = R.NEW['rules']


def one(rules, joints=R.STIFF, job='deep crouch', until=1.2, events=(), unit=None, **k):
    b, pl, T = R.plan(job); r = P.Run(pl, b, load=R.JOBS[job][1], right=R.JOBS[job][2], unit_=unit, **(R.PARTS | dict(rules=rules, joints=joints) | k)); [r.event(*e) for e in events]; r.go(until); return r


class Copy(unittest.TestCase):
    def test_same_as_the_original_with_every_rule_off(self):
        b, pl, _ = R.plan('fast crouch'); q = []
        for m in (P, OLD): r = m.Run(pl, b, joints=R.leg(), react=2, twist='measured'); r.event(.25, 'jump', 'left_knee', .1); r.go(.4); q.append([x['q'] for x in r.joints().values()])
        self.assertLess(np.abs(np.subtract(*q)).max(), 1e-12); r = one(dict(trim=1.), joints=R.leg(), job='fast crouch', until=.4)
        self.assertGreater(np.abs(np.subtract(q[1], [x['q'] for x in r.joints().values()])).max(), 1e-4)      # a rule that is on must show


class Slip(unittest.TestCase):
    def test_why_the_sensor_after_the_gear_cannot_vote(self):
        """By hand: a quarter electrical turn is 90 deg / 20 pole pairs / 15:1 = 5.2 mrad at the knee, less than the gear's own play of 5.8 mrad and a quarter of the card's limit."""
        x = math.pi / 2 / 20 / 15; self.assertAlmostEqual(x, 5.236e-3, 6); self.assertLess(x, P.FRAME['play']); self.assertLess(3.8 * x, .02)

    def test_sudden_slip_is_taken_out(self):
        """By hand: half an electrical turn is pi / 20 = 0.157 rad at the rotor. The drive must subtract just that, to within the motor's travel in one 50 us step."""
        r = one(NEW, events=[(.5, 'jump', 'left_knee', math.pi / 20)]); f = r.noticed()['drive']; self.assertEqual(list(f), ['left_knee']); self.assertAlmostEqual(f['left_knee'], -math.pi / 20, delta=.004); self.assertGreater(r.state()['down'], -2); self.assertLess(r.state()['tilt'], .03)
        off = one({}, events=[(.5, 'jump', 'left_knee', math.pi / 20)]); self.assertEqual(off.noticed()['drive'], {})                       # planted: without the rule nothing is taken out

    def test_slow_slip_is_found_by_the_motor_voltage(self):
        """By hand: at 1.9 rad/s of the knee, 15:1, 20 pole pairs and 0.083 / 30 V.s, the turning motor makes 1.6 V. The check trusts it above 0.5 V + 0.4 x 0.027 ohm x 30 A = 0.8 V."""
        w = 1.875 * 15 * 20; self.assertAlmostEqual(w * .083 / 30, 1.56, 2); self.assertGreater(w * .083 / 30, .5 + .4 * .0271 * 30)
        for t in (.5, -.25):
            r = one(NEW | dict(jump=0.), events=[(.5, 'jump', 'left_knee', t * math.pi / 10)], slip_s=.02, until=.8); f = r.noticed()['drive']['left_knee']; self.assertLess(abs(f + t * math.pi / 10) * 20, .8, t)      # left over: under 0.8 rad electrical, so at least 0.7 of the torque
            self.assertFalse([w for w in r.watcher() if w['kind'] != 'none'])

    def test_card_sensor_slip(self):
        r = one(NEW, events=[(.5, 'ownjump', 'right_hip_pitch', .1)], until=.8); self.assertAlmostEqual(r.noticed()['card']['right_hip_pitch'], -.1, delta=.003); self.assertFalse([w for w in r.watcher() if w['kind'] != 'none'])
        r = one(NEW | dict(own=0.), events=[(.5, 'ownjump', 'right_hip_pitch', .1)], until=.8); self.assertTrue([w for w in r.watcher() if w['kind'] != 'none'])


class LostBus(unittest.TestCase):
    def test_both_legs_take_the_agreed_path(self):
        """By hand: after the last command the knee goes on for 30 ms at v and then slows at 25 rad/s2, v x 0.03 + v^2 / 50. The leg that still hears the host must end there too."""
        r = one(NEW, job='fast crouch', events=[(.25, 'bus', 0)], until=1.2, trace=10); o = r.rows(); n = r.noticed(); self.assertAlmostEqual(n['lost_t'], .25 + .014, delta=.006); k = P.NAMES.index('right_knee'); l = P.NAMES.index('left_knee'); i = np.argmin(abs(o['t'] - .2495))
        _, pl, _ = R.plan('fast crouch'); q, v = np.interp(.2495, np.arange(len(pl)) * 1e-3, r.plan[1000:, k, 0]), np.interp(.2495, np.arange(len(pl)) * 1e-3, r.plan[1000:, k, 1]); hand = q + .03 * v + v * v / 50
        self.assertAlmostEqual(o['ref'][-1, k], hand, delta=.03); self.assertAlmostEqual(o['q'][-1, k], o['q'][-1, l], delta=.04); self.assertLess(r.state()['tilt'], .1)
        self.assertAlmostEqual(o['ref'][-1, k], o['ref'][np.argmin(abs(o['t'] - .6)), k], delta=1e-6)                                   # found while developing: the path was forgotten after 256 ms and the command jumped


class Crouch(unittest.TestCase):
    def test_why_stiffer_joints_stop_the_sideways_fall(self):
        """By hand. Knees bent 80 deg: a knee with 400 N.m/rad in the drive and a 1614 N.m/rad gear, lever 0.35 sin(0.7) m, holds a foot 0.09 m from the middle."""
        roll = lambda kp: 2 * .09**2 / (1 / kp + 1 / P.FRAME['k']) / (.35 * math.sin(.7))**2; self.assertAlmostEqual(roll(400.), 102, delta=2); self.assertAlmostEqual(roll(800.) / roll(400.), 1.67, delta=.01)

    def test_trim_is_the_gear_twist(self):
        b, pl, _ = R.plan('deep crouch'); r = one(dict(trim=1.), until=-.9); k = P.NAMES.index('left_knee'); i = 1150; e = np.random.default_rng([1, 9]).uniform(.9, 1.1, 24)[k]
        self.assertAlmostEqual(r.plan[1000 + i, k, 0] - pl[i, k, 0], pl[i, k, 2] / (P.FRAME['k'] * e), 9); self.assertGreater(abs(pl[i, k, 2]) / P.FRAME['k'], .02)


class Report(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.D = report.load(); cls.S = report.load('second'); p = P.TOP.parents[1] / 'docs/independent-commercial/topics/RECOVER.md'; cls.text = p.read_text()

    def test_scored_once_with_one_frozen_program(self):
        import hashlib; self.assertEqual(sorted(self.D), list(range(40))); self.assertEqual(sorted(self.S), list(range(40))); self.assertEqual({d['code'] for d in self.D.values()}, {'e416e224170df990'}); now = hashlib.sha256(b''.join((P.HERE / f).read_bytes() for f in R.FROZEN)).hexdigest()[:16]; self.assertEqual({d['code'] for d in self.S.values()}, {now})

    def test_fresh_robots(self):
        self.assertFalse(set(P.SEEDS.values()) & set(OLD.SEEDS.values())); self.assertEqual(len({tuple(P.unit((w, i))['stiff']) for i in range(40) for w in P.SEEDS}), 200)

    def test_ranges(self):
        """Known values: 0 of 40 leaves up to 1 - 0.025^(1/40) = 8.8%, and 6 of 12 leaves 21 to 79%."""
        self.assertAlmostEqual(report.bounds(40, 40)[0], .025**(1 / 40), 6); self.assertAlmostEqual(report.bounds(0, 40)[1], 1 - .025**(1 / 40), 6); lo, hi = report.bounds(6, 12); self.assertAlmostEqual(lo, .211, 3); self.assertAlmostEqual(hi, .789, 3)

    def test_the_report_quotes_the_results(self):
        t = report.tables(self.D) | report.second_tables(self.S); missing = [c for rows in t.values() for row in rows for c in row[1:] if c not in self.text]; self.assertEqual(missing, [])
        h = report.healthy(self.D); self.assertIn(f'{len(h)} healthy runs', self.text); h = report.healthy(self.S, 'second'); self.assertIn(f'{len(h)} healthy runs', self.text); self.assertIn(f"{max(v['top'] for *_, v in h):.2f} rad", self.text)

    def test_the_small_tables_quote_their_files(self):
        E = lambda n: json.loads((R.OUT / f'extra-{n}.json').read_text())['results']; c = lambda v, k='up': f"{v[k]} of {v['of']}"; want = []
        z = E('size'); want += [f"| {s} | {c(z[f'knee slips {s} turn over 0.02 s, first rules'])} | {c(z[f'knee slips {s} turn over 0.02 s, corrected rules'])} |" for s in ('0.09', '0.11', '0.13', '0.15', '0.17')]
        z = E('bottom'); want += [f"| {s} | {c(z[f'knee slips {s} at the bottom, first rules'])} | {c(z[f'knee slips {s} at the bottom, corrected rules'])} |" for s in ('+0.5 turn over 0.02 s', '-0.5 turn over 0.1 s', '+0.25 turn over 0.1 s', '-0.25 turn over 0.02 s')]
        z = E('unknown'); want += [f"| {m} kg | " + ' | '.join(c(z[f'plan thinks the hands are empty, {m} kg in the left hand, {j}'], 'finished') for j in ('deep crouch', 'slow crouch')) + ' |' for m in ('0.25', '0.5', '1')]
        z = E('zero'); want += [f"| {m} | {v['false']} of {v['of']} | {v['largest_shift_rad']:.2f} rad | {v['top']:.2f} rad | {c(v)} |" for m, v in (('none', z['zero error up to 0 A']), *((f'up to {a} A', z[f'zero error up to {a} A']) for a in ('0.5', '1', '1.5')))]
        z = E('slowslip'); want += [f"| {s} turn | " + ' | '.join(c(z[f'knee slips {s} turn over 0.02 s, {j}, corrected rules']) for j in ('deep crouch', 'slow crouch')) + ' |' for s in ('0.18', '0.5')]
        for n in ('limp', 'freeze'): z = E(n); want += [f"{c(z[k])} | {c(z[k.replace('present', 'corrected')])} |" for k in z if 'present' in k]
        z = E('why'); want += [c(v, 'finished') for v in z.values()]; self.assertEqual([w for w in want if w not in self.text], []); self.assertGreater(len(want), 25)

    def test_the_words_agree(self):
        self.assertIn('## What this does not show', self.text); self.assertEqual(len(report.falls(self.D)), int(self.text.split('<!-- falls ')[1].split(' ')[0])); self.assertEqual(len(report.falls(self.S, 'second')), int(self.text.split('<!-- second falls ')[1].split(' ')[0]))


if __name__ == '__main__': unittest.main()
