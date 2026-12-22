"""The false stop of the first repaired patch: its 5 ms main-loop limit stopped a healthy motor when all settings were listed. SPDX-License-Identifier: Apache-2.0

    bin/light python3 -B -m unittest tests.test_watchdog_listing -v
"""
import json, pathlib, re, shutil, subprocess, tempfile, unittest
B = pathlib.Path(__file__).resolve().parents[1]; S = B / 'studies/watchdog'; R = S / 'results'; W = B / 'build/watchdog'; WD = W / 'emu-target/release/wd'
load = lambda n: json.loads((R / f'{n}.json').read_text()); LIMIT_MS = 30.


class Listing(unittest.TestCase):
    def rows(self, fw): return [r for r in load('listing')['data'] if r['firmware'] == fw]

    def test_repaired(self):
        r = self.rows('watchdog'); self.assertEqual(len(r), 15)
        for x in r: self.assertEqual((x['mode'], x['fault'], x['resets'], x['unfinished']), (10, 0, 0, 0), x); self.assertLess(x['longest_main_gap_ms'], LIMIT_MS / 2)

    def test_old_limit_stops_a_healthy_motor(self):
        r = self.rows('five ms'); self.assertEqual(len(r), 5); bad = [x for x in r if x['fault'] == 64]; self.assertGreaterEqual(len(bad), 3)
        for x in r: self.assertEqual(x['fault'] == 64, x['longest_main_gap_ms'] > 5, x)      # exactly those whose main loop paused for more than 5 ms

    def test_limit_in_the_source(self):
        self.assertEqual(float(re.search(r'kMainFaultS = ([\d.]+)f', (S / 'patch/ext_watchdog.h').read_text())[1]) * 1e3, LIMIT_MS)

    def test_main_loop_stuck(self):
        """By hand: 30 ms after the main loop's last lap, which was up to 1 ms before the fault, then the maker's 256 - 64 control steps of bringing
        the current to zero (vendor/moteus/fw/bldc_servo_structs.h:694-695, bldc_servo_control.h:1565-1572)."""
        r = [x for x in load('watchdog')['data']['rows'] if x['case'] == 'main loop']; self.assertGreaterEqual(len(r), 18)
        for x in r: t = LIMIT_MS + 192e3 / min(x['pwm_hz'], 30000); self.assertGreater(x['off_us'] / 1e3, t - 1.1, x); self.assertLess(x['off_us'] / 1e3, t + .1, x)

    def test_same_patch_as_the_combined_image(self):
        """The two copies of the watchdog patch may not drift apart again. The files they make must be the same, comments and all."""
        other = B / 'studies/image/patches/0001-watchdog.patch'
        if not other.exists(): self.skipTest('studies/image is missing')
        def tree(patch, header):
            with tempfile.TemporaryDirectory() as d:
                shutil.copytree(B / 'vendor/moteus/fw', d + '/fw', symlinks=True); subprocess.run(['patch', '-p1', '--quiet', '--no-backup-if-mismatch', '-i', str(patch)], cwd=d, check=True)
                if header: shutil.copy(header, d + '/fw')
                return {p.name: p.read_bytes() for p in pathlib.Path(d, 'fw').glob('*') if p.is_file()}
        a, b = tree(S / 'patch/0001-watchdog.patch', S / 'patch/ext_watchdog.h'), tree(other, None if '+++ b/fw/ext_watchdog.h' in other.read_text() else other.parent / 'ext_watchdog.h')
        self.assertEqual(sorted(a), sorted(b)); self.assertEqual([n for n in a if a[n] != b[n]], [])

    @unittest.skipUnless(WD.exists() and (W / 'fivems.elf').exists(), 'build/watchdog is missing')
    def test_executed(self):
        """Both programs again, n1 at its own rate, about 80 kB listed."""
        for fw, key, want in (('fivems', 'fivems_g_ext_watchdog', (1, 64)), ('watchdog', 'g_ext_watchdog', (10, 0))):
            r = json.loads(subprocess.run([WD, W / f'{fw}.elf', 'n1', '0', f"{load('build')[key]:x}", 'listing', '1000', 'conf enumerate'], text=True, capture_output=True, check=True).stdout.splitlines()[-1])
            self.assertEqual((r['mode'], r['fault']), want, r); self.assertGreater(r['bytes'], 70000)


if __name__ == '__main__': unittest.main()
