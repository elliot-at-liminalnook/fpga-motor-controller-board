"""Stop board: circuits against hand sums, no hole in the failure walk, limits in order, page in step. SPDX-License-Identifier: MIT

Each check has a planted fault that must make it fail. It tests a paper design, not a board."""
import copy, csv, inspect, json, math, re, sys, unittest
from pathlib import Path
BASE = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(BASE))
from studies.stopspec import circuits as C, hours, limits as L, tables, walk as W
HERE = BASE / 'studies/stopspec'; PAGE = BASE.parents[1] / 'docs/independent-commercial/topics/STOPBOARD.md'
READ = lambda n: json.loads((HERE / n).read_text())


class Circuits(unittest.TestCase):
    def test_reset_lead(self):
        for name, p in C.CASES.items():
            r = C.reset(p); self.assertAlmostEqual(r['sim_us'] / r['hand_us'], 1, delta=.05); self.assertLess(r['sim_low_V'], r['counts_as_low_below_V']); d = C.reset(p, default_path=True)
            self.assertLess(d['sim_us'], 40)                                              # a slow gate edge makes the hand sum 25% short here: it treats the transistor as a switch
            self.assertAlmostEqual(d['sim_us'] / d['hand_us'], 1, delta=.30); self.assertAlmostEqual(C.reset(p)['sim_us'], READ('circuits.json')['reset'][name]['second_transistor']['sim_us'], delta=.05)

    def test_planted_ground_shift_defeats_the_reset(self):
        p = C.CASES['typical']; self.assertGreater(C.reset(p, shift=1.2)['sim_low_V'], .99); self.assertLess(C.reset(p, shift=.5)['sim_low_V'], .99)

    def test_health_receiver(self):
        for leads in (1, 3):
            r = C.coupled(leads=leads); self.assertFalse(r['counted_as_pulse']); self.assertAlmostEqual(r['sim_V'] / r['hand_V'], 1, delta=.12)
        self.assertFalse(C.coupled(leads=3, cc=200e-12)['counted_as_pulse']); self.assertTrue(C.coupled(leads=3, cc=200e-12, cf=1e-9)['counted_as_pulse'])      # review, 2026-12-22: at twice the guessed coupling the first filter, 1 nF, let noise through
        self.assertGreater(C.healthy_pulse(cf=1.1 * C.CF)['sim_high_V'], 1.92); self.assertAlmostEqual(C.coupling_limit()['sim_pF_per_m'], READ('circuits.json')['health']['limit_three_leads']['sim_pF_per_m'], delta=2)
        self.assertTrue(C.coupled(rpd=1e5, rf=100., cf=1e-11)['counted_as_pulse']); self.assertTrue(C.coupled(rf=100., cf=1e-11)['counted_as_pulse'])
        h = C.healthy_pulse(); self.assertGreater(h['sim_high_V'], 1.92); self.assertLess(h['sim_low_V'], .89); self.assertAlmostEqual(h['sim_high_V'] / h['hand_high_V'], 1, delta=.02)
        self.assertLess(C.healthy_pulse(5e-6)['sim_high_V'], 1.92)                         # planted: a filter this slow would lose a pulse of 5 us

    def test_brake(self):
        fast, slow = C.let_go(80, .5, 68.), C.let_go(80, .5, .8)
        for r in (fast, slow): self.assertAlmostEqual(r['sim_ms'] / r['hand_ms'], 1, delta=.02)
        self.assertAlmostEqual(slow['sim_ms'], 70, delta=.7)                              # must give back the maker's 90 - 20 ms
        i, l = 8. / C.coil(80, .5)['r'], fast['coil_H']; self.assertLess(fast['clamp_J'], .5 * l * i * i); self.assertGreater(fast['clamp_J'], .8 * .5 * l * i * i)
        # settling after 24 V: current is 3 x the holding value and falls towards it, 5% left
        worst = max(C.coil(s, d)['l'] / C.coil(s, d)['r'] for s in C.MAYR for d in C.DROP); self.assertLess(1e3 * worst * math.log(2 / .05), L.LIMITS['brake_settle_ms']['value'])

    def test_delays(self):
        for k, v in C.delays().items():
            self.assertAlmostEqual(v['first_ms'] / v['hand_first_ms'], 1, delta=.07, msg=k); self.assertAlmostEqual(v['gap_ms'] / v['hand_gap_ms'], 1, delta=.07); self.assertGreaterEqual(v['gap_ms'], 3)


class Limits(unittest.TestCase):
    def test_order(self): self.assertEqual(L.broken_orders(), []); self.assertEqual(json.loads(json.dumps(L.LIMITS)), READ('limits.json')['limits'])

    def test_planted_values_are_caught(self):
        def with_(**kw):
            x = copy.deepcopy(L.LIMITS)
            for k, v in kw.items(): x[k].update(value=v, low=v, high=v)
            return x
        for kw in (dict(drive_max_voltage_V=46.), dict(brake_grip_ms=108.), dict(health_lapse_ms=.09), dict(reset_to_cut_ms=1.), dict(clamp_peak_V=46.9), dict(drive_max_voltage_V=55.)):
            with self.subTest(kw): self.assertTrue(L.broken_orders(with_(**kw)))

    def test_readback_window_holds_a_good_lead_and_no_bad_one(self):
        r = C.readback(); lo, hi = (L.LIMITS[k]['value'] for k in ('reset_ratio_low', 'reset_ratio_high'))
        self.assertLess(lo, r['lowest']); self.assertGreater(hi, r['highest']); self.assertLess(r['broken_wire'], lo); self.assertGreater(r['touching_3V3'], hi); self.assertGreater(r['pin_still_high_V'], r['counts_as_high_above_V'])


class Walk(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.rows = W.walk()

    def test_no_hole_and_file_is_fresh(self):
        self.assertEqual(W.holes(self.rows), []); d = READ('walk.json'); self.assertEqual(json.loads(json.dumps(self.rows, default=str)), d['rows']); self.assertEqual(len(self.rows), len(W.WIRES) * 4 - len(W.NORMAL_STATE) + sum(map(len, W.PARTS.values())) + 2 * len(W.STORED))

    def test_healthy_board(self):
        self.assertEqual(W.start_test(None), []); quiet = W.Joint(None, None).go(); self.assertEqual(quiet['noticed'], {}); self.assertTrue(quiet['final']['hold'])
        for t in W.TROUBLE: self.assertIsNotNone(W.Joint(None, t).go()['push_ends_ms'])

    def test_leaving_out_a_check_opens_a_hole(self):
        for s, hole in (('start_test', 'brake: does not grip'), ('host_question', 'processor: runs but decides nothing')): self.assertIn(hole, [W.name(r) for r in W.holes([W.judge(tuple(hole.split(': ')), (s,))])])

    def test_rules_see_pins_only(self):
        """Review, 2026-12-22: the rules looked up the name of the broken part, so 19 quick detections were not earned."""
        def names(c): return set(c.co_names) | set(c.co_freevars) | set(c.co_varnames) | set().union(*(names(k) for k in c.co_consts if inspect.iscode(k)))
        hidden = {'b', 'is_', 'broken', 'trouble', 'look', 'hw', 'fried', 'Joint', 'PARTS', 'WIRES', 'MEMORY', 'push'}
        self.assertEqual(list(inspect.signature(W.rules).parameters), ['m', 'c', 's', 'lim', 'on']); self.assertEqual(names(W.rules.__code__) & hidden, set()); self.assertTrue(names(W.Joint.look.__code__) & hidden)      # the second shows that the search can find them
        x = W.Joint(); m = x.sense(x.look()); lines = {r['signal'] for r in csv.DictReader((HERE / 'signals.csv').read_text().splitlines())}
        self.assertEqual(set(m), set(W.SIGNALS)); self.assertLessEqual(set(W.SIGNALS.values()), lines); self.assertNotIn('brake plus voltage in', lines)

    def test_good_readings_hide_any_break(self):
        """Planted: feed the rules a healthy board's readings while the plus wire touches the battery. They must then notice nothing, or they know something the pins do not say."""
        x = W.Joint(); good = x.sense(x.look()); y = W.Joint(('brake plus', 'battery')); y.sense = lambda v: dict(good); self.assertEqual(y.go(60.)['noticed'], {}); self.assertIn('brake current too high', W.Joint(('brake plus', 'battery')).go(60.)['noticed'])

    def test_wrong_limit_in_memory(self):
        """Review, 2026-12-22: with this limit far too large, a wrong program was never stopped and nothing noticed. The checksum notices."""
        f = ('memory notice_wrong_ms', 'far too large'); self.assertIsNone(W.Joint(f, 'program wrong').go()['push_ends_ms']); r = W.judge(f); self.assertEqual((r['stop'], r['noticed'], r['by']), ('lost', 'at once', ['wrong answer to the trick question'])); self.assertTrue(W.start_test(f))
        self.assertEqual(W.judge(f, ('limits_checksum',))['noticed'], 'never'); self.assertEqual(set(W.STORED), {k for k in W.T if re.search(rf"lim\['{k}'\]", inspect.getsource(W.rules))})

    def test_shared_reset_resistor(self):
        """Review, 2026-12-22: one 100 ohm resistor carries both ways to reset. It was not on the list."""
        r = W.judge(('reset resistor 100 ohm', 'open')); self.assertEqual((r['stop'], r['noticed']), ('weaker', 'at the next start')); self.assertEqual({v['by'] for k, v in r['after'].items() if k.startswith('program')}, {'supply cut'})

    def test_contactor_takes_its_time(self):
        """Review, 2026-12-22: the 12 ms to open were written down and never used."""
        end = lambda b: W.Joint(b, 'transistor shorted').go()['push_ends_ms']; self.assertAlmostEqual(end(('branch transistors Q7', 'on')) - end(None), W.T['contactor_ms'] + 1, delta=.6); self.assertEqual(W.judge(('branch driver U9', 'high'))['stop'], 'weaker')

    def test_hot_coil_slows_the_brake(self):
        """Review, 2026-12-22: a plus switch stuck on also leaves the coil at 24 V. Hand sum against ngspice, then through the walk."""
        b = READ('circuits.json')['brake']
        for hand, key in ((W.grip_ms(8., 68.), 'size 80, SMCJ58A clamp'), (W.grip_ms(8., .8), 'size 80, diode only'), (W.grip_ms(24., 44.), 'size 80, plus switch stuck on at 24 V, current fully risen'), (W.grip_ms(37.8, 30.2), 'size 80, battery on the plus wire, current fully risen')): self.assertAlmostEqual(hand / b[key]['grips_ms'][1], 1, delta=.01)
        f = ('brake switch plus Q5', 'on'); r = W.judge(f); self.assertEqual((r['stop'], r['noticed']), ('weaker', 'at once')); self.assertAlmostEqual(W.Joint(f, 'program frozen', ('brake_current',)).go(at=600.)['brake_grips_ms'], 81.1, delta=1)

    def test_drive_that_lets_go(self):
        """Review, 2026-12-22: a drive that dropped its load while its pulses went on was never noticed."""
        r = W.Joint(None, 'lets go, pulses go on').go(); self.assertIn('joint does not do as ordered', r['noticed']); self.assertAlmostEqual(r['brake_grips_ms'], W.T['notice_wrong_ms'] + W.T['brake_grip_ms'], delta=1)

    def test_every_safeguard_earns_its_place(self):
        for k, v in READ('sweep.json').items():
            with self.subTest(k): self.assertTrue(v['worse'])

    def test_a_lost_angle_wire_still_ends_in_a_stop(self):
        """Failure seen while writing this: with the angle wire broken the board closed the brake and left the drive pushing against it. The pause now opens the stop wire and resets the drive."""
        for h in W.HARM: self.assertNotEqual(W.judge(('angle signal', h))['stop'], 'lost')

    def test_two_hidden_breaks(self):
        self.assertIsNone(W.Joint((('branch driver U9', 'high'), ('contactor loop', 'ground')), 'transistor shorted').go()['push_ends_ms'])
        p = READ('walk.json')['hidden_pairs']; self.assertEqual(p['stop_lost'], p['found_by_the_start_test'])


class Page(unittest.TestCase):
    def test_tables_and_numbers(self):
        t = PAGE.read_text(); f = ' '.join(t.split()); d, h = READ('walk.json'), READ('hours.json'); self.assertEqual(json.loads(json.dumps(hours.total())), h)
        for x in (tables.wires(), tables.broken_parts(), tables.limits(), tables.safeguards()): self.assertIn(x, t)
        a, m, p = d['wires_and_parts'], d['stored_limits'], d['hidden_pairs']; q, z = a['stop'], a['noticed']
        for x in (f"{a['tried']} wires and parts", f"{q['kept']} keep the full stop, {q['weaker']} leave a slower or weaker one, and {q['lost']} take it away", f"{z['at once']} are noticed within about a second, {z['when it next moves']} when the joint next moves, and {z['at the next start']} at the next start. {z['never']} are never", f"{m['tried']} wrong numbers", f"{m['stop']['lost']} take the stop away",
                  f"{p['stop_lost']} of {p['tried']}", f"{h['logic']['first_board'][1]:.0f} hours, or {h['logic']['with_expected_replacement'][1]} with", f"{h['branch']['first_board'][1]:.0f} to {h['branch']['with_expected_replacement'][1]} hours", f"{tables.pins(2)} pins", f"{tables.pins(4)} pins"): self.assertIn(x, f)
        self.assertEqual(m['noticed']['at once'], m['tried']); self.assertEqual({r['stop'] for r in d['rows'] if r['noticed'] == 'never'}, {'kept'}); c = READ('circuits.json')['health']
        for x in (f"{c['limit_three_leads']['sim_pF_per_m']:.0f} pF per metre", f"failed at {c['first_version_1_nF_limit_three_leads']['sim_pF_per_m']:.0f}", f"{c['healthy_30_kHz']['sim_high_V']:.2f} V", f"{c['broken_wire_three_leads_at_once']['sim_V']:.2f} V"): self.assertIn(x, f)
        for x in W.PARTS: m = re.search(r' ([UQD]\d+)', x); self.assertTrue(re.search(rf'\b{m[1]}\b', f) if m else x.lower() in f.lower() or x == '3.3 V rail', x)
        self.assertTrue(t.rstrip().split('\n## ')[-1].startswith('What this does not show'))

    def test_too_few_pins_on_the_small_processor(self): self.assertGreater(tables.pins(2), 42); self.assertLessEqual(tables.pins(2), 52); self.assertGreater(tables.pins(4), 52)


if __name__ == '__main__': unittest.main()
