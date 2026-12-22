"""PROTECTION.md quotes only numbers that are in the tracked result files. SPDX-License-Identifier: MIT

This checks quoting, not whether the numbers are right. test_faults.py checks the physics and each failure we found."""
import json
import sys
import unittest
from pathlib import Path

TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from studies.faults import defend as df, joints as jt, tables as tb  # noqa: E402

D = tb.D; DOC = (TOP.parents[1] / 'docs/independent-commercial/PROTECTION.md').read_text(); FLAT = ' '.join(DOC.split())
LIM, MAT, DEF, NUI, HOST = (tb.load(n) for n in ('limits', 'matrix', 'defend', 'nuisance', 'host'))
SLIP = 'encoder slipped half a turn'; HE = 'heavy | lowering'


class Report(unittest.TestCase):
    def says(self, text): self.assertIn(text, FLAT)

    def test_tables(self):
        for name, make in tb.ALL.items():
            for row in make():
                with self.subTest(name, row=row): self.assertIn(row, DOC.splitlines())

    def test_headline(self):
        s = DEF['stack']; rest = {k: D * v['out_rad'] for k, v in s.items() if '| holding |' in k}; self.assertAlmostEqual(max(rest.values()), 11, delta=.2); self.says('more than about 11° under any fault')
        self.assertLess(max(v for k, v in rest.items() if SLIP in k), 2); w = s[f'{HE} | {SLIP}']; self.assertEqual((round(D * w['travel_rad']), round(D * w['out_rad'])), (25, 6)); self.says('it turned 25° before stopping, 6° of that outside')
        self.assertEqual(round(D * max(v['travel_rad'] for k, v in s.items() if k.startswith(HE))), 57); self.says('The worst fault turned it 57°')
        h = LIM['heavy']['stop_while_lowering']; self.assertEqual((round(h['travel_deg']), round(h['brake_at_once_deg'])), (26, 12)); self.says('takes 26°'); self.says('would take 12°')
        up = [v for k, v in s.items() if '| raising |' in k]; self.assertEqual((round(D * max(v['out_rad'] for v in up), 1), round(D * max(v['travel_rad'] for v in up))), (3.7, 46)); self.says('at most 3.7° outside'); self.says('travel 46°')

    def test_varied_units(self):
        g = lambda j, n: [D * v['out_rad'] for k, v in DEF['units'].items() if k.startswith(j) and n in k]
        x = g('heavy', SLIP); self.assertEqual((len(x), round(min(x), 1), round(max(x), 1)), (8, 5.4, 6.5)); self.says('5.4–6.5° outside'); self.assertEqual(round(max(g('heavy', 'encoder frozen'))), 21)
        self.assertEqual(round(max(g('finger', 'stuck'))), 41); self.says('reached 41° outside')

    def test_frozen_processor(self):
        s = DEF['sink']; self.assertLess(D * max(v['travel_rad'] for k, v in s.items() if '| holding' in k), .5)
        self.assertLess(D * max(v['out_rad'] for k, v in s.items() if k.startswith('finger')), 1)
        down = [v['still_moving'] for k, v in s.items() if '| lowering' in k]; self.assertTrue(2.5 < min(down) and max(down) < 3.3, down); self.says('sinks at about 3 rad/s')
        self.assertTrue(any(v['still_moving'] > 2 for k, v in s.items() if '| raising at 75%' in k))

    def test_messages(self):
        q, s = DEF['quiet'], DEF['stack']; a, b = f'heavy | holding | {SLIP}', f'{HE} | {SLIP}'
        self.says(f"moved the heavy joint {D * q[a]['out_rad']:.1f}° while holding instead of {D * s[a]['out_rad']:.1f}°"); self.says(f"travelled {D * q[b]['travel_rad']:.0f}° instead of {D * s[b]['travel_rad']:.0f}°")
        t = [1e3 * v[k] for v in DEF['alone'].values() for k in ('trip_first_s', 'trip_s')]; self.assertEqual((round(min(t)), round(max(t))), (9, 65)); self.says('alone needs 9 to 65 ms')
        self.assertTrue(all(v['code_s'] < 1e-3 for k, v in MAT['rows'].items() if 'moteus set up' in k and 'slipped, 180' in k))
        for j in tb.JO: self.assertEqual((NUI[f'{j} replies']['3 ms']['stopped'], NUI[f'{j} replies']['8 ms']['stopped']), (32, 0))

    def test_false_trips(self):
        c = [NUI[f'{j} confirmation'] for j in tb.JO]; self.assertEqual((sum(x['runs'] for x in c), sum(x['units_stopped'] + x['errors'] for x in c)), (192, 0))
        self.assertEqual({r['unit'] for x in c for r in x['rows']}, set(range(16, 32))); self.assertAlmostEqual(1 - .05 ** (1 / 16), .17, delta=.005)
        h = NUI['heavy heavier']; self.assertEqual((h['units_stopped'], h['units'], h['drive_trips'], h['supervisor_trips']), (7, 8, 7, 7)); self.assertTrue(all(r['motion'] == 'raise fast' for r in h['rows'] if r['trip']))

    def test_single_claims(self):
        self.assertEqual(len(MAT['rows']), 624); self.assertFalse([k for k, v in MAT['rows'].items() if 'error' in v]); self.assertEqual(len({k.split(' | ')[3] for k in MAT['rows']}), 15); self.says('All 624 rows cover fifteen faults')
        for k, v in MAT['rows'].items():           # Revision E never notices these three, and does notice the other three
            if 'Revision E' in k and any(x in k for x in ('current sensor', 'frozen at a valid')): self.assertEqual(v['code'], 0, k)
            if 'heavy | Revision E' in k and any(x in k for x in ('slipped', 'host silent', 'supply lost')): self.assertNotEqual(v['code'], 0, k)
        h = LIM['heavy']; self.says(f"{h['turned_off']['accel_rad_s2']:.0f} rad/s²"); self.says(f"{h['one_low_switch_stuck_on']['sinks_at_output_rad_s']:.1f} rad/s"); f = LIM['finger']['supply_limit']; self.says(f"about {f['needed_for_normal_work_a']:.2f} A"); self.says(f"{f['times_normal_peak']:.2f} times its normal peak")
        r = [LIM[j]['react_s']['5 deg, program wrong, full voltage while still commutating'].values() for j in tb.JO]; r = [min(x for x in v if x is not None) for v in r]; self.assertEqual((round(1e3 * min(r), 1), round(1e3 * max(r), 1)), (.3, 1.4)); self.says('0.3 to 1.4 ms, let the current')
        self.assertEqual(tuple(round(DEF['order'][f'heavy | supply first, reset 3 ms later | stuck at full voltage | {c}']['vbus_max']) for c in ('no clamp', 'clamp')), (137, 97)); self.says('reaches 137 V, or 97 V with a clamp')
        self.assertGreater(D * max(v['out_rad'] for k, v in DEF['cut'].items() if k.startswith('finger | 2400 uF') and SLIP in k), 90)
        self.assertEqual(sum(v['host_first'] for j in tb.JO for k, v in HOST[j]['found'].items() if k.startswith('current sensor stuck')), 23); self.says('23 of 24 cases')

    def test_all_ones_claim(self):
        for j in ('arm', 'heavy'):
            for k, v in DEF['ones'].items():
                if k.startswith(f'{j} | moteus set up') and abs(float(k.split(' | ')[2])) > .101: self.assertNotEqual(v['code'], 0, k)
            self.assertEqual(DEF['ones'][f'{j} | moteus set up | 0']['code'], 0)
        self.says('only within 0.1 rad of zero')

    def test_settings(self):
        self.says(' and '.join([', '.join(f'{df.AMPS[j]:.0f}' for j in tb.JO[:2]), f"{df.AMPS['heavy']:.0f} A for 2 ms"]))
        w = [D * df.WINDOW[j][0] for j in tb.JO]; self.says(f'{w[0]:.0f}° position error on a finger, {w[1]:.1f}° on the arm and {w[2]:.1f}° on the heavy')
        for i, n in enumerate(('`servo.fault_position_error`', '`servo.fault_velocity_error`')):
            row = next(x for x in DOC.splitlines() if x.startswith(f'| {n}')).split('|')[2:5]; self.assertEqual([float(x) for x in row], [jt.LIMITS[j][i] for j in tb.JO])
        self.assertEqual(df.SILENT, 8e-3); self.assertTrue(DOC.rstrip().split('\n## ')[-1].startswith('What this does not show'))


if __name__ == '__main__':
    unittest.main()
