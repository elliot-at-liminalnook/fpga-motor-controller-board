"""Saving settings with the watchdog patch: found by a reviewer, after our emulator had left a documented wait out.
SPDX-License-Identifier: Apache-2.0

    bin/light python3 -B -m unittest tests.test_watchdog_flash -v

While a page of one flash bank is erased or written, reading that bank stops the processor (RM0440 Rev 9 p. 103).
moteus keeps settings in bank 2, and its program is long enough to reach into it.
"""
import json, pathlib, re, subprocess, unittest
B = pathlib.Path(__file__).resolve().parents[1]; S = B / 'studies/watchdog'; R = S / 'results'; W = B / 'build/watchdog'; WD = W / 'emu-target/release/wd'
ELF = {'stock': B / 'build/firmware/moteus.elf', 'first layout': W / 'first-layout.elf', 'watchdog': W / 'watchdog.elf'}
BANK2 = 0x8040000; ERASE_MS, WORD_MS = 24.47, .08335          # DS12288 Rev 6 p. 124, slowest
NEW, DEFAULT = ('6.5', '0.65'), ('4', '0.1')                    # kp and time limit: as saved, and as the vendor's program starts without settings
load = lambda n: json.loads((R / f'{n}.json').read_text())
built = unittest.skipUnless(WD.exists() and all(e.exists() for e in ELF.values()), 'build/watchdog is missing')


def save(fw, hold=1, board='c1', hz=30000, erase=ERASE_MS):
    at = 0 if fw == 'stock' else load('build')[('first_layout_' if fw == 'first layout' else '') + 'g_ext_watchdog']
    return json.loads(subprocess.run([WD, ELF[fw], board, str(hz), f'{at:x}', 'save', str(hold), str(erase)], text=True, capture_output=True, check=True).stdout)


class Layout(unittest.TestCase):
    """What is where in the program, for both ways of building it."""
    def test_control_interrupt_stays_out_of_bank_2(self):
        for n in ('build', 'clean'):
            b = load(n); self.assertLessEqual(b['bank1_only_end'], BANK2); self.assertGreater(b['control_interrupt_reaches']['functions_followed'], 40)
            self.assertEqual(b['control_interrupt_reaches']['in_bank2'], [], n)
        self.assertGreater(load('build')['first_layout_reaches'], 5)            # the same search does find them in the vendor's layout

    def test_moteus_tool_flashes_every_section(self):
        """It takes sections by name. One with a new name would be left out without a word, and the drive would not start."""
        t = (B / 'vendor/moteus/lib/python/moteus/moteus_tool.py').read_text(); known = set(re.findall(r'"(\.[\w.]+)"', re.search(r'_read_elf\(elffile, \[(.*?)\]', t, re.S)[1]))
        for n in ('build', 'clean'): self.assertGreater(len(load(n)['sections_to_flash']), 4); self.assertLessEqual(set(load(n)['sections_to_flash']), known, n)


class Results(unittest.TestCase):
    def rows(self, fw): return [r for r in load('save')['data'] if r['firmware'] == fw]

    def test_patched(self):
        r = self.rows('watchdog'); self.assertEqual(len(r), 32); self.assertEqual({x['pwm_hz'] for x in r}, {15000, 30000, 60000}); self.assertEqual(len({x['board'] for x in r}), 3)
        for x in r:
            self.assertEqual((x['resets'], x['stalls'], x['writes_with_data_cache_on'], x['gate_low_events'], x['kp'], x['timeout']), ([], 0, 0, 0, *NEW), x)
            self.assertEqual((x['mode'], x['fault']), (10, 0) if x['case'] == 'holding' else (0, 0)); self.assertTrue(x['program_unchanged']); self.assertEqual(x['pages'], [0x7f000, 0x7f800])
            self.assertEqual(x['aux_errors'], [0, 0]); self.assertLess(x['feed_gap_us'], 120); self.assertLess(x['main_gap_ms'], 120)

    def test_first_layout_loses_the_settings(self):
        r = self.rows('first layout'); self.assertEqual(len(r), 20)
        for x in r: self.assertEqual((x['resets'], x['kp'], x['timeout']), (['WWDG'], *DEFAULT), x)

    def test_word_writes_alone(self):
        """The reviewer's third objection: with instant erases, the 83 us word writes still trouble our first layout."""
        r = load('words')['data']; self.assertEqual(len(r), 6)
        for x in r:
            self.assertLess(x['longest_stall_ms'], .08335)                                   # DS12288 Rev 6 p. 124: slowest word
            self.assertGreater(x['feed_gap_us'], 100)
        # Which holding runs suffer depends on where the linker puts things: 1 reset and 1 drop with the 5 ms version, 2 drops with the 30 ms one.
        hurt = [x['case'] for x in r if x['resets'] or x['fault'] == 37]; self.assertGreaterEqual(len(hurt), 1); self.assertEqual(set(hurt), {'holding'})

    def test_stock(self):
        """It waits, mostly keeps the settings, and sometimes hangs in its timer interrupt before all is written."""
        r = self.rows('stock'); self.assertEqual(len(r), 20); s = load('save_stock')['data']; self.assertEqual(len(s), 48)
        self.assertEqual({(x['mode'], x['fault']) for x in s if x['case'] == 'holding'}, {(1, 37)})
        hung = [x for x in s if not x['still_answers']]; self.assertEqual(len(hung), 2)
        for x in hung: self.assertEqual((x['case'], x['kp'], x['timeout']), ('stopped', *DEFAULT)); self.assertLess(x['writes_with_data_cache_on'], 356)
        for x in r + s:
            if not x['still_answers']: continue
            self.assertEqual((x['resets'], x['kp'], x['timeout']), ([], *NEW)); self.assertAlmostEqual(x['longest_stall_ms'], x['erase_ms'], delta=.1)
            self.assertLessEqual(x['stalled_ms'], 2 * x['erase_ms'] + x['writes_with_data_cache_on'] * WORD_MS + .1)     # by hand: two pages, then the words

    def test_main_loop_gap_by_hand(self):
        """The main loop waits for two pages and every word; stock counts the words."""
        words = {x['writes_with_data_cache_on'] for x in self.rows('stock') if x['board'] == 'moteus-c1' and x['still_answers']}
        for x in self.rows('watchdog'):
            if x['board'] == 'moteus-c1' and not x['extra']:
                least = 2 * x['erase_ms'] + min(words) * WORD_MS; self.assertGreater(x['main_gap_ms'], least); self.assertLess(x['main_gap_ms'], least + 40)


@built
class Executed(unittest.TestCase):
    def test_saving_over_earlier_settings(self):
        w = save('watchdog'); self.assertEqual((w['resets'], w['stalls'], w['writes_with_data_cache_on'], w['mode'], w['fault'], w['kp'], w['timeout'], w['program_unchanged']), ([], 0, 0, 10, 0, *NEW, True))

    def test_the_model_would_have_caught_our_first_patch(self):
        f = save('first layout', 0, erase=22.02); self.assertEqual((f['resets'], f['kp'], f['timeout']), (['WWDG'], *DEFAULT))

    def test_stock_stops_for_a_whole_erase(self):
        s = save('stock'); self.assertAlmostEqual(s['longest_stall_ms'], ERASE_MS, delta=.1); self.assertGreater(s['writes_with_data_cache_on'], 100); self.assertEqual((s['kp'], s['timeout']), NEW)


if __name__ == '__main__': unittest.main()
