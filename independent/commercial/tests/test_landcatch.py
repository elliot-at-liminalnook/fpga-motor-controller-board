"""Catching a leg that is landing: studies/landcatch. Hand sums, bookkeeping, honesty rules and the stored tables. SPDX-License-Identifier: MIT"""
import ctypes as C, hashlib, json, subprocess, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.landcatch import bounce, built, cost, fail, gait, hand, model as M, page, rough, step, study as S
R = M.HERE / 'results'
def load(n): return json.loads((R / n).read_text())


class Physics(unittest.TestCase):
    def test_hand_sums(self):
        rows = hand.cases(); self.assertEqual(len(rows), 10)
        for r in rows: self.assertLessEqual(r['off_percent'], r['allowed_percent'], r)
        self.assertEqual(rows, load('hand.json'))

    def test_energy_closes(self):
        for c in M.CONCEPTS:
            for k in (0, 1, 3, 4):
                ps = M.lanes('tune', range(3), 1.8, k, c); o = M.go(ps); e = [.5 * (p['MASS'] + .3) * 1.8**2 for p in ps]
                self.assertLess(float((o['O_ERR'] / e).max()), .005, (c, k))

    def test_half_the_step_changes_little(self):
        for c in ('windings + spring', 'windings + planned brake', 'crush block'):
            a, b = (M.go(M.lanes('tune', range(6), 1.8, 3, c, lambda p, m: p.update(H=h))) for h in (2e-5, 1e-5)); np.testing.assert_allclose(a['O_SMAX'], b['O_SMAX'], atol=1.5e-4); np.testing.assert_allclose(a['O_JPEAK'], b['O_JPEAK'], rtol=.04)

    def test_a_locked_brake_does_not_creep(self):
        """First model: smoothed friction let a held leg sink. Dry friction is now an impulse that can stop a motion but not reverse it."""
        p = M.nominal(.05, KIND=1, TFAULT=0., TDET=0., B_T0=0., B_T1=1e-3, B_F=343., TEND=2.); _, r = M.trace(p); s = r[:, 1]; self.assertLess(abs(s[-1] - s[len(s) // 2]), 1e-5)

    def test_a_locked_leg_can_hop(self):
        """'Still moving' was first counted as sinking. The trace showed the foot in the air: a caught leg on a springy foot jumps."""
        ps = M.lanes('tune', range(24), 1.2, 1, 'windings + planned brake', None, S.at(0)); o = M.go(ps); self.assertGreater(o['O_HOP'].max(), .010); self.assertEqual(int((o['O_STOP'] >= 0).sum()), 0); self.assertLess(M.verdict(o).tolist().count('sinks'), 3)


    def test_the_foot_plate_ends_after_22_mm(self):
        """The first round let the sprung foot sink without end, up to 38 mm, although its source allows 22. Planted here: a landing that needs more."""
        a, b = (M.go(M.lanes('tune', range(40), 3.0, 4, 'windings + rubber block', lambda p, m: p.update(P_STOP=x, H=4e-5), S.at(0))) for x in (0., 1e6)); self.assertGreater(1e3 * a['O_PLATE'].max(), 35); self.assertLess(1e3 * b['O_PLATE'].max(), 23.6); self.assertGreater(b['O_JPEAK'].max(), a['O_JPEAK'].max())

    def test_a_stronger_wrong_way(self):
        p, q = (M.lanes('tune', [0], 1.2, 3, 'nothing', lambda p, m: f and f(p, m))[0] for f in (None, rough.amps(140))); a, b = (M.trace(x, 1)[1] for x in (p, q)); k = int((p['TFAULT'] + .001) / p['H']); self.assertAlmostEqual(b[k, 6] / a[k, 6], 140 / 42, 6)


class Honest(unittest.TestCase):
    def test_nothing_acts_before_the_fault(self):
        for c in ('planned brake', 'windings + spring', 'windings + planned brake + crush block', 'second drive'):
            a, b = (M.lanes('tune', [1], 1.2, k, c)[0] for k in (0, 3)); a['TEND'] = b['TEND']; x, y = M.trace(a)[1], M.trace(b)[1]; n = int(b['TFAULT'] / b['H'] / 100); self.assertGreater(n, 3); np.testing.assert_array_equal(x[:n], y[:n])

    def slow_machine(self): return next(i for i in range(50) if M.machine('tune', i, 1.2)[1]['slow'] > .010)

    def first_difference(self, i, c, kind=3):
        """The time at which a leg with catch c first differs from the same leg without, every step compared."""
        a = M.lanes('tune', [i], 1.2, kind, 'nothing')[0]; b = M.lanes('tune', [i], 1.2, kind, c, lambda p, m: p.update(MROT=a['MROT'], TRAVEL=a['TRAVEL']))[0]; x, y = M.trace(a, 1)[1], M.trace(b, 1)[1]; self.assertEqual(len(x), len(y)); d = np.flatnonzero((x != y).any(1)); return b, x[d[0], 0] if len(d) else None

    def test_a_catch_waits_for_the_notice(self):
        """Brake and windings may use the wire that reports the fault, never the fault itself. The first version of this test compared every 2 ms on a machine with a quick notice, and a reviewer's planted bug got past it."""
        for c in ('windings', 'planned brake', 'windings + planned brake'):
            b, t = self.first_difference(self.slow_machine(), c); self.assertGreater(b['TDET'], .010); self.assertGreaterEqual(t, b['TFAULT'] + b['TDET'] - b['H']); self.assertLess(t, b['TFAULT'] + b['TDET'] + .032)

    def test_a_catch_that_sees_the_fault_is_caught(self):
        """The planted bug itself: the notice time left out of sim.c. The check above must then fail."""
        bad = M._src.replace('tn = t - p[TFAULT] - p[TDET]', 'tn = t - p[TFAULT]'); self.assertNotEqual(bad, M._src); keep = M.lib()
        with tempfile.TemporaryDirectory() as d:
            subprocess.run(['gcc', '-O1', '-shared', '-fPIC', '-x', 'c', '-o', d + '/bad.so', '-', '-lm'], input=bad.encode(), check=True); l = C.CDLL(d + '/bad.so'); l.run.argtypes = keep.run.argtypes; M.lib.__defaults__[0][0] = l
            try: b, t = self.first_difference(self.slow_machine(), 'windings')
            finally: M.lib.__defaults__[0][0] = keep
        self.assertLess(t, b['TFAULT'] + b['TDET'] - .005)

    def test_faults_cover_the_whole_landing(self):
        """No planting at flattering moments: the eight moments of every machine run from 10 ms before the touch to 150 ms after it, one in each eighth."""
        for i in range(20):
            _, m, _ = M.machine('score', i, 1.8); t = [S.at(j)(m) for j in range(S.MOMENTS)]; self.assertLess(t[0], .0101); self.assertGreater(t[-1], .1299); np.testing.assert_allclose(np.diff(t), .020)
            for j, x in enumerate(t): self.assertTrue(-.010 + .020 * j <= x <= .010 + .020 * j + 1e-12)
        t = [S.at(j)(M.machine('score', i, 1.8)[1]) for i in range(200) for j in range(S.MOMENTS)]; self.assertLess(min(t), -.009); self.assertGreater(max(t), .149); self.assertTrue(np.histogram(t, 16, (-.010, .150))[0].min() > 60)

    def test_what_counts_as_a_hit(self):
        o = dict(O_STOP=np.array([.1, .1, -1., -1.]), O_VSTOP=np.array([.31, .29, 0., 0.]), O_DRIFT=np.array([0, 0, .003, 0]), O_HOP=np.zeros(4), O_WANDER=np.zeros(4)); self.assertEqual(M.verdict(o).tolist(), ['hit', 'soft', 'sinks', 'held'])

    def test_every_machine_gets_its_own_part(self):
        k = [p['A_K'] for p in M.lanes('tune', range(60), 1.8, 0, 'rubber block')]; self.assertLess(min(k), .85 * M.SIZE['bump_k']); self.assertGreater(max(k), 1.15 * M.SIZE['bump_k'])
        k = [p['A_F1'] / fail.points('TR76-46')[0][1] for p in M.lanes('tune', range(60), 1.8, 0, fail.real('TR76-46'))]; self.assertLess(min(k), .55); self.assertGreater(max(k), 1.2)

    def test_exact_limits(self):
        self.assertAlmostEqual(S.limits(0, 200)[1], 1 - .025**(1 / 200), 9); self.assertAlmostEqual(S.limits(200, 200)[0], .025**(1 / 200), 9)

    def test_machines_are_counted_not_runs(self):
        r = S.worst('tune', range(4), 1.2, 1, 'nothing'); self.assertEqual((r['n'], len(r['worst']), r['runs']), (4, 4, 4 * S.MOMENTS)); self.assertEqual(sum(S.count(r)), 4)

    def test_streams_differ(self): self.assertEqual(len(set(M.SEED.values()) | set(M.RETIRED.values())), 6); self.assertNotEqual(M.machine('pick', 0, 1.2)[0]['MASS'], M.machine('score', 0, 1.2)[0]['MASS'])

    def test_a_broken_gear_defeats_everything_on_the_motor_side(self):
        for c in ('planned brake', 'windings', 'windings + planned brake', 'second drive'): self.assertEqual(S.count(S.worst('tune', range(6), 1.2, 4, c))[4], 6, c)
        self.assertEqual(S.count(S.worst('tune', range(6), 1.2, 4, 'crush block'))[4], 0)


class Stored(unittest.TestCase):
    def test_same_cliff_as_revision_e(self):
        r = load('reve_check.json'); self.assertLess(r['ours'][5] / 160, .15); self.assertLess(r['theirs'][5] / 160, .15)
        for a, b in zip(r['ours'], r['theirs']): self.assertLess(abs(a - b) / 160, .19)      # same shape; ours loses more of the late cuts because its leg stands 3 mm deeper

    def test_cost(self): self.assertEqual(cost.table(), load('cost.json'))

    def test_scored_once_with_frozen_sizes(self):
        """The sizes and both source files were written down before the first scoring run. Changing either means scoring on a new stream."""
        f = load('frozen.json'); self.assertEqual(f['size'], M.SIZE); h = lambda n: hashlib.sha256((M.HERE / n).read_bytes()).hexdigest(); self.assertEqual({k: h(k) for k in f['sha256']}, f['sha256']); self.assertEqual(set(f['sha256']), {'model.py', 'sim.c', 'fail.py'})
        rows = load('score.json'); self.assertEqual({r['concept'] for r in rows}, set(f['scored'])); self.assertEqual({(r['n'], r['runs']) for r in rows}, {(200, 1600)}); self.assertEqual(len(rows), 5 * 4 * 5)
        for r in rows: self.assertEqual(sum(r['count'].values()), 200); np.testing.assert_allclose([100 * x for x in S.limits(r['count']['hit'], 200)], r['hit_limits'], atol=.051); self.assertLess(r['err'] / (.5 * 8.4 * r['v']**2), .001)      # joules lost by the bookkeeping, against the landing's energy

    def test_a_scored_row_can_be_made_again(self):
        """Machines of a cheap row with hits, worked out anew: the very same machines must hit, not just 'not more'."""
        rows = page.index(load('score.json')); n = 0
        for c, v, k in (('planned brake', 1.2, 3), ('planned brake + rubber block', 3.0, 3)):
            r = S.worst('score', range(24), v, k, c, lambda p, m: p.update(H=4e-5)); want = [u for u in rows[c, v, k]['hits'] if u < 24]; self.assertEqual(r['hits'], want); self.assertLessEqual(max(r['leg']), rows[c, v, k]['leg'][1]); n += 0 < len(want) < 24
        self.assertGreater(n, 0)

    def test_the_step_does_not_change_the_verdicts(self):
        """The fold moves by some tenths of a millimetre between 40 and 10 us, more than first claimed (0.05 mm). What counts is that hardly any machine changes sides."""
        rows = load('step.json'); self.assertEqual({r['machines'] for r in rows}, {48}); self.assertEqual(len(rows), 18)
        for r in rows: self.assertLessEqual(r['verdicts_changed'], 1 if '+ rubber block' in r['concept'] and r['v'] == 3.0 else 0, r); self.assertLess(r['fold_diff_mm']['p99'], 1., r)
        t = page.DOC.read_text(); self.assertIn(f"changed {sum(r['verdicts_changed'] for r in rows)} of {sum(r['verdicts'] for r in rows):,} hit verdicts", t); self.assertIn(f"up to {max(abs(r['worst_leg_diff_percent']) for r in rows):.0f} %, and that of single machines by up to {max(r['leg_force_diff_percent'] for r in rows):.0f} %", t)
        r = step.compare('windings + rubber block', 2.4, range(3)); self.assertLess(r['fold_diff_mm']['most'], .5); self.assertEqual(r['verdicts_changed'], 0)

    def test_page_tables_are_the_stored_results(self): t = page.DOC.read_text(); self.assertEqual(page.fill(t), t)

    def test_catalogue_blocks(self):
        """The points read off the maker's pictures must give the energies the sheets state in words: TR93-57 50 J at about 31 mm, TS44-23 50 J at about 14 mm, rated energy reached before the curve ends."""
        for fam, x in (('TR', 31.), ('TS', 14.)):
            e, full, pts = fail.CURVE[fam]; self.assertLess(abs(fail.energy(pts, x) / 1e3 / 50 - 1), .05); self.assertGreater(fail.energy(pts, pts[-1][0]) / 1e3, e); self.assertLess(pts[-1][0], full)
        for n in fail.BLOCKS: a = fail.CURVE[n[:2]]; s = fail.BLOCKS[n][2] / (1e-3 * a[1]); self.assertAlmostEqual(fail.energy(fail.points(n), s * 1e-3 * a[2][-1][0]) / (fail.energy(a[2], a[2][-1][0]) / 1e3), fail.BLOCKS[n][0] / a[0], 6)
        x, f = fail.points('TR76-46')[0]; line = 2 * 34.5 / .046**2; self.assertAlmostEqual(line * x / f, .53, delta=.02); self.assertLess(fail.SPREAD[0], line * x / f)      # the first round's straight line lies inside the spread, near its soft end

    def test_joint_runs_kept_their_books(self):
        rows = load('on_joint.json')['rows']; self.assertEqual(len(rows), 32); self.assertLess(max(r['energy_err_J'] for r in rows), .05)

    def test_joint_gain_is_on_every_machine(self):
        rows = load('on_joint.json')['rows']; a, b = ({r['unit'][1]: r for r in rows if (r['name'] == 'planned brake') == x} for x in (True, False)); self.assertEqual(len(a), 16); self.assertEqual(set(a), set(b))
        for u in a: self.assertLess(b[u]['moved_mm'], .7 * a[u]['moved_mm']); self.assertLess(b[u]['gear_nm'], .8 * a[u]['gear_nm'])

    def test_soft_landing_does_not_save_the_brake(self):
        """Pencil: before the brake grips the motor folds the leg by about 35 mm (noticed after 2 ms) to 76 mm (after 17 ms), on top of the 20 to 40 mm it stood at. 65 mm is not enough, however softly it lands."""
        self.assertAlmostEqual(1e3 * gait.free_fold(.030, .2), .2 * 30 + 1e3 * M.G * .03**2 / 2 * 8 / (8 + M.nominal()['MROT']), 9); self.assertAlmostEqual(1e3 * gait.pushed_fold(.032, 0.), 35, delta=1); self.assertAlmostEqual(1e3 * gait.pushed_fold(.047, 0.), 76, delta=1)
        q = M.nominal(); f = q['MASS'] / (q['MASS'] + q['MROT']); p = hand.bare(.2, KIND=3, TDET=1., FMAX=q['FMAX'], TEND=.15); _, t = M.trace(p, 100); got = float(np.interp(.030, t[:, 0], t[:, 1])); self.assertLess(abs(got / gait.pushed_fold(.030, .2 * f, foot=.04) - 1), .06)
        for r in load('gait.json'):
            self.assertEqual(r['n'], 96)
            if r['concept'] == 'planned brake': (self.assertEqual if r['kind'] == 1 else self.assertGreater)(r['count']['hit'], 0)

    def test_the_set_one_would_fit(self):
        rows = load('built.json'); self.assertEqual({r['n'] for r in rows}, {200}); self.assertEqual({r['v'] for r in rows}, {1.2, 1.8, 2.4, 3.0, 3.6}); a = built.part(1.8, range(1000, 1003), (3,))[0]; b = page.index(rows)[built.NAME, 1.8, 3]; self.assertLessEqual(max(a['leg']), b['leg'][1]); self.assertLessEqual(S.count(a)[4], b['count']['hit'])

    def test_tuning_was_repeated_on_the_final_code(self):
        rows = load('tune.json'); self.assertEqual(len(rows), 2 * sum(map(len, S.TUNE.values()))); size, f = S.TUNE['spring + damper'][4]; r = S.worst('tune', range(24), 1.2, 3, f, lambda p, m: p.update(H=4e-5)); old = next(x for x in rows if (x['concept'], x['v'], x['size']) == ('spring + damper', 1.2, size)); self.assertEqual(S.count(r), old['wrong'])

    def test_numbers_in_the_text(self):
        t = page.DOC.read_text(); b = load('built.json'); s = load('score.json'); q = lambda v, k='block_J': max(r[k] if k == 'block_J' else r[k][1] for r in b if r['v'] == v); near = lambda x: f"{round(x, -1):,}"
        self.assertIn(f"at most {q(1.2)} J at 1.2 m/s and {q(3.0)} J at 3.0 m/s", t); self.assertIn(f"About {near(q(1.8, 'leg'))} N at 1.8 m/s, {near(q(3.0, 'leg'))} N at 3.0 m/s", t); self.assertIn(f"forces reached about {near(q(1.8, 'leg'))} N", t)
        self.assertEqual(sum(r['count']['hit'] for r in s if 'block' in r['concept'] and r['v'] <= 1.8) + sum(r['count']['hit'] for r in b), 0); self.assertIn(f"about {cost.table()['damper']['damper_life_h']:.0f} hours", t)
        self.assertEqual(sum(r['count']['hit'] for r in load('fail.json') if r['concept'].startswith('only') and r['v'] <= 1.8), 0)

    def test_worse_assumptions(self):
        """What the page says under 'When our own assumptions are too kind', and one cell worked out again."""
        t = page.DOC.read_text(); rows = load('rough.json'); self.assertEqual({r['n'] for r in rows}, {100}); d = page.index(rows); vs = sorted({r['v'] for r in rows}); self.assertEqual(vs, [1.2, 1.8, 2.4, 3.0]); self.assertEqual({r['concept'].split(' | ')[0] for r in rows}, set(rough.CASES)); c = lambda n, x: f'{n} | {x}'; near = lambda x: f"{round(x, -1):,}"
        for x in (page.FULL, 'damper + rubber block'): self.assertEqual(sum(r['count']['hit'] for r in rows if r['concept'].endswith('| ' + x) and (x == page.FULL or r['v'] <= 2.4)), 0, x)
        self.assertGreater(d[c('stiff foot, floor 4 x harder', 'windings + rubber block'), 1.8, 4]['count']['hit'], 0); self.assertGreater(d[c('140 A the wrong way', 'windings + rubber block'), 1.8, 3]['count']['hit'], 0)
        legs = [max(d[c(n, page.FULL), 1.8, k]['leg'][1] for k in (1, 3, 4)) for n in ('as scored', 'stiff foot', 'stiff foot, floor 4 x harder')]; self.assertIn(f"in the full set from about {near(legs[0])} to {near(legs[1])} N at 1.8 m/s, and to {near(legs[2])} N", t)
        n = {x: [sum(r['count']['hit'] for r in rows if r['concept'].endswith('| ' + x) and r['v'] <= v) for v in (1.8, 3.0)] for x in ('only TR76-46', 'windings + TR76-46', page.FULL)}; self.assertEqual(list(n.values()), [[0, 3], [0, 1], [0, 0]])      # 'the block alone 3 in the whole table and windings with the block 1'
        for k in (1, 3): f = lambda x: d[c('as scored', x), 1.8, k]['leg'][1]; self.assertLess(f('windings + TR76-46') / f('only TR76-46'), .56)      # 'roughly halves the force'
        n = c('stiff foot, floor 4 x harder', 'windings + rubber block'); r = rough.part(2.4, range(3000, 3005), ('stiff foot, floor 4 x harder',)); r = next(x for x in r if x['concept'] == n and x['kind'] == 4); self.assertEqual(r['hits'], [u for u in d[n, 2.4, 4]['hits'] if u < 3005]); self.assertGreater(len(r['hits']), 0)

    def test_the_brake_makes_caught_legs_bounce(self):
        d = page.index(load('bounce.json')); f = lambda c, k: d[c, 1.8, k]['count']['held']
        for k in (1, 3):
            for b in ('25 mm block', 'TR76-46'): self.assertLess(f('brake + windings + ' + b, k), 3); self.assertGreater(f('windings + ' + b, k), 20)
            self.assertGreater(f('brake 300 ms later + windings + TR76-46', k), 20)
