"""The short way from a fresh copy to the virtual joint, its pages, and 25 published numbers. SPDX-License-Identifier: MIT

It does not download or compile anything: that was done by hand in a closed-off copy, and results/clean.json holds the log. The two tests that run the
joint are skipped when the drive program is not built. Hand calculation and simulation must agree within 10%."""
import json, re, subprocess as sp, sys, tempfile, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]; ROOT = TOP.parents[1]; sys.path.insert(0, str(ROOT))
from independent.commercial.studies.fresh2 import again, fix_paths, licences, published, start, watch
HERE = TOP / 'studies/fresh2'; DOC = ROOT / 'docs/independent-commercial'; PAGE = DOC / 'topics/USEIT.md'; LIB = TOP / 'build/joint/image/joint_x1.so'
STORED = json.loads((HERE / 'results/watch.json').read_text()); CLEAN = json.loads((HERE / 'results/clean.json').read_text()); NUM = json.loads((HERE / 'results/numbers.json').read_text()); AGAIN = json.loads((HERE / 'results/again.json').read_text())
MINE = [*HERE.glob('*.py'), *HERE.glob('results/*'), TOP / 'README.md', TOP / 'NOTICE.md', PAGE, Path(__file__)]


def table(name): return re.search(rf'<!-- table {name} -->\n(.*?)<!-- end -->', PAGE.read_text(), re.S)[1]


class Start(unittest.TestCase):
    def test_package_check_works_in_a_new_interpreter(self):
        """The first try on a fresh copy died here: importlib.util was not imported."""
        r = sp.run([sys.executable, '-B', '-c', 'import runpy;print(type(runpy.run_path("independent/commercial/studies/fresh2/start.py")["missing"]()).__name__)'], cwd=ROOT, capture_output=True, text=True); self.assertEqual(r.stdout.strip(), 'list', r.stderr)

    def test_each_missing_package_is_named(self):
        self.assertEqual(start.missing(lambda c: None, lambda p: False, lambda m: False), ['gcc', 'git', 'patch', 'diffutils', 'python-numpy', 'python-scipy', 'fmt', 'boost'])
        self.assertEqual(start.missing(lambda c: c, lambda p: True, lambda m: True), [])

    def test_guides_install_what_the_script_wants(self):
        for t in (PAGE.read_text(), (TOP / 'README.md').read_text()):
            for p in start.missing(lambda c: None, lambda p: False, lambda m: False): self.assertIn(p, t)

    def test_sources_are_the_locked_ones(self):
        for n in start.NEED: self.assertRegex(start.locked()[n][1], r'^[0-9a-f]{40}$')

    def test_clean_run_gave_the_stored_stop(self):
        pages = (PAGE.read_text(), (TOP / 'README.md').read_text()); c, b, f = (CLEAN[k] for k in ('small_copy', 'busy_day', 'full_copy'))
        for x in (c, b, CLEAN['repaired_copy']): self.assertEqual(x['exit_code'], 0); self.assertAlmostEqual(x['moved_mm'], STORED['frozen']['moved_mm'], delta=.5)
        for x in (c, b): self.assertLess(x['total_s'], 900)
        self.assertAlmostEqual(b['minutes_shown'], b['total_s'] / 60, delta=.51); self.assertEqual(set(f['exit_codes']), {0})
        for t in pages: self.assertIn(f"{c['total_s']} seconds", t); self.assertIn(f"{b['minutes_shown']} minutes", t)
        s = CLEAN['every_suite']; self.assertEqual(s['passed'] + s['passed_with_skips'] + s['failed'], s['suites']); self.assertEqual(sum(map(len, s['failed_because'].values())), s['failed'])
        self.assertIn(f"{s['suites'] - s['failed']} of {s['suites']} suites had no failure. {s['passed_with_skips']} of those skipped", pages[1]); self.assertIn(f"{CLEAN['faults_played_from_the_small_copy']['listed']} faults", pages[0])
        self.assertIn(f"{c['git_mb'] + c['files_mb']} MB in all", pages[0]); self.assertIn(f"{c['git_mb_when_the_server_ignores_the_filter'] + c['files_mb']} MB", pages[0]); self.assertIn(f"about {c['later_runs_s']} s", pages[0])


class Watch(unittest.TestCase):
    def test_numpy_true_can_be_stored(self):
        """--save failed on NumPy's own kind of true."""
        import numpy as np
        class A: t_fault = 0.; trace = {'t': np.arange(2.), 'j0.q': np.zeros(2), 'j0.qd': np.ones(2)}; log = [(0., 0, 'x')]; label = ''
        json.dumps(watch.numbers(A, A, {'held': np.bool_(True), 'mm': np.float64(1)}, {}, 'other', 'lower'))

    def test_hand_calculation_against_an_exact_case(self):
        """No gravity, no friction, instant grip: v squared over twice the slowing. 10 rad/s, 100 rad/s2, 0.4 m gives 200 mm."""
        m = dict(joint=dict(gear=dict(ratio=1, fric_fixed_nm=0, fric_load=0), motor=dict(rotor_j=0)), load=dict(j=1, gravity_nm=0, hand_m=.4), brake=dict(grip_s=0, nm=100)); self.assertAlmostEqual(watch.by_hand(m, 10, 0), 200)
        m['brake']['grip_s'] = .01 / .88; self.assertAlmostEqual(watch.by_hand(m, 10, 0), 240)

    def test_stored_run_agrees_with_the_hand_calculation(self): self.assertLess(abs(STORED['by_hand_mm'] / STORED['frozen']['moved_mm'] - 1), .10)

    @unittest.skipUnless(LIB.exists(), 'the drive program is not built: studies/fresh2/start.py')
    def test_run_again(self):
        a, b, x, y = watch.play(); d = watch.numbers(a, b, x, y, watch.FAULT, watch.JOB)
        self.assertTrue(x['held']); self.assertLess(abs(d['by_hand_mm'] / x['moved_mm'] - 1), .10); self.assertAlmostEqual(x['moved_mm'], STORED['frozen']['moved_mm'], delta=1, msg='the joint has changed: run watch --save and write USEIT.md again')
        self.assertEqual([e[1] for e in d['events']], [e[1] for e in STORED['events']])

    def test_a_moment_after_the_job_is_refused(self):
        """`--job short` at the usual 0.75 s once ended in a NumPy error: that job is over by then."""
        with self.assertRaisesRegex(SystemExit, 'lasts'): watch.play(job='short')

    @unittest.skipUnless(LIB.exists(), 'the drive program is not built: studies/fresh2/start.py')
    def test_faults_that_once_crashed_the_guide(self):
        """The first version drove the joint through core.py, which cannot do 29 of the 57 faults that --list offers. One of each kind of refusal."""
        for f in ('gear slips', 'orders lost', 'branch pulled down by a neighbour', 'joint angle sensor noisy', 'stop board stuck at run', 'coupling broken'):
            with self.subTest(f): r = watch.play(f); json.dumps(watch.numbers(*r, f, watch.JOB))

    @unittest.skipUnless(LIB.exists(), 'the drive program is not built: studies/fresh2/start.py')
    def test_a_fault_that_cannot_be_played_says_so(self):
        import io, contextlib, unittest.mock as mock
        with mock.patch.object(sys, 'argv', ['watch', watch.FAULT]), mock.patch.object(watch, 'play', side_effect=KeyError('cannot do it')), self.assertRaises(SystemExit) as e, contextlib.redirect_stdout(io.StringIO()): watch.main()
        self.assertIn('Nothing was tested', str(e.exception))

    @unittest.skipUnless(LIB.exists(), 'the drive program is not built: studies/fresh2/start.py')
    def test_a_brake_that_does_not_grip_drops_the_arm(self): self.assertFalse(watch.play('brake does not grip', then_stop=True)[2]['held'])


class Pages(unittest.TestCase):
    def test_event_and_stop_tables(self):
        from independent.commercial.studies.fresh2 import tables
        for n, t in tables.made().items():
            with self.subTest(n): self.assertEqual(table(n), t)

    def test_text_quotes_the_store(self):
        t = PAGE.read_text(); self.assertIn(f"By hand that gives {STORED['by_hand_mm']:.0f} mm. The simulation gives {STORED['frozen']['moved_mm']:.0f} mm", t); self.assertNotIn('@@', t + (TOP / 'README.md').read_text())

    def test_no_private_path_or_signed_link(self):
        bad = re.compile('/' + r'home/(?!stranger)\w+|X-[A]mz-|[?&](?:sig|token|Signature)=|[\w.]+@[\w-]+\.(?:com|org|net)\b')
        for f in MINE: self.assertIsNone(bad.search(f.read_text()), f.name)


class Folder(unittest.TestCase):
    def test_no_file_hides_one_of_pythons_own_modules(self):
        """numbers.py in this folder stopped NumPy from loading in any script that was started from here."""
        self.assertEqual([f.stem for f in HERE.glob('*.py') if f.stem in sys.stdlib_module_names], [])


class Paths(unittest.TestCase):
    H = '/ho' + 'me/somebody/'

    def copy(self, d):
        """The lines that hold a folder name, as they were on 2026-12-22, with another name in them."""
        h, inc = self.H, self.H + '.local/opt/arch-build/usr/include'; sh = f'BOOST="${{BOOST_INCLUDE:-{inc}}}"\n'; ask = "boost = re.search(r'BOOST_INCLUDE:-([^}]+)}', (a / 'build.sh').read_text())[1]"
        old = {'adapters/moteus/build.sh': sh, 'adapters/moteus/build_vendor_tests.sh': sh, 'studies/quietfw/build.sh': sh, 'studies/commission/build.py': f"x = ['-isystem', '{inc}']\n", 'studies/currentcheck/build.py': f"boost = '{inc}'; text = (a / 'build.sh').read_text(); assert boost in text\n",
               'studies/benchday/build.py': ask.replace('(a / ', '(TOP / ').replace("'build.sh'", "'adapters/moteus/build.sh'") + '\n', 'joint/image/build.py': ask + '; flags = []\n', 'tests/test_currentcheck.py': "boost = re.search(r'/\\S*arch-build/usr/include', (BASE / 'adapters/moteus/build.sh').read_text())[0]\n",
               'openstack/robot/README.md': f'cd {h}Projects/x\nnext\n', 'openstack/fast/equal.json': f'{{"script": "{h}p/independent/commercial/a.py"}}', 'openstack/fast/equal/safety.json': f'{{"script": "{h}p/independent/commercial/a.py"}}', 'openstack/fast/equal.py': 'write_text(json.dumps(out, indent=1) + "\\n")', 'studies/fresh/audit.json': f'["build.sh:7 {h}"]'}
        self.assertEqual(set(old), set(fix_paths.FIX))
        for f, x in old.items(): q = Path(d) / f; q.parent.mkdir(parents=True, exist_ok=True); q.write_text(x)
        (Path(d) / 'bin').mkdir(); return Path(d)

    def test_every_rule_changes_its_file_once(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.copy(d); self.assertEqual({s for _, s in fix_paths.fix(c)}, {'to change'}); self.assertEqual({s for _, s in fix_paths.fix(c, True)}, {'changed'}); self.assertEqual({s for _, s in fix_paths.fix(c, True)}, {'clean'})
            for f in fix_paths.FIX: self.assertNotIn(self.H, (c / f).read_text(), f); self.assertNotIn('BOOST_INCLUDE', (c / f).read_text(), f)
            for f in fix_paths.FIX:
                if f.endswith('.py') and 'equal' not in f: compile((c / f).read_text(), f, 'exec')
            for f in ('openstack/fast/equal.json', 'openstack/fast/equal/safety.json'): self.assertEqual(json.loads((c / f).read_text())['script'], 'independent/commercial/a.py')

    def test_boost_finder(self):
        with tempfile.TemporaryDirectory() as d:
            c = self.copy(d); fix_paths.fix(c, True); (c / 'mine/boost').mkdir(parents=True); (c / 'mine/boost/version.hpp').write_text('')
            r = sp.run([c / 'bin/boost-include'], env={'PATH': '/usr/bin', 'HOME': d, 'BOOST_INCLUDE': str(c / 'mine')}, capture_output=True, text=True); self.assertEqual(r.stdout.strip(), str(c / 'build/inc'), r.stderr); self.assertTrue((c / 'build/inc/boost/version.hpp').exists())
            if not Path('/usr/include/boost/version.hpp').exists(): self.assertEqual(sp.run([c / 'bin/boost-include'], env={'PATH': '/usr/bin', 'HOME': d}, capture_output=True).returncode, 1)


class Numbers(unittest.TestCase):
    def test_new_random_numbers_do_not_move_the_guesses(self):
        r = AGAIN['rows']; self.assertEqual([x for x in r if not x['within']], []); self.assertEqual({x['what']: x['published'] for x in r}, again.PUBLISHED); self.assertEqual(AGAIN['moved'], 0)
        new = again.odds(20000, 5); self.assertLess(max(abs(new[x['what']] - x['again']) for x in r if x['what'] in new), 1.5)

    def test_a_moved_number_would_show(self): self.assertGreater(abs(40 - 33), again.allowed(33)); self.assertLessEqual(abs(33.9 - 33), again.allowed(33))

    def test_work_again(self):
        self.assertEqual(len(published.ROWS), 25); again = published.work()
        for old, new in zip(NUM['rows'], again):
            with self.subTest(old['published'][:40]):
                if new['verdict'] == 'no source in this copy': continue
                self.assertEqual(json.loads(json.dumps(new['stored'])), old['stored'])
        self.assertEqual(sum(NUM['count'].values()), 25)

    def test_a_changed_page_is_noticed(self):
        keep = published.ROWS[:]
        try: published.ROWS[:] = [(published.R, 'a sentence that is not there', lambda: 1, published.HOLDS, '')]; self.assertEqual(published.work()[0]['verdict'], 'page changed')
        finally: published.ROWS[:] = keep


class Notice(unittest.TestCase):
    def test_every_file_that_is_not_mit_is_named(self):
        n = (TOP / 'NOTICE.md').read_text(); lost = [f for f in licences.found() if not licences.named(f, n)]; self.assertEqual(lost, [])

    def test_finder_on_known_answers(self):
        self.assertEqual(licences.licence('// SPDX-License-Identifier: GPL-3.0-or-later'), 'GPL-3.0-or-later'); self.assertEqual(licences.licence('# x\nlicense = "Apache-2.0"'), 'Apache-2.0'); self.assertIsNone(licences.licence('# SPDX-License-Identifier: MIT'))
        self.assertTrue(licences.named('a/b/c.py', 'see `a/b`')); self.assertFalse(licences.named('a/bc/c.py', 'see `a/b`')); self.assertFalse(licences.named('d.py', 'nothing'))

    def test_licence_texts_are_here(self):
        for f in ('Apache-2.0.txt', 'GPL-3.0-or-later.txt'): self.assertGreater((TOP / 'studies/fresh/licences' / f).stat().st_size, 9000)


if __name__ == '__main__': unittest.main()
