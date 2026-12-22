"""What a beginner is told to do first, checked across the pages that say it: safety, order, prices, the maker's battery advice. SPDX-License-Identifier: MIT
Each check stands for a mistake a reader found on 2026-12-22.

    bin/light python3 -B -m unittest tests.test_first_steps      (from independent/commercial)"""
import json, re, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]; DOCS = TOP.parents[1] / 'docs/independent-commercial'
PAGES = 'MEASURE OPEN-PATH OPEN-HARDWARE COMMISSIONING topics/FIRSTJOINT topics/STARTER topics/REGEN topics/ROBOTPACK'.split()
T = {p: (DOCS / f'{p}.md').read_text() for p in PAGES}
REACH = 'Nobody may be under or within reach of a powered joint, at any step'
GUIDE = TOP / 'vendor/moteus/docs/guides/electrical-setup.md'


def slug(h): return re.sub(r'[^\w\- ]', '', re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', h).strip().lower()).replace(' ', '-')
def row(page, n): return next(l for l in T[page].splitlines() if l.startswith(f'| {n}. '))


class Safety(unittest.TestCase):
    def test_nobody_within_reach(self):
        for p in PAGES:
            if p != 'topics/REGEN': self.assertIn(REACH, T[p], p)           # REGEN tells nobody to power a joint
        for p in ('MEASURE', 'topics/FIRSTJOINT'):                           # and again beside the steps themselves
            t = T[p]; at = t.index('## Safety steps') if p == 'MEASURE' else t.index('## Checklist for a beginner'); self.assertIn(REACH, t[at:at + 900], p)
    def test_no_plain_battery(self):
        """'Record again on a battery' sent a beginner to a supply without a current limit, with no type, fuse or warning."""
        for p in ('MEASURE', 'topics/FIRSTJOINT', 'topics/STARTER'):
            for s in re.split(r'(?<=[.:|])\s', re.sub(r'(?m)^#.*\n', '', T[p])):
                if re.search(r'second (recording|one)', s) and 'battery' in s and 'needs no battery' not in s: self.assertRegex(s, r'sealed|exception|rules', (p, s))
        t = T['topics/FIRSTJOINT']; part = t[t.index('### The second recording, on a battery'):t.index('**B. First joint')]
        for w in ('Never a bare lithium pack', '5 A fuse right at the plus terminal', 'three times', 'no current limit', 'last', 'Do this only after a "change resistors"'): self.assertIn(w, part)
        self.assertNotIn('battery', row('topics/FIRSTJOINT', 6))
    def test_reset_pin_test_needs_a_helper_and_a_meter(self):
        r = row('topics/FIRSTJOINT', 11); self.assertIn('Not alone', r); self.assertIn('debug pin 2 is not ground', r); self.assertLess(r.index('unpowered'), r.index('Reset-pin test')); self.assertIn('No helper', r.split('|')[-2])
        for p in ('MEASURE', 'OPEN-PATH', 'topics/STARTER'): self.assertRegex(T[p], r'(?i)not alone|do this one alone', p); self.assertIn('debug probe', T[p], p)


class MakersAdvice(unittest.TestCase):
    def test_nine_cells_are_shown_with_what_the_maker_says(self):
        for p in ('topics/REGEN', 'topics/ROBOTPACK'): t = T[p]; self.assertIn('9 ', t); self.assertIn('at most 8 cells (33.6 V)', t, p); self.assertRegex(t, r'(?i)do not buy (this|a 9-cell) pack yet', p); self.assertRegex(t, r'75 to 80%', p)
        self.assertAlmostEqual(8 * 4.2, 33.6); self.assertAlmostEqual(9 * 4.2, 37.8)
    @unittest.skipUnless(GUIDE.exists(), 'vendor sources are not fetched')
    def test_the_quoted_lines_say_so(self):
        L = GUIDE.read_text().splitlines(); a = '\n'.join(L[103:108]); self.assertIn('not to exceed 8S (33.6V peak)', a); self.assertIn('75 or 80% state of charge', a); self.assertIn('most dangerous', L[109]); b = '\n'.join(L[66:78]); self.assertIn('hot-plugged', b); self.assertIn('XT90-S is connected *last*', b)


class Order(unittest.TestCase):
    def test_c1_first_then_name_then_joint(self):
        t = T['OPEN-PATH']; t = t[t.index('## The next five steps'):t.index('## What the first real joint must measure')]; a, b, c = (t.index(x) for x in ('buy one moteus c1', 'Name the exact motor and gear', 'buy that joint')); self.assertTrue(a < b < c); self.assertIn('Skip this step', t)
        self.assertNotIn('It cannot take a step', T['OPEN-PATH']); r = row('topics/FIRSTJOINT', 7); self.assertIn('Before you order', r); self.assertIn('exact motor and gear', r)
    def test_prices_add_up(self):
        """After the c1 test the joint costs the whole kit less what both share. The c1 itself is not shared: the prediction is for an n1."""
        P = json.loads((TOP / 'measurement/plan.json').read_text()); K = P['kit']; s = [*P['sets']['bare'], *P['tests']['noise']['kit']]; shared = [k for k in s if k != 'drive']; usd = lambda ks: sum(K[k]['usd'][1] for k in ks); c1 = usd(shared) + P['drive_c1']['usd'][1]; whole = usd(K)
        self.assertEqual((c1, usd(shared), whole), (298, 229, 1488)); more = whole - usd(shared); self.assertEqual(round(more, -1), 1260)
        h = sum(k['hours'] for k in K.values()) + sum(t['hours'] for t in P['tests'].values()) - sum(K[k]['hours'] for k in shared); self.assertEqual(h, 89.5); self.assertEqual(h - P['tests']['noise']['hours'], 86.5)      # without a second noise test on the n1
        for p in ('OPEN-PATH', 'topics/FIRSTJOINT', 'topics/STARTER'): self.assertRegex(T[p], r'about \$1,260 and 85 to 90 hours more', p)
    def test_the_predicted_gear_is_no_product(self):
        g = json.loads((TOP / 'bench/joints.json').read_text())['planetary'] if 'planetary' in json.loads((TOP / 'bench/joints.json').read_text()) else next(v['planetary'] for v in json.loads((TOP / 'bench/joints.json').read_text()).values() if isinstance(v, dict) and 'planetary' in v)
        self.assertIn('AK80-9', g['src']); self.assertIn('borrowed from the cable stage', g['estimate']); self.assertIn('This gear is not a product', T['topics/FIRSTJOINT'])


class CleanCopy(unittest.TestCase):
    def test_what_to_copy_and_install(self):
        t = T['topics/STARTER']; self.assertIn('Leave out `build`, `data` and `vendor`', t); self.assertIn('`boost` package is not installed there', t)
        need = set(re.findall(r'(?:miss\+=\(|need [\w+-]+ )([\w -]+?)[;)\n]', (TOP / 'studies/fresh/setup.sh').read_text())); line = next(l for l in t.splitlines() if l.startswith('sudo pacman')); names = {w for x in need for w in x.split() if not w.startswith('"')}
        for n in names & {'boost', 'fmt', 'gcc', 'make', 'git', 'curl', 'python-numpy', 'python-scipy', 'python-yaml'}: self.assertIn(n, line.split())
        self.assertIn('boost', names)
    def test_step_one_needs_only_the_set_up(self):
        r = row('topics/FIRSTJOINT', 1); self.assertIn('studies/starter/try c1', r); self.assertNotIn('rehearse', r); t = T['topics/FIRSTJOINT']; self.assertLess(t.index('studies/starter/try c1  '), t.index('probe/build.sh  ')); self.assertIn('6 GB', t)
    def test_links(self):
        for p, t in T.items():
            for f, a in re.findall(r'\]\((?!https?:)([^)#\s]*)(?:#([^)\s]+))?\)', t):
                q = (DOCS / f'{p}.md').parent / f if f else DOCS / f'{p}.md'; self.assertTrue(q.exists(), (p, f))
                if a and q.suffix == '.md': self.assertIn(a, [slug(h.lstrip('# ')) for h in q.read_text().splitlines() if h.startswith('#')], (p, f, a))


if __name__ == '__main__': unittest.main()
