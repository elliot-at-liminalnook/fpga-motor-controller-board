"""studies/latest: known answers, hand calculations and planted mistakes for the reading of Revision E's commits 0058b8ec..173ec1f6. SPDX-License-Identifier: MIT"""
import hashlib, json, re, subprocess, sys, unittest
from math import sqrt
from pathlib import Path
from unittest import mock
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP)); sys.path.insert(0, str(TOP / 'studies/gearing')); L = TOP / 'studies/latest'
from studies.latest import near, pin, rail, recount, wrong_output
from studies.package import supply
from studies.regen import bus
DOC = TOP.parents[1] / 'docs/independent-commercial/topics/LATEST.md'; load = lambda n: json.loads((L / n).read_text())
try: pin.git('cat-file', '-e', pin.NEW); HAVE = True
except Exception: HAVE = False
history = unittest.skipUnless(HAVE, 'needs the Revision E commit in this git history')


class Rail(unittest.TestCase):
    def test_same_as_the_older_program_when_all_brake(self):
        for ohm in (1., 1.5):
            v, r = supply.peak(37.8, t_open=0., **supply.clamp(37.8, ohm), **supply.diodes(supply.TVS[37.8], 85.)); o = rail.run([rail.PAIR(ohm=ohm) for _ in range(4)], t_open=0., tend=.12)
            self.assertAlmostEqual(o['volts'], v, delta=.08)
            self.assertAlmostEqual(sum(o['clamp_J']), r['clamp_J'], delta=.03 * r['clamp_J'])

    def test_energy_is_accounted_for(self):
        o = rail.run([rail.PAIR(), rail.PAIR(dead=True), rail.PAIR(), rail.puller()]); self.assertGreater(o['moved_J'], 40); self.assertLess(abs(o['balance_J']), .01 * o['moved_J'])

    def test_energy_and_sense_in_every_published_case(self):
        """Review, 2026-12-22: a branch that was cut off went on braking without power and ran to -4,229 V, 5,000 J out of balance. The energy test had covered no cut."""
        for speed in (1., 1.5):
            for lets_go in (0., 46.):
                for k, (b, *_) in rail.layouts(speed, lets_go=lets_go).items():
                    with self.subTest(k, speed=speed, lets_go=lets_go): o = rail.run(b); self.assertLess(abs(o['balance_J']), .02 * o['moved_J'] + .01); self.assertGreater(min([o['low'], *o['end']]), 9.5)
        b = rail.layouts()['leg branch of four heavy joints is cut off while braking, 1.0 ohm'][0]
        for x in b: x.v_min = -1e9                                                              # planted: the first version
        self.assertLess(rail.run(b)['low'], -1000)

    def test_drives_let_go_first(self):
        c = load('rail.json')['cases']; x = c['leg branch of four heavy joints is cut off while braking, 1.0 ohm']; self.assertGreater(x['volts'], 49.9); self.assertLess(x['volts_if_drives_let_go_at_46'], 46.1); self.assertAlmostEqual(x['drives_let_go_ms'], 2.19, delta=.02)
        for v in c.values(): self.assertEqual(v['volts'] > 46, v['drives_let_go_ms'] is not None)

    def test_faster_than_the_job(self):
        k = 'same, and one braking branch has a dead clamp'; r = lambda o: rail.run(rail.layouts(1.5, o)[k][0])['volts']; self.assertGreater(r(1.), 46); self.assertLess(r(.75), 43)
        # hand: 1.5 x speed gives 2 (793.7 x 1.5 - 146.3) + 2 (86 x 1.5 - 57.7) = 2,231 W a branch; three of those in three clamps: sqrt(2,231 x 1.0) = 47.2 V before the joints slow
        self.assertAlmostEqual(r(1.), sqrt(2 * rail.power(rail.fast(rail.LEG, 1.5)) + 2 * rail.power(rail.fast(rail.ARM, 1.5))), delta=.8); self.assertEqual(load('rail.json')['at_1_5_times_job_speed']['largest_ohm_under_46_V']['all four brake, one clamp dead, branches joined'], .7)

    def test_supply_settles_where_watts_times_ohm_says(self):
        """Constant power into a clamp that never switches off: V = sqrt(1000 W x 3 ohm) = 54.8 V."""
        b = rail.Branch(5e-4, .012, 1e-6, rail.NEVER, 0., 3., 40.8, 39.8, 5e-6, 0, 1, 1, 0, 1, 1, 0, 0, (rail.Group * 3)(rail.watts(1000.))); o = rail.run([b], tend=.05); self.assertAlmostEqual(o['volts'], sqrt(3000), delta=.3)

    def test_returned_watts_by_hand(self):
        # leg: .07874 N.m/A x 60 A x 168 rad/s = 793.7 W, less 1.5 x .0271 x 3600 = 146.3 W: 647.4 W. Arm: .06148 x 20 x 70 - 1.5 x .0961 x 400 = 28.4 W
        self.assertAlmostEqual(rail.power(rail.LEG), 647.4, delta=.2); self.assertAlmostEqual(rail.power(rail.ARM), 28.4, delta=.1); self.assertAlmostEqual(rail.largest_ohm(4 * 647.4 + 2 * 28.4), .629, delta=.002)

    def test_neighbour_stops(self):
        o = rail.run([rail.PAIR(), rail.PAIR(), rail.PAIR(), rail.puller()]); self.assertLess(o['volts'], 42.4)
        weak = rail.run([rail.PAIR(ohm=3.), rail.PAIR(ohm=3.), rail.PAIR(ohm=3.), rail.puller(ohm=3.)]); self.assertGreater(weak['volts'], 46)      # planted: a clamp three times too weak must be caught
        self.assertAlmostEqual(weak['volts'], sqrt(.75 * 1351.6 * 3), delta=4)

    def test_limb_branch(self):
        self.assertGreater(rail.run([rail.LIMB(cut=rail.STOP), rail.LIMB(), rail.ARMS(), rail.ARMS()])['volts'], 46); self.assertLess(rail.run([rail.LIMB(cut=rail.STOP, ohm=.5), rail.LIMB(ohm=.5), rail.ARMS(), rail.ARMS()])['volts'], 42.6)

    def test_open_transistor_still_passes_current_out(self):
        """Planted: treating our switch like a pulled plug overstates the danger by 9 V."""
        plug, switch = (rail.run([rail.PAIR(cut=rail.STOP, body=b, dead=True), rail.PAIR(), rail.PAIR(), rail.puller()])['volts'] for b in (0., rail.BODY)); self.assertGreater(plug, 52); self.assertLess(switch, 43.2)

    def test_lowest_clamp_takes_the_neighbours_energy(self):
        t = load('rail.json')['thresholds']; a, b = (t[f'every drive at its limit, one clamp {d} V low and three {d} V high']['most_J_in_one_clamp'] for d in ('0', '0.4')); self.assertAlmostEqual(a, 26.8, delta=.3); self.assertGreater(b, 2 * a)


@history
class Theirs(unittest.TestCase):
    def test_their_case_on_our_circuit(self):
        for row, ohm, stops in ((21, 2., True), (22, 1., True), (18, 2., False)):
            o, _ = rail.theirs(ohm, stops); self.assertAlmostEqual(o['volts'], pin.num(pin.pick(pin.table('hub-cases'), id=row)[0], 'maximum'), delta=.5)

    def test_one_line_rule(self):
        r = rail.rule(); self.assertEqual((r['runs'], r['agree']), (120, 112)); self.assertEqual((r['climbing'], r['climbing_found'], r['false_alarms'], r['always_saying_holds_scores'], r['groups'], r['groups_misjudged']), (20, 18, 6, 100, 32, 4)); self.assertAlmostEqual(r['reads_low_by_up_to_V'], 3.9, delta=.05); self.assertEqual(sum(m['run'] == 'opposed' for m in r['misses']), 6)

    def test_recount(self):
        r = recount.run(); bad = [x for x in r if not x['ok']]; self.assertEqual(len(r), 116); self.assertEqual({x['doc'] for x in bad}, {'BEAT.md', 'QUARTET.md'}); self.assertEqual(len(bad), 7)

    def test_recount_can_fail(self):
        real = recount.T
        def planted(name):
            rows = [dict(r) for r in real(name)]
            if name == 'hub-cases': rows[21]['maximum'] = '47.76'
            return rows
        with mock.patch.object(recount, 'T', planted): self.assertEqual(sum(not x['ok'] for x in recount.run()), 8)


class Near(unittest.TestCase):
    d = load('near.json')

    def test_shorted_neighbour(self):
        # 0.083/1.5 x 168 = 9.30 V; less 1.02 V of diode; over |.0271 + j .0333| = .0429 ohm: 193 A steady. The first swing may reach twice that, slowing pulls it down
        s = self.d['shorted_neighbour']; self.assertAlmostEqual(near.hand_shorted(), 193, delta=1); steady = near.shorted(slows=False, tend=.02); self.assertGreater(steady['peak_A'], 193); self.assertLess(steady['peak_A'], 386)
        self.assertGreater(s['at_12_rad_s']['peak_A'], 120); self.assertLess(s['at_6_rad_s']['peak_A'], 120); self.assertLess(near.shorted(bus=37.8, tend=.005)['peak_A'], 5)      # planted: a healthy supply must block it

    def test_settled_current_matches_hand(self):
        a = near.shorted(slows=False, tend=.03); h = supply.brake('heavy'); heat = 1.5 * h['r'] * 192.9**2 * .03; self.assertAlmostEqual(a['heat_J'] / heat, 1, delta=.08)

    def test_x1_code_returns_the_same_watts(self):
        x = self.d['x1_at_their_point']; self.assertAlmostEqual(x['returned_W'], x['hand_W'], delta=12)      # .08 x 30 x 192 - 1.5 x .044 x 900 = 401 W; Revision E's own drive returns about 391 W

    def test_shared_wire(self):
        # bad day: 24.795 V / 1.0666 = 23.25 V needed; 9 cells rest empty at 26.1 V: 2.85 V to lose; 8 x 41.1 A = 329 A: 8.7 mohm
        w = self.d['shared_wire']['cases']['bad day']; self.assertAlmostEqual(w['shared_mohm']['8'], 1e3 * (26.1 - 24.795 / 1.0666) / (8 * 41.12), delta=.1); self.assertLess(w['shared_mohm']['2'], 45)

    def test_switch_pins(self):
        rows = self.d['switch_slew']['rows']; as_built = [r for r in rows if r['gate_ohm'] == 3.]; self.assertTrue(all(r['pin_V_per_us']['10 ns'] > 60 for r in as_built)); self.assertTrue(all(r['pin_peak_V'] > 100 for r in as_built if r['capacitor_nH'] == 5.))
        s = self.d['switch_slew']; near_ = s['ceramic_10_uF_at_the_switch']; self.assertTrue(all(r['pin_peak_V'] < 60 for r in near_)); self.assertTrue(all(r['pin_V_per_us']['10 ns'] > 60 for r in near_ if r['gate_ohm'] == 3.)); self.assertLess(s['filtered']['vs_after_filter_V_per_us'], 60); self.assertGreater(s['filtered']['pin_V_per_us']['10 ns'], 60)      # the filter helps its own pin only
        # hand: the capacitor's step is current x 7.5 mohm = 2.2 V at 298 A; seen over 100 ns that is 22 V/us
        self.assertAlmostEqual(as_built[0]['pin_V_per_us']['100 ns'], as_built[0]['peak_A'] * 7.5e-3 / .1, delta=2.5); self.assertAlmostEqual(near.slew(gate=3.)['peak_A'], as_built[0]['peak_A'], delta=3)


class WrongOutput(unittest.TestCase):
    """Revision E's monitor rules against a drive that puts out the wrong voltage."""
    def test_stored_result(self):
        d = load('wrong_output.json'); s = wrong_output.summary(d['rows']); self.assertEqual(json.loads(json.dumps(s)), d['summary']); self.assertEqual((s['healthy_runs'], s['healthy_stopped'], len(d['rows'])), (80, 0, 1040)); self.assertEqual(s['groups']['still or creeping']['0.05']['nobody_in_20_ms'], 9)

    def test_current_by_hand(self):
        """At rest the current settles at voltage / resistance. The motor's own ohms, plus 5 mohm of contact and the switches."""
        for r in load('wrong_output.json')['rows']:
            if r['case'] == 'rest' and abs(r['share'] or 0) == .05 and r['drive_ms'] is None and abs(r['q_A']) > 15: self.assertAlmostEqual(.05 * .95 * r['volts'] / sqrt(3) / abs(r['q_A']), r['ohm'] + .0125, delta=.007)

    def test_advice_page(self):
        t = (DOC.parents[1] / 'REV-E-ADVICE.md').read_text(); g = load('wrong_output.json')['summary']['groups']; still = [g['still or creeping'][k] for k in ('0.05', '0.12', '0.2')]; self.assertLessEqual(len(t.split()), 700); self.assertLessEqual(max(v['slowest_ms'] for v in g['turning fast'].values()), .4)
        self.assertIn(f"{sum(v['nobody_in_20_ms'] for v in still)} of {sum(v['runs'] for v in still)}", t); self.assertIn(f"all {sum(v['runs'] for v in g['turning fast'].values())} faults", t); self.assertIn(f"{.5 * 480e-6 * (47**2 - 42**2) / 391 * 1e3:.2f} ms", t); self.assertIn(f"{38.4 * 24:.0f} W", t)

    @unittest.skipUnless(HAVE and subprocess.run(['git', '-C', str(TOP), 'cat-file', '-e', wrong_output.PIN], capture_output=True).returncode == 0 and Path('/usr/bin/c++').exists(), 'needs the commit and a C++ compiler')
    def test_live(self):
        """Known answer: the monitor stays quiet on the healthy drive and stops the one with the planted fault."""
        r = {x['share']: x for x in wrong_output.run(motors=['M83'], units=[5511], cases=['rest'])}; self.assertIsNone(wrong_output.first_ms(r[None])); self.assertAlmostEqual(r[None]['torque_Nm'][1], r[None]['torque_Nm'][0], delta=.01); self.assertAlmostEqual(r[-.12]['monitor_ms'], 5.367, delta=.02); self.assertIsNone(r[-.12]['drive_ms']); self.assertLess(r[-.12]['torque_Nm'][1], -5)


class Page(unittest.TestCase):
    def test_inputs_unchanged(self):
        used = {**load('rail.json')['used'], **load('near.json')['used']}; moved = [p for p, h in used.items() if hashlib.sha256((TOP / p).read_bytes()).hexdigest()[:16] != h]
        if moved: self.skipTest(f'other studies changed, rerun rail.py and near.py: {moved}')

    def test_numbers_in_the_page(self):
        t = DOC.read_text(); c = load('rail.json')['cases']; n = load('near.json'); r = load('recount.json'); v = lambda k: f"{c[k]['volts']:.1f} V"
        for k in c: self.assertIn(v(k), t, k)
        for x in (f"{r['matched']} of {r['checked']}", f"{n['shorted_neighbour']['at_12_rad_s']['peak_A']:.0f} A", f"{n['shared_wire']['cases']['bad day']['shared_mohm']['8']:.1f} mΩ", '18 of the 20', '100 that hold', '112 of 120', '173ec1f6', *(f"{x:.1f} V" for v in load('rail.json')['at_1_5_times_job_speed']['volts'].values() for x in v.values()), 'What this does not show'): self.assertIn(x, t)
        self.assertLessEqual(len(re.findall(r'^\d+\. ', t.split('## Suggestions')[1].split('\n## ')[0], re.M)), 8)


if __name__ == '__main__': unittest.main()
