"""Checks for studies/showdown: hand sums, planted faults, agreement with the full switched bench, and the quoted numbers.
SPDX-License-Identifier: MIT"""
import json, math, unittest
import numpy as np
from independent.commercial.studies.showdown import bridge, extra as X, final as F, show as S, tune as U

SLACK = dict(f0=0, f1=0, f0n=0, f1n=0, cog1=0, cog2=0, soff=0, sgain=0, snoise=0, gap=0, ecc=0, kterr=0, creep=0)
OPEN = dict(law=1, tD=0, tki=0, til=0, tcomp=0)          # request a force and never correct it
def hold(drive, finger, noise, force=1., T=.6, i=4, tD=0, **over):
    x = S.unit(finger, 'development', i); p = S.params(drive, x, dict(OPEN, tD=tD), 1., noise, 'gram', **{**SLACK, 'native': 0, **over}); r = S.sim(drive, p, T, [(0, force)], dec=1); assert not r['err'] and not r['fault'], r; w = r['t'] > .1; return x, r['F'][w], r['i'][w]


class Hand(unittest.TestCase):
    def test_force_by_hand(self):
        """Without friction, force = current x torque constant x ratio / 35 mm, and the drive delivers the request.
        Damping is on: without it the joint rings at 28 Hz and a 0.5 s average is still 1/(175 x 0.5) = 1.1% out. Damping adds nothing at rest."""
        for d in S.LIBS:
            for f, per in (('gl30', 7.522), ('cable', 5.714)):      # newtons per ampere by hand
                _, F_, i = hold(d, f, {}, T=1., tD=.02, kt=S.FINGERS[f]['kt'], inl=0, **{f'{a}{k}': 0 for a in 'og' for k in (1, 2, 3)}); self.assertAlmostEqual(F_.mean() / i.mean(), per, delta=.02); self.assertAlmostEqual(F_.mean(), 1., delta=.02)

    def test_noise_by_hand(self):
        """Independent noise in three phases is sqrt(2/3) as large on the torque axis. Slow noise passes the current loop whole. Fast noise is cut to
        the loop's band: a one-pole 1 kHz loop keeps sqrt(1571/15000) of white noise read 30,000 times a second."""
        for d, per, keep in (('moteus', 10.07, math.sqrt(1571 / 15000)), ('reve', 4.88, math.sqrt(1728 / 10000) / math.sqrt(75))):
            base = hold(d, 'gl30', {}, i=9)[2].std()
            fast = 1e3 * math.sqrt(hold(d, 'gl30', dict(fast=4.7), i=9)[2].var() - base**2); self.assertAlmostEqual(fast / (4.7 * per * .8165 * keep), 1, delta=.45, msg=(d, fast))
            slow = 1e3 * np.mean([hold(d, 'gl30', dict(slow=4.7), T=1.5, i=k)[2].std() for k in (4, 9, 14)]); self.assertAlmostEqual(slow / (4.7 * per * .8165), 1, delta=.2, msg=(d, slow))

    def test_shared_noise_by_hand(self):
        """Noise common to all three phases has no part on the torque axis: with a share s of the power common, sqrt(2/3 (1 - s)) of the phase value is left.
        A review pointed out that our runs had only independent noise, the harmful case."""
        axis = lambda **n: 1e3 * math.sqrt(np.mean([hold('moteus', 'gl30', n, T=1.5, i=k)[2].var() for k in (4, 9, 14)]))
        full = 4.7 * 10.07 * .8165; quiet = axis(); self.assertAlmostEqual(axis(slow=4.7, common=.5) / (full * math.sqrt(.5)), 1, delta=.2); self.assertLess(math.sqrt(max(0, axis(slow=4.7, common=1)**2 - quiet**2)), .05 * full)

    def test_octave_noise_by_hand(self):
        """Eight equal parts with corners spread evenly in octaves from 1 to 3,000 Hz, together 4.7 x 10.07 x sqrt(2/3) = 38.6 mA on the torque axis.
        The current loop takes away some of the fastest parts, and the undamped joint, which rings at 28 Hz, adds some: 20% either way, over 12 units."""
        self.assertAlmostEqual(1e3 * math.sqrt(np.mean([hold('moteus', 'gl30', dict(pink=4.7), T=1.5, i=k)[2].var() for k in range(4, 64, 5)])) / 38.6, 1, delta=.2)

    def test_late_commands_by_hand(self):
        """A request made at 10 ms with a 1 ms delay acts at 11 ms; with 4 ms more it acts at 15 ms."""
        x = S.unit('gl30', 'development', 4); p = S.params('moteus', x, OPEN, 1., {}, 'gram', **SLACK); at = []
        for lag in ([], [4000]):
            S.L('moteus'); S.set_lags(lag)
            try: q = S.sim('moteus', p, .05, [(0, 0), (.01, 0), (.01, 1), (.05, 1)], dec=1)
            finally: S.set_lags([])
            at.append(1e3 * q['t'][np.nonzero(q['u'] > .5)[0][0]])
        self.assertAlmostEqual(at[1] - at[0], 4, delta=.05); self.assertTrue(10.9 < at[0] < 12.1, at)

    def test_late_reading_by_hand(self):
        """At rest the all-low part of the cycle lets current fall by R i / L. Reading 10 us too old sees 6 mA too much at 0.13 A, so the drive gives 6 mA too little."""
        a, b = (hold('moteus', 'gl30', {}, late=t)[2].mean() for t in (0, 1e-5)); self.assertAlmostEqual(1e3 * (a - b), 1e3 * (.765 + .015) * b / 165e-6 * 1e-5, delta=1.)

    def test_matches_full_bench(self):
        """Mean force within 4%, current noise within 40% or 0.6 mA, against bench/ with every transistor edge solved."""
        for d, f, c in (('moteus', 'tendon', 4.7), ('reve', 'gl30', 4.7)):
            r = bridge.pair(d, f, c); self.assertNotIn('err', r); self.assertAlmostEqual(r['force'][0] / r['force'][1], 1, delta=.04); self.assertLess(abs(r['noise_ma'][0] - r['noise_ma'][1]), max(.6, .4 * r['noise_ma'][1]))


class Planted(unittest.TestCase):
    def test_wrong_amplifier_scale_is_refused(self):
        """Found on 2026-12-22: noise scaled for gain 20 while the firmware believed 40 doubled every current, and the force loop hid it."""
        x = S.unit('tendon', 'development', 4); p = S.params('moteus', x, OPEN, 1., {}, 'gram');
        with self.assertRaisesRegex(ValueError, '-14'): S.sim('moteus', dict(p, apc=.0201), .1, [(0, 1)])
        self.assertEqual(S.sim('moteus', dict(p, apc=3.3 / 4096 / .04, gain=20), .1, [(0, 1)])['err'], 0)

    def test_refused_rate_is_not_a_failed_trial(self):
        """At 20 kHz stock firmware puts its voltage out half a period early, which this simulator cannot do. It refused, and all 360 blocks were scored as failures. Now it stops."""
        l = S.L('moteus'); p = S.params('moteus', S.unit('gl30', 'development', 4), OPEN, 1., {}, 'gram', **SLACK)
        try:
            self.assertEqual(l.set_opt(b'pwm_hz', 20000.), 0)
            with self.assertRaisesRegex(ValueError, '-10'): S.sim('moteus', p, .05, [(0, 1.)])
            X.set_rate(20000); self.assertEqual(S.sim('moteus', p, .05, [(0, 1.)])['rate'], 20000)
        finally: X.set_rate(0)
        self.assertEqual(S.sim('moteus', p, .05, [(0, 1.)])['rate'], 30000)

    def test_score_edges(self):
        t = np.arange(0, 2.0, 1e-4); f = np.interp(t, *zip(*S.STAIR)); r = lambda e: [dict(err=0, fault=0, t=t, F=f + e, peak=1.1)]
        self.assertTrue(S.score('stair', r(.0049))[0]); self.assertFalse(S.score('stair', r(.0051))[0]); self.assertFalse(S.score('stair', r(.02 * np.sin(300 * t)))[0]); self.assertFalse(S.score('stair', [dict(r(0)[0], fault=33)])[0])
        g = [dict(err=0, fault=0, t=t, F=np.interp(t, *zip(*q)), peak=5) for q in S.JOBS['gram'][1]]; self.assertTrue(S.score('gram', g)[0]); self.assertFalse(S.score('gram', [g[0], g[0], g[2]])[0])

    def test_verdict_rule(self):
        self.assertEqual(F.verdict(-1, -3, 1), 'tie'); self.assertEqual(F.verdict(-9, -12, -6), 'Revision E better'); self.assertEqual(F.verdict(-4, -7, 1), 'unresolved')
        a = np.ones((3, 7, F.UNITS)); b = a.copy(); b[:, 0] = 0; d = F.paired(b, a); self.assertAlmostEqual(d[0], -100 / 7, places=6); self.assertAlmostEqual(d[1], d[2])

    def test_large_noise_hurts(self):
        """A drive with 30 codes of slow noise must fail the staircase that the quiet one passes."""
        law = U.load()[json.dumps(['moteus', ['fast', .6], .25, 'gl30', 'stair'])]['law']; g = lambda c: sum(S.trial('moteus', 'gl30', 'development', i, 'stair', law, .25, dict(slow=c))[0] for i in range(5)); self.assertGreaterEqual(g(.1), 4); self.assertEqual(g(30), 0)


class Records(unittest.TestCase):
    def test_streams_are_separate(self):
        self.assertEqual(len(set(S.SEED.values())), len(S.SEED)); a, b = (S.unit('gl30', s, 0) for s in ('development', 'final')); self.assertNotEqual(a['kt'], b['kt'])
        self.assertNotIn("'final'", (S.HERE / 'tune.py').read_text()); text = (S.HERE / 'extra.py').read_text(); search = text[text.index('def grade'):text.index('def searches')]; self.assertIn("'retune'", search); self.assertNotIn("'check'", search)

    def test_results_replay(self):
        """One stored block of 15 units, run again now, gives the same passes for each drive."""
        F.CHOSEN.update(U.load()); rows = {json.dumps(r['cell']): r for r in json.loads(F.OUT.read_text())['rows']}
        for c in (['moteus', ['slow', 2.1], .25, 'tendon', 'stair'], ['reve', ['slow', 2.1], .25, 'tendon', 'touch'], ['perfect', None, 1.0, 'gl30', 'squeeze']): self.assertEqual(F.do((c, 15))['ok'], rows[json.dumps(c)]['ok'][15:30])

    def test_extra_replay(self):
        """One stored block of the runs added after the review, for each drive and with late commands, gives the same passes now."""
        X.ready(stored=True); rows = json.loads(X.OUT.read_text())['runs']; law = {json.dumps(c['cell']): c['law'] for c in json.loads(X.OUT.read_text())['searches']}
        late = next(n for n in rows if 'late full image, 25' in n and n.startswith('bare'))
        for n, f, j in ((late, 'cable', 'gram@bare'), ('bare moteus slow 1 at 10 Hz', 'gl30', 'stair@bare'), ('five reve slow 0.6', 'tendon', 'touch')): self.assertEqual(''.join(map(str, X.score([n, f, j, 15])['ok'])), rows[n]['ok'][f'{f} {j}'][15:30], n)
        self.assertEqual({len(v) for r in rows.values() for v in r['ok'].values()}, {45}); self.assertGreater(len(law), 100)

    def test_scores_use_the_final_settings(self):
        """Found on 2026-12-22: blocks scored before their search had finished used old settings, and late commands seemed to cost 7 to 12 points for good."""
        X.ready(stored=True); rows = json.loads(X.OUT.read_text())['runs']; n = 'bare moteus late full image, 25 kHz new settings'; now = X.score([n, 'tendon', 'wave@bare', 0])['ok']
        self.assertEqual(''.join(map(str, now)), rows[n]['ok']['tendon wave@bare'][:15]); self.assertGreaterEqual(sum(now), 14); self.assertEqual(rows['bare moteus late full image, 25 kHz']['ok']['tendon wave@bare'].count('1'), 0)

    def test_searched_settings_come_from_the_tracked_file(self):
        """Found on 2026-12-22: the two replays above read build/, which Git ignores, so they failed on every fresh copy. While searching, a missing
        search must still stop the run and never fall back to stored settings."""
        from pathlib import Path
        from unittest import mock
        src, a = ['searched', 'moteus', dict(slow=1., slow_hz=10), .25], ('gl30', 'stair@bare', .25, dict(slow=1., slow_hz=10))
        try:
            with mock.patch.object(X, 'DIR', Path('/nowhere')):
                X.ready(stored=True); law = X.law_of(src, *a); self.assertEqual(law, next(c['law'] for c in json.loads(X.OUT.read_text())['searches'] if c['cell'] == [*src[1:], *a[:2]]))
                X.STORED.clear()
                with self.assertRaises(FileNotFoundError): X.law_of(src, *a)
        finally: X.STORED.clear()

    def test_corrected_findings(self):
        """What the report says after the review, from the stored passes."""
        from independent.commercial.studies.showdown import report as R
        t = R.load(); e = X.table(json.loads(X.OUT.read_text())['runs']); d = lambda a, b: F.paired(e[a], e[b])
        gap = [abs(v) - m for b in t for c, m in ((.6, 2.93), (2.1, 10.25), (4.7, 22.95)) for v in R.flips(R.curve(t[b], 'slow', .25, ref=c))]; self.assertTrue(.5 < min(gap) and max(gap) < 8, gap)      # noisier than Revision E by 1 to 7 mA
        for b in ('five', 'bare'):
            self.assertEqual(F.verdict(*d(f'{b} moteus slow 0.6', f'{b} reve slow 0.6')), 'tie'); self.assertEqual(F.verdict(*d(f'{b} moteus slow 1.5', f'{b} reve slow 0.6')), 'Revision E better')
            self.assertEqual(F.verdict(*d(f'{b} moteus slow 1 all shared', f'{b} reve slow 0.6')), 'tie'); self.assertEqual(F.verdict(*d(f'{b} moteus fast 9.4 new settings', f'{b} reve fast 0.6')), 'Revision E better')
            for w in ('in drive', 'in helper'): self.assertGreater(d(f'{b} same settings moteus damping {w}', f'{b} same settings reve damping {w}')[1], 0)
        for k in json.loads(X.LAGS.read_text())['lists']:
            if f'bare moteus late {k} new settings' in e: self.assertGreater(d(f'bare moteus late {k} new settings', 'bare moteus fast 0.6')[1], -5, k)
        self.assertLess(d('bare moteus late stock, 30 kHz', 'bare moteus fast 0.6')[2], -5)      # without a new search
        self.assertLess(d('bare moteus slow 0.6 at 10 Hz', 'bare reve slow 0.6 at 10 Hz')[0], -10); self.assertGreater(d('bare moteus slow 0.6 at 10 Hz new settings', 'bare reve slow 0.6 at 10 Hz')[0], -5)

    def test_late_commands_come_from_the_image_study(self):
        """delays.json is extra delay over stock's typical reply, from the runs of the image study."""
        a = json.loads(X.LAGS.read_text()); q = json.loads((S.TOP / 'studies/image/results/delays.json').read_text()); r = [x for r in q['rows'] if r['image'] == 'stock' and r['pwm_arg'] == 30000 for x in r['delays_us']]
        self.assertEqual(a['images'], q['images']); self.assertAlmostEqual(float(np.median(r)), a['typical_stock_reply_us']); self.assertEqual(a['lists']['stock, 30 kHz'], [int(max(0, x - np.median(r))) for x in r])

    def test_report_numbers(self):
        """Every table in SHOWDOWN.md is what the stored results give now."""
        from independent.commercial.studies.showdown import report as R
        text = R.DOC.read_text(); used = 0
        for name, body in R.tables().items():
            if f'<!-- {name} -->' in text: used += 1; self.assertIn(f'<!-- {name} -->\n{body}\n<!-- end -->', text, name)
        self.assertEqual(used, text.count('<!-- end -->')); self.assertGreaterEqual(used, 18)

    def test_headline(self):
        """The three sentences the report rests on, from the stored passes."""
        from independent.commercial.studies.showdown import report as R
        t = R.load(); v = lambda b, l, m, r: F.verdict(*F.paired(t[b][('moteus', m, l, '')], t[b][('reve', r, l, '')]))
        for b in (False, True):
            self.assertEqual(v(b, .25, ('fast', 2.1), ('fast', .6)), 'tie'); self.assertEqual(v(b, .25, ('slow', 1.), ('slow', .6)), 'Revision E better')
            self.assertEqual(v(b, .25, ('slow', 1.), ('slow', 2.1)), 'tie'); self.assertTrue(6 < R.flips(R.curve(t[b], 'slow', .25))[0] < 9)


if __name__ == '__main__': unittest.main()
