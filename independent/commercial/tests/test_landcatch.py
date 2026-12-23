"""Catching a leg that is landing: studies/landcatch. Hand sums, bookkeeping, honesty rules and the stored tables. SPDX-License-Identifier: MIT"""
import hashlib, json, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.landcatch import built, cost, fail, gait, hand, model as M, page, step, study as S
R = M.HERE / 'results'
def load(n): return json.loads((R / n).read_text())


class Physics(unittest.TestCase):
    def test_hand_sums(self):
        rows = hand.cases(); self.assertEqual(len(rows), 8)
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


class Honest(unittest.TestCase):
    def test_nothing_acts_before_the_fault(self):
        for c in ('planned brake', 'windings + spring', 'windings + planned brake + crush block', 'second drive'):
            a, b = (M.lanes('tune', [1], 1.2, k, c)[0] for k in (0, 3)); a['TEND'] = b['TEND']; x, y = M.trace(a)[1], M.trace(b)[1]; n = int(b['TFAULT'] / b['H'] / 100); self.assertGreater(n, 3); np.testing.assert_array_equal(x[:n], y[:n])

    def test_a_catch_waits_for_the_notice(self):
        """Brake and windings may use the wire that reports the fault, never the fault itself."""
        a = M.lanes('tune', [1], 1.2, 3, 'nothing')[0]; b = M.lanes('tune', [1], 1.2, 3, 'windings + planned brake', lambda p, m: p.update(MROT=a['MROT']))[0]; x, y = M.trace(a)[1], M.trace(b)[1]; n = int((b['TFAULT'] + b['TDET']) / b['H'] / 100); np.testing.assert_array_equal(x[:n], y[:n])

    def test_exact_limits(self):
        self.assertAlmostEqual(S.limits(0, 200)[1], 1 - .025**(1 / 200), 9); self.assertAlmostEqual(S.limits(200, 200)[0], .025**(1 / 200), 9)

    def test_machines_are_counted_not_runs(self):
        r = S.worst('tune', range(4), 1.2, 1, 'nothing'); self.assertEqual((r['n'], len(r['worst']), r['runs']), (4, 4, 4 * S.MOMENTS)); self.assertEqual(sum(S.count(r)), 4)

    def test_streams_differ(self): self.assertEqual(len(set(M.SEED.values())), 4); self.assertNotEqual(M.machine('pick', 0, 1.2)[0]['MASS'], M.machine('score', 0, 1.2)[0]['MASS'])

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
        f = load('frozen.json'); self.assertEqual(f['size'], M.SIZE); h = lambda n: hashlib.sha256((M.HERE / n).read_bytes()).hexdigest(); self.assertEqual((f['model'], f['sim']), (h('model.py'), h('sim.c')))
        rows = load('score.json'); self.assertEqual({r['concept'] for r in rows}, set(f['scored'])); self.assertEqual({(r['n'], r['runs']) for r in rows}, {(200, 1600)}); self.assertEqual(len(rows), 5 * 4 * 5)
        for r in rows: self.assertEqual(sum(r['count'].values()), 200); np.testing.assert_allclose([100 * x for x in S.limits(r['count']['hit'], 200)], r['hit_limits'], atol=.051); self.assertLess(r['err'] / (.5 * 8.4 * r['v']**2), .001)      # joules lost by the bookkeeping, against the landing's energy

    def test_a_scored_row_can_be_made_again(self):
        """Machines of a cheap row with hits, worked out anew: the slice must fit inside the stored whole."""
        rows = page.index(load('score.json')); r = S.worst('score', range(4), 1.8, 1, 'planned brake', lambda p, m: p.update(H=4e-5)); self.assertLessEqual(S.count(r)[4], rows['planned brake', 1.8, 1]['count']['hit']); self.assertLessEqual(max(r['leg']), rows['planned brake', 1.8, 1]['leg'][1]); self.assertGreater(S.count(r)[4], 0)

    def test_the_step_does_not_change_the_verdicts(self):
        """The fold moves by some tenths of a millimetre between 40 and 10 us, more than first claimed (0.05 mm). What counts is that hardly any machine changes sides."""
        rows = load('step.json'); self.assertEqual({r['machines'] for r in rows}, {48}); self.assertEqual(len(rows), 18)
        for r in rows: self.assertEqual(r['verdicts_changed'], 0, r); self.assertLess(r['fold_diff_mm']['p99'], 1., r)
        t = page.DOC.read_text(); self.assertIn(f"none of {sum(r['verdicts'] for r in rows):,} hit verdicts", t); self.assertIn(f"up to {max(abs(r['worst_leg_diff_percent']) for r in rows):.0f} %, and that of single machines by up to {max(r['leg_force_diff_percent'] for r in rows):.0f} %", t)
        r = step.compare('windings + rubber block', 2.4, range(3)); self.assertLess(r['fold_diff_mm']['most'], .5); self.assertEqual(r['verdicts_changed'], 0)

    def test_page_tables_are_the_stored_results(self): t = page.DOC.read_text(); self.assertEqual(page.fill(t), t)

    def test_catalogue_blocks(self): self.assertAlmostEqual(fail.stiffness('TR76-46'), 2 * 34.5 / .046**2, 6); self.assertGreater(fail.stiffness('TS35-19') / M.SIZE['bump_k'], 3)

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
        rows = load('built.json'); self.assertEqual({r['n'] for r in rows}, {200}); self.assertEqual({r['v'] for r in rows}, {1.2, 1.8, 2.4, 3.0}); a = built.part(1.8, range(1000, 1003), (3,))[0]; b = page.index(rows)[built.NAME, 1.8, 3]; self.assertLessEqual(max(a['leg']), b['leg'][1]); self.assertLessEqual(S.count(a)[4], b['count']['hit'])

    def test_tuning_was_repeated_on_the_final_code(self):
        rows = load('tune.json'); self.assertEqual(len(rows), 2 * sum(map(len, S.TUNE.values()))); size, f = S.TUNE['spring + damper'][4]; r = S.worst('tune', range(24), 1.2, 3, f); old = next(x for x in rows if (x['concept'], x['v'], x['size']) == ('spring + damper', 1.2, size)); self.assertEqual(S.count(r), old['wrong'])

    def test_numbers_in_the_text(self):
        t = page.DOC.read_text(); b = load('built.json'); s = load('score.json'); q = lambda v: max(r['block_J'] for r in b if r['v'] == v)
        self.assertIn(f"at most {q(1.2)} J at 1.2 m/s and {q(3.0)} J at 3.0 m/s", t); self.assertIn(f"up to {max(r['amps'] for r in s + b if r['v'] == 1.8)} A at 1.8 m/s", t)
        self.assertEqual(sum(r['count']['hit'] for r in s if 'block' in r['concept'] and r['v'] <= 1.8) + sum(r['count']['hit'] for r in b), 0); self.assertIn(f"about {cost.table()['damper']['damper_life_h']:.0f} hours", t)
        self.assertEqual(sum(r['count']['hit'] for r in load('fail.json') if r['concept'].startswith('only') and r['v'] <= 1.8), 0)
