"""The fresh-copy tools: skipped suites are seen, planted faults are found, and the three-command comparison is right.
SPDX-License-Identifier: MIT. Run from the repository root: python3 -B -m unittest independent.commercial.tests.test_fresh"""
import json, math, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.fresh import audit, suites

HERE = Path(audit.HERE)


class Runner(unittest.TestCase):
    ALL = "test_a (x.A.test_a) ... skipped 'not built'\ntest_b (x.A.test_b) ... skipped 'not built'\n\nRan 2 tests in 0.001s\n\nOK (skipped=2)\n"

    def test_a_suite_that_skips_everything_is_not_a_pass(self):
        r = suites.read(self.ALL); self.assertEqual((r['ran'], r['skipped'], r['reasons']), (2, 2, {'not built': 2})); self.assertEqual(suites.verdict(r), 'NOTHING TESTED')

    def test_known_verdicts(self):
        v = lambda t: suites.verdict(suites.read(t))
        self.assertEqual(v('Ran 3 tests in 1s\n\nOK\n'), 'pass'); self.assertEqual(v('Ran 3 tests in 1s\n\nOK (skipped=1)\n'), 'part')
        self.assertEqual(v('Ran 3 tests in 1s\n\nFAILED (failures=1, skipped=1)\n'), 'FAIL'); self.assertEqual(v(''), 'FAIL')
        self.assertEqual(v('Ran 0 tests in 0s\n\nNO TESTS RAN\n'), 'FAIL')

    def test_every_suite_file_is_found(self):
        n = suites.find(); self.assertIn('tests.test_fresh', n); self.assertIn('external.motors.test_motors', n); self.assertEqual(len(n), len(set(n)))


class Audit(unittest.TestCase):
    def kinds(self, name, text): return [k for k, _, _ in audit.findings(name, text)]

    def test_planted_faults_are_found(self):
        home = '/ho' + 'me/someone/'; mit = '# SPDX-License-Identifier: MIT\n'
        self.assertEqual(self.kinds('a/x.py', mit + f"B = '{home}boost'\n"), ['personal path'])
        self.assertEqual(self.kinds('a/x.py', mit + "G = 'build/bazel/" + 'a' * 32 + "/external'\n"), ['folder named after one checkout'])
        self.assertEqual(self.kinds('a/x.py', 'print(1)\n'), ['no licence line']); self.assertEqual(self.kinds('a/x.py', mit), [])
        self.assertEqual(self.kinds('a/x.md', f'cd {home}repo\n'), ['personal path'])

    def test_stored_audit_and_size(self):
        a = json.loads((HERE / 'audit.json').read_text()); self.assertEqual(a['over_5_MB'], {}); now = audit.audit()
        self.assertEqual(now['over_5_MB'], {}, 'a file over 5 MB would be committed'); self.assertLess(now['bytes'], 100e6)

    def test_our_own_files_are_clean(self):
        for f in [*HERE.glob('*.py'), *HERE.glob('*.sh'), HERE.parents[1] / 'README.md']:
            if f.stat().st_size: self.assertEqual([x for x in audit.findings(f'x/{f.name}', f.read_text()) if x[0] != 'personal path' or f.name != 'audit.py'], [], f.name)


class Compare(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        from independent.commercial.studies.fresh import compare as c
        cls.c = c; cls.built = all((c.T.OUT / f'task_{x}.so').exists() for x in ('moteus', 'reve_small', 'smoke'))

    def test_chance_by_hand(self):                      # 5 units differ, all one way: 2 x (1/2)^5 = 0.0625
        p, q, x = self.c.chance([1] * 5 + [1] * 3, [0] * 5 + [1] * 3); self.assertEqual((p, q), (5, 0)); self.assertAlmostEqual(x, .0625)
        self.assertEqual(self.c.chance([1, 1], [1, 1])[2], 1.)

    def test_settings_are_the_recorded_ones(self):
        lw, _ = self.c.settings('force', 'tendon', 'pad', 'moteus, own task loop'); self.assertEqual(lw['sensor'], 'ads1220_1k'); self.assertEqual(lw['fv'], 3000.)
        with self.assertRaises(SystemExit): self.c.settings('force', 'tendon', 'pad', 'no such drive')

    def test_motor_current_by_hand_and_recorded_result(self):
        if not self.built: self.skipTest('run studies/fresh/setup.sh')
        T, D = self.c.T, self.c.D                       # frictionless finger: current = force x arm / (gear x torque constant)
        x = T.unit('force', 'x_bare', 'confirmation', 0); lw, thr = self.c.settings('force', 'x_bare', 'none', 'Revision E, 400 ns')
        lib, _, kw, _, _ = D.setup('Revision E, 400 ns', 'force', 'x_bare'); r = T.bench(lib, x, T.law('force', 'x_bare', x=x, thr=thr, **lw), **kw)
        s = r['t'] - T.T0; w = (s > .4 * 3 + .2) & (s <= .4 * 3 + .4)      # the 1 N level
        hand = float(r['F'][w].mean()) * .035 / (10 * x['kt']); self.assertAlmostEqual(hand, .175, delta=.005)     # 1 N x 0.035 m / (10 x 0.02 N.m/A)
        self.assertAlmostEqual(float(r['i'][w].mean()), hand, delta=.02 * hand)
        self.assertGreater(abs(float(r['i'][w].mean()) - hand * 7 / 10), .02 * hand)                             # a wrong gear ratio would be caught

    def test_newer_settings_are_the_same_for_both_drives_and_only_for_their_task(self):
        v = self.c.VARIANT; self.assertEqual(v['moteus, newer settings'][2], v['Revision E, newer settings'][2]); self.assertEqual(self.c.NEWER['law']['ki'], 235.24733374558397)
        with self.assertRaises(SystemExit): self.c.variant(('force', 'cable', 'pad'), 'moteus, newer settings', 0)

    def test_newer_settings_reach_the_controller(self):    # joint 53 of the stored run: the first settings fail or do worse there
        if not self.built: self.skipTest('run studies/fresh/setup.sh')
        rows = {(r['drive'], r['first']): r for r in json.loads((HERE / 'ranked.json').read_text())['rows']}; old, new = (rows[n, 48]['err'] for n in ('moteus, own task loop', 'moteus, newer settings')); k = max(range(48), key=lambda i: old[i] - new[i])
        got = self.c.compare('force/tendon/pad', ['moteus, newer settings'], 1, first=48 + k)['moteus, newer settings'][0]; self.assertAlmostEqual(got['err'], new[k], places=3); self.assertGreater(old[k], got['err'] + 1)

    def test_stored_ranking_and_what_the_documents_say(self):
        rows = {(r['drive'], r['first']): r for r in json.loads((HERE / 'ranked.json').read_text())['rows']}; ok = lambda n: rows[n, 48]['ok']; t = (audit.ROOT / 'docs/independent-commercial/topics/FRESH.md').read_text()
        for a, b, p in (('moteus, own task loop', 'Revision E, 400 ns', '0.0063'), ('moteus, finest range', 'Revision E, 400 ns', '0.00098'), ('moteus, newer settings', 'Revision E, newer settings', '1'), ('moteus, newer settings, coarse range', 'Revision E, newer settings', '0.5')):
            x, y = ok(a), ok(b); self.assertEqual((len(x), len(y)), (48, 48)); m = lambda n: f"{np.median(rows[n, 48]['err']):.2f}"
            self.assertIn(f'| {sum(x)} of 48 | {sum(y)} of 48 | {m(a)} against {m(b)} | {p} |', t); self.assertEqual(f'{self.c.chance(x, y)[2]:.2g}', p)

    def test_readme_command_names_exist(self):
        import re, shlex
        t = (HERE.parents[1] / 'README.md').read_text(); names = [n for line in re.findall(r'compare (force/\S+ .*?)`?$', t, re.M) for n in shlex.split(line.split('`')[0])[1:] if n != './mine.so']; self.assertGreaterEqual(len(names), 3)
        for n in names: self.assertIn(n, set(self.c.VARIANT) | set(self.c.D.DRIVES))

    def test_controller_of_your_own_runs(self):
        if not self.built: self.skipTest('run studies/fresh/setup.sh')
        so = str(self.c.bm.OUT / 'smoke.so'); r = self.c.compare('force/x_bare/none', [so], 1)[so][0]; self.assertTrue(math.isfinite(r['err'])); self.assertLess(r['err'], 60)


class Report(unittest.TestCase):
    def test_table_matches_the_stored_runs(self):
        t = (audit.ROOT / 'docs/independent-commercial/topics/FRESH.md').read_text(); r = json.loads((HERE / 'runs.json').read_text())['runs']
        for k in ('bare0', 'clone1', 'clone2', 'reviewer', 'clone3', 'main_folder', 'clone4', 'clone5', 'main_folder2'):
            v = r[k]['verdicts']; cells = [r[k]['suites'], v.get('pass', 0), v.get('part', 0), v.get('NOTHING TESTED', 0), v.get('FAIL', 0)]; self.assertEqual(sum(cells[1:]), cells[0])
            self.assertIn('| ' + ' | '.join(map(str, cells)) + ' |', t)
        self.assertEqual({n for k in ('clone4', 'main_folder2') for n in r[k]['failed']}, {f'tests.test_{x}' for x in ('shake', 'stopspec', 'falsestop', 'firstjoint')})      # the four the text names, all passing when run again
        self.assertLessEqual({n for k in ('clone4', 'main_folder2') for n in r[k]['failed']}, set(r['main_folder2_again']['names'])); self.assertEqual(r['main_folder2_again']['failed'], [])


if __name__ == '__main__': unittest.main()
