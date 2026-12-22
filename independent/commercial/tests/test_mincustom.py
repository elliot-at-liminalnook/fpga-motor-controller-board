"""Fast checks for studies/mincustom. Each simulation is held to a hand calculation written here or beside it.

    bin/light python3 -B -m unittest tests.test_mincustom      (from independent/commercial)
SPDX-License-Identifier: MIT
"""
import json, math, sys, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studies.mincustom import designs as d, make_facts, nets, spice as s

SAVED = json.loads((ROOT / 'studies/mincustom/spice.json').read_text())
DOC = (ROOT.parents[1] / 'docs/independent-commercial/topics/MINCUSTOM.md').read_text()


SHEETS = all(p.exists() for p, _ in make_facts.DOC.values())      # the check opens every one, so one missing sheet is enough to stop it


class Sources(unittest.TestCase):
    @unittest.skipUnless(SHEETS, 'datasheets not downloaded')
    def test_every_quoted_phrase_is_on_its_page(self):
        now = make_facts.report()['facts']; self.assertEqual([f['fact'] for f in now if not f['phrase_on_page']], [])
        self.assertEqual(now, json.loads((ROOT / 'studies/mincustom/facts.json').read_text())['facts'])        # the stored record is what a copy without the sheets relies on

    @unittest.skipUnless((ROOT / 'vendor/moteus/hw').exists(), 'vendor source not fetched')
    def test_reset_is_on_connector_pin_2_and_enable_is_not_on_any(self):
        for name, path in nets.EAGLE.items():
            row = nets.summary(nets.eagle(path))
            self.assertEqual(row['reset reaches debug connector, pin'], '2', name)
            self.assertTrue(row['MOTOR_ENABLE reaches only processor and driver'], name)
        for name, row in json.loads((ROOT / 'studies/mincustom/nets.json').read_text())['boards'].items():
            self.assertEqual((row['reset reaches debug connector, pin'], row['anything else on reset']), ('2', []), name)
            self.assertTrue(row['MOTOR_ENABLE reaches only processor and driver'] and row['MOTOR_HIZ reaches only processor and driver'], name)


    @unittest.skipUnless((ROOT / 'vendor/moteus/docs').exists(), 'vendor source not fetched')
    def test_drawings_of_n1_and_r4_call_the_reset_pin_ground(self):
        # The first report said only that these drawings leave the pin unnamed. They contradict the schematic, which matters for safety.
        self.assertEqual({b: nets.drawn(b)['label_on_pin_2'] for b in ('c1', 'x1', 'r5', 'n1', 'r4')}, dict(c1='NRST', x1='NRST', r5='NRST', n1='GND', r4='GND'))
        # A plain text search wrongly said n1 does: the letters occur inside an embedded picture.
        self.assertEqual({b: nets.drawn(b)['names_reset'] for b in ('c1', 'x1', 'r5', 'n1', 'r4')}, dict(c1=True, x1=True, r5=True, n1=False, r4=False))


    def test_symbol_libraries_are_searched_too(self):
        # The first licence check skipped .kicad_sym files and missed SnapEDA's name in c1, x1 and r5.
        f = json.loads((ROOT / 'studies/mincustom/nets.json').read_text())['licence']['files']
        for b in ('c1', 'x1', 'r5'):
            self.assertGreater(f[f'{b}/moteus.kicad_sym']['mentions_SnapEDA'], 0)
            self.assertEqual(sum(v['third_party_all_rights_reserved'] for k, v in f.items() if k.startswith(b + '/')), 0)

    @unittest.skipUnless((ROOT / 'vendor/moteus/fw').exists(), 'vendor source not fetched')
    def test_shipped_driver_fault_latches(self):
        # A review said the next PWM edge clears the trip. The register table (SLVSDY6A p. 61, in facts.json) limits that to retry mode, and moteus ships latched mode.
        t = (ROOT / 'vendor/moteus/fw/drv8323.h').read_text()
        self.assertIn('OcpMode ocp_mode = OcpMode::kLatchedFault;', t); self.assertRegex(t, r'enum OcpMode \{\s*kLatchedFault,')
        # The stored record, because data sheets are not in Git. Where the sheets are present, the first test above holds that record to them.
        self.assertIn('Active only when OCP_MODE = 01b', [f['phrase'] for f in json.loads((ROOT / 'studies/mincustom/facts.json').read_text())['facts'] if f['phrase_on_page']])


class ResetTail(unittest.TestCase):
    def test_time_by_hand(self):
        # 21 us opto + 175 ohm x 0.1 uF x ln(3.3/0.99) + 0.35 us + 33.3 kohm x 30 pF x ln(3.3/0.8) + 0.2 us = 44.04 us
        hand = 21 + 17.5 * math.log(1 / .3) + .35 + 1.0 * math.log(4.125) + .2
        v = s.veto_logic(); self.assertAlmostEqual(v['hand_s'] * 1e6, hand, delta=.05)
        self.assertAlmostEqual(v['sim_s'], v['hand_s'], delta=.02 * v['hand_s'])

    def test_buffer_current_stays_inside_the_part(self):
        self.assertLess(s.VDD / s.R_SER, .024)                      # 22 mA into 24 mA rated at 3 V

    def test_broken_parts_fail_the_way_the_report_says(self):
        s_ = s.tail_states(); self.assertFalse(s_.pop('running normally, no stop asked')['drive_held_off'])
        got = {k: (v['joint_switch']['drive_held_off'], v['shared_feed']['drive_held_off']) for k, v in s_.items()}
        self.assertEqual(got, dict(nothing_broken=(True, True), lamp_wire_cut_or_hub_dead=(True, True), lead_loses_its_3V3=(False, False), opto_shorted=(False, False),
                                   buffer_output_open=(False, False), plug_out=(False, False),
                                   lamp_switch_shorted=(False, True), lamp_return_wire_touches_ground=(False, True)))      # the two cases first missed: light stuck on

    def test_time_to_notice_by_hand(self):
        # 0.08 x 60 x 8 x 0.9 / 0.2 = 172.8 rad/s2. 1.9 / 172.8 = 11.0 ms, plus 2 + 1 + 1 ms of sensing. The first report simply assumed 2 ms.
        n = s.notice(); self.assertAlmostEqual(n['notice_s'], .015, delta=.0002); self.assertEqual(s.LIKELY_DETECT, .015)
        # Gravity adds or takes away 17.28 / 0.2 = 86.4 rad/s2, so the fault shows after 1.9 / 259.2 + 4 ms or 1.9 / 86.4 + 4 ms.
        for k, hand in dict(gravity_helps=11.33e-3, gravity_opposes=25.99e-3).items(): self.assertAlmostEqual(n['notice_by_direction_s'][k], hand, delta=1e-5)
        self.assertLess(n['window_that_2ms_would_need_rad_s'], 1.39)        # below what healthy heavy joints reach, so 2 ms would stop good joints
        self.assertLess(n['one_step_over_four_frames_rad_s'], n['speed_window_rad_s'] / 4)

    def test_speed_gained_includes_gravity_and_the_priced_certified_drive(self):
        # (34.56 + 17.28) / 0.2 = 259.2 rad/s2. The first report used 172.8, without gravity, and the 4.8 ms of a drive that is not the one priced.
        from architecture import supervisor as a
        t = s.torque_gone(); self.assertAlmostEqual(s.PUSH, 259.2, places=6); self.assertAlmostEqual(s.PUSH * 1e-3, a.fault(1e-3)[0], places=9)
        for k, want in {'certified torque-off drive': a.F['sto_s'], 'branch cut and drain (architecture study)': a.report()['frozen_drive']['torque_gone_s']}.items(): self.assertAlmostEqual(t[k]['stop_s'], want, delta=1e-5)
        doc = DOC.replace('**', '')
        for row, k in (('Reset lead, or stop input inside a changed drive', 'reset line'), ('Certified torque-off drive, 6.3 ms', 'certified torque-off drive'), ('Branch cut and drain, 8 ms', 'branch cut and drain (architecture study)'),
                       ('Main contactor (a large relay) alone, 42 ms', 'contactor alone, 10 ms release plus 32 ms drain')):
            v = t[k]['with_detection_rad_s']; self.assertAlmostEqual(v['15 ms'], 259.2 * (.015 + t[k]['stop_s']), places=6)
            line = next(l for l in doc.splitlines() if l.startswith(f'| {row} |')); self.assertEqual([float(x.split()[0]) for x in line.strip('| ').split(' | ')[1:]], [round(v['15 ms'], 1), round(v['2 ms'], 2 if v['2 ms'] < 1 else 1)])

    def test_winding_energy_goes_to_the_supply(self):
        for c in (100e-6, 470e-6):
            r = s.coast(c); self.assertAlmostEqual(r['winding_J'], .0432, places=5)
            self.assertAlmostEqual(r['sim_s'], r['hand_s'], delta=.06 * r['hand_s'])
            gain, hand = r['sim_peak_V'] - s.VBAT, r['hand_peak_V'] - s.VBAT
            self.assertTrue(.85 * hand < gain <= hand * 1.01)        # diode and winding loss may only lower it

    def test_spinning_joint_needs_added_capacitors(self):
        r = s.spinning(); self.assertGreater(r['peak_V']['100 uF'], 54); self.assertLess(r['peak_V']['470 uF'], 54)
        self.assertAlmostEqual(r['least_capacitance_F'] * 1e6, 168, delta=1)


class BranchCard(unittest.TestCase):
    def test_short_peak_by_hand(self):
        r = s.short(); self.assertAlmostEqual(r['sim_peak_A'], 100 + 37.4 / .5 * 1.6, delta=.05 * r['sim_peak_A']); self.assertLess(r['sim_peak_A'], 400)

    def test_first_card_breaks_the_driver_pin_limits_whatever_the_breakdown_voltage(self):
        # The peak voltage only repeats the breakdown voltage typed into the model, so it is no result. That a limit is passed is.
        for bv in (105., 130.):
            a, b = s.short(front_cap=False, bv=bv), s.short(diode=False, bv=bv)
            self.assertAlmostEqual(a['input_peak_V'], bv, delta=1); self.assertGreater(a['input_peak_V'], 100)     # TPS48111 VS pin
            self.assertAlmostEqual(b['output_min_V'], 37.8 - 3 - bv, delta=3); self.assertLess(b['output_min_V'], -30)      # TPS48111 SRC pin
            self.assertLess(max(a['switch_J'], b['switch_J']), .274)            # inside one transistor's single-pulse avalanche rating
        good = s.short(); self.assertLess(good['switch_peak_V'], 60); self.assertGreater(good['output_min_V'], -5)

    def test_one_output_diode_survives_on_heating_so_the_second_is_margin(self):
        r = s.short(); self.assertAlmostEqual(r['tail_to_10A_s'], .5e-6 * r['sim_peak_A'] / 1., delta=.15 * r['tail_to_10A_s'])       # about 1 V of drop
        self.assertLess(r['sim_peak_A'] ** 2 * r['tail_to_10A_s'], .1 * 180 ** 2 * 10e-3 / 2)      # upper bound here against the half sine it is rated for

    def test_inrush(self):
        for r in (s.inrush(), s.inrush(15.)): self.assertAlmostEqual(r['sim_peak_A'], r['hand_peak_A'], delta=.02 * r['hand_peak_A'])
        r = s.inrush(); self.assertLess(r['each_of_four_transistors_if_even_A'], 400); self.assertGreater(r['time_to_95pct_s'], 100e-6)     # rating covers 100 us only
        r = s.inrush(15.); self.assertAlmostEqual(r['resistor_J'], r['capacitor_J'], delta=.02 * r['capacitor_J'])
        self.assertAlmostEqual(r['time_to_95pct_s'], 3 * 15.08 * 2.4e-3, delta=.02 * .108)

    def test_clamp(self):
        r = s.clamp(); self.assertAlmostEqual(r['sim_peak_V'], math.sqrt(42 ** 2 + 2 * 500.4 * 5e-6 / 470e-6), delta=.05)
        self.assertLess(r['switch_peak_V'], 45); self.assertGreater(s.clamp(diode=False)['switch_peak_V'], 100)

    def test_shorted_clamp_hides_from_the_overcurrent_trip(self):
        c = s.stuck()['clamp_shorted']; self.assertTrue(c['below_trip_level']); self.assertAlmostEqual(c['branch_A'], 25.2, places=1)


class Fork(unittest.TestCase):
    def test_trip(self):
        for l in (1e-6, 16e-6):
            r = s.trip(l); self.assertAlmostEqual(r['sim_peak_A'], r['hand_peak_A'], delta=.02 * r['hand_peak_A'])

    def test_built_in_trip_overshoots_far_past_its_level(self):
        # 42 A/us x (4 + 0.2 + 1.365) us = 233.7 A on top of the level. The first report compared levels only.
        b = s.builtin(); slow, fast = b['200 mV, 4 us filter'], b['200 mV, 1 us filter']
        self.assertAlmostEqual(slow['overshoot_1uH_A'], 42 * (4 + .2 + 1.365), delta=.1); self.assertAlmostEqual(fast['overshoot_1uH_A'], 42 * (1 + .2 + 1.365), delta=.1)
        for r in b.values():
            if isinstance(r, dict):
                for sim, hand in zip(r['sim_peak_1uH_lowest_and_highest_A'], (r['peak_1uH_hot_A'][0], r['peak_1uH_cold_A'][1])): self.assertAlmostEqual(sim, hand, delta=.01 * hand)
        self.assertGreater(fast['peak_1uH_hot_A'][0], s.trip(1e-6)['sim_peak_A'])          # the changed board is still lower than the best setting
        self.assertEqual(b['shunt trip, lowest 250 mV on 0.5 mohm'], 500)

    def test_gain_setting_matches_the_new_amplifier(self):
        q = list(s.sense().values()); self.assertAlmostEqual(q[1]['A_per_step'], q[2]['A_per_step'])


class Score(unittest.TestCase):
    def test_saved_results_match_the_code(self):
        self.assertEqual(json.loads(json.dumps(d.rounded(d.table()))), json.loads((ROOT / 'studies/mincustom/designs.json').read_text())['options'])
        self.assertEqual(s.rounded(s.veto_logic()), SAVED['reset_veto']); self.assertEqual(s.rounded(s.torque_gone()), SAVED['torque_gone']); self.assertEqual(s.rounded(s.notice()), SAVED['notice'])

    def test_one_board_by_hand(self):
        # tails at 40: between the 5 and 50 columns on a log scale
        f = math.log10(8); parts = {5: .28 + .3 + .1 + 1.5 + .8 + 6, 50: .17 + .2 + .05 + 1.2 + .6 + 3.5}
        self.assertAlmostEqual(d.price('A-tail', 40), (parts[5] * (1 - f) + parts[50] * f + .2) / .95 + 60 / 40, places=6)

    def test_weights_sum_to_one_and_a_perfect_option_scores_100(self):
        self.assertAlmostEqual(sum(v[0] for v in d.HAZARD.values()), 1)
        self.assertAlmostEqual(d.removed('A', bend={(h, 'A'): 1e9 if v[1]['A'] else 0 for h, v in d.HAZARD.items()}), 100 * (1 - .08))      # only the hard short is left

    def test_stock_trip_setting_gets_credit_but_less_than_the_changed_board(self):
        # The first score gave the bought drives nothing for fast overcurrent, though a saved setting lowers a trip that works without the processor.
        x = d.HAZARD['Very fast overcurrent in the motor wires'][1]; b = s.builtin(); board = s.trip(1e-6)['sim_peak_A']
        self.assertLess(b['200 mV, 4 us filter']['peak_1uH_hot_A'][1], b['700 mV, 4 us filter']['peak_1uH_hot_A'][0]); self.assertGreater(b['200 mV, 1 us filter']['peak_1uH_hot_A'][0], board)
        for o in ('A', 'A + clamp', 'B', 'A + B'): self.assertTrue(0 < x[o] < x['C + hub + clamp'] < x['Revision E as costed'], o)
        self.assertAlmostEqual(d.removed('A + clamp'), 100 * (.3 * d.held('reset line') + .08 * .1 + .2 * .9 + .15 * .8 + .07 * .9 + .05 * .5 + .07 * .4), places=6)

    def test_report_quotes_the_saved_scores(self):
        x = json.loads((ROOT / 'studies/mincustom/designs.json').read_text()); doc = DOC.replace('**', '')
        for o, name in (('A', 'A'), ('A + clamp', 'A + clamp'), ('B', 'B'), ('A + B', 'A + B'), ('C + hub + clamp', 'C + watchers + clamp'), ('Revision E as costed', 'Revision E as costed')):
            v = x['options'][o]; row = next(l for l in doc.splitlines() if l.startswith(f'| {name} | ')).strip('| ').split(' | ')
            self.assertEqual((float(row[1]), float(row[4]), float(row[5])), (round(v['risk_removed_points']), round(v['points_per_1000_USD']['10'], 2), round(v['points_per_engineering_month'], 0 if float(row[5]) >= 10 else 1)), o)
        views = x['points_when_added_risk_counts']; wins = x['most_risk_removed_when_added_risk_counts']; names = ('Risk removed only', '24 joints, runaways it causes included', '24 joints, dropped loads also included', '1 joint, runaways it causes included', '1 joint, dropped loads also included')
        for name, k in zip(names, views):
            row = next(l for l in doc.splitlines() if l.startswith(f'| {name} |')).strip('| ').split(' | ')
            self.assertEqual([int(c) for c in row[1:5]], [round(views[k][o]) for o in ('A + clamp', 'B', 'A + B', 'Revision E as costed')], k); self.assertEqual(int(row[5].split('%')[0]), round(100 * wins[k]['Revision E as costed']), k)

    def test_every_option_pays_upkeep_for_the_same_time(self):
        rows = {r['id']: r for r in __import__('csv').DictReader((ROOT / 'architecture/prices.csv').read_text().splitlines())}
        three = [float(rows['h_custom_keep'][k]) for k in ('low', 'likely', 'high')]; self.assertIn('three years', rows['h_custom_keep']['item'])
        self.assertEqual([3 * k for k in d.EFFORT['Revision E as costed']['keep']], three)
        self.assertEqual(d.one_off('Revision E as costed'), 100 * (2850 + 300) + 56000); self.assertEqual(d.three_years('Revision E as costed'), 431000)

    def test_robot_baseline(self):
        # Eight r4 and eight x1 are replaced by the fork, not sixteen x1. Boards carry the same 1.21 on every option.
        model = (ROOT / 'architecture/model.py').read_text()
        self.assertIn("'moteus': ('c1', 'r4', 'x1'", model); self.assertIn("'r4': (94, 86, 78), 'x1': (175, 165, 155)", model)
        p = lambda n, k: k * d.price(n, 10 * k)
        self.assertAlmostEqual(d.per_robot('A', 10), 1.21 * (p('A-hub', 3) + p('A-tail', 24) + p('S-lead', 24) + 320))
        robots = json.loads((ROOT / 'architecture/model.json').read_text())['robots']['24 | 10']
        self.assertAlmostEqual(d.per_robot('Revision E as costed', 10), robots['custom as costed']['likely'] - robots['moteus']['likely'] + 1.21 * (7 * (92.3136 + 25) + 320), delta=1)

    def test_watcher_can_hear_and_see_its_eight_joints(self):
        qty = lambda design, word: sum(int(r['qty']) for r in d.BOM if r['design'] == design and word in r['part'])
        for design in ('A-hub', 'B'): self.assertEqual((qty(design, 'TCAN1042'), qty(design, 'three CAN FD'), qty(design, 'angle leads')), (3, 1, 1), design)

    def test_added_risk_narrows_and_on_one_joint_reverses_the_lead(self):
        base = d.removed('Revision E as costed') - d.removed('A + B'); self.assertAlmostEqual(base, 8.33 - 100 * .05 * .5, delta=.02)      # 8.33 before the stock trip setting was credited
        one = d.VIEWS['1 joint: runaways, including those an option causes']
        self.assertAlmostEqual(one['Revision E as costed'], 1 - .0245 / .0294, places=6)
        self.assertLess(d.removed('Revision E as costed', push=one), d.removed('A + B', push=one))

    def test_slower_notice_never_helps(self):
        for o in d.EFFORT:
            v = [d.removed(o, push=d.push_row(x)) for x in s.DETECT]; self.assertEqual(v, sorted(v, reverse=True))

    def test_fork_and_full_design_never_win_on_value(self):
        w = d.shake(1500, 7)
        for k in ('points per dollar, 10 robots', 'points per month'):
            self.assertLess(w[k]['C + hub + clamp'] + w[k]['Revision E as costed'], .02)
        self.assertGreater(w['most risk removed']['Revision E as costed'], .5)      # the result that goes against us


if __name__ == '__main__': unittest.main()
