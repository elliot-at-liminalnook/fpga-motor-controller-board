"""A weak wrong voltage on a falling joint: hand calculations, one planted fault behind each headline, and checks that must fail when the rule is taken away. SPDX-License-Identifier: MIT

What it covers: that each rule sees and misses what the hand calculation says; that the monitor files are the project's own; that the recorded results belong to this program.
Not covered: real transistors, wiring, the monitor's own chip and link, and how often any of these faults happens.

    bin/light python3 -B -m unittest tests.test_weakout -v
"""
import hashlib, json, math, pathlib, re, subprocess, sys, unittest
BASE = pathlib.Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE.parents[1])); HERE = BASE / 'studies/weakout'; WORK = BASE / 'build/weakout'; RES = HERE / 'results'; DOC = BASE.parents[1] / 'docs/independent-commercial/topics/WEAKOUT.md'
load = lambda n: json.loads((RES / f'{n}.json').read_text()); built = unittest.skipUnless(all((WORK / f'{x}.so').exists() for x in ('cc_x1', 'reve_early', 'reve_now')), 'run studies/weakout/build.py')
FULL, OHM, FLUX = .95 * 42 / math.sqrt(3), .039 + .005, .08 / 1.5 / 7      # the heavy joint: 42 V, 95 % duty; winding plus one transistor; magnet
CHECK, ASKED, VOLT, BOTH, OUT, EARLY, EMON, NMON = ('moteus, check at 2', 'moteus, check and asked rule', 'moteus, check and voltage rule', 'moteus, check and both rules', 'moteus, check and outside sensors', 'Revision E early', 'Revision E early, monitor', 'Revision E newest, monitor')


class ByHand(unittest.TestCase):
    def test_what_each_rule_cannot_see_at_rest(self):
        h = load('faults')['hand']['8:1']; amps = 17.27 / 8 / .08; hold = amps * OHM; self.assertAlmostEqual(hold, 1.19, delta=.01); self.assertAlmostEqual(h['full_V'], FULL, delta=.01)
        rates = 1408 / 65536 * 2 * math.pi / (48 / 60000) * FLUX; self.assertAlmostEqual(rates, 1.286, delta=.005)      # sender.h: 1408 counts of 65536 a turn over 48 pulses
        for name, volts in (('voltage rule, 1.7 V', 1.7), ('RATES of the monitor', rates), ('asked rule, 50 A', 50 * OHM)):
            for a, b in zip(h['hidden_shares'][name], ((hold - volts) / FULL, (hold + volts) / FULL)): self.assertAlmostEqual(a, b, delta=2e-3)
        self.assertAlmostEqual(h['check_at_2_below'], 120 * OHM / FULL, delta=1e-3); self.assertAlmostEqual(h['early_loop_100_A_below'], 100 * OHM / FULL, delta=1e-3)

    def test_limits_are_the_ones_in_their_files(self):
        """The three numbers the hand calculation uses are read from their source, not remembered."""
        s = subprocess.run(['git', '-C', str(BASE.parents[1]), 'show', f"{load('build')['reve']['pin']}:reve/controller/sender.h"], capture_output=True, text=True, check=True).stdout
        self.assertIn('stale=delta>1408u', s); self.assertIn('s->repeat>=8u && s->count>=48', s); self.assertIn('s->velocities[48]'.replace('s->', ''), s)

    def test_the_monitor_is_their_file(self):
        b = load('build')['reve']
        for n, k in b['monitor'].items(): self.assertEqual(k, hashlib.sha256(subprocess.run(['git', '-C', str(BASE.parents[1]), 'show', f"{b['pin']}:reve/controller/{n}"], capture_output=True, check=True).stdout).hexdigest(), n)


@built
class Joint(unittest.TestCase):
    """Machine 1 of the development stream, never scored. Holding still, or lifting."""
    @classmethod
    def setUpClass(c):
        from independent.commercial.studies.weakout import joint as J; J.L.build(); c.J = J; c.memo = {}

    def one(self, way, share, motion='hold', **k):
        key = (way, share, motion, *k.items())
        if key not in self.memo: self.memo[key] = self.J.one(way, 1, motion, dict(hold=.5, lift=.3, lower=.32)[motion], share, stream='development', **k)
        r = self.memo[key]; self.assertNotIn('error', r); return r

    def test_the_hole_and_what_closes_it(self):
        stop = self.one(CHECK, None)['past_plan_mm']
        for w in (CHECK, EARLY): r = self.one(w, -.12); self.assertGreater(r['past_plan_mm'] - stop, 45, w); self.assertEqual(r['why'], 'too fast for the command')
        for w in (VOLT, EMON, NMON): r = self.one(w, -.12); self.assertLess(r['past_plan_mm'] - stop, 3, w); self.assertLess(r['own_ms'], .5)
        self.assertLess(self.one(ASKED, -.12)['past_plan_mm'] - stop, 9)

    def test_time_to_notice_by_hand(self):
        """Holding still. The program believes +hold, the motor gets -12 %. Voltage rule: a 0.3 ms filter climbs to 1.7 V, read every 1/15 ms. RATES: 48 pulses of 16.7 us, the difference must add up to 1408 counts."""
        gap = .12 * FULL + 1.19; filt = -.3 * math.log(1 - 1.7 / gap); self.assertLess(abs(self.one(VOLT, -.12)['own_ms'] - filt), .1)
        rates = .8 * 1.286 / gap; self.assertLess(abs(self.one(EMON, -.12)['own_ms'] - rates), .1)      # tolerance: the loop answers within these times, so the gap grows

    def test_the_hidden_window(self):
        """A fault that equals the voltage already there is the right output. By hand that share lies between current x resistance (5.5 %) and that plus the dead time loss, at most 3.0 % for moteus and 1.4 % for Revision E.
        The first version of this test left the dead time out, expected 5 % to hide, and failed. The spot delays a rule. It does not blind it: the loop's own voltage drifts away."""
        base = 28.7 * OHM / FULL; ms = lambda w: {s: self.one(w, s)['own_ms'] for s in (.02, .05, .065, .08, .12, .2)}
        for w, dead in ((VOLT, 4 / math.pi * 42 * 875e-9 * 15e3 / FULL), (EMON, 4 / math.pi * 42 * 100e-9 * 60e3 / FULL)):
            t = ms(w); self.assertNotIn(None, t.values()); slow = max(t, key=t.get); self.assertTrue(base < slow < base + dead, (w, t, base, dead)); self.assertGreater(t[slow], 2.5 * t[.02])
        self.assertLess(max(ms(VOLT).values()), 3)

    def test_the_early_loop_blinds_the_monitor_while_moving(self):
        """Its angle comes from the magnet sensor alone, so the angle rules compare two healthy sensors, and RATES waits for a sensor that stands still."""
        self.assertIsNone(self.one(EMON, .12, 'lift')['monitor']); r = self.one(NMON, .12, 'lift'); self.assertIsNotNone(r['monitor']); self.assertLess(r['own_ms'], 1)

    def test_a_program_that_believes_the_wrong_voltage(self):
        """Then what the program says it did explains the current. The voltage rule and their monitor pass it. The asked rule does not."""
        for w in (VOLT, EMON, NMON): r = self.one(w, -.12, belief=True); self.assertIsNone(r['monitor']); self.assertGreater(r['past_plan_mm'], 75, w)
        r = self.one(ASKED, -.12, belief=True); self.assertLess(r['own_ms'], 2); self.assertLess(r['past_plan_mm'], 40)

    def test_these_checks_can_fail(self):
        """Take each rule away and the same fault is missed again."""
        J = self.J; keep = J.RULE['voltage']['x1']; mon = J.WAYS[NMON]
        try:
            J.RULE['voltage']['x1'] = {**keep, 'ext_asked.error_V': 1e3}; r = J.one(VOLT, 1, 'hold', .5, -.12, stream='development'); self.assertGreater(r['past_plan_mm'], 75)
            J.WAYS[NMON] = (*mon[:3], dict(monitor=1, monitor_mask=0xfff & ~(16 | 32 | 64 | 128))); r = J.one(NMON, 1, 'hold', .5, -.12, stream='development'); self.assertGreater(r['past_plan_mm'], 75)
        finally: J.RULE['voltage']['x1'] = keep; J.WAYS[NMON] = mon

    def test_healthy_runs_are_left_alone(self):
        """No stop before the emergency stop we order. It is the false stop's code that would show here."""
        for w in (BOTH, EMON, NMON): r = self.one(w, None); self.assertEqual(r['why'], 'false stop', w); self.assertFalse(r['early']); self.assertIsNone(r['monitor'])


@built
class Healthy(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        from independent.commercial.studies.weakout import stops as T; T.rig(); c.T = T

    def test_hard_work_and_a_limit_that_is_too_tight(self):
        T = self.T; c = lambda o=None: T.run(T.case(BOTH, 'development', 0, 'steps', options=o)); self.assertEqual(c()['fault'], 0); self.assertEqual(c(T.volts(.3, 3e-4))['fault'], 75); self.assertEqual(c(T.asked(4, 3))['fault'], 74)

    def test_noise_stops_their_monitor(self):
        """RETURN allows the three leads' twelve readings to add up to 72 codes. Noise of 9.4 codes makes sqrt(36) x 9.4 = 56 of it: beyond 72 in one pulse of five."""
        T = self.T; i = next(i for i in range(60) if T.case(NMON, 'development', i, 'eased')['noise'] == 9.4); r = T.run(T.case(NMON, 'development', i, 'eased')); self.assertTrue(r['mon_why'] & 2)
        i = next(i for i in range(60) if T.case(NMON, 'development', i, 'eased')['noise'] == .6); self.assertEqual(T.run(T.case(NMON, 'development', i, 'eased'))['mon_why'], 0)


class Page(unittest.TestCase):
    def test_results_are_whole(self):
        f = load('faults'); self.assertEqual(f['errors'], []); self.assertEqual(f['brake_ms'], [32]); self.assertEqual({(r['way'], r['unit']) for r in f['stopped_before_the_fault']}, {(NMON, 33012)})      # one healthy arm machine, a false stop of their monitor; the page says so
        for g, n in (('8:1', 30), ('15:1', 30)): self.assertEqual({c['machines'] for t in f['tables'][g].values() for c in t.values()}, {n})
        limits = load('limits')['chosen']; self.assertEqual(limits['voltage']['x1']['ext_asked.error_V'], 1.7)

    def test_headline_numbers(self):
        f = load('faults')['heavy_all_shares']; n = lambda w: sum(f[w][s]['noticed_by_drive'] for s in ('reversed', 'forward')); self.assertEqual((n(CHECK), n(VOLT), n(EMON), n(NMON)), (539, 960, 753, 960))
        self.assertLess(n(VOLT + ', program believes it'), 120); self.assertLess(n(NMON + ', program believes it'), 120); self.assertGreater(n(BOTH + ', program believes it'), 190)
        s = load('stops')['tables']; both = s['bench both, x1']['all']; self.assertEqual((both['machines'], both['without_field_weakening']['stopped']), (240, 0)); self.assertEqual((s['moves both']['all']['machines'], s['moves both']['all']['stopped']), (240, 0))
        for noise, stopped in (('0.6', 10), ('4.7', 80), ('9.4', 80)): self.assertEqual(s['moves newest'][noise]['stopped'], stopped)
        self.assertEqual(both['stopped'], s['bench check, x1']['all']['stopped'])      # field weakening: the older check does it, the new rules add no machine

    def test_page(self):
        t = DOC.read_text(); self.assertRegex(t, r'2026-12-\d\d \d\d:\d\d UTC'); self.assertRegex(t.rstrip().split('\n## ')[-1], r'^What this does not show'); self.assertIn('32 ms', t)


if __name__ == '__main__': unittest.main()
