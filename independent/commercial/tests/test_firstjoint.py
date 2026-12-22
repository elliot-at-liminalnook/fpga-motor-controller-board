"""The c1 noise test and the first joint's predictions: hand calculations, planted faults, and predictions that may not change. SPDX-License-Identifier: MIT"""
import copy, datetime, hashlib, json, math, re, subprocess, sys, tempfile, unittest
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from unittest import mock
from studies.firstjoint import expect as E, fooled as F, fake as K, noise as N, predict as P, rates, record as R, score as S
FJ = Path(N.__file__).resolve().parent; HASH = '92a8714ca10fd078d5eca1a62c70ec22f26ddab53ecd432bef5677932c0e8405'       # written here and in FIRSTJOINT.md on the day it was made


def said(codes, job='mix'): return K.verdict(codes, job)
def look(c): return N.look(c, K.FS, N.ma_per_code(40, .002))


class Hand(unittest.TestCase):
    def test_white_noise(self):
        """20 mA of white noise on each phase. By hand: torque axis 0.816 x 20 = 16.3 mA, so 20 'per phase' again. All of it counts as fast: 20/9.7 and 20/5."""
        r = N.judge([look(c) for c in K.make(3, fast=20, gains=(40,), seconds=8)[40]]); s = math.hypot(20, N.ma_per_code(40, .002) / math.sqrt(12))
        self.assertAlmostEqual(r['equal_low_ma'][0], s / 9.7, delta=.06 * s / 9.7); self.assertAlmostEqual(r['equal_high_ma'][0], s / 5, delta=.03 * s / 5); self.assertLess(r['slow_ma'], .06 * 20)
    def test_slow_noise(self):
        """12 mA of wander with a 100 Hz corner: 12 x sqrt(2/pi x atan(3)) = 10.7 mA lies below 300 Hz."""
        r = N.judge([look(c) for c in K.make(4, slow=12, fast=0, gains=(40,), seconds=12)[40]]); self.assertAlmostEqual(r['slow_ma'], 12 * math.sqrt(2 / math.pi * math.atan(3)), delta=.4)
    def test_code_size(self): self.assertAlmostEqual(N.ma_per_code(40, .002), 10.07, places=2); self.assertAlmostEqual(N.ma_per_code(20, .002), 20.14, places=2)
    def test_shared_noise_cancels(self):
        a, b = (N.judge([look(c) for c in K.make(5, slow=3, fast=6, shared=s, white_shared=s, gains=(40,), seconds=8)[40]]) for s in (0, 30)); self.assertAlmostEqual(a['equal_high_ma'][0], b['equal_high_ma'][0], delta=.1); self.assertAlmostEqual(b['shared_ma'], 30 * math.sqrt(2), delta=2)
    def test_one_dead_amplifier_does_not_hide_the_others(self):
        """By hand: with one phase silent the worst motor angle still sees the whole noise of the other two."""
        for q in range(3): self.assertAlmostEqual(np.linalg.eigvalsh(1.5 * N.CLARKE @ np.diag([i != q for i in range(3)]).astype(float) @ N.CLARKE.T)[-1], 1.)
    def test_the_plain_formula_counts_white_noise_twice(self):
        """SHAKE's formula with everything below 300 Hz as 'slow' gives sqrt(300/15000 + 0.98/9.7^2) = 0.174 of the noise. Counted once it is 0.103."""
        self.assertAlmostEqual(math.sqrt(.02 + .98 / 9.7**2) / (1 / 9.7), 1.69, places=2)
        r = [look(c) for c in K.make(3, fast=20, gains=(40,), seconds=8)[40]]; plain = math.sqrt(np.trace(np.mean([x['slow'] + (x['all'] - x['slow']) / 9.7**2 for x in r], 0)) / 2); self.assertAlmostEqual(plain / 20, .174, delta=.012)
    def test_heat(self):
        """10 A peak in 47 mOhm: 1.5 x 100 x 0.047 = 7.05 W. At 4.1 K/W 28.9 C, 32.6 with warmer copper. A second hold follows from the first alone."""
        self.assertAlmostEqual(P.heat(10, 4.1), 28.905 / (1 - .00393 * 28.905), places=6); self.assertAlmostEqual(P.second(P.heat(10, 4.1), 10, 14), P.heat(14, 4.1), places=6)
    def test_stop(self): self.assertAlmostEqual(P.stop_us(14.9), 14.9 + 17.875, places=3)              # 28.6 uH x 10 A / 16 V


class Verdicts(unittest.TestCase):
    """Whole sessions with a known answer. Every way of being fooled that we thought of keeps one case here."""
    def _is(self, want, word='', job='mix', **kw):
        r = said(K.make(11, runs=3, **({'seconds': 8.} | kw)), job); self.assertEqual(r['verdict'], want, r['why']); self.assertIn(word, ' '.join(r['why'])); return r
    def test_quiet(self): self._is('FINE AS IS', slow=2, fast=8)
    def test_noisy(self): r = self._is('CHANGE RESISTORS', slow=14, fast=20); self.assertLess(r['with_20_mohm_ma'], 2)
    def test_between(self): self._is('UNCLEAR', 'lies between', slow=7.5, fast=8)
    def test_shared(self): self._is('FINE AS IS', slow=2, fast=6, shared=30, white_shared=30)
    def test_hum(self): self._is('UNCLEAR', 'mains hum', slow=2, fast=6, hum=15)
    def test_other_tone(self):
        """The first version said CHANGE RESISTORS here: it knew only 50 and 60 Hz."""
        self._is('UNCLEAR', 'steady tone', slow=2, fast=6, tone=((137.3, 15.),))
    def test_loose_wire(self): self._is('UNCLEAR', 'loose', slow=2, fast=6, loose=40)
    def test_dead(self): self._is('UNCLEAR', 'dead', dead=1)
    def test_dead_amplifier(self): self._is('UNCLEAR', 'much quieter', slow=10, fast=30, numb=2)
    def test_clipped(self): self._is('UNCLEAR', 'clipped', fast=20, clip=2045 - 2048 + 2040)
    def test_clipped_in_the_middle(self):
        c = K.make(2, fast=60, runs=3, seconds=4.); c[40] = [np.clip(x, None, 2051) for x in c[40]]; r = said(c); self.assertEqual(r['verdict'], 'UNCLEAR'); self.assertIn('piles up', r['why'][0])
    def test_warming_up(self): self._is('FINE AS IS', slow=2, fast=6, heat=60)
    def test_hard_warming(self): self._is('UNCLEAR', 'the zero moved', slow=2, fast=6, heat=300, heat_s=30, seconds=12.)
    def test_copied(self):
        c = K.make(1, fast=9, runs=3, seconds=2.); c[40][0][:, 1] = c[40][0][:, 0]; self.assertIn('copied', ' '.join(said(c)['why']))
    def test_where_it_enters(self): self.assertEqual(self._is('FINE AS IS', fast=20, before=1.)['enters'], 'before the amplifier'); self.assertEqual(self._is('FINE AS IS', fast=20)['enters'], 'after the amplifier')
    def test_wrong_verdict_rates(self):
        """The tracked results: nothing firmly wrong. A bound counts only boards with a clear answer, each direction apart: the first report divided by sessions that could not be wrong."""
        t = json.loads((FJ / 'rates.json').read_text()); b = t['bounds_95']; self.assertEqual(t['wrong'], 0); self.assertEqual(t['sessions'], sum(n for _, n in rates.CASES.values())); self.assertLess(t['worst_size_error'], .06); self.assertNotIn('wrong_at_most_95', t)
        a, q, n = (b[k] for k in ('clear boards', 'quiet board called noisy', 'noisy board called quiet')); self.assertEqual(q['sessions'] + n['sessions'], a['sessions']); self.assertLess(a['sessions'], t['sessions'] - 90)
        for x in (a, q, n): self.assertAlmostEqual(x['wrong_at_most_95'], 1 - .05**(1 / x['sessions']))
        r = rates.one('noisy board', 0); self.assertEqual(rates.kind(r), 'right'); self.assertEqual(rates.kind(r | dict(said='FINE AS IS')), 'WRONG')


class Fooled(unittest.TestCase):
    """The five recipes with which a reviewer got a firm CHANGE RESISTORS for a quiet board, and two that then fooled the repaired rule. Each must fool the first rule and not this one."""
    CASES = {'tone at 1.5 Hz': lambda g, n: F.sine(g, n, 1.5, 15), 'tone that wanders': lambda g, n: F.wander(g, n, 120, 15, 5), 'tone of varying strength': lambda g, n: F.sine(g, n, 137, 18) * F.path(g, n, 3000), 'chatter': lambda g, n: F.rattle(g, n, 40, 60), 'tone at 7.3 kHz': lambda g, n: F.sine(g, n, 7313, 100),
             'wide rumble': lambda g, n: 21.6 * F.SHAPE * F.hum(g, n, 12.2, 3.6), 'lopsided chatter': lambda g, n: F.rattle(g, n, 40, 100, 1, .21)}
    def test_reviewers_cases(self):
        zero = lambda runs: ([(np.zeros((2, 2)),) * 2] * len(runs), 0.)
        for name, d in self.CASES.items():
            x = [look(c) for c in F.make(6, d, slow=2, fast=8, gains=(40,), seconds=8.)[40]]; now = N.judge(x); self.assertEqual(now['verdict'], 'UNCLEAR', name); self.assertTrue(now['why'])
            with mock.patch.object(N, 'humps', zero): first = N.judge([q | dict(shape=q['shape'] * 0) for q in x])
            self.assertEqual(first['verdict'], 'CHANGE RESISTORS', name)
    def test_size_of_a_hump_by_hand(self):
        """15 mA on one phase and minus half on the others: the torque axis carries 15 mA RMS, which is 15 x sqrt(1.5) = 18.4 'per phase if independent'."""
        r = N.judge([look(c) for c in F.make(6, self.CASES['tone that wanders'], slow=2, fast=8, gains=(40,), seconds=8.)[40]]); self.assertAlmostEqual(r['hump_ma'], 15 * math.sqrt(1.5), delta=.9); self.assertAlmostEqual(r['hump_hz'], 120, delta=15)
    def test_plain_noise_is_left_alone(self):
        for kw in (dict(slow=13, fast=20), dict(slow=13, fast=9, hz=10.), dict(fast=95)): r = N.judge([look(c) for c in K.make(8, gains=(40,), seconds=12., **kw)[40]]); self.assertEqual(r['verdict'], 'CHANGE RESISTORS', (kw, r['why'])); self.assertLess(abs(r['shape']), .3)
    def test_two_level_noise_by_hand(self):
        """Two equal levels: the fourth moment equals the second squared, so the excess is 1 - 3 = -2. A sine: 3/8 over 1/4, so -1.5."""
        self.assertAlmostEqual(N.shape(np.array([np.arange(100000) % 100 < 21] * 3).astype(float))[0][0], 1 / (.21 * .79) - 6, delta=.01); self.assertAlmostEqual(N.shape(np.array([np.arange(100000) % 100 < 21] * 3).astype(float))[3][0], .58 / math.sqrt(.21 * .79), delta=.01)
        n = 60000; t = np.arange(n) / K.FS; x = np.array([np.sign(np.sin(2 * np.pi * 5 * t + .1)), np.sin(2 * np.pi * 5 * t), np.random.default_rng(1).normal(0, 1, n)]); s = N.shape(x)[0]; self.assertAlmostEqual(s[0], -2, delta=.01); self.assertAlmostEqual(s[1], -1.5, delta=.01); self.assertAlmostEqual(s[2], 0, delta=.1)
    def test_tracked_results(self):
        t = json.loads((FJ / 'fooled.json').read_text()); self.assertEqual(t['sessions'], F.EACH * len(F.KINDS)); self.assertEqual(t['wrong'], len(t['misses'])); self.assertEqual(sum(v[b]['WRONG'] for v in t['cases'].values() for b in ('quiet', 'noisy')), t['wrong']); self.assertEqual(sum(v[b]['WRONG'] for v in t['cases'].values() if v['group'] == 'review' for b in ('quiet', 'noisy')), 0); first = json.loads((FJ / 'fooled_first_draw.json').read_text()); self.assertEqual((first['wrong'], first['sessions']), (2, 264))
    def test_one_recording_is_never_enough(self):
        a = dict(unit_id='x', made_utc='2027-01-01T10:00Z', runs=[dict(sha256='1')]); b = dict(unit_id='x', made_utc='2027-01-02T10:00Z', runs=[dict(sha256='2')]); no, ok = dict(verdict='CHANGE RESISTORS'), dict(verdict='FINE AS IS')
        self.assertEqual(N.both(a, no, b, no), ('CHANGE RESISTORS', [])); self.assertEqual(N.both(a, ok, b, ok)[0], 'FINE AS IS')
        for q, s in ((b, ok), (a, no), (b | dict(unit_id='y'), no), (b | dict(runs=a['runs']), no)): self.assertEqual(N.both(a, no, q, s)[0], 'UNCLEAR')


class OneVerdict(unittest.TestCase):
    """Failure seen on 2026-12-22: a quiet made-up c1 got FAIL from measurement.score and FINE AS IS from noise.py."""
    H = dict(made_utc='2026-12-22T00:00Z', made_by='simulation', unit_id='x', bus_v=12., control_hz=30000, shunt_ohm=.002)
    def test_only_the_newer_program_judges_a_c1(self):
        from measurement import fmt, plan, score
        c = K.make(7, slow=2, fast=14); self.assertEqual(N.score(c)['verdict'], 'FINE AS IS')
        with tempfile.TemporaryDirectory() as t: p = Path(t) / 'm.csv'; N.csv(self.H, c, p); rec = fmt.read(p); r = score.score(rec)
        self.assertEqual(r['verdicts'], dict(noise=score.NOT_HERE, zero=score.NOT_HERE, drift=score.NOT_HERE)); self.assertIn('studies.firstjoint.noise', r['problems'][0]); self.assertGreater(r['numbers']['band_a'], r['numbers']['limit_a'])
        self.assertEqual(plan.decide({'noise.noise': score.NOT_HERE, 'touch.works': 'FAIL', 'touch.insensitive': 'FAIL'})['reasons'][plan.REASONS[0]], 'open')        # never read as a pass or a fail
        for name in ('moteus-n1 x', 'moteus-c10', 'arc1'): rec.head['drive'] = name; self.assertEqual(score.score(rec)['verdicts']['noise'], 'FAIL', name)       # the very same file on another drive is still judged
        for name in ('moteus-c1', 'moteus-c1 2025-07-21', 'Moteus C1', 'moteus_c1'): rec.head['drive'] = name; self.assertEqual(score.score(rec)['verdicts']['noise'], score.NOT_HERE, name)
    def test_a_real_c1_recording_uses_up_no_look(self):
        from measurement import score
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / 'm.csv'; N.csv(self.H | dict(made_by='hardware'), K.make(7, slow=2, fast=14), p); log = score.HERE / 'attempts.jsonl'; was = log.read_bytes() if log.exists() else None
            q = subprocess.run([sys.executable, '-B', '-m', 'measurement.score', str(p)], cwd=score.HERE.parent, capture_output=True, text=True); self.assertEqual(q.returncode, 0, q.stderr); self.assertIn(score.NOT_HERE, q.stdout); self.assertNotIn('"FAIL"', q.stdout); self.assertEqual(log.read_bytes() if log.exists() else None, was)


class Money(unittest.TestCase):
    """Failure seen on 2026-12-22: the program still printed limits that SHAKE.md had withdrawn."""
    ROWS = dict(grip='Holding a grip', mix='Our mix of ten jobs', gram='One-gram steps')
    def table(self, text):
        L = [[x.strip() for x in l.strip('| \n').split('|')] for l in text.split('**Step 1. Record c1 noise**')[1].split('<!-- limit -->')[1].split('<!-- end -->')[0].strip().splitlines()]; usd = [int(re.search(r'\$([\d,]+)', x)[1].replace(',', '')) for x in L[0][1:]]; rows = {r[0]: r[1:] for r in L[2:]}
        return {j: {u: None if x == 'never' else float(x.removesuffix(' mA')) for u, x in zip(usd, rows[n], strict=True)} for j, n in self.ROWS.items()}
    def test_the_limits_are_those_of_shake(self):
        text = (P.REPO / P.D / 'topics/SHAKE.md').read_text(); self.assertEqual(N.MONEY, self.table(text)); self.assertNotEqual(N.MONEY, self.table(text.replace('11.5 mA', '11 mA')))      # and a changed table is noticed
    def test_what_it_prints(self):
        c = K.make(5, slow=14, fast=20); r = N.score(c); self.assertEqual((r['money'][50000], r['money'][200000]), ('never pays', 'pays above 7 mA: yes')); s = N.say(dict(made_by='simulation'), r); self.assertIn('your design time counts as a cost', s); self.assertNotIn('4.5 mA', s)


class SecondRecording(unittest.TestCase):
    def test_a_battery_needs_a_fuse_in_its_words(self):
        """The old words claimed a current limit, which no battery has. A bare 'battery' must not do."""
        self.assertEqual(sorted(R.WORDS.values()), ['bench supply', 'sealed battery'])
        for w, s in R.WORDS.items(): self.assertEqual('5 A fuse at plus' in w, s == 'sealed battery'); self.assertEqual('current limit set' in w, s == 'bench supply'); self.assertIn('no motor, terminals insulated', w)
        with self.assertRaisesRegex(R.Stop, 'only if it is true'): R.hardware('/nowhere', 'a', '/nowhere', '/nowhere', 'no motor, terminals insulated, battery')
        page = (P.REPO / P.D / 'topics/FIRSTJOINT.md').read_text(); [self.assertIn(w, page) for w in R.WORDS]
    def test_two_bench_recordings_do_not_confirm(self):
        a = dict(unit_id='x', made_utc='1', runs=[dict(sha256='1')], supply='bench supply'); b = dict(unit_id='x', made_utc='2', runs=[dict(sha256='2')], supply='bench supply'); no, ok = dict(verdict='CHANGE RESISTORS'), dict(verdict='FINE AS IS')
        v, why = N.both(a, no, b, no); self.assertEqual(v, 'UNCLEAR'); self.assertIn('sealed battery', why[0]); self.assertEqual(N.both(a, no, b | dict(supply='sealed battery'), no), ('CHANGE RESISTORS', [])); self.assertEqual(N.both(a, ok, b, ok), ('FINE AS IS', []))
    def test_a_wrong_folder_is_refused_in_words(self):
        with self.assertRaisesRegex(N.Refused, 'not a recording'): N.load('/nowhere')
    def test_advice_never_says_plain_battery(self):
        for f in ('noise.py', 'record.py'): self.assertNotRegex((FJ / f).read_text(), r'(try|on) a battery')
    def test_a_clean_copy_is_told_what_is_missing(self):
        """Failure seen: in a clean copy the first step ended in 'cp: cannot stat' and a traceback."""
        with mock.patch.object(R, 'EXE', Path('/nowhere')), self.assertRaises(SystemExit) as e: R.rehearse('/nowhere/x')
        self.assertIn('starter/try c1', str(e.exception)); self.assertIn('6 GB', str(e.exception))
        with tempfile.TemporaryDirectory() as t:
            d = Path(t) / 'studies/firstjoint/probe'; d.mkdir(parents=True); (d / 'build.sh').write_bytes((FJ / 'probe/build.sh').read_bytes()); q = subprocess.run(['bash', str(d / 'build.sh')], capture_output=True, text=True); self.assertEqual(q.returncode, 2); self.assertIn('starter/try c1', q.stderr); self.assertNotIn('cannot stat', q.stderr)


class Expect(unittest.TestCase):
    def test_a_slow_part_by_hand(self):
        """14 mA fast leaves room for 5.1 mA slow, 26 mA for only 1.3, 27 for none. The runs agree on both sides of that line."""
        self.assertAlmostEqual(E.most_slow(14), math.sqrt((.8915 * 6)**2 - (196 + 8.45) / 25) / .8915, delta=.02); self.assertEqual(E.most_slow(27), 0); q = json.loads((FJ / 'expect.json').read_text())['with_slow_noise']['boards']
        for k, v in q.items():
            m, s = (float(x.split()[0]) for x in k.split(', '))
            if abs(s - E.most_slow(m)) > .5: self.assertEqual(set(v['said']), {'FINE AS IS' if s < E.most_slow(m) else 'UNCLEAR'}, k)


class Bytes(unittest.TestCase):
    def test_round_trip_and_loss(self):
        c = np.random.default_rng(1).integers(0, 4096, (5000, 3)); raw = N.pack(c); x, lost = N.unpack(raw[3:]); np.testing.assert_array_equal(x, c[1:]); self.assertEqual(lost, 4)
        cut = raw[:7000] + raw[7003:]; x, lost = N.unpack(cut); self.assertEqual(len(x), 4999); self.assertLess(lost, 8)
        h = dict(control_hz=5000); self.assertIn('lost readings', ' '.join(N.bad(np.random.default_rng(1).normal(2048, 3, (4800, 3)).round(), 0, h, 1.))); self.assertIn('broken', ' '.join(N.bad(np.random.default_rng(1).normal(2048, 3, (5000, 3)).round(), 400, h, 1.)))
    def _session(self, d, **change):
        c = K.make(1, slow=2, fast=6, runs=3, seconds=1.); runs = []
        for g in c:
            for i, x in enumerate(c[g]): b = N.pack(x); (d / f'{g}-{i}.bin').write_bytes(b); runs.append(dict(file=f'{g}-{i}.bin', gain=g, gain_read_back=float(g), seconds=1., sha256=hashlib.sha256(b).hexdigest()))
        h = dict(board='c1', unit_id='a', made_utc='2026-12-22T00:00Z', made_by='a test', motor='none', bus_v=12., control_hz=30000, shunt_ohm=.002, rehearsal=True, runs=runs, fault_after=None) | change; (d / 'session.json').write_text(json.dumps(h)); return h
    def test_session_is_checked(self):
        with tempfile.TemporaryDirectory() as t:
            d = Path(t); self._session(d); h, c = N.load(d); self.assertEqual(sorted(c), [20, 40]); N.csv(h, c, d / 'x.csv')
            from measurement import fmt
            q = fmt.read(d / 'x.csv'); self.assertEqual(q.head['synthetic'], 'yes')
            for k, v, w in (('motor', 'mj5208', 'disconnected'), ('fault_after', 33, 'fault 33'), ('board', 'n1', 'c1'), ('shunt_ohm', .0005, 'resistors'), ('rehearsal', False, 'short')):
                self._session(d, **{k: v})
                with self.assertRaisesRegex(N.Refused, w): N.load(d)
            h = self._session(d); h['runs'][0]['gain_read_back'] = 40.; (d / 'session.json').write_text(json.dumps(h))
            with self.assertRaisesRegex(N.Refused, 'drive reports'): N.load(d)
            self._session(d); (d / '40-1.bin').write_bytes(b'Z' * 70000)
            with self.assertRaisesRegex(N.Refused, 'changed after'): N.load(d)


class Frozen(unittest.TestCase):
    """The comparison may not be bent afterwards."""
    @classmethod
    def setUpClass(c): c.p = json.loads((FJ / 'predictions.json').read_text()); c.t = tempfile.TemporaryDirectory(); c.d = Path(c.t.name); (c.d / 'r.csv').write_text('made up'); c.sha = hashlib.sha256(b'made up').hexdigest()
    @classmethod
    def tearDownClass(c): c.t.cleanup()
    def bench(self, day='2026-12-22T00:00:00+00:00', **v):
        after = (datetime.datetime.fromisoformat(self.p['made_utc']) + datetime.timedelta(seconds=1)).isoformat() if day == 'after' else day
        return dict(made_utc=after, made_by='a test', joint=self.p['joint'], sources={k: dict(file='r.csv', sha256=self.sha, made_utc=after) for k in v}, values=v)
    def judge(self, b, sha=HASH, *a, **k): return S.judge(b, sha, *a, root=self.d, **k)
    def test_hash(self):
        self.assertEqual(S.blind(HASH)['sha256'], HASH); self.assertIn(HASH, (P.REPO / P.D / 'topics/FIRSTJOINT.md').read_text())
        q = copy.deepcopy(self.p); q['blind']['play_rad']['high'] = .1; f = self.d / 'p.json'; f.write_text(json.dumps(q))
        with self.assertRaisesRegex(S.Refused, 'edited'): S.blind(HASH, f)
        q['sha256'] = P.digest(q); f.write_text(json.dumps(q))                          # edited and given a new, valid hash
        with self.assertRaisesRegex(S.Refused, 'another prediction'): S.blind(HASH, f)
    def test_refusals(self):
        with self.assertRaisesRegex(S.Refused, 'before'): self.judge(self.bench('2026-12-01T00:00:00+00:00', play_rad=[.006, .005, .007]))
        with self.assertRaisesRegex(S.Refused, 'future'): self.judge(self.bench('2999-01-01T00:00:00+00:00', play_rad=[.006, .005, .007]))
        b = self.bench('after', play_rad=[.006, .005, .007])
        with self.assertRaisesRegex(S.Refused, 'another joint'): self.judge(b | dict(joint='x'))
        with self.assertRaisesRegex(S.Refused, 'name the recording'): self.judge(b | dict(sources={}))
        for word, day in (('recorded before', '2020-01-01T00:00:00+00:00'), ('recorded after', '2998-01-01T00:00:00+00:00')):      # a reviewer got a recording of 2020 accepted: only the file's own date was read
            c = copy.deepcopy(b); c['sources']['play_rad']['made_utc'] = day
            with self.assertRaisesRegex(S.Refused, word): self.judge(c)
        c = copy.deepcopy(b); del c['sources']['play_rad']['made_utc']
        with self.assertRaisesRegex(S.Refused, 'date and time'): self.judge(c)
        c = copy.deepcopy(b); c['sources']['play_rad']['sha256'] = '0'
        with self.assertRaisesRegex(S.Refused, 'missing or changed'): self.judge(c)
    def test_marks(self):
        r = self.judge(self.bench('after', play_rad=[.006, .005, .007], stiffness_nm_rad=[90, 80, 100], heat_c=[70, 40, 100])); self.assertEqual((r['blind']['play_rad'], r['blind']['stiffness_nm_rad'], r['blind']['heat_c'], r['verdict']), ('inside', 'OUTSIDE', 'cannot tell', 'INPUTS WRONG')); self.assertIn('PRACTICE', r['evidence'])
    def test_narrow(self):
        """The gear is 'measured' from a simulated joint. The same joint survives, and one with twice the peak push proves the simulation wrong."""
        x = {k: v[1] for k, v in P.SPREAD.items()}; b = dict(gear={k: [v, v * .97, v * 1.03] for k, v in x.items()}, heat_1=[10, 30.], heat_2_amps=14); pred = copy.deepcopy(self.p); pred['narrow']['draws'] = 4; pred['simulator'] = P.files(); pred['sha256'] = P.digest(pred); f = self.d / 'n.json'; f.write_text(json.dumps(pred)); n = P.narrow(b, pred); self.assertTrue(all(s['useful'] for s in n['spans'].values()))
        n['made_utc'] = pred['made_utc']; n['sha256'] = P.digest(n); y = P.simulate(x); v = {k: [a, a * .98, a * 1.02] for k, a in y.items()} | dict(heat_2_c=[62, 60, 64]); go = lambda v, **k: self.judge(self.bench('after', **v), pred['sha256'], n, k.pop('sha', n['sha256']), path=f, **k)
        self.assertEqual(go(v)['verdict'], 'SURVIVED on this one joint'); r = go(v | dict(peak_push_n=[70, 68, 72])); self.assertEqual(r['verdict'], 'SIMULATION WRONG'); self.assertIn('contact law', ' '.join(r['then']))
        with self.assertRaisesRegex(S.Refused, 'narrow prediction was edited'): go(v, sha='0')
        self.assertIn('changed since', ' '.join(go(v, now_files=pred['simulator'] | {'openstack/twin/twin.cpp': 'x'})['then']))
        n['simulator'] = n['simulator'] | {'openstack/twin/twin.cpp': 'x'}; n['sha256'] = P.digest(n)
        with self.assertRaisesRegex(S.Refused, 'changed between'): go(v)
    def test_how_often_an_error_is_noticed(self):
        """24 joints from the published spread, not one with likely values. No false alarm; friction three times too high is NOT always caught, as the first report implied."""
        d = json.loads((FJ / 'detect.json').read_text()); n, J = d['noticed'], d['joints']; self.assertEqual(J, 24); self.assertLessEqual(n['nothing'], 1); self.assertGreater(n['friction three times'], J / 2); self.assertLess(n['friction three times'], J); self.assertLess(n['friction 1.7 times'], n['friction three times']); self.assertLess(n['torque 20 % low'], J / 2)
        for r in d['rows']: self.assertEqual(len(r['noticed']), len(n))
    def test_blind_ranges_are_ordered(self):
        for k, v in self.p['blind'].items(): self.assertTrue(v['low'] <= v['likely'] <= v['high'], k); self.assertTrue(v['then_change'] and v['basis'])


if __name__ == '__main__': unittest.main()
