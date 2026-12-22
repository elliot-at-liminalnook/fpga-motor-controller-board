"""Force sensor on a stock drive: hand calculations, source checks, saved emulator runs, small failures.

    bin/light python3 -B -m unittest tests.test_forcesensor      (from independent/commercial)
"""
import csv, json, math, subprocess, sys, unittest
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
HERE = ROOT / 'studies/forcesensor'
sys.path.insert(0, str(HERE))
import model as m

EXE, ELF = ROOT/'build/forcesensor/fsprobe', ROOT/'build/firmware/moteus.elf'
SAVED = json.loads((HERE/'model.json').read_text())
TAL, FSS = 'pad, 500 g cell', 'pad, FSS005 button'


def row(cell, name):
    return next(r for r in m.noise_table() if r['cell'] == cell and r['electronics'] == name)


def run(plant, loop, cell=None, electronics=None):
    return next(r for r in SAVED['runs'] if r['plant'] == plant and r['loop'] == loop and (cell is None or r['cell'] == cell)
                and (electronics is None or r['electronics'] == electronics))


class Noise(unittest.TestCase):
    def test_volts_to_gram_force_by_hand(self):
        # 0.7 mV/V x 3.3 V / 500 gf = 4.62 uV per gf. ADS1220 0.70 uV, bridge 4.07 nV/rtHz over 500 Hz = 0.09 uV
        self.assertAlmostEqual(row(TAL, 'ADS1220, 1000/s')['per_sample'], math.hypot(.70, .091)/4.62, delta=.002)
        self.assertAlmostEqual(row(TAL, 'HX711, 80/s')['per_sample'], math.hypot(.090, .0257)/4.62, delta=.0005)
        # ADS131M02: bridge at 3.3 x 1090/1290 = 2.788 V, so 3.904 uV per gf; 2.39 and 0.364 uV
        self.assertAlmostEqual(row(TAL, m.M16)['per_sample'], math.hypot(2.39, .364)/3.904, delta=.002)
        # FSS005: 7.2 mV/V/N x 2.788 V x 9.807 mN = 196.9 uV per gf; gain 8 noise 5.42 uV, 5 kohm bridge 0.81 uV
        self.assertAlmostEqual(row(FSS, m.M16)['per_sample'], math.hypot(5.42, .81)/196.9, delta=.0003)

    def test_drive_converter_noise_by_hand(self):
        # 66.9 dB: 1448 counts rms full-scale sine / 2213 = 0.654 counts
        self.assertAlmostEqual(m.LSB, .654, delta=.002)

    def test_analog_chain_at_100_hz_by_hand(self):
        # bridge on 5 V: 7.0 uV per gf, gain 1.65 V / 3.85 mV = 429. Amplifier and bridge 8.98 nV/rtHz x sqrt(157 Hz) = 0.1125 uV;
        # converter 0.654 x 0.806 mV / 429 = 1.229 uV fresh each sample x sqrt(157/15000) = 0.1258 uV
        self.assertAlmostEqual(row(TAL, m.INA)['at_100hz'], math.hypot(.1125, .1258)/7.0, delta=.0005)

    def test_converter_three_times_noisier_still_under_half_a_gram_force(self):
        x = m.chain(TAL, m.INA)
        v = 6.6*math.hypot(3*x['white']*math.sqrt(math.pi/2*100/15000), x['density']*math.sqrt(math.pi/2*100))
        self.assertAlmostEqual(v, 6.6*math.hypot(3*.1258, .1125)/7.0, delta=.005); self.assertLess(v, .5)


class Electrical(unittest.TestCase):
    """The first version put a 3.3 V bridge on chips that do not allow its 1.65 V midpoint."""
    def test_every_pair_stays_inside_the_input_range(self):
        for r in m.noise_table():
            self.assertGreater(r['input_room_v'], .04, (r['cell'], r['electronics']))

    def test_planted_first_design_is_refused(self):
        # ADS131M02 limit 3.3 - 1.8 = 1.5 V, midpoint 1.65 V. INA818 floor 2 V, midpoint 1.65 V.
        self.assertAlmostEqual(m.input_ok(TAL, m.M16, 3.3), -.151, delta=.001)
        self.assertAlmostEqual(m.input_ok(TAL, m.INA, 3.3), -.351, delta=.001)
        # 3.0 V, the reviewer's first suggestion, sits on the limit with nothing to spare
        self.assertAlmostEqual(m.input_ok(TAL, m.M16, 3.0), 0, delta=.002)

    def test_slow_errors_by_hand(self):
        e = m.errors(TAL, m.M16, 100.)
        self.assertAlmostEqual(e['chip_zero_10c'], 3.0/3.904, delta=.001)  # 300 nV/C x 10 C, larger than the cell's own 0.5 gf
        self.assertAlmostEqual(e['cell_zero_10c'], .5); self.assertAlmostEqual(e['supply'], .25)
        self.assertEqual(m.errors(TAL, 'ADS1220, 1000/s', 100.)['supply'], 0)  # it can use the bridge supply as its reference
        f = m.errors(FSS, m.M16, 100.)
        self.assertAlmostEqual(f['cell_repeat'], 1.02, delta=.01); self.assertAlmostEqual(f['cell_span_10c'], 2.)

    def test_which_cell_fits_the_finger(self):
        self.assertGreater(max(m.CELLS[TAL]['size']), m.FINGER_MM)  # 47 mm bar, 35 mm finger
        self.assertLess(max(m.CELLS[FSS]['size']), 10)

    def test_button_costs_more_than_the_projects_allowance(self):
        p = {r['part']: float(r['USD_each']) for r in csv.DictReader((HERE/'prices.csv').read_text().splitlines())}
        get = lambda s: next(v for k, v in p.items() if s in k)
        rest = get('ADS131M02')+get('NUCLEO')+get('Chip adapter')
        self.assertAlmostEqual(rest+get('TAL221 load cell 500 g'), 44.66, delta=.01)
        self.assertAlmostEqual(rest+get('cheapest seen'), 111.23, delta=.01); self.assertAlmostEqual(rest+get('in stock'), 129.66, delta=.01)
        self.assertGreater(get('cheapest seen'), 60)


# The emulated motor: 5.6e-5 kg.m2 on a spring. SOFT is the first load, FINGERLIKE has the finger's 35 Hz bounce.
SOFT = dict(J=5.6e-5, k=1.39, fric=0, share=0, hold=.03, push=.02, unit=1)
FINGERLIKE = dict(SOFT, k=2.74, push=.0011)
SENSOR = dict(rate=16000, delay=94e-6)
HELPER, BUS = 'helper, 4 kHz, split damping', 'bus, 1 kHz same cycle, split damping'


class Loop(unittest.TestCase):
    def test_bare_contact_resonance_by_hand(self):
        p = m.PLANTS['finger']  # 0.0408 kg on 2000 N/m
        self.assertAlmostEqual(math.sqrt(p['k']/p['J'])/2/math.pi, 35.2, delta=.1)
        self.assertAlmostEqual(math.sqrt(2.74/5.6e-5)/2/math.pi, 35.2, delta=.1)

    def test_first_millisecond_cannot_be_saved(self):
        # 50 um in 1 ms on 2 N/mm = 0.1 N = 10.2 gf, before any loop can move 41 g
        self.assertAlmostEqual(m.PLANTS['finger']['k']*50e-6/m.GF, 10.2, delta=.01)
        for r in SAVED['runs']:
            if r['plant'] == 'finger': self.assertGreater(r['peak'], .9*r['rigid_peak'])

    def test_time_and_frequency_noise_agree_without_friction(self):
        p, ln = m.PLANTS['finger'], 'inside the drive, analog'
        r, e = run('finger', ln, TAL), m.chain(TAL, m.INA)
        x = m.simulate(p, m.LOOPS[ln], e, r['gains'], e['white']*m.GF, e['slow_rms']*m.GF, friction=False, T=2., tpush=1.9, pll=r['pll'])
        self.assertAlmostEqual(x['rms']/r['noise_linear'], 1, delta=.25)

    def test_margin_is_real(self):
        """Planted fault: the damping that works at 30 kHz swings when closed at 200 Hz, and the check says so."""
        p, ln = m.PLANTS['finger'], 'inside the drive, analog'; r, e = run('finger', ln, TAL), m.chain(TAL, m.INA)
        go = lambda l: m.simulate(p, l, e, r['gains'], .001*m.GF, friction=False, pll=r['pll'])
        fast, slow = go(m.LOOPS[ln]), go(m.LOOPS['bus, 200 Hz, split damping'])
        self.assertLess(fast['pp'], .05); self.assertFalse(fast['unstable'])
        self.assertTrue(slow is None or slow['unstable'])

    def test_nothing_unstable_on_unseen_contacts(self):
        for r in SAVED['runs']: self.assertEqual(r['unstable'], 0, r['loop'])

    def test_helper_against_bus_on_equal_terms(self):
        """Same converter, same damping choices. The first version compared split with speed-only and claimed 3 to 4 times."""
        for plant, cell in (('finger', FSS), ('arm', 'arm joint, 50 N.m')):
            h, b, late = (run(plant, x, cell, m.M16) for x in (HELPER, BUS, 'bus, 1 kHz one cycle later, split damping'))
            for k in ('rejects_to_hz', 'rejects_to_hz_worst'):
                self.assertGreater(h[k]/b[k], 1.2); self.assertLess(h[k]/b[k], 2.1)
                self.assertGreater(h[k]/late[k], 3)

    def test_uneven_command_delay_shakes_the_force(self):
        """Even delays let alternating commands cancel. With the measured spread they do not: 7 times more jitter."""
        g = m.gains(FINGERLIKE, 44.6, .35, .8, .1)
        go = lambda s: np.mean([m.simulate(FINGERLIKE, dict(m.LOOPS[HELPER], spread=s), dict(SENSOR, delay=139e-6), g, 1.86e-4, friction=False, pll=6000, T=.8, seed=i)['rms'] for i in (1, 2, 3, 4)])
        self.assertGreater(go(1)/go(0), 4)

    def test_which_parts_hold_half_a_gram_force(self):
        self.assertGreater(run('finger', HELPER, TAL, m.M16)['pp'], 2)       # the first recommendation does not
        self.assertLess(run('finger', HELPER, FSS)['pp_worst'], .5)
        self.assertLess(run('finger', HELPER, TAL, 'ADS1220, 1000/s')['pp_worst'], .5)
        self.assertLess(run('finger', 'inside the drive, analog', TAL)['pp_worst'], .5)
        self.assertTrue(all(q['pp'] > .5 for q in SAVED['quiet'][0]['rows']))  # slowing the first recommendation does not rescue it


class Sources(unittest.TestCase):
    def test_every_cited_line_exists(self):
        for who, claim, f, text in json.loads((HERE/'sources.json').read_text()):
            self.assertIn(text, (ROOT/f).read_text(errors='replace'), claim)

    def test_no_bridge_converter_driver_in_moteus(self):
        fw = ''.join(p.read_text(errors='replace') for p in (ROOT/'vendor/moteus/fw').glob('*.h')).lower()
        for chip in ('hx711', 'nau7802', 'ads1220', 'ads131'):
            self.assertNotIn(chip, fw)


class Emulated(unittest.TestCase):
    """Saved runs of the unmodified moteus firmware. Regenerate with emulate.py."""
    @classmethod
    def setUpClass(cls):
        cls.r = json.loads((HERE/'emulated.json').read_text())

    def get(self, case, path, *words, board='moteus-c1', group=None):
        hit = [r for r in self.r if r['case'] == case and r['board'] == board and r.get('path') == path and (group is None or r['group'] == group)
               and all(w in r['extra'].split() for w in words)]
        self.assertEqual(len(hit), 1, (case, path, words, group)); return hit[0]

    def test_pins(self):
        for r in (r for r in self.r if r['case'] == 'pins'):
            for s in r['sets']:
                self.assertEqual(s['error'], 8 if s['set'] == 'analog in, aux1 D E' else 0, (r['board'], s))

    def test_all_four_ways_hold_force_on_all_boards(self):
        for g in ('c1', 'n1', 'x1'):
            rows = [r for r in self.r if r['group'] == g]
            self.assertEqual({r['path'] for r in rows}, {'analog', 'encoder', 'serial', 'can'})
            for r in rows:
                self.assertEqual((r['mode'], r['fault']), (10, 0), r['extra'])
                self.assertAlmostEqual(r['held_before'], .03, delta=.0015); self.assertLess(r['rms_before_pct'], 2)

    def test_recommended_finger_settings_hold_at_half_and_double_stiffness(self):
        for g in ('finger_helper', 'finger_bus'):
            rows = [r for r in self.r if r['group'] == g and r['case'] == 'push']; self.assertEqual(len(rows), 3)
            for r in rows:
                self.assertEqual((r['mode'], r['fault']), (10, 0)); self.assertLess(r['late_rms_pct'], 1.5)

    def test_our_model_matches_the_firmware(self):
        for path, loop, share in (('analog', 'inside the drive, analog', 0), ('encoder', 'inside the drive, fake encoder', 0), ('serial', HELPER, .5)):
            r = self.get('push', path, group='c1')
            x = m.simulate(SOFT, m.LOOPS[loop], dict(rate=30000, delay=0) if path == 'analog' else SENSOR, m.gains(SOFT, 60, share), 0, friction=False)
            self.assertAlmostEqual(100*x['peak']/.03, r['peak_error_pct'], delta=5)

    def test_model_jitter_matches_the_firmware(self):
        """Within a factor of two, with and without a noisy cell."""
        for path, loop, sh, z, group, noise in (('serial', HELPER, .35, .8, 'jitter', 1.86e-4), ('serial', HELPER, .35, .8, 'jitter', 8.4e-6), ('can', BUS, .5, .5, 'jitter2', 1.86e-4)):
            r = [r for r in self.r if r['group'] == group and r['path'] == path and 'period=500' not in r['extra']
                 and ('noise=8.4e-6' in r['extra']) == (noise < 1e-5) and 'noise=0 ' not in r['extra'] and 'noise=4.6e-5' not in r['extra']]
            self.assertEqual(len(r), 1)
            x = np.mean([m.simulate(FINGERLIKE, m.LOOPS[loop], dict(SENSOR, delay=139e-6), m.gains(FINGERLIKE, 44.6, sh, z, .1), noise, friction=False, pll=6000, T=.8, seed=i)['rms'] for i in (1, 2, 3)])
            self.assertLess(abs(math.log2(r[0]['jitter_rms_pct']/(100*x/.03))), 1, r[0]['extra'])

    def test_speed_damping_hunts_within_one_encoder_count(self):
        # one of 16384 counts x 2.74 N.m/rad = 1.05 mN.m = 3.5% of the hold; the model has no encoder steps
        r = self.get('hold', 'serial', 'noise=4.6e-5')
        self.assertAlmostEqual(r['jitter_pp_pct'], 100*2*math.pi/16384*2.74/.03, delta=.6)

    def test_stability_edge(self):
        for path, good, bad in (('encoder', 'f=85', 'f=110'), ('analog', 'f=85', 'f=110')):
            self.assertLess(self.get('push', path, good)['peak_error_pct'], 105); self.assertGreater(self.get('push', path, bad)['peak_error_pct'], 500)
        for path in ('serial', 'can'):
            bad = self.get('push', path, 'f=85' if path == 'serial' else 'f=80')
            self.assertGreater(bad['rms_before_pct'], 50)

    def test_losing_contact(self):
        """Speed is bounded only if the drive damps real rotor speed. A loss test counts only if contact was held first."""
        for r in self.r:
            if r['case'] == 'loss': self.assertAlmostEqual(r['held_before'], .03, delta=.001)
        v = lambda r: r['speed_rev_s_at_ms']['50']
        for r in (self.get('loss', 'analog', 'time=0.11', 'trip=0.04'), self.get('loss', 'encoder'), self.get('loss', 'serial', 'share=0', group='damping')):
            self.assertGreater(v(r), 50)
        self.assertLess(v(self.get('loss', 'serial', 'share=1')), 5); self.assertLess(v(self.get('loss', 'serial', group='loss')), 5)
        for r in (r for r in self.r if r['case'] == 'loss' and 'guard=0.003' in r['extra'] and 'share=0' not in r['extra']):
            self.assertLess(abs(v(r)), .05)

    def test_broken_wire_and_silence(self):
        d = next(r for r in self.r if r['case'] == 'fault' and r['path'] == 'analog' and 'trip' not in r['extra'])
        self.assertGreater(d['max_tc'], 20*.03)  # drives into the object with no fault raised
        self.assertEqual(self.get('fault', 'analog', 'trip=0.04')['fault'], 49)
        d = self.get('fault', 'encoder')
        self.assertEqual(d['fault'], 42); self.assertAlmostEqual(d['torque_last_ms'], 200, delta=15)
        d = self.get('fault', 'serial')  # helper stops talking: the drive times out, never pushes much harder
        self.assertEqual(d['mode'], 11); self.assertLess(d['max_tc'], 1.3*.03)


@unittest.skipUnless(EXE.exists() and ELF.exists(), 'build with studies/forcesensor/build.sh')
class SmallFailures(unittest.TestCase):
    """Failures met while building this study, kept small. Vendor code executed."""
    def run_case(self, *a):
        return json.loads(subprocess.run([EXE, ELF, 'c1', *a], capture_output=True, text=True, timeout=100, check=True).stdout)

    def test_zero_word_at_start_is_refused(self):
        self.assertEqual(self.run_case('hold', 'path=1', 'bias=0', 'start=0', 'time=0.01')['fault'], 42)

    def test_amplifier_must_be_alive_before_the_drive(self):
        d = self.run_case('hold', 'path=0', 'dead=1', 'time=0.01')
        self.assertGreater(abs(d['log'][-1][3]), 50)  # rev/s: the motor ran away

    def test_lost_contact_guard_must_wait_for_first_contact(self):
        """Armed from the start, the guard sees no force and never lets the finger approach."""
        a = ['hold', 'path=2', 'period=250', 'guard=0.003', 'settle=0.03', 'time=0.01']
        self.assertLess(self.run_case(*a, 'armed=1')['log'][-1][1], .003)
        self.assertGreater(self.run_case(*a)['log'][-1][1], .015)


if __name__ == '__main__':
    unittest.main()
