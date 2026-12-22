"""Checks for studies/telemetry: hand sums, vendor recorder code, a planted recorder fault, twin causes, tracked results."""
import json, os, subprocess as sp, sys, tempfile, unittest
from pathlib import Path
import numpy as np
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP)); RES = TOP / 'studies/telemetry/results'
load = lambda n: json.loads((RES / n).read_text())
rows = lambda: [json.loads(x) for x in (RES / 'rates.jsonl').read_text().splitlines()]


class Rates(unittest.TestCase):
    def test_serial_budget_by_hand(self):
        """A byte is 10 bits on the wire. Whatever exceeds the port's rate must be what was lost, within 2% of the bytes made."""
        steps = {'c1': 30000, 'n1': 20000, 'x1': 15000}                    # control steps per second in the emulator run
        for r in (r for r in rows() if r['kind'] == 'uart' and r['bytes']):
            hz = steps[r['board']]
            made = r['bytes_per_step'] * hz; can = r['real_baud'] / 10; want = max(0, 1 - can / made) * r['bytes']
            self.assertLess(abs(r['lost_bytes'] - want), .02 * r['bytes'], r)

    def test_serial_loses_three_fields_at_the_default_rate_and_none_at_3_Mbaud(self):
        u = [r for r in rows() if r['kind'] == 'uart' and r.get('bytes_per_step', 0) > 6]
        for r in u:
            if r['baud'] == 921600: self.assertGreater(r['lost_bytes'], .1 * r['bytes'])
            else: self.assertEqual((r['lost_bytes'], r['records_found']), (0, r['control_steps']))
        self.assertGreater(len(u), 9)

    def test_stream_stops_at_100_per_second(self):
        for r in (r for r in rows() if r['kind'] == 'stream'):
            want = 0 if r['asked_ms'] < 10 else 1000 / r['asked_ms']; self.assertLessEqual(abs(r['records'] - want), 1)

    def test_no_reply_before_its_question(self):
        """An early version counted a slow case's leftovers as the next case's replies."""
        for r in (r for r in rows() if r['kind'] == 'poll'): self.assertGreater(r['query_to_reply_us']['min'], 0); self.assertLessEqual(r['answered'], r['sent'])

    def test_bus_by_hand(self):
        """Three drives, one 16 B request and a 64 B reply each, worst case bit stuffing, one 100 us wait for the first reply."""
        from studies.telemetry import rates
        d = load('rates.json'); f = d['frame_us']; x = next(x for x in d['can_fd'] if x['drives'] == 3 and x['reply'].startswith('15') and not x['one_request_for_all'])
        self.assertAlmostEqual(x['wire_hz'], 1e6 / (3 * (f['16'] + f['64']) + rates.TURN), delta=2)
        # 1 Mbit/s for the 29 bit address part, 5 Mbit/s for the rest: 64 B alone is 512 / 5 = 102 us, so a frame must be longer
        self.assertGreater(f['64'], 102.4 + 29); self.assertLess(f['64'], 220)


class Vesc(unittest.TestCase):
    def test_recorder(self):
        from studies.telemetry import vesc_scope as v
        if not (v.SRC / 'motor/mc_interface.c').exists(): self.skipTest('vendor source not fetched')
        L = v.build(); s = np.array(v.capture(L, 750, 15, 30000, steps=60000)['steps'], float)
        self.assertEqual((int((s <= 0).sum()), int((s > 0).sum())), (750, 250)); self.assertEqual(set(np.diff(s)), {15.})
        # by hand: 750 samples of 15 steps at 30 kHz reach 375 ms back
        self.assertAlmostEqual(-s[0] / 30, 375, delta=1)
        # the review said a computer cannot stop this recorder and keep the past. Run on the maker's code, it can: mode 0, then one sample at a time
        f = v.frozen(L); self.assertEqual((f['samples'], f['breaks_in_order']), (1000, 1)); self.assertAlmostEqual(f['oldest_age_ms'], 500, delta=1); self.assertEqual(f, load('vesc_scope.json')['frozen_by_the_computer'])
        self.assertEqual(load('vesc_scope.json')['second_fault_2_s_later'], dict(kept_first=True, second_recorded=False))


class Tap(unittest.TestCase):
    """The recorder in the middle must not change the run, and must not contain a true value."""
    @classmethod
    def setUpClass(cls):
        from studies.telemetry import twins, faults
        from bench import bm
        cls.t, cls.f, cls.bm = twins, faults, bm
        try: bm.adapter('libmoteus')
        except Exception as e: raise unittest.SkipTest(f'bench not built: {e}')
        if not (bm.OUT / 'bm_run').exists(): raise unittest.SkipTest('bench not built')

    def test_changes_nothing(self):
        c, _ = self.t.base(); c = self.bm.merge(c, {'duration_s': .1}); x, e = self.f.record(c); self.assertFalse(e)
        with tempfile.TemporaryDirectory(dir=self.f.OUT) as d:
            out = []
            for name, ad in (('a', self.bm.adapter('libmoteus')), ('b', str(self.f.OUT / 'tap.so'))):
                Path(d, name + '.json').write_text(json.dumps({**c, 'adapter': ad}))
                sp.run([str(self.bm.OUT / 'bm_run'), f'{d}/{name}.json', '--out', f'{d}/{name}.out'], check=True, capture_output=True, env={**os.environ, 'BM_TAP_INNER': self.bm.adapter('libmoteus'), 'BM_TAP_OUT': f'{d}/t.bin'})
                s = json.loads(Path(d, name + '.out').read_text()); out.append({k: v for k, v in s.items() if isinstance(v, (int, float)) and 'wall' not in k and 'time' not in k and 'ns' not in k})
        self.assertEqual(out[0], out[1]); self.assertGreater(len(out[0]), 3)

    def test_twins(self):
        d = load('twins.json')
        self.assertLess(d['output_drag_vs_steady_push']['before_reversal']['difference_over_noise'], 2)
        self.assertGreater(d['output_drag_vs_steady_push']['after_reversal']['difference_over_noise'], 20)
        self.assertLess(d['all_currents_read_10pct_high_vs_everything_scaled']['whole']['difference_over_noise'], 2)
        self.assertGreater(d['all_currents_read_10pct_high_vs_everything_scaled']['control_without_the_disguise']['difference_over_noise'], 10)

    def test_a_payload_is_not_the_disguise(self):
        """The first report called the disguise 'a heavier load with a cooler winding'. That is a different case, and it shows."""
        c, _ = self.t.base(); A, B, plain = self.t.disguise(c, .25); P = self.t.payload(plain); w = slice(1500, 7500)
        self.assertNotEqual(B['mech']['rotor_j'], plain['mech']['rotor_j']); self.assertEqual(P['mech']['rotor_j'], plain['mech']['rotor_j'])
        self.assertGreater(self.t.compare(A, P, w)[0]['difference_over_noise'], 5)
        d = load('twins.json')['all_currents_read_10pct_high_vs_payload_and_winding_only']; self.assertGreater(d['closest_of_18']['difference_over_noise'], 5)

    def test_tracking_error_fault(self):
        """The first report ran moteus with this limit off and called its fault code nearly useless. A frozen encoder must now raise 49."""
        c, meta, _ = self.f.unit('development', 0); g = np.random.default_rng(4); c, tf = self.f.inject(c, meta, 'encoder_frozen', g); c = self.bm.merge(c, {'duration_s': round(tf + .2, 4)}); k = self.f.C['fault']
        x, e = self.f.record(c); self.assertFalse(e); self.assertEqual(x[:, k].max(), 0)
        x, e = self.f.record(self.f.limited(c, 1.)); self.assertFalse(e); self.assertEqual(x[:, k].max(), 49); err = np.abs(x[:, self.f.C['pos']] - x[:, self.f.C['cmd']])
        # by hand: the code comes when the error passes 1 rad of motor turn, within a millisecond of host steps
        self.assertLess(abs(int(np.argmax(x[:, k] > 0)) - int(np.argmax(err > 1.))), 60)

    def test_twin_again(self):
        """Run the disguise live for 0.25 s, and the same pair without it, which must be told apart."""
        c, _ = self.t.base(); A, B, plain = self.t.disguise(c, .25); w = slice(1500, 7500)
        self.assertLess(self.t.compare(A, B, w)[0]['difference_over_noise'], 2.5); self.assertGreater(self.t.compare(A, plain, w)[0]['difference_over_noise'], 5)


class Learner(unittest.TestCase):
    def test_trees_on_a_known_problem(self):
        from studies.telemetry.diagnose import Trees
        r = np.random.default_rng(1); X = r.normal(size=(600, 6)); y = (X[:, 0] > 0) * 2 + (X[:, 1] > 0); p = Trees(60, keep=.5).fit(X[:400], y[:400], 4).proba(X[400:]); self.assertGreater((p.argmax(1) == y[400:]).mean(), .85)
        q = Trees(60, keep=.5).fit(X[:400], r.permutation(y[:400]), 4).proba(X[400:]); self.assertLess((q.argmax(1) == y[400:]).mean(), .4)   # shuffled labels must score near one in four

    def test_linear_on_a_known_problem(self):
        from studies.telemetry.diagnose import linear
        r = np.random.default_rng(2); X = r.normal(size=(600, 6)); y = (X[:, 0] > 0) * 2 + (X[:, 1] > 0); self.assertGreater((linear(X[:400], y[:400], X[400:], 4, .1) == y[400:]).mean(), .85)

    def test_false_alarms_by_hand(self):
        """10% of healthy joints named faulty, every fault found: 1,000 recordings with 50 faults give 95 false names against 50 real."""
        from studies.telemetry.diagnose import triage
        t = triage(np.array([[90, 10], [0, 100]])); self.assertEqual((t['healthy_called_faulty'], t['faults_noticed'], t['faults_named_right']), (95, 50, 50))

    def test_moved_trigger_and_matched_sample_count(self):
        """A short window pressed 150 ms late cannot hold the onset. Moved to 0-75 ms late it must. The slow recorders must hold 200 samples."""
        from studies.telemetry import diagnose as D
        n = int((D.PRE + .4) * D.HZ); on = D.AT - int(.15 * D.HZ); s = {k: (np.arange(n) >= on).astype(float) for k in ['cmd'] + D.NOM['full']}; g = np.random.default_rng(0)
        for name, sees in (('full 2 kHz, 100 ms', False), ('full 2 kHz, 100 ms, onset inside', True)):
            rate, a, b, ex, base, _ = D.VIEWS[name]
            for u in (.001, .074): _, v = D.view(s, g, rate, a, b, ex, base, None, int((u - .15) * D.HZ) if sees else 0); self.assertEqual(v['pos'].min() == 0 and v['pos'].max() == 1, sees)
        for name in ('full 2 kHz, 100 ms', '200 samples over 400 ms', '200 samples over 700 ms'): rate, a, b, *_ = D.VIEWS[name]; self.assertEqual(len(np.arange(-a, b + 1e-9, 1e3 / rate)), 200, name)

    def test_reported_numbers_add_up(self):
        d = load('diagnosis.json')
        for label, q in d['sets'].items():
            for n, v in q['views'].items():
                m = np.array(v['confusion']); self.assertEqual(set(m.sum(1)), {q['units']['confirmation']}, n); self.assertAlmostEqual(np.trace(m) / m.sum(), v['accuracy'], places=3); self.assertTrue(v['ci95'][0] <= v['accuracy'] <= v['ci95'][1])
                t = q['trigger']; self.assertAlmostEqual(v['accuracy'] * m.sum(), v['noticed'] * t['noticed'] + v['unnoticed'] * t['by_hand'] + v['healthy'] * m[0].sum(), delta=1)
            self.assertGreater(q['views']['full 1 kHz, 400 ms']['accuracy'], 3 * d['chance'])
        self.assertEqual(d['sets']['first']['views']['full 1 kHz, 700 ms']['accuracy'], .906)        # the number first published must still come out
        c = d['sets']['limit']['drive_code']; self.assertGreater(sum(c[k]['raised'] for k in c if k != 'healthy'), .5 * sum(c[k]['of'] for k in c if k != 'healthy'))


if __name__ == '__main__': unittest.main()
