"""Revision E's controller inside the virtual joint: hand calculations, planted mistakes, and every table against its stored result. SPDX-License-Identifier: MIT
OUR SIMULATION around project code that is executed. Nothing here is about hardware."""
import functools, json, math, unittest
import numpy as np
from independent.commercial.joint.cases import CASES, JOBS, play, work
from independent.commercial.joint.outside import data
from independent.commercial.joint.parts import Fault
from independent.commercial.studies.reveinjoint import adapter, drive, run, table
from independent.commercial.tests import test_joint_cases as TJ
READY = TJ.READY; APC = 5 / 4096 / (.0005 * 50)                        # A a count of Revision E's converter


def go(d, kind=None, value=0., part='drive', t=.19, job='short', end=.3, watch=None, **k):
    f = watch or getattr(drive, d); return play.run(JOBS[job], [data.heavy()], faults=[Fault('x', t, part, kind, value=value)] if kind else [], drive=f, end=end, **k)


@functools.lru_cache(None)
def healthy(d): return go(d)


class Theirs(unittest.TestCase):
    def test_nothing_of_theirs_was_changed(self):
        adapter.build()
        for k, v in adapter.sources().items(): self.assertEqual((adapter.SRC / k).read_bytes(), v, k)
        self.assertEqual(adapter.receipt()['commit'], '00001f2e'); self.assertIn('00001f2e', (adapter.HERE / 'plan_m83.h').read_text())

    def test_their_own_gains_for_this_motor(self):
        """Their profile: kp 0.0684 V/A in 50 us steps. By hand 2 pi x 1100 Hz x 9.9 uH = 0.0684."""
        import re, struct
        b = bytes(int(x, 16) for x in re.findall(r'0x([0-9a-f]{2})', (adapter.HERE / 'plan_m83.h').read_text())); kp = struct.unpack('<f', b[16:20])[0]; self.assertAlmostEqual(math.tau * drive.GAIN_HZ * 9.9e-6, kp, delta=.01 * kp)

    def test_conditions(self):
        """The numbers of CONDITIONS.md are the ones in the program."""
        t = (adapter.HERE / 'CONDITIONS.md').read_text(); c = data.heavy()['joint']['conf']
        for x in ('20 kHz', '60 kHz', '60 A', '47.8 V', '200 us', '20 ms', '1,100 Hz'): self.assertIn(x, t)
        self.assertEqual((c['servo.pwm_rate_hz'], c['servo.max_current_A'], c['servo.max_voltage'], c['servo.pid_dq_hz'], drive.DEAD_S, drive.GAIN_HZ, drive.drives.GUARD_S), (20000., 60., 47.8, 600., 100e-9, 1100., 200e-6)); self.assertIn('bus_max = 47.8f', adapter.text()); self.assertEqual((run.FIRST, run.HEALTHY), (47000, 47500))
        from independent.commercial.openstack import twin
        self.assertEqual(twin.BOARDS['moteus_x1']['dead_s'], 875e-9); self.assertEqual(data.heavy()['joint']['bridge'], {}); self.assertIn('875 ns', t)


class Joint(unittest.TestCase):
    def test_holding_current(self):
        """Still at 0.089 rad: load 17.28 cos q = 17.21 N.m, friction 2.07, so (17.21 -+ 2.07) / 15 / 0.083 = 12.2 to 15.5 A, as for the bought drive."""
        T = healthy('loop').trace; k = (T['t'] > .105) & (T['t'] < .118); i = float(T['j0.iq_a'][k].mean()); self.assertTrue(12.2 < i < 15.5, i); self.assertLess(np.ptp(T['j0.rotor_rad'][k]), .02)      # still settling after the brake opened, as the bought drive does

    def test_drop_until_the_brake_grips(self):
        """A held arm at 0.29 rad whose drive lets go. Turning mass 0.18 + 15^2 x 0.000569 = 0.308 kg.m2, pull 17.28 cos 0.29 = 16.55, friction about 1.3 N.m: 49.5 rad/s2.
        The brake has half its force after 25.25 ms, 0.25 ms after the fault: 0.0161 rad. From 1.26 rad/s it stops with (60 + 1.3 - 16.55) / 0.308 = 145 rad/s2: 0.0055 rad. Together 8.6 mm at the hand, for every drive. The arm then swings on its gear, up to 15 mm, without a hand calculation."""
        a = (17.28 * math.cos(.29) - 1.3) / .308; v = a * .0255; hand = 400 * (.5 * a * .0255**2 + v * v / 2 / ((60 + 1.3 - 16.55) / .308))
        for d in ('bought', 'best'):
            T = go(d, 'hang', t=.4, job='hold', end=.6).trace; k = T['t'] >= .4; x = T['j0.rotor_rad'][k]; self.assertAlmostEqual(400 * (x[0] - x.min()) / 15, hand, delta=.1 * hand, msg=d)

    def test_energy(self):
        a = healthy('loop').audit; self.assertLess(max(abs(a['supply']), abs(a['drive'][0]), abs(a['link'])), 1e-3 * a['moved'])

    def test_nobody_sees_the_fault_coming(self):
        a, b = healthy('best').trace, go('best', 'current_scaled', .5).trace; k = a['t'] < .19 - 1e-9
        for n in ('j0.q', 'j0.iq_a', 'j0.gear'): np.testing.assert_array_equal(a[n][k], b[n][k])
        self.assertGreater(np.abs(a['j0.iq_a'] - b['j0.iq_a'])[~k].max(), .1)

    def test_silent_monitor_changes_nothing(self):
        """What allows run.py to run `loop` and `wired` only where the monitor spoke."""
        w = run.Watch(drive.best); a = go('best', watch=w).trace; self.assertEqual(w.said, [])
        for d in ('loop', 'wired'):
            b = healthy(d).trace
            for n in ('j0.q', 'j0.rotor_rad', 'j0.iq_a', 'v'): np.testing.assert_array_equal(a[n], b[n], n) if n in a else None

    def test_frozen_program(self):
        """The guard ends the output 200 us after the program froze, within one 50 us step and the 0.25 ms row of the trace. With the monitor the missing record ends it after one 16.7 us period."""
        T = go('loop', 'hang').trace; off = T['t'][(T['t'] >= .19) & (T['j0.gates'] < .5)][0]; self.assertLess(off - .19, 200e-6 + 50e-6 + 250e-6)
        w = run.Watch(drive.best); go('best', 'hang', watch=w); self.assertEqual(w.said[-1]['alarm'], ['FRAME']); self.assertLess(w.said[-1]['alarm_t'] - .19, 2 / 60e3)

    def test_a_frozen_program_does_not_read_its_stop_wire(self):
        """Found after the scoring: our model of the stop wire still switched a frozen Revision E off, while a frozen moteus keeps pushing until its supply is cut. By hand: the board opens the wire 3.5 ms after the freeze and cuts the supply about 10 ms later, so both must still push after 8 ms and be off after 60."""
        for d in ('bought', 'loop', 'wired'):
            T = play.run(JOBS['hold'], [data.heavy()], faults=[Fault('x', .4, 'drive', k) for k in ('hang', 'guard_dead', 'reset_broken')], drive=getattr(drive, d), end=.5).trace; i = np.searchsorted(T['t'], .408); self.assertEqual(T['j0.gates'][i], 1., d); self.assertGreater(T['j0.iq_a'][i], 5., d); self.assertLess(abs(T['j0.iq_a'][-1]), 6., d)

    def test_permission_runs_out(self):
        """Orders come each 2 ms and take 0.3 ms. The last one arrives between 1.7 ms before and 0.3 ms after the silence, so the permit ends 18.3 to 20.3 ms after it. Their code then reports 1, permission refused."""
        r = go('loop', 'silent', part='host'); T = r.trace; off = T['t'][(T['t'] >= .19) & (T['j0.gates'] < .5)][0] - .19; self.assertTrue(18.2e-3 < off < 20.8e-3, off); self.assertIn(201, T['j0.fault'])


class Monitor(unittest.TestCase):
    def test_current_rule_by_hand(self):
        """Their limit: 144 counts between two sums of 12 readings, 144 / 12 x 0.0488 A = 0.586 A. The second sensor's own errors reach 0.6 % of 20 A + 0.09 A = 0.21 A. So 0.3 A must pass and 1 A must not. The other rule on the same readings, the sum of three phases, allows 72 / 12 x 0.0488 = 0.293 A: 0.25 A passes."""
        self.assertAlmostEqual(144 / 12 * APC, .586, delta=.001); self.assertAlmostEqual(72 / 12 * APC, .293, delta=.001)
        for amps, seen in ((.2, False), (1., True)):
            w = run.Watch(lambda m: self.shift(drive.best(m), amps)); go('best', watch=w, end=.12); self.assertEqual(bool(w.said), seen, amps)
            if seen: self.assertTrue({'RETURN', 'CURRENT'} & set(w.said[0]['alarm']), w.said)

    @staticmethod
    def shift(d, amps):
        """An offset on one reading that nobody calibrated away, from 0.1 s on."""
        old = d.advance
        def advance(te, x):
            if te > .1 and not getattr(d, 'moved', False): d.moved = True; d.L.jx_fault(d.h, 3, amps)
            return old(te, x)
        d.advance = advance; return d

    def test_the_cutoff_is_what_stops_a_deaf_stage(self):
        """The output stage ignores the program. `best` credits a circuit past the program, so the gates open; `wired` and `loop` do not, and the push goes on until the stop board's reset. 12 % of full voltage: stronger ones make the short-circuit trip of the branch end the run first."""
        off = {}
        for d in ('best', 'wired', 'loop'):
            r = play.run(JOBS['short'], [data.heavy()], faults=[Fault('x', .19, 'drive', 'wrong_volts', value=.12), Fault('x', .19, 'drive', 'stage_ignores_off')], drive=getattr(drive, d), end=.3); T = r.trace; k = (T['t'] >= .19) & (T['j0.gates'] < .5); off[d] = float(T['t'][k][0] - .19) if k.any() else math.inf
        self.assertLess(off['best'], 2e-3); self.assertGreater(off['wired'], off['best'] + 1e-3); self.assertGreater(off['loop'], off['best'] + 1e-3)

    def test_following_error_limits_are_the_bought_drives(self):
        """0.5 turn of the motor: an order 0.6 turn away ends it at once with the maker's code 49, 0.4 turn does not."""
        for turns, code in ((.6, 49), (.4, 0)):
            r = go('loop', 'order_misread', turns * math.tau, end=.1915); self.assertEqual(int(np.nanmax(r.trace['j0.fault'])), code)


class Lists(unittest.TestCase):
    def test_no_table_mixes_two_joints(self):
        """A piece that was run with other files than the frozen ones is refused."""
        import tempfile, types
        adapter.OUT.mkdir(parents=True, exist_ok=True)
        from pathlib import Path
        from unittest import mock
        with tempfile.TemporaryDirectory(dir=adapter.OUT) as d, mock.patch.object(run, 'frozen', lambda: dict(folder='.', files=dict(joint='a', all='b'))), mock.patch.object(run.sp, 'run', lambda *a, **k: types.SimpleNamespace(returncode=0, stdout=json.dumps(dict(files=dict(joint='a', all='c'), rows=[])))):
            with self.assertRaises(RuntimeError): run.small(Path(d), ['fault', 'best', 'development', 0, {}])
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_same_machines_moments_and_sizes(self):
        a, b = run.strikes('confirmation', 8), run.strikes('confirmation', 8); self.assertEqual(a, b); self.assertEqual({s.unit for s in a}, set(range(47000, 47008)))
        self.assertEqual([f.value for f in play.aim(CASES['weak wrong voltage'], a[0], 'confirmation')], [f.value for f in play.aim(CASES['weak wrong voltage'], b[0], 'confirmation')])

    def test_every_fault_can_be_done(self):
        """No fault may count as handled because the drive refused it. One is refused by moteus's library and is therefore in no total."""
        raw = json.loads((table.HERE / 'results/faults-confirmation.json').read_text())['rows']; self.assertEqual({r['case'] for r in raw if r['outcome'] == 'not tested'}, {table.APART}); self.assertEqual(table.APART, run.BELIEVED)
        for r in table.load('faults')['rows']: self.assertNotEqual(r['outcome'], 'not tested', r['case'])

    def test_each_drive_got_everything(self):
        rows = table.load('faults')['rows']; k = lambda d: sorted((r['case'], r['machine'], r['t'], tuple(r['values'])) for r in rows if r['drive'] == d); a = k('bought'); self.assertEqual(len(a), (len(CASES) - 1) * len({r['machine'] for r in rows}))
        for d in ('best', 'loop', 'wired'): self.assertEqual(k(d), a)

    def test_what_the_correction_after_scoring_moved(self):
        """All faults with a frozen program were run again. What the arm did may differ only in the one fault where nothing but the stop wire was left to switch the drive off, and only without the cutoff. In `frozen, watcher dead` the drive's own timer and the stop wire act together, so there only the name of the first to act may change."""
        if table.load('frozen')['made']['frozen_utc'] <= table.load('faults')['made']['frozen_utc']: self.skipTest('the whole list was run again with the correction')
        old, new = table.load('faults', corrected=False)['rows'], table.load('faults')['rows']; self.assertEqual(len(old), len(new)); did = ('outcome', 'wrong_mm', 'moved_mm', 'past_plan_mm', 'beyond_healthy_mm', 'off_path_mm', 'peak_a', 'peak_v'); names = ('first', 'first_text')
        moved = lambda keys: {(a['drive'], a['case']) for a, b in zip(old, new) if any(a.get(k) != b.get(k) for k in keys)}
        self.assertEqual(moved(did), {(d, 'frozen, own watchdog dead, reset lead broken') for d in ('loop', 'wired')}); self.assertEqual({c for _, c in moved(names)}, {'frozen, watcher dead'}); self.assertEqual(len(json.loads((table.HERE / 'results/frozen-confirmation.json').read_text())['rows']), len(run.STUCK) * 8 * 3)

    def test_page(self):
        """Every table of the page is what the stored results give."""
        page = table.PAGE.read_text()
        for name, text in table.blocks().items(): self.assertIn(text, page, name)


if __name__ == '__main__': unittest.main()
