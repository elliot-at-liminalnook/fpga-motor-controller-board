"""The short way from a fresh copy to the virtual joint, its pages, and 25 published numbers. SPDX-License-Identifier: MIT

It does not download or compile anything: that was done by hand in a closed-off copy, and results/clean.json holds the log. The two tests that run the
joint are skipped when the drive program is not built. Hand calculation and simulation must agree within 10%."""
import json, math, re, subprocess as sp, sys, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]; ROOT = TOP.parents[1]; sys.path.insert(0, str(ROOT))
from independent.commercial.studies.fresh2 import licences, numbers, start, watch
HERE = TOP / 'studies/fresh2'; DOC = ROOT / 'docs/independent-commercial'; PAGE = DOC / 'topics/USEIT.md'; LIB = TOP / 'build/joint/image/joint_x1.so'
STORED = json.loads((HERE / 'results/watch.json').read_text()); CLEAN = json.loads((HERE / 'results/clean.json').read_text()); NUM = json.loads((HERE / 'results/numbers.json').read_text())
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
        c = CLEAN['small_copy']; self.assertEqual(c['exit_code'], 0); self.assertLess(c['total_s'], 900); self.assertAlmostEqual(c['moved_mm'], STORED['frozen']['moved_mm'], delta=.5)
        self.assertIn(f"{c['minutes_shown']} minutes", PAGE.read_text()); self.assertIn(f"{c['minutes_shown']} minutes", (TOP / 'README.md').read_text()); self.assertAlmostEqual(c['minutes_shown'], c['total_s'] / 60, delta=.51)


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


class Numbers(unittest.TestCase):
    def test_work_again(self):
        self.assertEqual(len(numbers.ROWS), 25); again = numbers.work()
        for old, new in zip(NUM['rows'], again):
            with self.subTest(old['published'][:40]):
                if new['verdict'] == 'no source in this copy': continue
                self.assertEqual(json.loads(json.dumps(new['stored'])), old['stored'])
        self.assertEqual(sum(NUM['count'].values()), 25)

    def test_a_changed_page_is_noticed(self):
        keep = numbers.ROWS[:]
        try: numbers.ROWS[:] = [(numbers.R, 'a sentence that is not there', lambda: 1, numbers.HOLDS, '')]; self.assertEqual(numbers.work()[0]['verdict'], 'page changed')
        finally: numbers.ROWS[:] = keep


class Notice(unittest.TestCase):
    def test_every_file_that_is_not_mit_is_named(self):
        n = (TOP / 'NOTICE.md').read_text(); lost = [f for f in licences.found() if not licences.named(f, n)]; self.assertEqual(lost, [])

    def test_finder_on_known_answers(self):
        self.assertEqual(licences.licence('// SPDX-License-Identifier: GPL-3.0-or-later'), 'GPL-3.0-or-later'); self.assertEqual(licences.licence('# x\nlicense = "Apache-2.0"'), 'Apache-2.0'); self.assertIsNone(licences.licence('# SPDX-License-Identifier: MIT'))
        self.assertTrue(licences.named('a/b/c.py', 'see `a/b`')); self.assertFalse(licences.named('a/bc/c.py', 'see `a/b`')); self.assertFalse(licences.named('d.py', 'nothing'))

    def test_licence_texts_are_here(self):
        for f in ('Apache-2.0.txt', 'GPL-3.0-or-later.txt'): self.assertGreater((TOP / 'studies/fresh/licences' / f).stat().st_size, 9000)


if __name__ == '__main__': unittest.main()
