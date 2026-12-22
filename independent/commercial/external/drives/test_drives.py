#!/usr/bin/env python3
"""Checks on the published-measurement study. SPDX-License-Identifier: MIT
    bin/light python3 external/drives/test_drives.py      # about 1 s; network not used
Raw-file checks are skipped, and say so, when data/raw/drives is absent."""
import json, math, sys, unittest
from pathlib import Path
import numpy as np
H = Path(__file__).resolve().parent; TOP = H.parents[1]
sys.path.insert(0, str(H))
import digitize as D  # noqa: E402
L = json.loads((H / 'library.json').read_text()); N = json.loads((H / 'noise.json').read_text()); P = json.loads((H / 'replay.json').read_text())
RAW = TOP / 'data/raw/drives'
DOC = TOP.parents[1] / 'docs/independent-commercial/EVIDENCE-DRIVES.md'


def rows(b, c, step): return [r for r in P if (r['board'], r['noise_codes'], r['step_a']) == (b, c, step)]


class Method(unittest.TestCase):
    def test_projection_against_random_numbers(self):
        """Three unequal phase noises, Clarke/Park at random angles, against the closed form."""
        g = np.random.default_rng(3); s = np.array([1.8, 4.25, 2.1]); n = g.normal(size=(400000, 3)) * s; th = g.uniform(0, 2 * np.pi, 400000)
        q = -2 / 3 * sum(n[:, k] * np.sin(th - k * 2 * np.pi / 3) for k in range(3))
        self.assertAlmostEqual(q.std() / D.project(s)['q_codes'], 1, delta=.01)

    def test_digitizer_on_a_drawn_line(self):
        """A picture with a known answer: ink at row 20 in one half, 10 in the other, and a decoy colour."""
        a = np.full((40, 60, 3), 255); a[20, :30] = (31, 119, 180); a[10, 30:] = (31, 119, 180); a[30, :] = (255, 127, 14)
        p = dict(box=(0, 0, 60, 40), legend=(99, 0, 99, 0), mark=())
        t = D.trace(a, p, D.INK['ch0'], (1, 0), (-.1, 4))
        self.assertEqual(len(t), 60); self.assertAlmostEqual(t[5, 1], 2, places=6); self.assertAlmostEqual(t[50, 1], 3, places=6)

    def test_one_code(self): self.assertAlmostEqual(D.A_PER_CODE, .0805664, places=6)


class Stored(unittest.TestCase):
    def test_n1_noise(self):
        b = N['boards']['n1']
        for ch, want in (('ch0', 1.8), ('ch1', 4.4), ('ch2', 2.2)):    # read by eye before digitizing, +/-0.35
            self.assertAlmostEqual(b[ch]['at_zero'], want, delta=.35)
        self.assertLess(b['axis_fit_worst_codes'], .05)

    def test_x1_hand(self):
        per = .62 / math.sqrt(3); self.assertAlmostEqual(per / D.A_PER_CODE, 4.44, places=2)

    def test_replay_matches_text(self):
        self.assertEqual([sum(r['passed'] for r in rows('n1', c, .005)) for c in (2.06, 2.93)], [1, 0])
        self.assertEqual([sum(r['units'] for r in rows('n1', c, .005)) for c in (2.06, 2.93)], [12, 12])
        self.assertEqual([rows('n1', 2.93, s)[0]['passed'] for s in (.01, .02)], [2, 6])
        self.assertEqual([rows('x1', 4.5, s)[0]['passed'] for s in (.005, .02)], [0, 5])
        self.assertEqual({r['ran'] == r['units'] for r in P}, {True})

    def test_scatter_scales_with_noise(self):
        """White noise: the confidence half-width must grow in proportion to the noise."""
        w = {c: np.mean([x for r in rows('n1', c, .005) for x in r['ci95_ma']]) for c in (2.06, 2.93)}
        self.assertAlmostEqual((w[2.93] / w[2.06]) / (2.93 / 2.06), 1, delta=.1)

    def test_ak80_friction_names_its_basis(self):
        """Failure seen: '8.8% of load'. The paper's share is of calculated motor-side torque, and the two differ by 9 % at 8.64 N m."""
        v = next(r['value'] for r in L if r['key'] == 'ak-dephy') if 'key' in L[0] else next(r['value'] for r in L if 'AK80-9 with Dephy' in str(r))
        self.assertIn('8.8% of the calculated motor-side torque', v); self.assertNotIn('8.8% of load', v)

    def test_library(self):
        self.assertEqual(len({r['id'] for r in L}), len(L))
        for r in L:
            self.assertIn(r['cls'], ('MV', 'VS', 'MI', 'AN')); self.assertTrue(r['url'].startswith('https://')); self.assertTrue(r['date'] and r['author'] and r['licence'])

    def test_report_ids_exist(self):
        import re
        used = set(re.findall(r'\[([a-z0-9-]+)\](?!\()', DOC.read_text())); known = {r['id'] for r in L}
        self.assertEqual(used - known, set()); self.assertEqual(known - used, set())


@unittest.skipUnless(RAW.exists(), 'raw downloads absent: run fetch.py')
class Raw(unittest.TestCase):
    def test_hashes(self):
        import hashlib
        for r in L:
            if r['sha256']:
                self.assertEqual(hashlib.sha256((RAW / r['saved']).read_bytes()).hexdigest(), r['sha256'], r['id'])

    def test_vendor_words_name_x1(self):
        s = (TOP / 'vendor/moteus/fw/test/simulation_test.cc').read_text()
        k = s.index('used to calibrate the CSA noise model'); self.assertIn('moteus-x1', s[k - 200:k])


if __name__ == '__main__':
    unittest.main()
