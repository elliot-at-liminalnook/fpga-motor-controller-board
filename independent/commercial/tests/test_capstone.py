"""Integrated arm (studies/capstone): dynamics against hand calculations, energy books, stop timing, every bug found on the way.
SPDX-License-Identifier: MIT. OUR SIMULATION, no measurements. The maker's control code runs inside the moteus cases."""
import ctypes, json, math, os, shutil, subprocess as sp, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.studies.capstone import sim as S, tasks as T

D = lambda a: (ctypes.c_double * len(a))(*map(float, a))
G = 9.81
LIB = TMP = None


def setUpModule():
    """A private build, so a test never replaces the program under a running study. It starts from a stale file: once, an old program was used after an edit."""
    global LIB, TMP
    S.WORK.mkdir(parents=True, exist_ok=True); TMP = tempfile.TemporaryDirectory(dir=S.WORK); w = Path(TMP.name); S.EXE = w / 'arm'; S.EXE.write_text('stale'); os.utime(S.EXE, (1, 1)); S._built.clear(); S.build()
    sp.run(['g++', '-std=c++17', '-O1', '-ffp-contract=off', '-shared', '-fPIC', str(S.HERE / 'check.cpp'), '-o', str(w / 'check.so'), '-ldl'], check=True); LIB = ctypes.CDLL(str(w / 'check.so'))
    for f in ('energy', 'swing', 'alone'): getattr(LIB, f).restype = ctypes.c_double
    LIB.swing.argtypes = [ctypes.c_int] + [ctypes.POINTER(ctypes.c_double)] * 3 + [ctypes.c_double, ctypes.c_long]
    LIB.accel.argtypes = [ctypes.c_int] + [ctypes.POINTER(ctypes.c_double)] * 4 + [ctypes.c_double] * 2 + [ctypes.POINTER(ctypes.c_double)]
    LIB.alone.argtypes = [ctypes.c_char_p, ctypes.c_char_p, ctypes.c_double]


def tearDownModule(): TMP.cleanup(); S.EXE = S.WORK / 'arm'; S._built.clear()


def accel(p, q, qd, tau, fx=0., fy=0.):
    n = len(q); o = D([0] * 4); LIB.accel(n, D(p), D(q), D(qd), D(tau), fx, fy, o); return np.array(o[:n])


def params(tip=1.): return [x for i in range(3) for x in (S.ARM['l'][i], S.ARM['m'][i], S.ARM['c'][i], S.ARM['i'][i])] + [tip]


def mass(p, q):
    """Inertia matrix read back from unit torques."""
    b = accel(p, q, [0] * 3, [0] * 3); return np.linalg.inv(np.array([accel(p, q, [0] * 3, np.eye(3)[k]) - b for k in range(3)]).T)


class Dynamics(unittest.TestCase):
    def test_two_links_closed_form(self):
        """The textbook two-link arm (Spong, Hutchinson, Vidyasagar, planar elbow manipulator), written out separately here."""
        l1, m1, c1, I1, l2, m2, c2, I2 = .35, 2.1, .225, .025, .3, 1.2, .2, .012
        for q, w, t in (((.3, -.9), (1.2, -2.), (3., 1.)), ((-1., 2.), (-3., 4.), (0., -2.))):
            C, H = math.cos(q[1]), -m2 * l1 * c2 * math.sin(q[1]); m22 = m2 * c2**2 + I2; m12 = m22 + m2 * l1 * c2 * C; m11 = m1 * c1**2 + I1 + m2 * l1**2 + 2 * m2 * l1 * c2 * C + m22
            g2 = m2 * c2 * G * math.cos(sum(q)); g1 = (m1 * c1 + m2 * l1) * G * math.cos(q[0]) + g2
            hand = np.linalg.solve([[m11, m12], [m12, m22]], [t[0] - H * (2 * w[0] * w[1] + w[1]**2) - g1, t[1] + H * w[0]**2 - g2])
            np.testing.assert_allclose(accel([l1, m1, c1, I1, l2, m2, c2, I2, 0], q, w, t), hand, rtol=1e-10)

    def test_three_links_against_lagrange(self):
        """Independent route: accelerations must satisfy d/dt(dL/dqd) = dL/dq + torque, with L from numerical differences of plain kinematics."""
        p = params(); L, m, c, I = (np.array(p[k:12:4]) for k in range(4)); r = np.random.default_rng(1)
        def mass(q):
            a = np.cumsum(q); M = np.zeros((3, 3)); V = 0
            for k in range(4):
                n = min(k, 2); d = [*L[:n], c[n]] if k < 3 else list(L); u = np.array([[-sum(d[z] * math.sin(a[z]) for z in range(i, len(d))), sum(d[z] * math.cos(a[z]) for z in range(i, len(d)))] if i < len(d) else [0, 0] for i in range(3)]).T
                w = np.array([1. * (i <= n) for i in range(3)]); mm = m[k] if k < 3 else p[12]; M += mm * u.T @ u + (I[k] * np.outer(w, w) if k < 3 else 0); V += mm * G * sum(d[z] * math.sin(a[z]) for z in range(len(d)))
            return M, V
        for _ in range(5):
            q, w, t = r.uniform(-1.5, 1.5, 3), r.uniform(-4, 4, 3), r.uniform(-5, 5, 3); h = 1e-5; dM = []; dV = []
            for i in range(3): e = h * np.eye(3)[i]; a, b = mass(q + e), mass(q - e); dM.append((a[0] - b[0]) / 2 / h); dV.append((a[1] - b[1]) / 2 / h)
            Mdot = sum(dM[i] * w[i] for i in range(3)); hand = np.linalg.solve(mass(q)[0], t - Mdot @ w + .5 * np.array([w @ dM[i] @ w for i in range(3)]) - dV)
            np.testing.assert_allclose(accel(p, q, w, t), hand, rtol=1e-6)

    def test_free_swing_keeps_its_energy_and_the_check_has_teeth(self):
        """Released from horizontal for 1 s. Books must close to 1e-6 of the swing. Leaving out the speed-dependent forces must be caught."""
        p = params(); q, w = D([0, .5, 0, 0]), D([0] * 4); scale = sum(p[4 * k + 1] for k in range(3)) * G * .7; worst = LIB.swing(3, D(p), q, w, 1 / 120000, 120000); self.assertLess(worst, 1e-6 * scale)
        q = np.array([0, .5, 0]); w = np.zeros(3); E = LIB.energy(3, D(p), D(q), D(w)); dt = 1e-3; bad = 0
        for _ in range(600): a = accel(p, q, [0, 0, 0], [0, 0, 0]); w = w + dt * a; q = q + dt * w; bad = max(bad, abs(LIB.energy(3, D(p), D(q), D(w)) - E))
        self.assertGreater(bad, .05 * scale)

    def test_swing_period_of_one_rod(self):
        """Small swing about hanging: T = 2 pi sqrt((I + m c^2) / (m g c)). 1.8 kg, 0.25 m, I 0.0375 gives 1.1582 s."""
        T0 = 2 * math.pi * math.sqrt(.15 / (1.8 * G * .25)); self.assertAlmostEqual(T0, 1.1582, 4); q, w = D([-math.pi / 2 + .01, 0, 0, 0]), D([0] * 4)
        LIB.swing(1, D([.5, 1.8, .25, .0375, 0]), q, w, 1e-4, int(round(T0 / 4 * 1e4))); self.assertLess(abs(q[0] + math.pi / 2), 1e-5)


class Whole(unittest.TestCase):
    def test_static_torques_and_energy_books(self):
        """Held still at reach, each gear output carries the gravity moment of what hangs on it. Books close to 1e-6 with the maker's code driving."""
        u = S.nominal(); c = S.case('moteus', u, dict(moves=[dict(t=.2, dur=.2, to=[.45, .10, 0.])]), .9, dry=True); r = S.run(c); self.assertFalse(r.err); q = r.tr['q'][-1]; a = np.cumsum(q); m, cc, l = S.ARM['m'], S.ARM['c'], S.ARM['l']; x = [0]
        for i in range(3): x.append(x[-1] + l[i] * math.cos(a[i]))
        cx = [x[i] + cc[i] * math.cos(a[i]) for i in range(3)]
        for j in range(3): hand = G * sum(m[k] * (cx[k] - x[j]) for k in range(j, 3)); self.assertAlmostEqual(float(r.tr['tau'][-400:, j].mean()), hand, delta=.02 * hand + .02)
        for k in ('arm_energy_residual_j', 'joint_energy_residual_j'): self.assertLess(abs(r[k]), 1e-6 * r['energy_scale_j'])
        self.assertLess(abs(r['electrical_residual_rel']), 1e-4)

    def test_collision_peak(self):
        """First peak of a hit: v sqrt(m K), m = the arm's effective mass at the tip along x plus the motors felt through the gears. The gears give way, so
        the peak lies between the bare arm and the arm with rigid gears."""
        u = S.nominal(); r = S.run(T.collide(u, 'ideal', dry=True)); s = T.collision(r); i = int(np.argmax(r.tr['F'] > 0)); q = r.tr['q'][i]; p = params(0.); f = []
        for J in (0, 1):
            M = mass(p, q) + J * np.diag([j['jm'] * j['ratio']**2 for j in S.JOINTS]); a = np.cumsum(q); X = np.r_[0, np.cumsum(np.array(S.ARM['l']) * np.sin(a))]; jx = -(X[3] - X[:3]); f.append(r.tr['vx'][i - 1] * math.sqrt(25000 / (jx @ np.linalg.solve(M, jx))))
        self.assertGreater(s['peak_n'], .9 * f[0]); self.assertLess(s['peak_n'], 1.15 * f[1])

    def test_stop_line_timing_and_fall(self):
        """Frozen elbow processor while holding still. The stop line opens the elbow's transistors 20 us after the trip. With gear friction and play
        removed the elbow carries nothing, while shoulder and wrist still push as before: (inertia + geared motors) x acceleration = change of torque,
        so the elbow moves half a t^2 in the first 8 ms, before the other drives have reacted."""
        u = S.nominal(); c = T.faulted(u, 'moteus', 'hang', moving=False, joint=1, gear=dict(fric_fixed_nm=0, fric_load=0, backlash_rad=0), calibrated=False); r = S.run(c); self.assertFalse(r.err); self.assertEqual((r['trip_why'], r['trip_joint']), ('no reply', 1))
        self.assertAlmostEqual(1e6 * (r['gates_off_t'][1] - r['trip_t']), 20, delta=9)                       # one 120 kHz step
        self.assertAlmostEqual(1e3 * (r['gates_off_t'][0] - r['trip_t']), 25, delta=.1)
        t = r.tr['t']; k = int(np.argmax(t >= r['trip_t'])); e = int(np.argmax(t >= r['trip_t'] + .008)); q = r.tr['q'][k]; lost = r.tr['tau'][t < .95][-200:].mean(0)
        hand = .5 * np.linalg.solve(mass(params(0.), q) + np.diag([j['jm'] * 64 for j in S.JOINTS]), [0, -lost[1], 0])[1] * .008**2; self.assertAlmostEqual(r.tr['q'][e, 1] - q[1], hand, delta=.2 * abs(hand))

    def test_copies_of_the_makers_code_do_not_share_state(self):
        """moteus keeps its state in file-scope variables. Two joints taking turns must match one joint alone, bit for bit."""
        with tempfile.TemporaryDirectory(dir=S.WORK) as d:
            u = S.unit('development', 0); f = []
            for i, j in enumerate((0, 1)):
                c = S.drive(j, 'moteus', u); shutil.copy(c['so'], f'{d}/{i}.so'); c['so'] = f'{d}/{i}.so'; Path(d, f'{i}.json').write_text(json.dumps(c)); f.append(str(Path(d, f'{i}.json')).encode())
            solo = LIB.alone(f[0], b'', .05)
            for i in range(2): shutil.copy(f'{d}/{i}.so', f'{d}/b{i}.so'); x = json.loads(Path(d, f'{i}.json').read_text()); x['so'] = f'{d}/b{i}.so'; Path(d, f'{i}.json').write_text(json.dumps(x))
            pair = LIB.alone(f[0], f[1], .05); self.assertTrue(math.isfinite(solo)); self.assertNotEqual(solo, 0); self.assertEqual(solo, pair)


class Found(unittest.TestCase):
    """Mistakes met while building this, each kept as a case with a known answer."""
    def test_misspelt_setting_is_refused(self):
        c = S.case('ideal', S.nominal(), dict(moves=[]), .3); c['supervisor']['encoders'][0]['cprr'] = 1; self.assertIn('unused case keys', S.run(c).err)

    def test_restart_after_a_short_pause_does_not_whip(self):
        """The host once restarted from the point where it had stopped, behind the coasting arm: 2.85 m/s in a 1.6 m/s motion."""
        for gap in (.02, .05):
            r = S.run(T.paused(S.unit('development', 0), 'moteus', gap, sup=False, setup=False)); v = float(np.hypot(r.tr['vx'], r.tr['vy']).max()); self.assertLess(v, 2.1, gap)

    def test_windows_learned_from_two_units_stopped_a_healthy_arm(self):
        """Windows of 1.6 times the largest error of two units stop selection unit 1 in a hard motion. The windows in use must not."""
        R = S.HERE / 'results'; old = json.loads((R / 'pilot_first.json').read_text())['window']; f = R / 'window.json'; f = f if f.exists() else R / 'pilot/window.json'; new = json.loads(f.read_text())['window']; S.SCALE['moteus'] = (1.2, 1.2); u = S.unit('selection', 1)
        self.assertEqual(S.run(T.hard(u, 'moteus', sup_more=old), False)['trip_why'], 'position'); self.assertEqual(S.run(T.hard(u, 'moteus', sup_more=new), False)['trip_why'], '')

    def test_load_cells_correct_only_along_the_push(self):
        """Correcting every joint torque with the cells also cancelled the position hold: the hand slid 9 mm along a smooth wall and the supervisor stopped the arm."""
        slide = {}
        for a in (1, 0): slide[a] = T.pressing(S.run(T.press(S.unit('development', 0), 'ideal', cells=True, dry=True, host=dict(cell_all=a, cell_ki=40.))))
        self.assertGreater(slide[1]['slide_mm'], 5); self.assertLess(slide[0]['slide_mm'], 2.5); self.assertLess(slide[0]['worst_n'], 1)

    def test_full_effort_is_not_a_revision_e_fault(self):
        """Our stiffness law once asked the pinned controller for its exact current ceiling. Rounding took it past, and the controller latched: a hit then looked
        like a drive fault, and a frozen encoder looked as if Revision E had noticed it."""
        r = S.run(T.faulted(S.unit('development', 0), 'reve', 'enc_freeze', joint=1, sup_more=S.WINDOW)); self.assertNotEqual(r['trip_why'], 'drive reported a fault'); self.assertTrue(r['trip_why'])

    def test_silence_stops_the_arm(self):
        """A host silent for 100 ms: the supervisor's 60 ms limit stops the arm. It does not blame a joint."""
        s = T.after_fault(S.run(T.paused(S.unit('development', 0), 'moteus', .1))); self.assertTrue(s['why']); self.assertTrue(s['stopped']); self.assertLess(s['leaves_path_mm'], 25)


class Reviewed(unittest.TestCase):
    """Mistakes an independent reviewer found in the first version of the report, each kept as a case with a known answer."""
    def setUp(self):
        """The study's own gains and limits, put back afterwards because the older cases use the defaults."""
        old = [(d, dict(d)) for d in (S.SCALE, S.WINDOW, S.PRESS, S.CONTACT)]; self.addCleanup(lambda: [(d.clear(), d.update(o)) for d, o in old]); S.settings()

    def off(self, c): r = S.run(c); self.assertFalse(r.err); return T.after_fault(r)

    def test_one_fault_time_is_not_a_worst_case(self):
        """We broke things at one moment only and called the largest distance a limit. The same frozen shoulder sensor in a harder motion is over twice as bad.
        Comparing motor and output angles catches it. Hand figure: at shoulder speed w the two differ by the limit after limit / w, then two replies 2 ms apart are needed."""
        u = S.unit('development', 0); first = self.off(T.broken_at(u, 'moteus', T.OUT, .42, 'enc_freeze', 0)); c = T.broken_at(u, 'moteus', T.HARD[:1], .38, 'enc_freeze', 0); hard = self.off(c)
        self.assertLess(first['leaves_path_mm'], 25); self.assertGreater(hard['leaves_path_mm'], 2 * first['leaves_path_mm']); self.assertTrue(hard['stopped'])
        c['supervisor']['cross_rad'] = [.03] * 3; r = S.run(c); s = T.after_fault(r); self.assertEqual(s['why'], 'motor and output angles disagree'); self.assertLess(s['leaves_path_mm'], 20)
        t = r.tr['t']; q = r.tr['q'][:, 0]; moved = np.abs(q - q[np.argmax(t >= .38)]); hand = 1e3 * (t[np.argmax((t > .38) & (moved > .03))] - .38); self.assertGreater(s['detect_ms'], hand - 8); self.assertLess(s['detect_ms'], hand + 8)      # 8 ms: gear play and sensor error (up to 0.01 rad) at this speed, plus two replies

    def test_sensor_frozen_late_in_a_move_goes_unnoticed(self):
        """The supervisor's shoulder limit, 0.033 rad, is 25 mm at the hand. A sensor frozen late in the move stays inside it. The angle check sees it."""
        self.assertAlmostEqual(1e3 * S.WINDOW['pos_rad'][0] * sum(S.ARM['l']), 25, delta=3); u = S.unit('development', 0); a = self.off(T.broken_at(u, 'moteus', T.OUT, .52, 'enc_freeze', 0)); b = self.off(T.broken_at(u, 'moteus', T.OUT, .52, 'enc_freeze', 0, sup_more=dict(cross_rad=[.03] * 3)))
        self.assertEqual(a['why'], ''); self.assertGreater(a['leaves_path_mm'], 15); self.assertEqual(b['why'], 'motor and output angles disagree')

    def test_supervisor_follows_a_wrong_host(self):
        """The supervisor's reference is what the host sent. A smooth motion to the wrong place, here half a metre off, raises nothing."""
        r = S.run(T.reach(S.unit('development', 0), 'ideal')); self.assertEqual(r['trip_why'], ''); self.assertAlmostEqual(1e3 * math.hypot(r.tr['x'][-1] - T.B[0], r.tr['y'][-1] - T.B[1]), 1e3 * math.hypot(.02, .5), delta=10)

    def test_guard_delay_decides_a_full_voltage_freeze(self):
        """Wrist drive frozen at full voltage. 0.2 ms is a stuck program, 1.06 ms a stopped processor clock (WATCHDOG.md), 0 is no guard."""
        d = {}
        for g in (200e-6, 1.06e-3, 0):
            c = T.broken_at(S.unit('development', 0), 'moteus', T.OUT, .40, 'hang_full', 2, 1.)
            for j in c['joints']: j['watch_s'] = g
            d[g] = self.off(c)['leaves_path_mm']
        self.assertLess(d[200e-6], 10); self.assertLess(d[200e-6], d[1.06e-3]); self.assertLess(d[1.06e-3], 20); self.assertGreater(d[0], 35)

    def test_time_out_equal_to_the_pause(self):
        """A 20 ms host pause stopped the bought drive only because we had set its time-out to 20 ms as well."""
        for out, why in ((.02, True), (.025, False)):
            c = T.paused(S.unit('development', 0), 'moteus', .02)
            for j in c['joints']: j['timeout_s'] = out
            self.assertEqual(bool(self.off(c)['why']), why)

    def test_constant_error_is_told_from_moving_error(self):
        """No simulation. A shoulder that is always 0.01 rad off, on a straight arm of 0.75 m, gives 7.5 mm, all of it constant. A 0.01 rad sine adds 7.5 / sqrt 2."""
        t = np.arange(0, 1.2, 1e-3); p = np.zeros((len(t), 3)); r = S.Out(); q = p.copy(); q[:, 0] = .01; r.tr = dict(t=t, q=q, qplan=p); s = T.split(r); self.assertAlmostEqual(s['whole_mm'], 7.5, 3); self.assertAlmostEqual(s['moving_mm'], 0, 6)
        q[:, 0] = .01 + .01 * np.sin(2 * math.pi * 10 * t); s = T.split(r); self.assertAlmostEqual(s['moving_mm'], 7.5 / math.sqrt(2), 1); self.assertAlmostEqual(s['whole_mm'], math.hypot(7.5, 7.5 / math.sqrt(2)), 1)

    def test_report_quotes_the_worst_run_of_every_stage(self):
        """The first report quoted 44 mm while another of its own files held 69 mm. Its summary must carry the largest supervised distance of all stages, and the document must quote it."""
        R = S.HERE / 'results'; s = json.loads((R / 'summary.json').read_text())['worst']; doc = (S.HERE.parents[3] / 'docs/independent-commercial/topics/CAPSTONE.md').read_text()
        for name in ('bought + supervisor', 'Revision E + gate stop'):
            z = [r for f in ('fault', 'sweep', 'late') for r in json.loads((R / f'{f}.json').read_text())['rows'] if r['stack'] == name]; w = max(r['leaves_path_mm'] for r in z); self.assertAlmostEqual(s[name]['off_path_worst_mm'], w, 6); self.assertEqual(s[name]['runs'], len(z)); self.assertIn(f'{w:.0f} mm', doc)
        slow = max(r['leaves_path_mm'] for r in json.loads((R / 'stopline.json').read_text())['rows'] if r['stop'] == '20 us, brakes at 50 ms'); self.assertIn(f'{slow:.0f} mm', doc)


if __name__ == '__main__': unittest.main()
