"""Fast checks for architecture/. Hand calculations stand beside each model result.

    bin/light python3 -B -m unittest tests.test_architecture      (from independent/commercial)
"""
import csv, json, math, random, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from architecture import model as m, supervisor as s

A = json.loads((ROOT / 'architecture/audit.json').read_text())


class Audit(unittest.TestCase):
    """Saved output of the project's own cost code at the pin."""

    def test_project_totals_reproduce(self):
        for k, want in dict(region=9912.85, pair=10878.94, buy=11590.91).items():
            self.assertAlmostEqual(A['totals'][k]['total_USD'], want, delta=.01)
            self.assertAlmostEqual(sum(A['totals'][k]['lines'].values()), want, delta=.05)

    def test_adapter_blocks_sum_to_the_published_price(self):
        self.assertAlmostEqual(sum(A['adapter_by_function_USD_per_motor'].values()), 158.41, delta=.01)
        self.assertAlmostEqual(A['totals']['buy']['adapter_USD'] / 24, 158.41, delta=.01)

    def test_tie_price_and_57_robots_by_hand(self):
        gap = 11590.91 - 9912.85
        self.assertAlmostEqual(158.41 - gap / 24, 88.49, delta=.01)
        row = next(r for r in m.adapter_grid() if r['adapter_USD'] == 158.41)
        self.assertEqual(row['100000'], 57)

    def test_custom_card_carries_the_same_protection_blocks(self):
        # The finding: bought minus custom per motor, protection cancelled, explains the gap.
        d = A['marginal_drive_USD']
        gap = 8 * sum(d[k]['bought'] - d[k]['custom'] for k in d)
        self.assertAlmostEqual(gap, 8 * (9.4026 + 103.8906 + 97.7834), delta=.01)
        self.assertGreater(gap, .95 * (11590.91 - 9912.85))


class Cost(unittest.TestCase):
    def test_moteus_robot_by_hand(self):
        g = m.robot('moteus', '24', 1)
        drives = 8 * (69 + 94 + 175)
        clamps = 7 * (124.2345 + 25) + 16 * 20
        force = 8 * (60 + 95 + 150) + 24 * 12 + 6 * 31.5
        wiring = 8 * 39 + 1034 + 432
        labour = 24 * 26 / 60 * 45
        parts = drives + 8 * (70 + 220 + 380) + 24 * 24 + force + clamps + 16 * 60 + wiring + 8 * 32 + 24 * 15
        spares = .1 * (drives + clamps)
        self.assertAlmostEqual(g['total'], (parts + spares) * 1.1 + labour, delta=.5)

    def test_groups_sum_and_every_price_is_ordered(self):
        for k in m.SYSTEMS:
            g = m.robot(k, '48', 10); total = g.pop('total')
            self.assertAlmostEqual(total, sum(g.values()), places=6)
        for k, r in m.P.items():
            self.assertTrue(float(r['low']) <= float(r['likely']) <= float(r['high']), k)
            self.assertTrue(r['source'] and r['date'] and r['label'], k)

    def test_every_price_line_moves_some_result(self):
        # A line that changes nothing is a typing mistake in prices.csv or model.py.
        every = lambda p: [m.robot(x, '24', 1, p, t)['total'] + m.one_off(x, p, t) for x in m.SYSTEMS for t in (False, True)]
        base = every(m.LIKELY)
        for k, r in m.P.items():
            p = m.LIKELY | {k: float(r['high'])}
            self.assertNotEqual(base, every(p), k)

    def test_shared_lines_cancel(self):
        p = m.LIKELY | {'force_H': 300., 'landed': 1.}
        q = m.LIKELY | {'landed': 1.}
        d = lambda x: m.robot('moteus', '24', 1, x)['total'] - m.robot('custom lean', '24', 1, x)['total']
        self.assertAlmostEqual(d(p), d(q), places=6)

    def test_equal_cooling(self):
        # First round charged the fan to moteus only, which made the custom break-even look like 600 robots.
        f = lambda k: m.robot(k, '24', 1)['total'] - m.robot(k, '24', 1, m.LIKELY | {'fan': 0.})['total']
        for k in ('moteus', 'sto', 'g431', 'servo+moteus', 'custom lean', 'custom per motor', 'moteus per motor'):
            self.assertAlmostEqual(f(k), 8 * 32 * 1.1, places=6, msg=k)
        for k in ('smart', 'servo+smart', 'custom as costed'): self.assertEqual(f(k), 0, k)      # built in, or the project's own bill

    def test_break_even_on_equal_terms(self):
        # Numbers from replication/cost/COMPARE.md, reached there by subtracting lines from the first model.
        win = lambda s, ref, extra, p=m.LIKELY: m.first_win(s, '24', p, ref=ref, extra=extra)
        self.assertEqual([win('moteus', 'custom lean', x) for x in (25000, 100000, 390000)], [69, 270, 1100])
        self.assertIsNone(win('moteus', 'custom lean', 25000, m.LIKELY | {'bank': 0.}))
        self.assertEqual([win('moteus per motor', 'custom per motor', x) for x in (251000, 390000)], [300, 460])

    def test_protection_on_every_motor_by_hand(self):
        # Swap seven cards, the banks, hubs and amplifiers for 24 adapters and the project's fixed permission parts.
        a = A['totals']['region']['lines']; fixed = a['second brake coil cards'] + a['second brake coil services'] + 180 + 96 + 208
        card = 7 * (124.2345 + 25) + 16 * 20
        want = m.robot('moteus', '24', 1)['total'] + 1.1 * (1.1 * (24 * 158.4099 + fixed - card) - 24 * 12 - 6 * 31.5)
        self.assertAlmostEqual(m.robot('moteus per motor', '24', 1)['total'], want, delta=.01); self.assertAlmostEqual(want, 23320.4, delta=.1)

    def test_joint_stop_cost_by_hand(self):
        d = lambda k: m.robot(k, '24', 1, stops=True)['total'] - m.robot(k, '24', 1)['total']
        self.assertAlmostEqual(d('moteus'), 24 * (10 + 1.5) * 1.21, places=6)
        self.assertAlmostEqual(d('custom lean'), 24 * (5 + 1.5) * 1.21, places=6)
        self.assertAlmostEqual(d('servo+moteus'), 16 * (10 + 1.5) * 1.21, places=6)
        self.assertEqual((d('smart'), d('servo+smart')), (0, 0))           # no reset path known, so none may be credited
        self.assertEqual(m.one_off('moteus', stops=True) - m.one_off('moteus'), m.one_off('custom lean', stops=True) - m.one_off('custom lean'))

    def test_stop_lead_price_follows_the_reset_lead_study(self):
        rows = [r for r in csv.DictReader((ROOT / 'studies/mincustom/bom.csv').read_text().splitlines()) if r['design'] == 'A-tail']
        five, fifty = (sum(int(r['qty']) * float(r[c]) for r in rows) for c in ('usd5', 'usd50')); f = math.log10(24 / 5)
        self.assertAlmostEqual((five * (1 - f) + fifty * f + .2) / .95 + 60 / 24, m.LIKELY['stop_lead'], delta=1.5)

    def test_dear_actuators_reverse_the_saving(self):
        # Negative result kept: at CubeMars list prices integrated actuators cost more than custom cards.
        d = m.dear_actuators()
        for v in d.values(): self.assertGreater(v['total'], m.robot('custom lean', '24', 1)['total'] + 3000); self.assertLess(v['robots_to_repay'], 100)

    def test_heavy_actuator_can_hold_the_load(self):
        c = m.capability(); self.assertEqual(m.SYSTEMS['smart'][2], 'rs04')
        self.assertGreater(c['rs04']['rated_locked'], c['heavy_need']['rated']); self.assertLess(c['rs03']['rated_locked'], c['heavy_need']['rated'])

    def test_crossover_by_hand(self):
        n = m.first_win('sto', '24')
        extra = m.one_off('custom lean') - m.one_off('sto')
        self.assertAlmostEqual(extra, (2500 + 900) * 100 + 50000)
        save = lambda k: k * (m.robot('sto', '24', k)['total'] - m.robot('custom lean', '24', k)['total'])
        self.assertTrue(save(n - 1) < extra <= save(n))

    def test_ranking_survives_sampling(self):
        rng = random.Random(1); draws = [m.draw(rng) for _ in range(150)]
        cheaper = sum(m.robot('servo+smart', '24', 1, p)['total'] < m.robot('custom lean', '24', 1, p)['total'] for p in draws)
        self.assertGreater(cheaper / 150, .95)

    def test_known_reversal_when_motors_are_sold_without_drives(self):
        # Negative result kept: the smart-actuator win comes from cheap motors, not from the electronics.
        d = m.stripped()
        self.assertLess(d['smart_minus_custom_as_priced'], 0)
        self.assertGreater(d['smart_minus_custom_stripped'], 0)

    def test_planted_low_battery_breaks_the_heavy_actuator(self):
        # Negative result kept: neither RobStride heavy actuator can turn at 12 rad/s on an empty nine-cell battery.
        c = m.capability()
        self.assertAlmostEqual(c['rs03']['no_load_rpm_empty_battery'], 106.0, delta=.1)
        self.assertGreater(c['heavy_need']['speed_rpm'], c['rs03']['no_load_rpm_empty_battery'])
        self.assertLess(c['heavy_need']['speed_rpm'], c['rs03']['no_load_rpm_full_battery'])
        self.assertAlmostEqual(c['rs04']['no_load_rpm_empty_battery'], 200 * 26.1 / 48, places=6)
        self.assertGreater(c['heavy_need']['speed_rpm'], c['rs04']['no_load_rpm_empty_battery'])

    def test_saved_results_are_current(self):
        d = json.loads((ROOT / 'architecture/model.json').read_text())
        for k in m.SYSTEMS:
            self.assertAlmostEqual(d['groups']['24'][k]['total'], m.robot(k, '24', 1)['total'], delta=.06)
            self.assertAlmostEqual(d['with_joint_stops']['24 | 1'][k]['likely'], m.robot(k, '24', 1, stops=True)['total'], delta=.06)
        now = m.equal(trials=1)
        for k, v in d['equal_terms_24'].items():
            for c, row in v.items(): self.assertEqual(row['robots_to_repay'], now[k][c]['robots_to_repay'], (k, c))


class Supervisor(unittest.TestCase):
    def test_discharge_matches_the_exponential(self):
        for c in (470e-6, 2.4e-3, 4.8e-3):
            hand = 1.5 * c * math.log(37.8 / 5.4)
            self.assertAlmostEqual(s.bus(c, 2 * hand, dump=True)['dead_s'], hand, delta=.005 * hand)

    def test_rail_rise_matches_the_energy_balance(self):
        t = s.rise(470e-6, 250.2, 50.4, 54.)
        self.assertAlmostEqual(t, 353e-6, delta=1e-6)
        self.assertAlmostEqual(s.bus(470e-6, t, v0=50.4, regen=250.2, clamp=False)['peak_V'], 54., delta=.05)

    def test_clamp_holds_two_braking_joints_under_44_V(self):
        r = s.bus(470e-6, 20e-3, regen=500.4)
        hand = math.sqrt(42 ** 2 + 2 * 500.4 * s.REACTION / 470e-6)
        self.assertAlmostEqual(r['peak_V'], hand, delta=.1)
        self.assertLess(r['peak_V'], 44)

    def test_planted_missing_clamp_is_caught(self):
        self.assertGreater(s.bus(470e-6, 20e-3, regen=500.4, clamp=False)['peak_V'], 54)

    def test_planted_slow_clamp_is_caught(self):
        # 10 ms is the contactor's reaction. It must fail, since only 81 us are available.
        self.assertGreater(s.bus(470e-6, 20e-3, regen=500.4, delay=10e-3)['peak_V'], 54)

    def test_planted_stuck_switch_never_kills_the_drive(self):
        # A shorted cut leaves the battery on: current keeps flowing, so the rail cannot fall.
        load = 37.8 ** 2 / s.R_CLAMP
        self.assertIsNone(s.bus(2.4e-3, 20e-3, regen=load, dump=True)['dead_s'])
        self.assertAlmostEqual(load, 952.6, delta=.1)

    def test_planted_lowering_joint_keeps_the_drive_alive(self):
        # First round claimed torque always ends in 8 ms. A leg lowering its load at 12 rad/s returns 165 W, which holds the rail near 16 V.
        P = 17.28 * 12 - 1.5 * .039 * 27 ** 2; self.assertAlmostEqual(s.lowering_W(12), P, places=6); self.assertAlmostEqual(P, 164.7, delta=.1)
        r = s.bus(2.4e-3, .1, regen=P, dump=True)
        self.assertIsNone(r['dead_s']); self.assertAlmostEqual(r['end_V'], math.sqrt(1.5 * P), delta=.02)
        edge = s.lowering_speed(5.4); self.assertAlmostEqual(edge, 3.59, delta=.01)
        self.assertIsNone(s.bus(2.4e-3, .1, regen=s.lowering_W(edge * 1.05), dump=True)['dead_s'])
        self.assertIsNotNone(s.bus(2.4e-3, .1, regen=s.lowering_W(edge * .95), dump=True)['dead_s'])
        self.assertAlmostEqual(s.lowering_speed(8.), (64 / 1.5 + 1.5 * .039 * 27 ** 2) / 17.28, places=6)      # x1 and r4.11 gate driver
        self.assertGreater(r['end_V'], s.F['brake_hold_V'])                 # so the brakes need their own switch-off

    def test_gravity_helps_the_fault(self):
        f = s.report()['frozen_drive']
        self.assertAlmostEqual(f['added_joint_speed_rad_s'], (34.56 + 17.28) / .2 * 8.006e-3, delta=.01)
        self.assertAlmostEqual(f['arm_added_speed_rad_s'], (9.6 + 3.2) / .05 * 15.01e-3, delta=.01)

    def test_backup_cut_waits_for_the_reset(self):
        # studies/resetstop: a supply cut at the same moment as the reset lets a stuck drive push the rail over 200 V. So the backup cut starts 3 ms later.
        d = s.report(); x = d['cut_as_backup_to_reset']; a = 259.2; t = 11.006e-3
        self.assertAlmostEqual(x['torque_gone_s'], t, delta=1e-5); self.assertAlmostEqual(x['added_joint_speed_rad_s'], a * t, delta=.01)
        w = a * t; v = w + 86.4 * .02; self.assertAlmostEqual(x['travel_until_brake_holds_deg'], math.degrees(a * t * t / 2 + w * .02 + 86.4 * .02 ** 2 / 2 + v * v / 2 / 57.6), delta=.02)
        self.assertEqual(json.loads((ROOT / 'studies/resetstop/motor.json').read_text())['heavy']['frozen at full voltage for 15 ms, at rest, supply cut at the same moment']['bus_v'] > 200, True)

    def test_report_quotes_the_stop_table(self):
        doc = (ROOT.parents[1] / 'docs/independent-commercial/ARCHITECTURE.md').read_text().replace('**', ''); d = s.report(); f = d['frozen_drive']; trav = f['travel_until_brake_holds_deg']; b = d['cut_as_backup_to_reset']
        low = d['lowering']['travel_until_brake_holds_from_6_25_rad_s_deg']; low = (low['reset lead after a dead supervisor'], low['certified drive input'], None, None)
        for (row, t, w, deg), down in zip((('Reset lead, or the same input on a custom card', '1.04 ms', d['joint_stop']['added_joint_speed_rad_s'], trav['reset lead after a dead supervisor']), ('Everest certified input', '6.3 ms, plus detection', s.fault(s.F['sto_s'])[0], trav['certified drive input']),
                               ('Branch cut with drain resistor', '8 ms', f['added_joint_speed_rad_s'], trav['branch cut and drain']), ('Branch cut as the backup, 3 ms after a reset', '11 ms', b['added_joint_speed_rad_s'], b['travel_until_brake_holds_deg'])), low):
            self.assertIn(f"| {row} | {t} | {w:.1f} rad/s | {deg:.{1 if deg < 10 else 0}f}° | {f'{down:.0f}°' if down else 'Torque does not end'} |", doc)

    def test_fault_while_lowering_by_hand(self):
        # Already lowering at 6.25 rad/s: 20 ms of free fall, then a 28.8 N.m brake against 17.28 N.m of load.
        t = s.report()['lowering']['travel_until_brake_holds_from_6_25_rad_s_deg']; v = 6.25 + 86.4 * .02
        self.assertAlmostEqual(t['torque simply lost'], math.degrees(6.25 * .02 + 86.4 * .02 ** 2 / 2 + v * v / 2 / 57.6), places=6); self.assertGreater(t['torque simply lost'], 15 * s.fall())
        rail = math.sqrt(1.5 * s.lowering_W(6.25)); self.assertAlmostEqual(rail, 9.9, delta=.01); self.assertGreater(rail, s.F['other_driver_dead_V']); self.assertIsNone(t['branch cut'])      # so a cut does not end torque

    def test_travel_until_the_brake_holds(self):
        # replication/cutoff steps the same motion in time and gets 2.48 and 11.03 degrees. Winding rise time is why it differs slightly.
        t = s.report()['frozen_drive']['travel_until_brake_holds_deg']
        self.assertAlmostEqual(t['torque simply lost'], 2.48, delta=.03); self.assertAlmostEqual(t['branch cut and drain'], 11.03, delta=.2)
        w = 86.4 * .02; self.assertAlmostEqual(t['torque simply lost'], math.degrees(.5 * 86.4 * .02 ** 2 + w * w / 2 / 57.6), places=6)
        self.assertLess(t['reset lead after a dead supervisor'], t['certified drive input'])

    def test_priced_certified_drive_uses_its_own_time(self):
        self.assertIn('XCR', m.P['everest']['item']); self.assertIn('XCR', s.FACTS['sto_s'][2]); self.assertEqual(s.F['sto_s'], 6.3e-3)

    def test_fault_tree_cut_sets(self):
        singles = {next(iter(x)) for x in s.cuts(s.TREES['torque stays after a bad drive, main contactor as second cut']) if len(x) == 1}
        self.assertEqual(singles, {'supervisor program keeps permission wrongly', 'output sensor reads plausibly wrong'})
        self.assertEqual(s.cuts(('and', 'a', ('or', 'a', 'b'))), {frozenset('a')})

    def test_untested_chance_by_hand(self):
        t = s.TREES['torque stays after a bad drive, branch cut only']
        self.assertAlmostEqual(s.chance(t, 10000), 260e-9 * 10000 / 2, places=9)

    def test_bom_and_saved_results(self):
        d = json.loads((ROOT / 'architecture/supervisor.json').read_text())
        rows = csv.DictReader((ROOT / 'architecture/supervisor_bom.csv').read_text().splitlines())
        total = sum(int(r['qty']) * float(r['likely']) for r in rows)
        self.assertAlmostEqual(d['card_cost_USD']['likely'], total, delta=.1)
        bom = (ROOT / 'architecture/supervisor_bom.csv').read_text()
        for part in ('EEH-ZS1J151V at the input', 'V10P10 from output', 'V10P10 across the resistor', 'Precharge'): self.assertIn(part, bom)   # missing from the first list
        self.assertAlmostEqual(d['frozen_drive']['torque_gone_s'], s.report()['frozen_drive']['torque_gone_s'], delta=1e-5)
        self.assertLess(max(d['branch_A'].values()), d['card_rating_A'])


if __name__ == '__main__':
    unittest.main()
