"""The reports must agree with each other on the points an audit found them split on. SPDX-License-Identifier: MIT

It checks wording and links, not whether the engineering is right. STATUS.md and the two quiet-drive reports have other owners and are left out."""
import json
import re
import unittest
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]; DOCS = BASE.parents[1] / 'docs/independent-commercial'
SKIP = {'STATUS.md', 'QUIETFW.md', 'QUIETHW.md'}
TEXT = {p.name: p.read_text() for p in [*DOCS.glob('*.md'), *DOCS.glob('topics/*.md')]}
FLAT = {k: ' '.join(v.split()) for k, v in TEXT.items()}
FENCE = re.compile(r'^```.*?^```', re.S | re.M)


def anchors(text):
    """GitHub's heading anchors, close enough: lower case, drop punctuation, spaces to dashes."""
    heads = re.findall(r'^#+ (.+)$', FENCE.sub('', text), re.M); clean = [re.sub(r'\[([^]]*)\]\([^)]*\)', r'\1', h) for h in heads]
    return {re.sub(r'[^\w\- ]', '', h.lower()).replace(' ', '-') for h in clean}


def broken(path, text):
    out = []
    for link in re.findall(r'\]\(([^)\s]+)\)', FENCE.sub('', text)):
        if re.match(r'[a-z]+:', link): continue
        name, _, part = link.partition('#'); there = (path.parent / name).resolve() if name else path
        if not there.exists() or part and there.suffix == '.md' and part not in anchors(there.read_text()): out.append(link)
    return out


class Links(unittest.TestCase):
    def test_every_local_link_and_section_exists(self):
        for p in [*DOCS.glob('*.md'), *DOCS.glob('topics/*.md')]:
            if p.name not in SKIP:
                with self.subTest(p.name): self.assertEqual(broken(p, p.read_text()), [])

    def test_a_broken_link_is_caught(self):
        p = DOCS / 'TASKS.md'
        self.assertEqual(broken(p, '[a](NOPE.md) [b](TASKS.md) [c](TASKS.md#nope) [d](https://x.example/y)'), ['NOPE.md', 'TASKS.md#nope'])


class Agreement(unittest.TestCase):
    def test_the_working_gear_ratio_is_named_where_a_lower_one_is_argued(self):
        """Failure seen: Architecture and Thermal recommended 8.5:1 after Package had shown the motor needs 14:1."""
        for n in ('ARCHITECTURE.md', 'THERMAL.md', 'NEEDS.md', 'CLAIMS.md', 'PROJECT-EVIDENCE.md', 'GEARING.md', 'PROTECTION.md', 'EVIDENCE-MOTORS.md'):
            with self.subTest(n): self.assertIn('14:1', TEXT[n]); self.assertIn('PACKAGE.md', TEXT[n])
        self.assertNotIn('geared 8.5:1 or more', TEXT['ARCHITECTURE.md'])

    def test_the_brake_sum(self):
        """One 4 N.m motor brake through the gear at 90 %. Protection assumes 37.8 N.m at the joint."""
        self.assertAlmostEqual(4 * 8 * .9, 28.8); self.assertAlmostEqual(4 * 14 * .9, 50.4)
        self.assertIn('4 × 14 × 0.9 = 50.4 N·m', FLAT['ARCHITECTURE.md']); self.assertIn('28.8 N·m', FLAT['PROTECTION.md'])

    def test_the_false_stop_condition_is_near_the_top(self):
        """Failure seen: four reports recommended a watcher and only one said it pays off just below a false-stop rate nobody knows."""
        for n in ('FAULTTREE.md', 'PROTECTION.md', 'MINCUSTOM.md', 'CAPSTONE.md'):
            with self.subTest(n):
                self.assertIn('studies/watcher', TEXT[n].split('\n## ')[0])

    def test_time_to_notice_is_split_into_two_cases(self):
        for n in ('ARCHITECTURE.md', 'PROTECTION.md', 'MINCUSTOM.md', 'CAPSTONE.md', 'FAULTTREE.md', 'VETO.md'):
            with self.subTest(n): self.assertIn('9 to 65 ms', FLAT[n])

    def test_bus_capacity_comes_from_the_fleet_study(self):
        """Failure seen: Market called 48 joints at 1 kHz closed, from wire time alone. Fleet finds 1 drive per port."""
        rows = json.loads((BASE / 'studies/fleet/results/arch.json').read_text())['capacity']
        most = {(r['adapter'], r['payload']): [r[k] for k in ('1000', '500', '250')] for r in rows if r['pattern'] == 'sync'}
        self.assertEqual((most['mjcanfd', 'compact'], most['mjcanfd', 'full'], most['pcie', 'compact']), ([0, 4, 11], [0, 3, 9], [1, 8, '16+']))
        self.assertNotIn('Bandwidth closed', TEXT['MARKET.md']); self.assertIn('A USB adapter carries 0, 4 or 11', FLAT['MARKET.md']); self.assertIn('it fits 3 drives with full reports at 500 a second, or 4 with short 20-byte ones, and none at 1,000', FLAT['TELEMETRY.md'])

    def test_the_first_tests_cost_what_the_plan_says(self):
        """Failure seen: Mincustom quoted $863 for a kit that Measure priced higher."""
        order = {r['test']: r['total_usd'] for r in json.loads((BASE / 'measurement/order.json').read_text())['order']}
        self.assertIn(f"costs about ${order['freeze']:,}, or ${order['touch']:,} for all five", FLAT['MINCUSTOM.md'])

    def test_c1_noise_is_called_unmeasured_wherever_it_decides(self):
        for n in ('FINGERS.md', 'TASKS.md', 'FASTLOOP.md', 'SMOOTHFINGER.md', 'DISTURBANCE.md', 'CONTROLLERS.md'):
            with self.subTest(n): self.assertRegex(FLAT[n], r'4\.7'); self.assertRegex(FLAT[n], r'(?i)c1 (has|have) (none|no figure)|figure for the c1|for the c1 (there is no|nobody)|c1 noise is unmeasured')


if __name__ == '__main__':
    unittest.main()
