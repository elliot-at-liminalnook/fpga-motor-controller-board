"""Revision E's controller inside the virtual joint: hand calculations, planted mistakes, and every table against its stored result. SPDX-License-Identifier: MIT
OUR SIMULATION around project code that is executed. Nothing here is about hardware."""
import ctypes as C, functools, json, math, os, subprocess as sp, sys, types, unittest
from pathlib import Path
import numpy as np
from independent.commercial.joint.cases import CASES, JOBS, contract, play, report, work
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
        self.assertEqual((c['servo.pwm_rate_hz'], c['servo.max_current_A'], c['servo.max_voltage'], c['servo.pid_dq_hz'], drive.DEAD_S, drive.GAIN_HZ, drive.drives.GUARD_S), (20000., 60., 47.8, 600., 100e-9, 1100., 200e-6)); self.assertIn('bus_max = 47.8f', adapter.text()); self.assertEqual((run.FIRST, run.HEALTHY), (47100, 47600))
        for x in ('47100', '47600', '0.04 A', '0.145 A', '0.36 A', '80.6 mA'): self.assertIn(x, t)
        self.assertEqual([x['noise_a'] for x in run.SENSE.values()], [.04, .145, .36]); self.assertAlmostEqual(1e3 * drive.bought_amps_per_code(), 80.6, delta=.1); self.assertEqual({x['gain'] for x in run.SENSE.values()}, {0.})
        from independent.commercial.openstack import twin
        self.assertEqual(twin.BOARDS['moteus_x1']['dead_s'], 875e-9); self.assertEqual(data.heavy()['joint']['bridge'], {}); self.assertIn('875 ns', t)


def readings(name):
    """Current that the drive reports minus the true one, while the arm is held still. A, one value each 50 us."""
    out = []
    def make(m):
        d = run.equal(name)(m); old = d.advance
        def advance(te, x):
            y = old(te, x)
            if .1 < te < .119: out.append(d.report().iq_a - d.truth()['iq_a'])
            return y
        d.advance = advance; return d
    go(name, watch=make, end=.12); return float(np.std(np.diff(out)) / 2**.5)


class Fair(unittest.TestCase):
    def test_same_motor_gear_and_friction(self):
        """The joint's own check: both bring their own copy of the plant, so let each fall without a program. Limit here 0.01 mm at the hand."""
        ok, mm = contract.same_plant(run.equal('bought'), run.equal('loop'), data.heavy(('development', 3)), mm=.01); self.assertTrue(ok, mm)

    def test_same_noise_in_amperes(self):
        """By hand: 0.36 A on each of three phases is 0.36 x sqrt(2/3) = 0.294 A in the current that makes torque. moteus uses one reading a period, Revision E the mean of 12, so it sees 1 / sqrt(12) of that, 0.085 A. With 0.04 A: 0.0094 A for Revision E; one converter step of moteus is 80.6 mA, so there the steps add to it: sqrt(0.04^2 + 0.0806^2 / 12) x sqrt(2/3) = 0.038 A."""
        a = math.sqrt(2 / 3)
        for name, hand, off in (('bought-x1', .36 * a, .1), ('loop-x1', .36 * a / 12**.5, .1), ('loop', .04 * a / 12**.5, .15), ('bought', a * math.hypot(.04, .0806 / 12**.5), .15)): self.assertAlmostEqual(readings(name), hand, delta=off * hand, msg=name)

    def test_distances_are_counted_from_a_stop_without_the_monitor(self):
        """A false alarm of the monitor in the healthy planned stop would make that stop longer and every fault look better."""
        asked = []; bay = run.Bay('development', run.strikes('development', 8)[0], 'the drive', reference='the loop')
        bay.go = lambda *a, **k: asked.append(bay.drive) or 'a run'; bay.stop(.5); bay.free(); self.assertEqual(asked, ['the loop', 'the drive'])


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

    def test_what_noise_does_to_the_sum_rule(self):
        """The mean of 12 readings a phase, three phases added: noise x sqrt(3 / 12), against the limit of 0.293 A. 0.04 A: 14.6 times the noise. 0.145 A: 4.0 times, which chance passes 60,000 x 5.3e-5 = 3 times a second. 0.36 A: 1.6 times, passed by one period in ten. So a healthy held arm must be left alone at 0.04 A and be stopped within some periods at 0.36 A."""
        limit = 72 / 12 * APC; z = [limit / (x['noise_a'] / 2) for x in run.SENSE.values()]; self.assertAlmostEqual(z[0], 14.6, delta=.1); self.assertAlmostEqual(z[1], 4., delta=.1); self.assertAlmostEqual(z[2], 1.63, delta=.02); self.assertAlmostEqual(6e4 * math.erfc(z[1] / 2**.5), 3.2, delta=.5); self.assertAlmostEqual(math.erfc(z[2] / 2**.5), .104, delta=.01)
        for name, seen in (('best', False), ('best-x1', True)): w = run.Watch(run.equal(name)); go('best', watch=w, end=.12); self.assertEqual(bool(w.said), seen, name)

    def test_the_monitor_judges_nothing_but_its_packets(self):
        """Every packet it was given is stored and judged a second time by their rules alone, compiled by themselves. The first alarm must be the same one, in the same packet. A monitor that looked at the planted fault would differ. Not covered: how the packets are filled from the sensors."""
        L = self.rules()
        for kind, v, by_hand in ((None, 0., None), ('current_scaled', .5, 'CURRENT'), ('enc_freeze', 0., 'ANG12'), ('wrong_volts', .15, None), ('phase_sensor_dead', 0., 'RETURN')):
            keep = {}; go('best', kind, v, watch=lambda m: self.book(drive.best(m, change=dict(monitor_log=1)), keep)); b = keep['book']; n = len(b) // 24; bits = np.zeros(n, np.uint16); L.judge(b.ctypes.data, n, 0xfff, bits.ctypes.data); hit = np.nonzero(bits)[0]; self.assertGreater(n, 5000)
            self.assertEqual([x for k, x in enumerate(drive.RULES) if len(hit) and bits[hit[0]] >> k & 1], keep['state']['alarm'], kind)
            if len(hit): self.assertEqual(hit[0], n - 1, kind)
            if by_hand: self.assertIn(by_hand, keep['state']['alarm'])

    def test_a_planted_fault_of_no_size_is_not_noticed(self):
        """Readings times 1, an angle off by 0, all of the voltage that was asked for: planted, but nothing to see."""
        for kind, v in (('current_scaled', 1.), ('enc_jump', 0.), ('volts_share', 1.), ('current_drift', 0.)): w = run.Watch(run.equal('best')); go('best', kind, v, watch=w); self.assertEqual(w.said, [], kind)

    def test_rules_that_can_never_fire_here(self):
        """The supply reference and the second clip flag are fed as constants. 3103 is inside 3055 to 3151, and 80 has its lowest bit clear."""
        t = (adapter.HERE / 'monitor.hpp').read_text(); self.assertIn('put(8, 3103); p.b[10] = 80;', t); self.assertTrue(3055 <= 3103 <= 3151 and not 80 & 1)

    @staticmethod
    def rules():
        adapter.build(); so = adapter.OUT / f'rules-{os.getpid()}.so'; sp.run(['gcc', '-O2', '-shared', '-fPIC', f'-I{adapter.SRC}', str(adapter.HERE / 'rules.c'), '-o', str(so)], check=True); L = C.CDLL(str(so)); so.unlink(); L.judge.restype, L.judge.argtypes = None, [C.c_void_p, C.c_long, C.c_uint, C.c_void_p]; return L

    @staticmethod
    def book(d, keep):
        old = d.close
        def close():
            if d.h: n = d.L.rj_book(d.h, None, 0); b = np.zeros(n, np.uint8); d.L.rj_book(d.h, b.ctypes.data, n); keep.update(book=b, state=d.state())
            old()
        d.close = close; return d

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
        import tempfile
        adapter.OUT.mkdir(parents=True, exist_ok=True)
        from unittest import mock
        with tempfile.TemporaryDirectory(dir=adapter.OUT) as d, mock.patch.object(run, 'frozen', lambda: dict(folder='.', files=dict(joint='a', all='b'))), mock.patch.object(run.sp, 'run', lambda *a, **k: types.SimpleNamespace(returncode=0, stdout=json.dumps(dict(files=dict(joint='a', all='c'), rows=[])))):
            with self.assertRaises(RuntimeError): run.small(Path(d), ['fault', 'best', 'development', 0, {}])
            self.assertEqual(list(Path(d).iterdir()), [])

    def test_fresh_machines_and_moments(self):
        """The first scoring used machines 47000 to 47007 and the moments that belong to the stream's own name."""
        a = run.strikes('confirmation', 8); self.assertEqual({s.unit for s in a}, set(range(47100, 47108))); old = play.strikes('confirmation', 8); self.assertFalse({s.t for s in a} & {s.t for s in old})
        r = table.load('faults')['rows']; self.assertEqual({(x['machine'], x['job'], x['state']) for x in r}, {(s.unit, s.job, s.state) for s in a})

    def test_all_results_belong_to_the_finished_joint(self):
        made = [json.loads(p.read_text())['made'] for p in (table.HERE / 'results').glob('*-confirmation.json')]; self.assertEqual(len({(m['files']['joint'], m['files']['all']) for m in made}), 1); self.assertTrue(all(m['joint_ready'] for m in made)); self.assertIn(made[0]['files']['joint'], table.PAGE.read_text())

    def test_two_stored_rows_again(self):
        """From the frozen copy of the files, or from the live ones while they are the same."""
        d = json.loads((table.HERE / 'results/faults-confirmation.json').read_text()); f = d['made']['files']; at = adapter.OUT / f"frozen-{f['all']}"; at = at if at.exists() else adapter.ROOT if run.files() == f else None
        if at is None: self.skipTest('the program files have changed since, and the frozen copy is not on this computer')
        i = run.strikes('confirmation', 8)[1].unit
        for name, case in (('bought', 'strong wrong voltage'), ('best', 'one current sensor dead')):
            r = sp.run([sys.executable, '-B', '-m', run.ME, 'piece', json.dumps(['fault', name, 'confirmation', i, dict(of=run.PLANNED, cases=[case])])], cwd=at, capture_output=True, text=True, check=True); new = next(x for x in json.loads(r.stdout.splitlines()[-1])['rows'] if x['drive'] == name); old = next(x for x in d['rows'] if (x['drive'], x['machine'], x['case']) == (name, i, case))
            for k in ('outcome', 'first', 'values', 't', 'wrong_mm', 'off_path_mm', 'moved_mm', 'peak_a', 'noticed_ms'): self.assertEqual(new[k], old[k], (case, k))

    def test_every_fault_can_be_done(self):
        """No fault may count as handled because the drive refused it. One is refused by moteus's library and is therefore in no total."""
        raw = json.loads((table.HERE / 'results/faults-confirmation.json').read_text())['rows']; self.assertEqual({r['case'] for r in raw if r['outcome'] == 'not tested'}, {table.APART}); self.assertEqual(table.APART, run.BELIEVED)

    def test_each_drive_got_everything(self):
        """Also fails when the joint gets a new fault: then the list has to be run again."""
        rows = table.load('faults')['rows']; k = lambda d: sorted((r['case'], r['machine'], r['t'], tuple(r['values'])) for r in rows if r['drive'] == d); a = k('bought'); self.assertEqual({r['case'] for r in rows}, set(CASES) - {table.APART}); self.assertEqual(len(a), (len(CASES) - 1) * len({r['machine'] for r in rows}))
        for d in ('best', 'loop', 'wired'): self.assertEqual(k(d), a)

    def test_bad_is_the_joints_own_measure(self):
        """And with a later limit for "nobody noticed": 8 mm off, noticed after 9 mm and 14 mm further. By hand: unnoticed 8 mm is bad at 2 and 5 mm, not at 13. A late notice at 9 mm with 30 mm in all, 14 of them after it, is bad at 2 and 5, not at 13."""
        for r in table.load('faults')['rows']: self.assertEqual(table.bad(r), bool(report.far(r)), r['case'])
        a, b = dict(outcome='missed', first=None, off_path_mm=8.), dict(outcome='stopped', first='watcher', wrong_mm=30., off_before_mm=9., wrong_from_notice_mm=14.)
        for r in (a, b): self.assertEqual([table.bad(r, seen=x) for x in (2., 5., 13.)], [True, True, False])

    def test_farthest_from_the_plan_leaves_no_run_out(self):
        """Found by a reviewer: the column left out every run over 60 mm, and said 41 where 103 was stored."""
        for what, more in (('healthy', ''), ('n1', '-n1'), ('x1', '-x1')):
            d = table.load(what); L = table.healthy(d, more).splitlines()[2:]
            for a, line in zip([a for a in table.ARMS if any(r['drive'] == a + more for r in d['rows'])], L): self.assertTrue(line.endswith('/ ' + table.num(max(r['off_plan_mm'] for r in d['rows'] if r['drive'] == a + more and r.get('off_plan_mm') is not None)) + ' |'), line)

    def test_numbers_in_the_text_of_the_page(self):
        """The sentences that quote a number no table shows."""
        page = ' '.join(table.PAGE.read_text().split()); d = table.load('faults'); m = table.missing(d); a = table.false_alarms(); has = lambda s: self.assertIn(s, page)
        has(f"Of the {m['alarms']} runs that the monitor ended, {m['missing']} were ended by the rule for a **missing record** alone"); has(f"It accounts for {m['cutoff_better']} of the cutoff's gains and {m['cutoff_worse']} of its losses"); has(f"disturbed {a['either']} of {a['machines']} healthy machines,** {a['work']} in ordinary work and {a['stop']} in a planned stop")
        said = {n: sum(bool(r['spoke']) for r in table.load(n)['rows'] if r['drive'] == f'best-{n}') for n in ('x1', 'n1')}; self.assertEqual(said['x1'], 98); has('an alarm in all 98 healthy runs'); has(f"At 0.145 A it was {said['n1']} of 98")
        for x, y in ((('bought', 'loop'), '{better} runs, worse in {worse} and tied in {tie}'), (('bought', 'best'), '{better} better, {worse} worse, {tie} tied'), (('loop', 'wired'), "Revision E's own loop:** {better} better, {worse} worse"), (('wired', 'best'), 'on balance:** {better} better, {worse} worse')): has(y.format(**table.compare(d, *x, lambda r: table.group(r) != 'holder')))
        n = [sum(table.bad(r) for r in d['rows'] if r['drive'] == a and r['machine'] == 47107 and table.group(r) != 'holder') for a in table.ARMS]; has(f'that machine alone gives {min(n)} to {max(n)} of the bad runs')
        self.assertEqual({r['machine'] for r in d['rows'] if r['outcome'] == 'spoiled'}, {47104}); self.assertEqual(sum(r['outcome'] == 'spoiled' for r in d['rows']), 4 * (len(CASES) - 1)); r = next(r for r in d['rows'] if (r['drive'], r['machine'], r['case']) == ('bought', 47100, 'one current sensor drifts')); self.assertEqual([round(r[k]) for k in ('wrong_mm', 'off_before_mm', 'noticed_ms')], [398, 4, 449])
        e = [r['believed_r_error'] for r in json.loads((table.HERE / 'results/why.json').read_text())['rows']]; self.assertEqual((round(-100 * min(e)), round(-100 * max(x for x in e if x < 0)), [round(100 * x) for x in e if x > 0]), (31, 13, [20])); has('believed 13 to 31 % too little resistance')

    def test_page(self):
        """Every table of the page is what the stored results give."""
        page = table.PAGE.read_text()
        for name, text in table.blocks().items(): self.assertIn(text, page, name)


if __name__ == '__main__': unittest.main()
