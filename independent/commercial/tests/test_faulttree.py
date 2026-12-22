"""Checks for studies/faulttree. Each uses a hand calculation or a second, separate method.

    bin/light python3 -B -m unittest tests.test_faulttree      (from independent/commercial)
"""
import json, math, sys, unittest
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parents[1] / 'studies/faulttree'
sys.path.insert(0, str(HERE))
import bridge as b, tree as t
from params import P, COST

L = t.LIKELY
SAVED = json.loads((HERE / 'results.json').read_text())
DOC = (HERE.parents[3] / 'docs/independent-commercial/topics/FAULTTREE.md').read_text()


class Bridge(unittest.TestCase):
    def test_two_shorts_match_ohms_law(self):
        # 37.8 V across two windings, two paths and two 3 milliohm switches, rotor held.
        self.assertAlmostEqual(b.run(('ah', 'bl'), hold_speed=True, seconds=.01)['end_A'], 37.8 / (2 * .044 + .006), delta=2)

    def test_one_short_drags_and_energy_balances(self):
        r = b.run(('ah',), speed=12., hold_speed=True, seconds=4 * b.turn(12.))
        self.assertLess(r['mean_joint_Nm'], -20)                                        # brakes hard with every gate off
        self.assertAlmostEqual(-r['mean_joint_Nm'] * 12 / r['mean_loss_W'], 1, delta=.03)  # shaft power in = heat out
        self.assertGreater(b.run(speed=12., hold_speed=True, seconds=.02)['mean_joint_Nm'], -.5)  # a healthy drive coasts

    def test_supply_cut_does_not_remove_that_drag(self):
        self.assertLess(b.run(('ah',), speed=12., hold_speed=True, cut=0., dump=True, seconds=10 * b.turn(12.))['mean_joint_Nm'], -20)

    def test_one_short_makes_no_torque_at_rest(self):
        self.assertLess(abs(b.run(('ah',), hold_speed=True, seconds=.005)['mean_joint_Nm']), .05)

    def test_shorts_and_a_frozen_processor_do_not_run_away(self):
        half = 180 / 7 / 8
        for a in range(0, 12, 3):
            r = b.run(('ah', 'bl'), angle=a * math.pi / 6, seconds=.04, dt=1e-6)
            self.assertLess(max(r['max_deg'], -r['min_deg']), 2 * half)                 # swings past the rest angle, at most as far again
        r = b.run(frozen=(60 * b.R, math.pi / 2), iq=60., seconds=.3, dt=2e-6)
        self.assertAlmostEqual(r['moved_deg'], 90 / 7 / 8, delta=.2)                    # settles a quarter electrical turn on

    def test_frozen_processor_drops_a_load_that_rises(self):
        # Review: the first version froze an unloaded joint only and called a freeze harmless. By hand, the frozen vector pulls with
        # HELD x cos(electrical angle moved), so it holds at most HELD: below that the joint rests at acos(rise), above it slips.
        self.assertAlmostEqual(b.HELD, .08 * 30 * 8, places=9)
        self.assertAlmostEqual(b.frozen_hold(.8, seconds=.3)['moved_deg'], math.degrees(math.acos(.8)) / 7 / 8, delta=.05)
        self.assertLess(b.frozen_hold(1.05)['min_deg'], -10)
        f = b.drag(b.HELD); edge = 1 + f / b.HELD; self.assertAlmostEqual(edge, 1.107, delta=.001)      # friction moves the edge, no more
        self.assertGreater(b.frozen_hold(edge - .03, friction=f)['min_deg'], -1.); self.assertLess(b.frozen_hold(edge + .05, friction=f)['min_deg'], -10)

    def test_travel_to_rest_by_hand(self):
        # Torque for 18 ms, coast to 38 ms, then the brake. Constant torque in each part, no friction.
        w = 34.56 * .018 / .22; hand = w * .018 / 2 + w * .020 + w * w * .22 / 2 / 30
        self.assertAlmostEqual(b.travel(.008, friction=0., brake_after_cut=True)['total_deg'], math.degrees(hand), delta=.05)
        self.assertGreater(b.travel(.008)['total_deg'], 2 * b.moved_in(.018))                 # what the first version left out
        gap = lambda **k: b.travel(.008, **k)['total_deg'] - b.travel(.001, **k)['total_deg']
        self.assertGreater(gap(), 1.5); self.assertGreater(gap(brake=0.), 20)
        self.assertGreater(b.travel(0., 12., torque=0.)['total_deg'], 40)                      # from full speed even a normal stop takes this

    def test_travel_with_gravity_by_hand(self):
        # The first report left gravity out. Torque 34.56 and load 17.28 N.m for 18 ms, load alone to 30 ms, then a 30 N.m brake against the load.
        a, g, c = 51.84 / .22, 17.28 / .22, (30 - 17.28) / .22; w = a * .018; v = w + g * .012
        hand = w * .018 / 2 + w * .012 + g * .012 ** 2 / 2 + v * v / 2 / c
        self.assertAlmostEqual(b.travel(.008, friction=0., load=17.28)['total_deg'], math.degrees(hand), delta=.05)
        self.assertGreater(b.travel(.008, load=17.28)['total_deg'], 3 * b.travel(.008)['total_deg'])
        lost = math.degrees(.5 * g * .02 ** 2 + (g * .02) ** 2 / 2 / c); self.assertAlmostEqual(b.travel(0., torque=0., notice=0., friction=0., load=17.28)['total_deg'], lost, delta=.02)
        with self.assertRaises(ValueError): b.travel(.008, brake=16., load=17.28)              # planted: a brake weaker than the load
        self.assertGreater(b.travel(.000044, load=17.28)['total_deg'], 10)                     # so even the fastest stop leaves our 10 degree window

    def test_friction_rule_starts_from_motor_side_torque(self):
        # 0.37 N.m plus 8.8% of the calculated motor-side torque. Written for a load it is .4057 + .0965 x load (bench/joints.json). They must agree.
        p = json.loads((HERE.parents[1] / 'bench/joints.json').read_text())['planetary']['gear']; f = b.drag(b.HELD)
        self.assertAlmostEqual(f, .37 + .088 * 19.2, places=9); self.assertAlmostEqual(p['fric_fixed_nm'] + p['fric_load'] * (b.HELD - f), f, delta=.002)

    def test_ten_degrees_by_hand(self):
        self.assertAlmostEqual(b.J, .2 + 3.125e-4 * 64, places=9)                               # rotor inertia counts too
        self.assertAlmostEqual(b.time_to_move(10), math.sqrt(2 * .17453 * .22 / 34.56), delta=1e-4)
        self.assertGreater(b.moved_in(.052), 10); self.assertLess(b.moved_in(.018), 2)


class Tree(unittest.TestCase):
    def test_bought_alone_by_hand(self):
        c = t.causes(L, 'bought')
        self.assertAlmostEqual(c['wrong setting'], 10 * .012 * .2 * .4, places=9)
        self.assertAlmostEqual(c['operator command'], 100 * .012 * .01, places=9)
        self.assertAlmostEqual(c['wiring or connector'], .01 * .05 * (1 - .7 * .85), places=9)
        self.assertAlmostEqual(c['frozen processor, load rises'], (3e-4 + 25e-9 * 500) * .3, places=9)
        every = .0096 + .012 + .01 + .005 * .15 + .0002025 + 1.0125e-6 + 9.375e-5
        self.assertAlmostEqual(t.total(t.tree(L, 'bought')['runaway']), .9 * every, delta=1e-6)
        self.assertAlmostEqual(t.total(t.tree(L, 'bought', button=False)['runaway']), .97 * every, delta=1e-6)

    def test_random_sampling_of_every_step_agrees(self):
        # A second method: draw each basic event as a coin and follow it through. Inputs are pushed high so that events occur.
        q = {k: v[2] for k, v in P.items()}; q.update(sessions=1, slip=.4, slip_harm=.5, settings=1, hep=.4, flaw_custom=.4, wire=.4, watch=.7, watch_op=.4, card_dead=.3, veto_dead=.4, reset_dead=.4, hang=.1)
        rng = np.random.default_rng(5); n = 400000; coin = lambda x: rng.random(n) < x
        for o in ('bought', 'bought+cut', 'bought+modules', 'bought+reset', 'custom', 'custom port'):
            custom = o.startswith('custom'); same = o == 'custom'; hit = np.zeros(n)
            for cause, start in {'wrong setting': coin(.4) & coin(q['run_set']) & ~coin(q['self_set']), 'operator command': coin(.4) & coin(.5),
                    'wiring or connector': coin(.4) & coin(q['run_wire']) & (coin(q['defaults']) | ~coin(q['self_enc'])),
                    'frozen processor, load rises': coin(.1) & coin(q['run_freeze']),
                    'hardware design flaw, all axes': coin(.4 if custom else q['flaw_bought']) & coin(q['run_flaw']),
                    'firmware bug, all axes': (coin(1 - math.exp(-20 * 2.5 * .03)) if same else coin(.05) | (coin(1 - math.exp(-4 * 2.5 * .03)) & custom))}.items():
                caught = coin(q['human_stop'])
                if o != 'bought':
                    works = ~(coin(.4 if custom or o == 'bought+reset' else .3) & ~coin(q['test_finds'])) & coin(.4 if cause == 'operator command' else .7)
                    if o == 'bought+modules': works &= coin(q['contactor_ok'])
                    if cause == 'wrong setting' or same and cause.startswith('firm'): works &= ~coin(q['same_hand'])
                    if (custom or o == 'bought+reset') and cause.startswith('hard'): works &= ~coin(q['shared_board'])
                    caught |= works
                hit += start & ~caught
            r = t.tree(q, o)['runaway']; want = t.total(r) - r['sensor chip'] - t.causes({**q, 'hang': 0.}, o)['frozen processor, load rises']
            self.assertAlmostEqual(hit.mean() / want, 1, delta=.03, msg=o)

    def test_gate_stop_gets_no_credit_for_a_short(self):
        for o in ('bought', 'certified', 'bought+cut', 'custom mature'): self.assertEqual(t.shorts(L, o), t.shorts(L, 'bought'))
        self.assertEqual(t.total(t.tree(L, 'certified')['battery_short']), t.total(t.tree(L, 'bought')['battery_short']))
        x = t.tree(L, 'bought+cut')['battery_short']; bare = t.total(t.tree(L, 'bought')['battery_short'])
        self.assertLess(t.total(x) - x['flaw in the new card'], .1 * bare); self.assertGreater(x['flaw in the new card'], bare)   # the card brings its own path

    # Each test down to the false-stop limit guards one error an independent reviewer found in the first version.
    def test_a_false_stop_unloads_every_joint_on_the_branch(self):
        d = lambda o, **k: t.tree(L, o, **t.R24, **k)['drop']['false stop']
        self.assertAlmostEqual(d('bought+cut'), 16 * 1 * .01); self.assertAlmostEqual(d('bought+modules'), .16)     # 6 branches x 16/6 joints x brake
        self.assertAlmostEqual(d('bought+reset'), 6 * .01); self.assertAlmostEqual(d('custom'), .06)                # one joint each
        self.assertAlmostEqual(d('custom', whole_branch=True), .16)

    def test_every_option_has_the_same_button_so_torque_off_adds_nothing_here(self):
        for shape in (t.ONE, t.R24, t.R48):
            self.assertAlmostEqual(t.total(t.tree(L, 'certified', **shape)['runaway']), t.total(t.tree(L, 'bought', **shape)['runaway']), places=12)
        self.assertEqual(COST['estop'][1], t.money()['r24']['bought'][1] - 16 * COST['drive'][1])

    def test_new_card_has_its_own_first_build_flaws(self):
        x = t.tree(L, 'bought+cut', **t.R24)
        self.assertAlmostEqual(x['no_drive']['flaw in the new card'], .1 * 16 / 6); self.assertAlmostEqual(x['drives_destroyed']['flaw in the new card'], .1 * 16 / 6 * .3)
        self.assertEqual(t.tree(L, 'bought')['no_drive']['flaw in the new card'], 0)

    def test_ported_firmware_removes_most_of_the_custom_penalty(self):
        self.assertAlmostEqual(t.new_bug(L, 'custom port'), 1 - .99 * math.exp(-.01), places=9)
        a, c, o = (t.total(t.tree(L, k)['runaway']) for k in ('bought+cut', 'custom', 'custom port')); self.assertLess(o - a, .4 * (c - a))

    def test_order_at_robot_scale(self):
        r = {o: t.total(t.tree(L, o, **t.R24)['runaway']) for o in t.OPTIONS}
        self.assertLess(r['custom'], r['bought+modules'])                       # shop-bought modules lose to a first custom build
        self.assertLess(r['bought+reset'], r['custom']); self.assertLess(r['bought+cut'], r['custom'])
        p = SAVED['robot_24']['pairs']['as_found']['chance']
        self.assertLess(p['bought+cut beats custom']['runaway_plus_drop'], .5); self.assertGreater(p['bought+reset beats custom']['runaway_plus_drop'], .5)

    def test_break_even_depends_on_robot_size(self):
        x = SAVED['break_even_scale']; self.assertIsNone(x['one']['bugs_only']); self.assertGreater(x['r24']['bugs_only'], 0)
        self.assertLess(x['one']['bugs_and_flaws'], x['r24']['bugs_and_flaws']); self.assertLess(x['r24']['bugs_and_flaws'], x['r48']['bugs_and_flaws'])

    def test_watcher_price_follows_the_board_study(self):
        q = json.loads((HERE.parents[0] / 'mincustom/designs.json').read_text())['board_USD_by_quantity']['A-set: one hub, eight reset leads, eight angle leads']
        self.assertEqual(COST['reset_set'][:2], (round(q['50']), round(q['5'])))              # was 110 and 217, from an older parts list

    def test_report_quotes_the_saved_numbers(self):
        d = json.loads((HERE / 'bridge.json').read_text()); g, level = d['travel_with_gravity_helping'], d['travel_to_rest']; doc = DOC.replace('**', '')
        for row, k in (('Reset lead, 0.04 ms', 'reset_lead_44us'), ('Gate veto, 1 ms (assumed)', 'gate_veto_1ms'), ('Certified drive, 6.3 ms', 'certified_6_3ms'), ('Supply cut card, 8 ms', 'power_cut_card_8ms'), ('Contactor, 42 ms', 'modules_contactor_42ms')):
            cells = next(l for l in doc.splitlines() if l.startswith(f'| {row} |')).strip('| ').split(' | ')[1:]
            for cell, near, late in ((cells[0], g['deg']['from 0 rad/s'], g['brake_fed_from_the_cut_supply']['from 0 rad/s']), (cells[1], level['deg']['brake_30Nm from 0 rad/s'], level['brake_fed_from_the_cut_supply_30Nm']['from 0 rad/s'])):
                want = [near[k]] + ([late[k]] if k in late else []); got = [float(x) for x in cell.rstrip('°').split('–')]; self.assertEqual(len(got), len(want), row)
                for x, y in zip(got, want): self.assertAlmostEqual(x, y, delta=.5 if y > 10 else .051, msg=row)
        m = SAVED['money_USD']['r24']
        for o in ('bought', 'bought+reset', 'bought+cut', 'custom'): self.assertIn(f'${m[o][1]:,.0f}', doc, o)

    def test_settings_do_nothing_in_current_mode(self):
        # The vendor code checks the two limits only inside its position routine (emulator/README.md). The first report gave them credit in every mode.
        m = SAVED['by_drive_mode']; self.assertEqual(t.rounded(t.by_drive_mode(t.LIKELY)), m)
        for s in m.values(): self.assertEqual(s['current_mode']['stand_and_written_test'], s['current_mode']['those_plus_settings']); self.assertLess(s['position_mode']['those_plus_settings'], s['position_mode']['stand_and_written_test'])
        a, c = m['r24']['position_mode'], m['r24']['current_mode']
        for x in (a, c): self.assertAlmostEqual(1 - x['stand_and_written_test'] / x['as_found'], 2 / 3, delta=.03)
        self.assertIn(f"from {a['stand_and_written_test']:.3f} to {a['those_plus_settings']:.3f}. In current mode it stays at {c['those_plus_settings']:.3f}", DOC)

    def test_low_end_of_new_code_is_the_counted_c(self):
        self.assertEqual(P['kloc'][0], 1.6)      # 1,609 lines of .h at e77d0b5. The 1,990 lines of Python run on a computer

    def test_shared_bug_does_not_grow_with_joints_but_part_failures_do(self):
        a, z = t.causes(L, 'bought'), t.causes(L, 'bought', **t.R48)
        self.assertEqual(a['firmware bug, all axes'], z['firmware bug, all axes']); self.assertAlmostEqual(z['wrong setting'] / a['wrong setting'], 32)

    def test_handbook_transistor_rate_by_hand(self):
        self.assertAlmostEqual(math.exp(-1925 * (1 / 334.2 - 1 / 298)), 2.005, delta=.02)  # the paper's temperature factor is a junction near 61 C
        self.assertAlmostEqual(.012e-6 * 2.005 * 8 * 8 * 1 * 1e9, 1540, delta=1)
        self.assertAlmostEqual(math.sqrt(5 * 1540), P['fet'][1], delta=1)

    def test_where_the_watcher_sits_does_not_matter(self):
        r = t.perfect_veto(L); self.assertLess(r['bought_with_perfect_watcher'], r['bought_with_cut'])
        self.assertLessEqual(r['bought_with_perfect_watcher'], r['custom_perfect_veto'])

    def test_false_stop_limit(self):
        for shape in (t.ONE, t.R24):
            for o in ('bought+cut', 'bought+reset'):
                q = {**L, 'nuisance': t.false_stop_limit(L, shape, o)}
                self.assertAlmostEqual(t.harms(q, 'bought', shape)[1], t.harms(q, o, shape)[1], places=9)
        self.assertLess(t.false_stop_limit(L, t.R24), L['nuisance']); self.assertGreater(t.false_stop_limit(L, t.R24, 'bought+reset'), L['nuisance'])

        n = t.next_step(L, t.draw(10))          # with the cheap steps in place, modules lose on the plain count and the card wins
        self.assertLess(n['bought+modules']['false_stops_allowed'], L['nuisance']); self.assertGreater(n['bought+cut']['false_stops_allowed'], L['nuisance'])

    def test_inputs_are_ordered_and_sourced(self):
        for k, v in P.items():
            self.assertTrue(v[0] < v[1] < v[2], k); self.assertTrue(v[4].startswith('ours') or v[5], k)
        for k, v in COST.items(): self.assertTrue(v[0] <= v[1] <= v[2], k)

    def test_saved_results_are_current(self):
        now = t.rounded(t.system(L, t.draw(), t.ONE))
        for o in t.OPTIONS: self.assertEqual(now[o]['runaway'], SAVED['one_joint'][o]['runaway'])
        self.assertEqual(t.rounded(t.money()), SAVED['money_USD']); self.assertEqual(now['compare'], SAVED['one_joint']['compare']); self.assertEqual(now['pairs'], SAVED['one_joint']['pairs'])


if __name__ == '__main__': unittest.main()
