"""Checks of studies/watchdog. SPDX-License-Identifier: Apache-2.0

    bin/light python3 -B -m unittest tests.test_watchdog -v

Needs build/watchdog (studies/watchdog/README.md); the tests that execute firmware are skipped without it.
"""
import json, math, pathlib, re, subprocess, unittest
B = pathlib.Path(__file__).resolve().parents[1]; S = B / 'studies/watchdog'; R = S / 'results'
W = B / 'build/watchdog'; WD = W / 'emu-target/release/wd'; ELF = {'stock': B / 'build/firmware/moteus.elf', 'watchdog': W / 'watchdog.elf'}
PCLK = 85e6; LSI = (29500., 34000.)          # moteus's APB clock; DS12288 Rev 6 p. 122
load = lambda n: json.loads((R / f'{n}.json').read_text())
built = unittest.skipUnless(WD.exists() and ELF['watchdog'].exists(), 'build/watchdog is missing')


def run(fw, *a, board='c1', hz=30000):
    p = f"{load('build')['g_ext_watchdog']:x}" if fw != 'stock' else '0'
    r = subprocess.run([WD, ELF[fw], board, str(hz), p, *map(str, a)], text=True, capture_output=True, check=True)
    return [json.loads(l) for l in r.stdout.splitlines() if l.startswith('{')]


class Model(unittest.TestCase):
    """The peripheral model against ST's own published examples."""
    @built
    def test_st_examples(self):
        d = json.loads(subprocess.run([WD, 'selftest'], text=True, capture_output=True, check=True).stdout)
        self.assertAlmostEqual(d['iwdg_div4_rl4095_ms'], 512, delta=.2)                # DS12288 Table 85
        self.assertAlmostEqual(d['iwdg_div256_rl4095_ms'], 32768, delta=8.1)           # and its full period of uncertainty
        self.assertAlmostEqual(d['iwdg_div4_rl0_ms'][1], .125, delta=.004)
        self.assertAlmostEqual(d['wwdg_tb0_t0_pclk'] / 170e3, .0241, delta=1e-4)       # DS12288 Table 86
        self.assertAlmostEqual(d['wwdg_tb0_t63_pclk'] / 170e3, 1.542, delta=1e-3)
        self.assertAlmostEqual(d['wwdg_tb3_t63_pclk'] / 48e3, 43.69, delta=.01)        # RM0440 Rev 9 p. 1568

    def test_code_matches_hand_calculation(self):
        t = (S / 'patch/ext_watchdog.h').read_text(); n = lambda k: float(re.search(k + r' = ([\d.]+)', t)[1])
        self.assertEqual((n('kGuardUs'), n('kWwdgCounts'), n('kIwdgReload')), (200, 6, 7))
        period = 1e6 / 15000                                        # slowest control interrupt, us
        w = [c * 4096 / PCLK * 1e6 for c in (5, 6)]                  # one count of uncertainty
        i = [7 * 4 / LSI[1] * 1e6, 8 * 4 / LSI[0] * 1e6]
        self.assertGreater(200, 2 * period); self.assertGreater(w[0], 200); self.assertGreater(i[0], w[1])   # ordered: guard, WWDG, IWDG


class Results(unittest.TestCase):
    """The numbers quoted, against hand calculation."""
    def rows(self, fw, case, **k): return [r for r in load(fw)['data']['rows'] if r['case'] == case and all(r[a] == b for a, b in k.items())]

    def test_stock_never_stops(self):
        for c in ('main loop, interrupts off', 'control interrupt', 'timer interrupt', 'core lockup', 'clock'):
            r = self.rows('stock', c); self.assertGreater(len(r), 50); self.assertTrue(all(x['off_us'] is None for x in r), c)

    def test_guard_time(self):
        """From 200 us less one control period, to 200 us, and what the last calculation still had to do."""
        for hz in (15000, 30000, 60000):
            for c in ('main loop, interrupts off', 'core lockup', 'timer interrupt', 'control interrupt'):
                r = self.rows('watchdog', c, pwm_hz=hz); self.assertTrue(r); period = 1e6 / min(hz, 30000)
                for x in r:
                    self.assertIsNotNone(x['off_us'], (c, x)); self.assertLessEqual(x['off_us'], 200 + period + 2); self.assertGreaterEqual(x['off_us'], 200 - period - 2)
                    self.assertIsNone(x['on_again_us']); self.assertEqual(x['cause'], 'WWDG')

    def test_stopped_clock_time(self):
        r = self.rows('watchdog', 'clock'); self.assertGreater(len(r), 50)
        for x in r:
            top = 8 * 4 / x['lsi_hz'] * 1e6; self.assertLessEqual(x['off_us'], top + 2); self.assertGreaterEqual(x['off_us'], top * 7 / 8 - 1e6 / 15000 - 2)

    def test_no_errors_and_no_nuisance(self):
        for n in ('stock', 'watchdog'): self.assertEqual(load(n)['data']['errors'], [])
        rows = load('nuisance')['data']; self.assertGreaterEqual(len(rows), 60)
        for r in rows: self.assertNotIn('error', r); self.assertEqual(r['resets'], 0, r); self.assertIn(r['fault'], (0, 37, 41), r)   # 37 and 41 come from stock too

    def test_restart_waits_for_a_stop(self):
        r = [x for x in load('restart')['data'] if x['kind'] == 'restart']; self.assertEqual(len(r), 3)
        for x in r: self.assertEqual((x['after_1_5_s_of_commands'], x['gate_on_events'], x['after_stop'], x['after_new_command']), ([1, 63], 0, [0, 0], [10, 0]))
        u, = [x for x in load('restart')['data'] if x['kind'] == 'update' and x['firmware'] == 'watchdog']; self.assertTrue(u['reached_bootloader']); self.assertFalse(u['watchdog_running'])

    def test_outputs_stay_off_after_a_short_freeze(self):
        """Found by reading: after a freeze too short for a reset, the first patch switched the outputs on again to cool down."""
        r = self.rows('watchdog', 'main loop, interrupts off briefly'); self.assertEqual(len(r), 10)
        for x in r: self.assertEqual((x['on_again_us'], x['reset_us'], x['mode'], x['fault']), (None, None, 1, 65))

    def test_unlucky_stopped_clock(self):
        """One output unlike the two others: 2/3 of 24 V on 0.047 ohm and 28.6 uH (emulator motor) until the reset."""
        r = load('unlucky')['data']; self.assertEqual(len(r), 60)
        for x in r:
            self.assertNotIn(x['levels'], ([0, 0, 0], [1, 1, 1])); t = 20e-3 if x['firmware'] == 'stock' else x['off_us'] * 1e-6         # stock: until we stopped watching
            self.assertAlmostEqual(x['peak_A'] / (16 / .047 * (1 - math.exp(-t * .047 / 28.6e-6))), 1, delta=.1, msg=x)      # by hand the rotor stands still; in the model it swings into line

    def test_vesc(self):
        for lsi in (17000, 32000, 47000):
            t = 141 * 4 / lsi * 1e3; c, f = (load('vesc')['data'][f'{k} {lsi}'] for k in ('chip', 'foc'))
            self.assertAlmostEqual(c['max_ms'], t, delta=.15); self.assertAlmostEqual(c['min_ms'], t - 10, delta=.15); self.assertAlmostEqual(f['max_ms'], t + 10, delta=.2)

    def test_joint_current(self):
        """Still joint, full stuck vector, first moment: I = V / R (1 - exp(-t R / L)), peak phase."""
        V = {'finger': (24, .365, 9e-4), 'arm': (36, .1, 1e-4), 'heavy': (42, .044, 1.6e-5)}; d = load('joints')['rows']
        for name, k in (('stopped clock', .95 / math.sqrt(3)), ('stopped clock, pins fully on', 2 / 3)):
            for j, (v, r, l) in V.items():
                rise = k * v / r * (1 - math.exp(-2e-4 * r / l)); held = d[f'{j} | still | last duty kept | never (stock moteus)']['i_peak_a']
                got = d[f'{j} | still | {name} | gate guard, 0.2 ms']['i_peak_a']         # with the holding current already there, or not
                self.assertGreater(got, .94 * rise, j); self.assertLess(got, 1.03 * (rise + held), j)      # at 250 A the supply sags

    def test_holding_joint_falls_without_a_brake(self):
        """The price of switching off. Gravity less friction: angle = (load - friction) t^2 / 2 / inertia."""
        d = load('joints')['rows']; t = .4 - 2e-4
        for j, load_nm, fric, inertia in (('arm', 3.2, .4057, .053584), ('heavy', 17.28, .4057, .22)):
            got = d[f'{j} | still | last duty kept | gate guard, 0.2 ms, no brake']['out_rad']; free = load_nm * t * t / 2 / inertia
            self.assertLess(got, free); self.assertGreater(got, .8 * (load_nm - fric - .0965 * load_nm) * t * t / 2 / inertia)
            self.assertLess(d[f'{j} | still | last duty kept | never (stock moteus)']['out_rad'], .01)


@built
class Executed(unittest.TestCase):
    def test_nothing_injected_is_the_vendor_emulator(self):
        """emulator/'s own program gives the timing report that this copy gave (results/timing.json), digit for digit."""
        first = B / 'build/emu-target/release/probe'
        if not first.exists(): self.skipTest('emulator/ is not built')
        a = [json.loads(l) for l in subprocess.run([first, ELF['stock'], 'c1', '30000', 'timing'], text=True, capture_output=True, check=True).stdout.splitlines()]
        b = [{k: v for k, v in r.items() if k not in ('firmware', 'pwm_hz')} for r in load('timing')['data'] if r['firmware'] == 'stock' and r['board'] == 'moteus-c1']
        self.assertGreater(len(a), 5); self.assertEqual(a, b)

    def test_frozen(self):
        for c in ('main loop, interrupts off', 'core lockup', 'hard fault'):
            s, = run('stock', 'stuck', c, .5, 0, .004, 3, 1); w, = run('watchdog', 'stuck', c, .5, 0, .004, 3, 1)
            if c != 'hard fault': self.assertIsNone(s['off_us'])
            self.assertLess(w['off_us'], 236); self.assertEqual(w['cause'], 'WWDG')

    def test_assertion_does_not_switch_back_on(self):
        """Found here: with stock firmware the outputs return after an assertion at an unlucky moment (seed 1)."""
        s, = run('stock', 'stuck', 'assertion', .5, 0, .003, 1, 1); self.assertIsNotNone(s['on_again_us'])
        for w in run('watchdog', 'stuck', 'assertion', .5, 0, .003, 1, 6): self.assertIsNone(w['on_again_us'])

    def test_saving_settings_while_holding(self):
        """Found here: the first patch took the end of a flash write for a stall and stopped the motor with fault 64."""
        r, = run('watchdog', 'nuisance', 4); self.assertEqual((r['mode'], r['fault'], r['resets']), (10, 0, 0))

    def test_live_bus_dead_control(self):
        """Stock answers the bus while nothing controls the motor."""
        s, = run('stock', 'stuck', 'control interrupt disabled', .5, 0, .13, 1, 1); self.assertTrue(s['still_answers']); self.assertIsNone(s['off_us'])
        w, = run('watchdog', 'stuck', 'control interrupt disabled', .5, 0, .13, 1, 1); self.assertLess(w['off_us'], 236); self.assertEqual(w['fault'], 63)

    def test_sees_nothing_wrong_with_a_wrong_sign(self):
        w, = run('watchdog', 'stuck', 'wrong gain sign', 0, 0, .05, 1, 1); self.assertIsNone(w['reset_us']); self.assertIsNone(w['off_us'])


if __name__ == '__main__': unittest.main()
