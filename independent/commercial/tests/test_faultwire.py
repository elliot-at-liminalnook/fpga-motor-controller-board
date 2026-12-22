"""Checks of studies/faultwire. SPDX-License-Identifier: Apache-2.0

    bin/light python3 -B -m unittest tests.test_faultwire -v

Needs build/faultwire (studies/faultwire/README.md) for the tests that execute firmware; they are skipped without it.
"""
import json, math, pathlib, re, shutil, subprocess, tempfile, unittest
B = pathlib.Path(__file__).resolve().parents[1]; S = B / 'studies/faultwire'; R = S / 'results'; W = B / 'build/faultwire'; WIRE = W / 'emu-target/release/wire'
load = lambda n: json.loads((R / f'{n}.json').read_text()); rows = lambda n, **k: [r for r in load(n)['rows'] if all(r.get(a) == b for a, b in k.items())]
PERIOD = {('moteus-c1', 30000): 1e6 / 30000, ('moteus-c1', 15000): 1e6 / 15000, ('moteus-n1', 0): 50., ('moteus-x1', 0): 1e6 / 15000}      # us, control steps
RECEIVER = 300.      # us: the longest a receiver may wait for the next change
built = unittest.skipUnless(WIRE.exists() and (W / 'wire.elf').exists(), 'build/faultwire is missing')


def run(image, board, pwm, *a):
    r = subprocess.run([WIRE, W / f'{image}.elf', board, str(pwm), f"{load('build')[image].get('g_ext_watchdog', 0):x}", *map(str, a)], text=True, capture_output=True)
    if r.returncode: raise RuntimeError(r.stderr)
    return [json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')]


class Health(unittest.TestCase):
    """The pin which changes at every control step."""
    def test_no_error_rows(self):
        for f in ('setup', 'stops', 'timing', 'frozen', 'alone', 'alone_work', 'noticed', 'nuisance', 'restart'): self.assertEqual(rows(f, kind='error'), [], f)

    def test_every_freeze_ends_it(self):
        """Nothing changes the pin but a finished control step, so the last change is at most one step and what was left of the running one after the fault."""
        r = [x for x in load('frozen')['rows'] + load('alone')['rows'] if x['kind'] in ('stuck', 'clock') and x.get('case') not in ('main loop', 'wrong gain sign')]; self.assertGreater(len(r), 500)
        for x in r:
            P = PERIOD[x['board'], x['pwm_arg']]; w = x['wire']; self.assertTrue(w['went_quiet'], x); self.assertLess(w['last_change_us'], P, x); self.assertGreater(w['last_change_us'], -P - 25, x)
            self.assertLessEqual(len(w['later']), 1, x)                    # the reset itself: the pin lets go. One change is not a signal
            self.assertLess(w['longest_gap_before_us'], 2 * P + 1, x)

    def test_transistors_off_and_wire_quiet_before_the_receiver_gives_up(self):
        r = [x for x in rows('frozen', kind='stuck') if x['case'] not in ('main loop', 'wrong gain sign')]
        for x in r: self.assertIsNotNone(x['off_us'], x); self.assertLess(x['off_us'], RECEIVER)
        c = rows('frozen', kind='clock'); self.assertGreater(len(c), 60); self.assertLess(max(x['off_us'] for x in c), 1.082e3 + 2)

    def test_faults_the_drive_notices(self):
        """No later than two control steps after the drive's own fault, and with the fault already reported or the command gone."""
        for c in ('driver chip reports a fault', 'supply too high', 'supply too low', 'host sends stop', 'stop wire opens'):
            r = rows('noticed', case=c); self.assertEqual(len(r), 9, c)
            for x in r: P = PERIOD[x['board'], x['pwm_arg']]; self.assertTrue(x['wire']['went_quiet'], x); self.assertLess(x['wire']['last_change_us'], 2 * P + 25 + (400 if c == 'host sends stop' else 0), x)
        for x in rows('noticed', case='commands stop coming'): self.assertAlmostEqual(x['wire']['last_change_us'] / 1e3, 100, delta=3); self.assertEqual(x['mode'], 11)      # the default time limit of commands, 0.1 s

    def test_healthy_or_unseen_faults_keep_it_going(self):
        """The wire says what the drive believes. A frozen angle sensor without error limits is not seen, and the wire says healthy."""
        for x in rows('noticed', case='none') + rows('noticed', case='angle sensor freezes'):
            self.assertFalse(x['wire']['went_quiet'], x); self.assertEqual(x['mode'], 10)

    def test_never_quiet_while_working(self):
        """Longest wait between changes in the heaviest work we know, saving and listing the settings included: a receiver of 150 us does not trip."""
        r = [x for x in rows('nuisance') if x['wire_gap_us'] is not None and x['mode'] == 10 and x['fault'] in (0,) or x['kind'] == 'listing']; self.assertGreater(len(r), 25)
        for x in r: self.assertLess(x['wire_gap_us'], 150, x)

    def test_a_stuck_main_loop_without_the_watchdog_patch(self):
        """The first report left this out of its count: the pulse goes on until the drive's own command time limit, 0.1 s as delivered, and the transistors stay on."""
        r = [x for x in load('alone')['rows'] + load('alone_work')['rows'] if x.get('case') == 'main loop']; self.assertEqual(len(r), 10); self.assertEqual({x['board'] for x in r}, {'moteus-c1', 'moteus-n1', 'moteus-x1'})
        for x in r: self.assertAlmostEqual(x['wire']['last_change_us'] / 1e3, 100, delta=3); self.assertIsNone(x['off_us']); self.assertGreater(x['wire']['changes_after_fault'], 1000)
        for x in rows('frozen', case='main loop'): self.assertLess(x['wire']['last_change_us'], 31e3); self.assertLess(x['off_us'], 43.5e3)

    def test_healthy_work_without_the_watchdog_patch(self):
        """Holding, a full bus, streaming and listing are quiet. Saving the settings of a holding motor is not: fault 37 and a pulse gone for 0.2 s."""
        r = rows('alone_work'); ok = [x for x in r if x['kind'] == 'listing' or x['kind'] == 'nuisance' and x['motor_on'] and x['mode'] == 10]; self.assertGreater(len(ok), 15)
        for x in ok: self.assertLess(x['wire_gap_us'], 150, x)
        s = [x for x in r if x['kind'] == 'save' or x.get('fault') == 37 and x['wire_gap_us'] > 150e3]; self.assertEqual(len(s), 6)
        for x in s: self.assertEqual(x['fault'], 37); self.assertGreater(x['wire_gap_us'], 190e3)
        for x in rows('nuisance', kind='save'): self.assertEqual(x['fault'], 0); self.assertLess(x['wire_gap_us'], 100)      # with both patches the motor keeps holding

    def test_a_level_would_not_do(self):
        """Why it is a pulse: at a freeze the pin stays where it was, high about as often as low. A pin that was high shows one last change when the reset lets it go."""
        r = [len(x['wire']['later']) for x in rows('frozen', image='wire', case='core lockup')]; self.assertEqual(len(r), 60); self.assertGreater(sum(r), 15); self.assertLess(sum(r), 45)


class Stop(unittest.TestCase):
    def test_time_by_hand(self):
        """The wire is read once a control step and must read open twice in a row: 1 to 2 steps after a moment at random, plus the rest of that step."""
        r = rows('stops'); self.assertGreaterEqual(len(r), 7)
        for x in r:
            P = x['period_us']
            for t in x['off_us']: self.assertGreater(t, P); self.assertLess(t, 2 * P + 15)
            for t in x['last_change_us']: self.assertLess(t, P + 15); self.assertGreater(t, -P)
            self.assertEqual((x['stayed_off'], x['ran_again_after_a_stop']), (x['times'], x['times']))

    def test_random_phase(self):
        for x in rows('stops', image='wire'): u = [t / x['period_us'] for t in x['off_us']]; self.assertGreater(max(u) - min(u), .5)      # not always the same moment of the step

    def test_settings(self):
        want = {'as intended': (10, 0), 'stop wire open from the start': (1, 66), 'stop pin in use for something else': (1, 66), 'health pin in use for something else': (10, 0), 'a pin that does not exist': (1, 66), 'settings lost': (10, 0), 'the other two pins': (10, 0)}
        r = rows('setup'); self.assertEqual(len(r), 3 * len(want))
        for x in r:
            self.assertEqual((x['mode'], x['fault']), want[x['case']], x); on = x['case'] in ('as intended', 'the other two pins')
            self.assertAlmostEqual(x['changes_in_20_ms'], 20e3 / x['period_us'] if on else 0, delta=2)      # lost settings: the motor runs, but the wire stays quiet, so the brakes stay shut


class Patch(unittest.TestCase):
    def test_applies_with_and_without_the_watchdog(self):
        ours = sorted((S / 'patches').glob('*.patch')); self.assertEqual(len(ours), 2)
        for first in ([], [B / 'studies/watchdog/patch/0001-watchdog.patch']):
            with tempfile.TemporaryDirectory() as d:
                shutil.copytree(B / 'vendor/moteus/fw', d + '/fw', symlinks=True)
                for p in (*first, *ours): self.assertEqual(subprocess.run(['patch', '-p1', '--quiet', '-i', str(p)], cwd=d, capture_output=True).returncode, 0, p)

    def test_pins_against_the_makers_tables(self):
        """Pin names in the patch are those of fw/moteus_controller.cc for boards c1, n1 and x1."""
        h = (S / 'patches/0002-health-wire.patch').read_text(); got = {int(a): b for a, b in re.findall(r'case (\d+): \{ return (P[A-F]_\d+); \}', h)}; self.assertEqual(got, {13: 'PA_15', 14: 'PB_3', 20: 'PF_1', 23: 'PB_7'})
        t = (B / 'vendor/moteus/fw/moteus_controller.cc').read_text(); i = t.index('aux_options.rs422_re = family2or4'); one, two = t[i:].split('return aux_options', 2)[:2] if 'return aux_options' in t[i:] else (t[i:i + 2500], t[i + 1500:i + 6000])
        for n, pin in got.items(): self.assertRegex(one if n < 20 else two, r'\{ %d, %s,' % (n % 10, pin))

    def test_fits(self):
        b = load('build'); self.assertEqual(b['wire']['control_interrupt_reaches_bank2'], []); self.assertEqual(b['all']['control_interrupt_reaches_bank2'], [])
        for n in ('wire', 'alone', 'all'): self.assertGreaterEqual(b[n]['fast_memory_left'], 0)

    def test_built_from_these_patches(self):
        import hashlib
        for p in (S / 'patches').glob('*.patch'): self.assertIn(f'faultwire/{p.name} {hashlib.sha256(p.read_bytes()).hexdigest()[:12]}', load('build')['wire']['patches'])


@built
class Executed(unittest.TestCase):
    def test_frozen_and_stopped_clock(self):
        for c in ('core lockup', 'clock'):
            x, = run('wire', 'x1', 0, 'stuck', c, .5, 0, .004, 40, 1); self.assertTrue(x['wire']['went_quiet']); self.assertLess(x['wire']['last_change_us'], 67); self.assertLess(x['off_us'], 1090)

    def test_stop_wire(self):
        x, = run('wire', 'c1', 30000, 'stops', 2); self.assertEqual((x['stayed_off'], x['ran_again_after_a_stop']), (2, 2)); self.assertLess(max(x['off_us']), 2 * x['period_us'] + 15)

    def test_planted_wire_not_fitted(self):
        """With the program that lacks our patches the settings are refused, so this suite cannot pass on the wrong firmware."""
        self.assertRaises(RuntimeError, run, 'watchdog', 'c1', 30000, 'stops', 1)


class Joint(unittest.TestCase):
    G = 17.27; I = .2 + 3.1e-4 * 64          # N.m level, kg.m2 with the rotor seen through 8:1 (test_watcher.py)
    PLAY = {180: .29 + .04, 181: .46 + .06, 182: .47 + .06, 183: .48 + .04}      # degrees: gear play of these units plus wind-up, G / stiffness (../studies/watcher/sim.py, unit and LASH)

    def test_fall_by_hand(self):
        """Holding level: free fall from the moment the transistors go off until the brake grips, then the brake stops it. The brake holds the motor side, so the
        load may run on through the gear play. Friction varies from unit to unit and can take up to 15 %."""
        a = (self.G - .4057) / (.2 + 3.1e-4 * 64 * 1.0965); dec = (37.8 + .4 - self.G) / self.I; n = 0
        for x in json.loads((R / 'joint_heavy.json').read_text())['rows']:
            if x['motion'] != 'hold' or x['fault'] != 'processor frozen' or x['way'] == 'moteus as sold': continue
            T = 1e-3 * (x['notice_ms'] - x['torque_off_ms'] + x['brake_ms']); v = a * T; want = math.degrees(a * T * T / 2 + v * v / 2 / dec); n += 1
            self.assertGreater(x['travel_deg'], .85 * want, x); self.assertLess(x['travel_deg'], 1.05 * want + self.PLAY[x['unit']], x); self.assertEqual(x['notice_ms'] < 2, 'wire' in x['way'], x)
        self.assertGreater(n, 60)

    def test_same_as_revision_e(self):
        d = json.loads((R / 'summary.json').read_text())
        for kind in ('heavy', 'arm'):
            w = d[kind]['ways']; self.assertEqual(d[kind]['errors'], 0)
            for f in w['moteus as sold']:
                for b, x in w['moteus, watchdog and wire'][f].items(): self.assertLess(abs(x['worst_extra_mm'] - w['Revision E with its wire'][f][b]['worst_extra_mm']), 3, (kind, f, b))

    def test_headline(self):
        """The numbers at the top of FAULTWIRE.md: worst of three faults, 20 ms brake."""
        w = json.loads((R / 'summary.json').read_text()); top = lambda kind, way: round(max(x['20']['worst_extra_mm'] for x in w[kind]['ways'][way].values()))
        got = [top('heavy', x) for x in ('moteus, watchdog and wire', 'Revision E with its wire', 'moteus as sold', 'moteus, watchdog only', 'moteus, wire and reset lead, no watchdog')]; self.assertEqual(got, [9, 8, 33, 72, 12])
        self.assertEqual([top('arm', x) for x in ('moteus, watchdog and wire', 'Revision E with its wire', 'moteus as sold')], [6, 4, 52])

    def test_letting_go_without_telling_the_brakes_is_worse(self):
        """The watchdog patch alone: on the heavy joint every fault costs more than with moteus as sold, at every brake time."""
        w = json.loads((R / 'summary.json').read_text())['heavy']['ways']
        for f, g in w['moteus, watchdog only'].items():
            for b, x in g.items(): self.assertGreater(x['worst_extra_mm'], w['moteus as sold'][f][b]['worst_extra_mm'] + 15, (f, b))

    def test_a_stopped_clock_is_the_weak_case(self):
        """Left out of the first headline: with the watchdog patch and the wire, 27 mm on the heavy joint at a 20 ms brake, three times the other freezes."""
        w = json.loads((R / 'summary.json').read_text()); top = lambda kind, b: max(x[b]['worst_extra_mm'] for x in w[kind]['ways']['moteus, watchdog and wire, clock stopped'].values()); self.assertEqual([round(top('heavy', '20')), round(top('heavy', '60')), round(top('arm', '20')), round(top('arm', '60'))], [27, 37, 14, 22])

    def test_a_plain_freeze_is_kind_to_the_bare_drive(self):
        """No jump to full voltage first: the bare drive brakes itself, so at a 20 ms brake its middle run ends shorter than a healthy stop and every wired drive's a little longer."""
        w = json.loads((R / 'summary.json').read_text())['heavy']['ways']; m = lambda x: w[x]['processor frozen']['20']['median_extra_mm']; self.assertLess(m('moteus as sold'), -5)
        for x in ('moteus, watchdog and wire', 'moteus, wire and reset lead, no watchdog', 'Revision E with its wire'): self.assertGreater(m(x), 0)

    def test_peak_currents(self):
        """Every stuck case on the heavy joint passes the x1's 120 A (topics/PACKAGE.md). The travel holds only if the power stage lives."""
        d = {}
        for f in ('joint_heavy', 'joint_heavy_reset'):
            for x in json.loads((R / f'{f}.json').read_text())['rows']:
                if x['brake_ms'] == 20 and 'stuck' in x['fault']: d[x['way']] = max(d.get(x['way'], 0), x['i_peak'])
        self.assertEqual({k: round(v) for k, v in d.items() if 'only' not in k and 'clock' not in k}, {'moteus as sold': 306, 'moteus, watchdog and wire': 251, 'Revision E with its wire': 233, 'moteus, wire and reset lead, no watchdog': 286})

    def test_inputs_are_the_measured_times(self):
        """The joint runs use 200 us and 1.082 ms to transistors off, and a wire noticed 0.1 ms later. The firmware runs must not be slower than that in the middle, nor the receiver later."""
        t = (S / 'joint.py').read_text(); cut, clock, wire = (float(x) for x in re.search(r'CUT, CUT_CLOCK, WIRE = ([\d.e-]+), ([\d.e-]+), ([\d.e-]+)', t).groups())
        frozen = [x['off_us'] for x in rows('frozen', kind='stuck') if x['case'] in ('main loop, interrupts off', 'control interrupt', 'timer interrupt', 'core lockup')]; self.assertLessEqual(max(frozen), cut * 1e6 + 5)
        self.assertLessEqual(max(x['off_us'] for x in rows('frozen', kind='clock')), clock * 1e6 + 2); self.assertAlmostEqual((cut + wire) * 1e6, RECEIVER)


class Live(unittest.TestCase):
    """A program that goes wrong and lives, and a main loop that sticks: live.py and check.py."""
    @classmethod
    def setUpClass(c): c.d = load('live'); c.k = load('check')
    def top(self, kind, fault, way, brake='20', what='worst_extra_mm'): return self.d[kind]['faults'][fault][way][brake][what]

    def test_same_simulator(self):
        """The changed copy gives joint.py's result, to the last digit, where nothing new is switched on."""
        key = lambda r: (r['unit'], r['motion'], r['t'], r['brake_ms']); old = {key(r): r for r in json.loads((R / 'joint_heavy.json').read_text())['rows'] if r['way'] == 'moteus as sold' and r['fault'] == 'stuck at full voltage, reversed'}; n = 0
        for r in self.d['heavy']['rows']:
            if r['fault'] == 'stuck at full voltage, reversed': n += 1; self.assertEqual((r['travel_deg'], r['i_peak']), (old[key(r)]['travel_deg'], old[key(r)]['i_peak']))
        self.assertEqual(n, 28); self.assertEqual(self.d['heavy']['errors'] + self.d['arm']['errors'], [])

    def test_the_wire_does_not_help_a_live_program(self):
        for f in ('full voltage, program alive', 'full voltage reversed, program alive'):
            for b in ('20', '60'): self.assertEqual(self.top('heavy', f, 'as sold', b), self.top('heavy', f, 'wire and reset lead, 100 ms', b))
        self.assertGreater(self.top('heavy', 'full voltage reversed, program alive', 'as sold'), 50); self.assertLess(self.top('heavy', 'full voltage reversed, program alive', 'Revision E with its wire'), 10)

    def test_push_by_hand(self):
        """Reversed, heavy joint: the current lasts until the reset. At most kt x I x 8 / inertia x time of extra speed, carried through the brake's 20 ms and paid back at the brake's slowing."""
        G, I = Joint.G, Joint.I; a, dec = G / I, (37.8 + .4 - G) / I; n = 0
        for r in self.d['heavy']['rows']:
            if r['fault'] != 'full voltage reversed, program alive' or r['way'] != 'as sold' or not r['limits'] or r['brake_ms'] != 20: continue
            dv = .08 * r['i_peak'] * 8 / I * 1e-3 * r['torque_off_ms']; v = 6.25 + a * .023; most = 400 * (dv * .023 + (2 * v * dv + dv * dv) / 2 / dec); n += 1; self.assertLess(r['extra_mm'], most, r)
        self.assertEqual(n, 28); self.assertGreater(self.top('heavy', 'full voltage reversed, program alive', 'as sold'), .4 * most)

    def test_a_stuck_main_loop_is_heard_on_the_bus(self):
        """Three questions 4 ms apart without a reply: 8 to 12 ms, and 2 to 3 ms for the messages and the supervisor's own tick. The wire comes later than that with or without our patch, so all the bought ways agree."""
        for kind in ('heavy', 'arm'):
            for w, v in self.d[kind]['faults']['main loop stuck'].items(): lo, hi = v['20']['notice_ms']; self.assertGreater(lo, 8, w); self.assertLess(hi, 15, w)
        z = {self.top('heavy', 'main loop stuck', w) for w in ('as sold, 100 ms', 'wire and reset lead, 100 ms', 'watchdog patch and wire, 100 ms')}; self.assertEqual(len(z), 1); self.assertEqual(round(z.pop()), 51)

    def test_a_current_check_would_do(self):
        """Not written in firmware. By hand on the heavy joint: 90 A after about 0.07 ms, two steps of 0.067 ms and one to act, 0.1 ms to the wire, up to 1 ms for the supervisor's tick: 1.4 ms at most."""
        h = self.k['heavy']; self.assertEqual((h['healthy']['stopped'], self.k['arm']['healthy']['stopped'], h['errors'], self.k['arm']['errors']), (0, 0, 0, 0))
        for f, x in h['faults'].items(): self.assertLess(x['notice_ms_worst'], 1.4); self.assertLess(x['worst_extra_mm'], 10)
        self.assertLess(-16e-6 / .044 * math.log(1 - 90 * .044 / (.95 * 42 / math.sqrt(3))), .08e-3)


if __name__ == '__main__': unittest.main()
