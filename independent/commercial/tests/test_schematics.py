"""Fast checks for studies/schematics. Hand answers and planted faults stand beside each result.

    bin/light python3 -B -m unittest tests.test_schematics      (from independent/commercial)
Tests that need git-ignored vendor or downloaded files skip when those are absent.
"""
import hashlib, json, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from studies.schematics import netlist, timing, trace

HERE = ROOT / 'studies/schematics'
SAVED = json.loads((HERE / 'boards.json').read_text())
EYE = json.loads((HERE / 'by_eye.json').read_text())
RAW = ROOT / 'data/raw/schematics'
VETO = (ROOT.parents[1] / 'docs/independent-commercial/VETO.md').read_text()
MOTEUS = [k for k in SAVED if k.startswith('moteus')]

TINY = '''(kicad_pcb (net 0 "") (net 1 "/a/EN_GATE") (net 2 "NRST") (net 3 "GND") (net 4 "VCC")
 (footprint "x" (property "Reference" "U1") (property "Value" "STM32G4")
  (pad "1" smd rect (net 1 "/a/EN_GATE") (pinfunction "PA3")) (pad "2" smd rect (net 2 "NRST")))
 (footprint "x" (property "Reference" "U2") (property "Value" "DRV8301") (pad "16" smd rect (net 1 "/a/EN_GATE")))
 (footprint "x" (property "Reference" "R1") (property "Value" "10k") (pad "1" smd rect (net 1 "/a/EN_GATE")) (pad "2" smd rect (net %s)))
 (footprint "x" (property "Reference" "%s") (property "Value" "SWD") (pad "5" smd rect (net %s))))'''


def tiny(rail='3 "GND"', ref='P2', pin='2 "NRST"'):
    with tempfile.NamedTemporaryFile('w', suffix='.kicad_pcb', dir=ROOT / 'build' if (ROOT / 'build').exists() else None) as f:
        f.write(TINY % (rail, ref, pin)); f.flush()
        b = netlist.load(f.name)
    row = dict(enable=trace.look(b, 'EN_GATE'), all_off=None, reset=trace.look(b, 'NRST'))
    return row, trace.classify(row)


class Planted(unittest.TestCase):
    """A board small enough to answer by hand, then changed one thing at a time."""

    def test_known_board(self):
        row, least = tiny()
        self.assertEqual(least, 'reset on a connector')
        self.assertEqual(row['enable']['processor'], ['U1.1:PA3'])
        self.assertEqual(row['enable']['pulldowns'], ['R1 10k'])

    def test_pull_up_is_not_reported_as_pull_down(self):
        row, _ = tiny(rail='4 "VCC"')
        self.assertEqual((row['enable']['pulldowns'], row['enable']['pullups']), ([], ['R1 10k']))

    def test_enable_on_the_connector_is_seen(self):
        self.assertEqual(tiny(pin='1 "/a/EN_GATE"')[1], 'enable on a connector')

    def test_no_connector_and_no_part_leaves_supply_only(self):
        self.assertEqual(tiny(pin='3 "GND"')[1], 'supply interruption only')

    def test_a_missing_net_is_an_error_not_a_pass(self):
        with self.assertRaises(KeyError):
            netlist.Board({}, {'A/NRST': [], 'B/NRST': []}).find('NRST')


class Traced(unittest.TestCase):
    def test_every_moteus_board_puts_reset_on_debug_pin_2_and_enable_nowhere(self):
        self.assertEqual(len(MOTEUS), 8)
        for k in MOTEUS:
            r = SAVED[k]
            self.assertTrue(r['reset']['connector_pins'][0].split('.')[1].startswith('2'), k)
            for part in ('enable', 'all_off'):
                self.assertEqual(r[part]['connector_pins'] + r[part]['other'], [], k)
            self.assertEqual(len(r['all_off']['driver']), 3, k)

    def test_r4_and_n1_copper_says_reset_where_the_makers_pinout_drawing_says_ground(self):
        # The pinout drawings for r4 and n1 label debug pin 2 GND. Schematic and board file both say NRST.
        import xml.etree.ElementTree as ET
        files = [trace.HW / 'controller/r4.11/controller.brd', trace.HW / 'n1/r1.3/moteus_n1.brd']
        if not all(f.exists() for f in files):
            self.skipTest('design files not present')
        for f in files:
            pins = {c.get('pad'): s.get('name') for s in ET.parse(f).getroot().iter('signal')
                    for c in s.iter('contactref') if c.get('element') == 'SWD'}
            self.assertEqual((pins['2'], pins['4'], pins.get('1')), ('NRST', 'GND', None), f.name)

    def test_cheap_focer_pulls_its_enable_up(self):
        self.assertEqual(SAVED['Cheap FOCer 2']['enable']['pullups'], ['R25 2k2'])
        self.assertTrue(all(not r['enable']['pullups'] for k, r in SAVED.items() if k != 'Cheap FOCer 2'))

    def test_saved_file_matches_a_fresh_trace(self):
        done = 0
        for k, v in trace.SCRIPTED.items():
            if v[0].exists():
                self.assertEqual(json.loads(json.dumps(trace.trace(*v))), SAVED[k], k); done += 1
        if not done:
            self.skipTest('design files not present')

    def test_no_control_pin_has_a_pull_up_after_reset(self):
        # DS12288 p.72 note 5: PA13, PA15 and PB4 have pull-ups after reset. None may carry enable or all-off.
        for k in MOTEUS:
            for part in ('enable', 'all_off'):
                pin = SAVED[k][part]['processor'][0].split('.')[1].split(':')[-1].split('-')[0]
                self.assertNotIn(pin, ('PA13', 'PA15', 'PB4'), k)


class ReadByEye(unittest.TestCase):
    def test_labels_are_on_the_page_named(self):
        # Shows only that the label is printed there. It cannot check which wire it sits on.
        seen = 0
        for e in EYE:
            f = RAW / e['file']
            if not f.exists():
                continue
            seen += 1
            text = subprocess.run(['pdftotext', '-f', str(e['page']), '-l', str(e['page']), str(f), '-'], capture_output=True, text=True).stdout
            for label in e['labels']:
                self.assertIn(label, text, f"{e['board']} p{e['page']}")
        if not seen:
            self.skipTest('drawings not present')

    def test_downloads_match_receipts(self):
        for r in json.loads((HERE / 'receipts.json').read_text()):
            f = RAW / r['file']
            if f.exists() and f.stat().st_size < 6e6:
                self.assertEqual(hashlib.sha256(f.read_bytes()).hexdigest(), r['sha256'], r['id'])


class Timing(unittest.TestCase):
    def test_reset_pin_by_hand(self):
        # 100 ohm x 0.1 uF = 10 us, times ln(1/0.3) = 1.204
        self.assertAlmostEqual(timing.RESET_S * 1e6, 12.04, delta=.01)

    def test_all_off_line_by_hand_and_by_steps(self):
        # 33.3 k x 30 pF = 1.00 us, times ln(3.3/0.8) = 1.417, gives 1.42 us
        t = timing.moteus()
        self.assertAlmostEqual(t['all_off_line_s'] * 1e6, 1.42, delta=.01)
        v, n, dt = 3.3, 0, 1e-9
        while v > .8:
            v -= v / (1e5 / 3 * 3e-11) * dt; n += 1
        self.assertAlmostEqual(n * dt, t['all_off_line_s'], delta=.002 * t['all_off_line_s'])

    def test_total_by_hand(self):
        self.assertAlmostEqual(timing.moteus()['total_s'] * 1e6, 12.04 + .35 + 1.42 + .2 + 1, delta=.02)

    def test_all_off_line_falls_before_the_enable_line_and_inside_40_us(self):
        # DRV832x p.51 wants the inputs low within 40 us of enable falling, or the gates can float up to 400 us.
        t = timing.moteus()
        self.assertLess(t['all_off_line_s'], t['enable_line_s'])
        self.assertLess(t['all_off_line_s'], 40e-6)

    def test_makers_resistor_keeps_a_valid_high_and_a_small_fight(self):
        r = timing.series_resistor()
        self.assertAlmostEqual(r['high_V'], 3.3 * 33.333 / 38.033, delta=.001)
        self.assertGreater(r['high_V'], 1.5)
        self.assertLess(2 * r['fight_mA'], 3)      # PC13 to PC15 share a 3 mA switch, DS12288 p.72
        self.assertGreater(timing.series_resistor(pulldown=5e4)['high_V'], 1.5)
        self.assertLess(timing.series_resistor(rs=1e5)['high_V'], 1.5)   # planted: too large a resistor fails

    def test_saved_numbers(self):
        s = json.loads((HERE / 'timing.json').read_text())
        self.assertAlmostEqual(s['moteus']['total_s'], timing.moteus()['total_s'], delta=1e-9)
        # Every stop time times (34.56 + 17.28) / 0.2 = 259.2 rad/s2. The first version left out the 17.28 N.m of gravity and saved 1.4 rad/s for 8 ms.
        for k, t in dict(moteus_reset=15.01e-6, enable_low_alone_400us=400e-6, certified_6_3ms=6.3e-3, supply_cut_8ms=8e-3).items():
            self.assertAlmostEqual(s['speed_added_rad_s'][k], 259.2 * t, delta=2e-3 * 259.2 * t, msg=k)

    def test_agrees_with_the_later_studies(self):
        from architecture import supervisor
        self.assertAlmostEqual(timing.ACCEL * 8e-3, supervisor.fault(8e-3)[0], places=9); self.assertEqual(timing.CERTIFIED_S, supervisor.F['sto_s'])
        chain = json.loads((ROOT / 'studies/resetstop/electrical.json').read_text())['chain']
        self.assertAlmostEqual(timing.moteus()['total_s'], chain['typical']['spice']['gates_off_s'], delta=.02 * 15e-6)      # that study simulates the circuit
        t = VETO.replace('**', ''); worst = chain['slow, with data-sheet leakage']['spice']['gates_off_s'] * 1e6
        self.assertIn(f"| Hold reset low, moteus | about {timing.moteus()['total_s'] * 1e6:.0f} µs, or {worst:.0f} µs with worst leakage | {timing.ACCEL * timing.moteus()['total_s']:.3f} rad/s |", t)
        for want in (f'{timing.ACCEL * 400e-6:.1f} rad/s', f'{timing.ACCEL * 6.3e-3:.1f} rad/s', f'{timing.ACCEL * 8e-3:.1f} rad/s'): self.assertIn(want, t)


if __name__ == '__main__':
    unittest.main()
