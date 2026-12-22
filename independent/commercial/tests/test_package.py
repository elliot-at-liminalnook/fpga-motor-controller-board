"""Hand calculations, planted faults and document checks for studies/package (sweep, supply, settings)."""
import csv, hashlib, json, math, re, sys, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP)); P = TOP / 'studies/package'
from studies.package import heat, spec, stretch, supply, sweep as sw
DOC = TOP.parents[1] / 'docs/independent-commercial/topics/PACKAGE.md'
INPUTS = ('studies/gearing/front.py', 'studies/gearing/catalog.py', 'studies/gearing/capacity.csv', 'studies/regen/bus.py', 'studies/regen/bus.c', 'studies/thermal/drive.py', 'studies/thermal/parts.py', 'studies/faults/joints.py', 'studies/faults/defend.py', 'studies/faults/limits.py')
sha = lambda p: hashlib.sha256((TOP / p).read_bytes()).hexdigest()
if __name__ == '__main__' and sys.argv[1:] == ['--lock']: (P / 'inputs.json').write_text(json.dumps({p: sha(p) for p in INPUTS}, indent=1) + '\n'); sys.exit()
CHANGED = [p for p, h in json.loads((P / 'inputs.json').read_text()).items() if not (TOP / p).exists() or sha(p) != h]
fresh = unittest.skipIf(CHANGED, f'other studies changed, rerun studies/package: {CHANGED}')
M = sw.MOTORS['M8325s']; X = next(d for d in sw.DRIVES if d[:3] == ('x1', 'fan_12v', 20000)); load = lambda n: json.loads((P / n).read_text())


@fresh
class Sweep(unittest.TestCase):
    r = sw.joint('heavy', M, 14., 9, X)

    def test_hand_hold_current(self):
        # (17.28*1.0965+0.4057)/14 = 1.3824 N.m; /0.083 = 16.655 A; saturation adds (16.7/258)^2 = 0.42 %
        self.assertAlmostEqual(self.r['hold_A'], 16.655 * 1.0042, delta=.02)

    def test_hand_motor_heat(self):
        # 70 C allowed: k*(1+.0585)+... -> k = 70/(1+.0585+.273) = 52.57 W.K/W; I = sqrt(k/(1.5*.024*2*1.2725)) = 23.95 A; /16.72 - 1 = 0.432
        self.assertAlmostEqual(self.r['margins']['motor heat, standing'], .432, delta=.005)
        rth = M['rth']; i = 23.95; k = 1.5 * .024 * i * i * 2 * rth; self.assertAlmostEqual(40 + k * 1.0585 / (1 - .0039 * k), 110, delta=.5)      # studies/gearing's own formula

    def test_hand_speed(self):
        # 9*2.9*.95 = 24.795 V; share 1-4*20000*1.5e-6 = .88; /sqrt3 = 12.597 V. wm = 168 rad/s, we = 3360: flux part .083/1.5*168 = 9.296 V,
        # resistance (.024*1.2145+.0017*1.3+.0014)*47.08 = 1.542 V, inductance 3360*9.9e-6*47.08 = 1.566 V: hypot(10.838, 1.566) = 10.950. 12.597/10.950 - 1 = .150
        self.assertAlmostEqual(self.r['margins']['battery voltage for speed'], .150, delta=.004)

    def test_hand_supply(self):
        # 1 ohm burns 1665 W at 40.8 V, more than the 1306 W that comes back, so the clamp switches: 40.8 + 1.5 V = 42.3 V. (54-42.3)/(42.3-37.8) = 2.6
        self.assertAlmostEqual(self.r['margins']['supply spike'], 2.6, delta=.02)

    def test_supply_margin_follows_the_motor(self):
        """Failure seen in review: one voltage per battery was used for every motor and ratio, so a motor with 6 milliohm windings kept the same margin. By hand, 1.5 ohm clamp: the chosen
        leg returns 4.52 x 168 - 1.5 x .0271 x 3249 = 615 W, or 677 W with .0091 ohm, and the voltage goes with the root of the branch's watts."""
        a = sw.joint('heavy', M, 14., 9, X, sw.BAD, ohm=1.5); b = sw.joint('heavy', {**M, 'r': .006}, 14., 9, X, sw.BAD, ohm=1.5); self.assertLess(b['margins']['supply spike'], a['margins']['supply spike'] - .1)
        up = lambda m: 54 - sw.joint('heavy', m, 14., 9, X, sw.BAD, ohm=1.5)['clamp_room_V']; self.assertAlmostEqual(up(M), math.sqrt(1.5 * 1352), delta=.4); self.assertGreater(up({**M, 'r': .006}), up(M) + .5)

    def test_friction_at_rest_by_hand(self):
        """Failure seen in review: the bad day made the motor pay for doubled friction for ever and did not say so. Load alone: 17.28/14/(.9 x .083) = 16.52 A, not 20.6."""
        q = lambda s: sw.joint('heavy', M, 14., 9, X, {**sw.BAD, 'rest': s}); self.assertAlmostEqual(q(0.)['hold_A'], 16.52 * 1.004, delta=.03); self.assertAlmostEqual(q(1.)['hold_A'], (17.28 * 1.193 + .8114) / 14 / .0747 * 1.0063, delta=.05)
        self.assertAlmostEqual(q(0.)['margins']['motor heat, standing'], .266, delta=.003); self.assertGreater(q(-1.)['margins']['motor heat, standing'], .6)
        d = load('sweep.json')['friction at rest']; self.assertEqual(d['motor pays for all of it (used in the tables) | bad day']['cells'], [9]); self.assertEqual(d['none: the motor carries the load alone | bad day']['cells'], [8, 9])

    def test_power_limit(self):
        # x1 table 2000 W to 36 V, 1000 W from 44 V, at 30 kHz: 37.8 V -> 1775 W; at 15 kHz half
        self.assertAlmostEqual(sw.power('x1', 37.8, 15000), 887.5, delta=.1); self.assertAlmostEqual(sw.power('r4', 40., 30000), 400., delta=.1)

    def test_agrees_with_gearing(self):
        """Same motor, ratio and battery: this sweep and studies/gearing's own function must agree on the motor side."""
        for n in (8., 10., 12., 14.):
            a = sw.joint('heavy', M, n, 9, X); b = sw.gf.joint('leg', M, sw.FRAME, n, 9, sw.gf.IDEAL)
            self.assertAlmostEqual(a['hold_A'], b['hold_A'], delta=.02); self.assertEqual(a['margins']['motor heat, standing'] >= 0, b['winding_C'] <= 110)

    def test_tracked_result(self):
        d = load('sweep.json')['classes']['heavy']; self.assertEqual({k for k, v in d['bad day']['by_cells'].items() if v['passes']}, {'9'}); self.assertEqual(d['bad day']['passed'], 5)
        self.assertEqual({x['ratio'] for x in csv.DictReader((P / 'passes.csv').read_text().splitlines()) if x['joint'] == 'heavy' and x['case'] == 'bad day'}, {'14.0', '14.5', '15.0'})
        self.assertLess(d['bad day']['by_cells']['9']['best']['ratio'], sw.RATIOS[-1])       # failure seen in review: the best ratio was the last one tried
        n = sum(sw.joint('heavy', M, r, c, X, sw.BAD)['ok'] for r in sw.RATIOS for c in sw.CELLS); self.assertEqual(n, 3)

    def test_planted_faults_are_caught(self):
        bad = lambda **k: sw.joint('heavy', {**M, **k}, 14., 9, X)
        self.assertEqual(bad(r=.06)['limit'], 'motor heat, standing'); self.assertEqual(bad(kt=.12)['limit'], 'battery voltage for speed'); self.assertFalse(bad(kt=.12)['ok'])
        self.assertFalse(sw.joint('heavy', M, 14., 12, X)['ok'])                                   # 12 cells: the clamp peak passes the drive's 54 V
        r4 = next(d for d in sw.DRIVES if d[0] == 'r4'); q = sw.joint('arm', sw.MOTORS['be8108'], 14., 9, r4); self.assertTrue(q['ok']); self.assertLess(q['diode_room_V'], 0)
        self.assertFalse(sw.joint('arm', sw.MOTORS['be8108'], 14., 9, r4, ohm=1.5)['ok'])          # with the first version's clamp a braking leg pushes the r4.11 past 44 V

    def test_counts_with_the_clamp_dead(self):
        rows = list(csv.DictReader((P / 'passes.csv').read_text().splitlines()))
        for cls, k in load('sweep.json')['classes'].items():
            for case, q in k.items(): z = [x for x in rows if x['joint'] == cls and x['case'] == case]; self.assertEqual((len(z), sum(x['backup_holds'] == 'True' for x in z)), (q['passed'], q['passed_with_the_clamp_dead_too']))


@fresh
class Supply(unittest.TestCase):
    def test_the_model_uses_the_chosen_motors(self):
        """Failure seen in review: the supply runs kept the old 0.039 ohm, 8:1 motor, which returns 250 W where the M8325s returns 647 W.
        By hand at 60 A: .083*60/(1+(60/258)^2) = 4.725 N.m; x 168 rad/s = 794 W; minus 1.5 x .0271 x 3600 = 146 W."""
        self.assertAlmostEqual(supply.bus.power(supply.brake('heavy'), 60.), 647, delta=2); d = load('supply.json'); self.assertAlmostEqual(d['returned_W_per_branch'], 2 * 647 + 2 * 29, delta=3); self.assertAlmostEqual(supply.bus.power(supply.bus.HEAVY, 60.), 250, delta=1)
        self.assertEqual((supply.CHOSEN['heavy'][0], supply.CHOSEN['heavy'][1], supply.CHOSEN['heavy'][3]), (spec.JOINT['heavy']['motor'], spec.JOINT['heavy']['ratio'], spec.JOINT['heavy']['i_max'])); self.assertEqual(supply.OHM, spec.CLAMP_OHM)

    def test_hand_clamp(self):
        # 1352 W into 1.5 ohm settle at 45.0 V; the joints slow down meanwhile, so the run peaks a little lower. 1 ohm burns 1665 W at 40.8 V: it switches
        d = load('supply.json'); c = d['cases']; full = c['every drive at its limit']; self.assertAlmostEqual(math.sqrt(1352 * 1.5), 45.03, delta=.01); self.assertAlmostEqual(full['1.5 ohm'], 45.03, delta=.8); self.assertLess(full['1 ohm'], 42.6)
        for name in c:
            if 'returned_W_per_branch' not in c[name]: continue
            for ohm in ('1.5 ohm', '1 ohm', '0.8 ohm'): self.assertAlmostEqual(c[name][ohm], supply.hand_clamp(37.8, c[name]['returned_W_per_branch'], float(ohm.split()[0])), delta=1.3, msg=(name, ohm))
        self.assertLess(c['same, arms at 12 rad/s']['1 ohm'], 43); self.assertGreater(c['legs and arms at 1.5 times job speed']['1 ohm'], 46)      # the known limit of the chosen clamp

    def test_makers_code_agrees(self):
        """One x1 running the maker's code with its share of the branch clamp. It burns a little in the motor from 43 V, so it may settle slightly lower."""
        u = load('runs.json')['brakehard']; self.assertAlmostEqual(u['heavy | 1.5 ohm | 1 x speed']['vbus_settled'], 45.03, delta=.6); self.assertLess(u['heavy | 1 ohm | 1 x speed']['vbus_max'], 41.2); self.assertEqual(u['heavy | 1.5 ohm | 1.5 x speed']['code'], 34)

    def test_hand_formulas_against_fresh_runs(self):
        """The sweep judges every motor and ratio with the hand formulas. Four that were not used to make them."""
        for name, n, i, v in (('M8325s', 10., 70., 37.8), ('MAD8318', 12., 40., 33.6), ('D6374', 14., 50., 42.), ('RI115-PH', 9., 40., 29.4)):
            h, a = supply.brake('heavy', sw.MOTORS[name], n, i, 12.), supply.brake('arm'); p = supply.returned(h, a)
            self.assertAlmostEqual(supply.peak(v, h, a, tend=.03, **supply.clamp(v))[0], supply.hand_clamp(v, p), delta=1.3, msg=name); self.assertAlmostEqual(supply.peak(v, h, a, tend=.03, **supply.diodes(supply.TVS[v], 85.))[0], supply.hand_diodes(v, p), delta=.7, msg=name)

    def test_hand_diodes(self):
        # Breakdown at 85 C: 49.1*(1+.00101*60) = 52.08 V. 128 diodes at .661 ohm: 4 x 1352 W / 52 V = 104 A * .0052 = .5 V. About 52.6 V, plus wiring
        lo = 49.1 * (1 + .00101 * 60); r = (64.5 - 49.1) / 23.3 / 128; self.assertAlmostEqual(load('supply.json')['rows']['9']['diodes, 85 C'], lo + 4 * 1352 / lo * r, delta=.4)

    def test_rerun_and_weak_clamp(self):
        self.assertAlmostEqual(supply.peak(37.8, **supply.clamp(37.8))[0], load('supply.json')['rows']['9']['clamp'], delta=.02)
        self.assertGreater(supply.peak(37.8, **supply.clamp(37.8, 6.))[0], 54.)      # planted: a clamp six times too weak


class Heat(unittest.TestCase):
    def test_constants_come_from_the_source(self):
        t = heat.params(); self.assertEqual(t.count('if (family =='), 5); src = (heat.FW / 'moteus_hw.cc').read_text(); one = re.search(r'result\.fet_thermal\.rds_on_ohm\s*=\s*([^;]+);', src); self.assertTrue(one is None or one.group(1) in t)

    def test_matches_the_thermal_study(self):
        # studies/thermal, average sensor and the maker's estimator: 60 A becomes 48.5 A at 37.8 V
        self.assertAlmostEqual(60 * heat.stand('x1', 37.8, 15000, 'fan_12v', 30, 60, angles=36)[1], 48.5, delta=1.5)

    def test_hand_board_heat(self):
        # moteus-c1 at 10 A, 33.6 V. Nothing hidden: more current, more heat, less capacity; hotter air, less capacity
        self.assertGreater(heat.table_W('x1', 37.8, 15000, 40), heat.table_W('x1', 37.8, 15000, 20)); self.assertLess(heat.stand('n1', 37.8, 20000, 'fan_5v', 14, 28, air=60)[0], heat.stand('n1', 37.8, 20000, 'fan_5v', 14, 28)[0])

    def test_sensor_limit_by_hand(self):
        # n1 at 14 A on a cold plate: board heat x 9.8 C/W + 40 C passes the 75 C fault level, so nothing is allowed
        w = heat.table_W('n1', 37.8, 20000, 14); self.assertGreater(40 + 9.8 * w, 75); self.assertEqual(heat.stand('n1', 37.8, 20000, 'heatspreader', 14, 28)[0], 0.)


class Settings(unittest.TestCase):
    def test_source_lines(self):
        """Each setting name must appear at its cited line range in the maker's file."""
        src = (heat.FW / 'bldc_servo_structs.h').read_text().splitlines(); seen = 0
        for k, (v, why, where) in spec.settings('heavy').items():
            m = re.match(re.escape(spec.S) + r'([\d, -]+)', where)
            if not m: continue
            lines = [x for a in re.findall(r'(\d+)(?:-(\d+))?', m[1]) for x in range(int(a[0]) - 1, int(a[1] or a[0]))]; name = k.split('.')[1] if 'pid_position' not in k else 'pid_position'
            self.assertTrue(any(name in src[i] or name in src[i - 1] for i in lines) or 'pid_position' in k, (k, where)); seen += 1
        self.assertGreater(seen, 12)

    def test_order_of_voltages(self):
        s = spec.settings('heavy')['servo.max_voltage'][0]; clamp = load('supply.json')['rows']['9']['clamp']
        self.assertGreaterEqual(s, spec.FULL + 5); self.assertLess(clamp, s - 3); self.assertLess(s, 54)            # clamp first, then motor braking (3 V below the trip), then the trip

    def test_hand_stop(self):
        # 100 rad/s2 at the joint, 14:1: 100*14/6.283 = 222.8 motor turns/s2. The delivered 50 turns/s2 is 22.4 rad/s2 at the joint
        self.assertEqual(spec.settings('heavy')['servo.default_accel_limit'][0], 223); self.assertAlmostEqual(50 * math.tau / 14, 22.4, delta=.1)

    @fresh
    def test_current_covers_the_bad_day(self):
        for j in ('heavy', 'arm'):
            r = stretch.check(j, sw.BAD); self.assertLess(max(r['burst_A'], r['move_A']), spec.JOINT[j]['i_max'])

    def test_files_match_the_code(self):
        t = {r['setting']: r for r in csv.DictReader((P / 'settings.csv').read_text().splitlines())}
        for k, v in spec.settings('heavy').items(): self.assertEqual(str(spec.SET[k]['heavy'] if k in spec.SET else v[0]), t[k]['heavy']); self.assertEqual(str(spec.RAN.get(k, v[0])), t[k]['runs_used_heavy'])

    def test_the_file_to_load_does_not_hold_a_withdrawn_value(self):
        """Failure seen: PACKAGE.md withdrew the 200 mV driver trip and settings.csv, the file someone would load, still gave it."""
        t = {r['setting']: r for r in csv.DictReader((P / 'settings.csv').read_text().splitlines())}; doc = {l.split('`')[1]: [c.strip() for c in l.split('|')[2:5]] for l in DOC.read_text().splitlines() if re.match(r'\| `(servo|drv8323_conf)\.', l)}; j = {r['setting']: r for r in load('spec.json')['settings']}
        self.assertEqual(set(t), set(doc)); self.assertEqual({k: str(r['heavy']) for k, r in j.items()}, {k: r['heavy'] for k, r in t.items()}); self.assertEqual([t['servo.max_voltage'][x] for x in ('heavy', 'arm')], ['47.8', '47.8'])
        for k, cells in doc.items():
            for name, cell in zip(('heavy', 'arm', 'finger'), cells):
                v = t[k][name]; self.assertTrue(cell == 'open' if v == 'not set' else 'own supply + 10' in cell if 'own supply' in v else ('Measure first' in cell and v.split()[-1] in cell) if 'measure' in v else v == cell == 'NaN' or re.match(rf'\**{re.escape(f"{float(v):g}")}\b', cell), (k, name, v, cell))


class Document(unittest.TestCase):
    def test_every_setting_is_listed_with_its_value(self):
        t = DOC.read_text()
        for k, v in spec.settings('heavy').items():
            row = next((l for l in t.splitlines() if l.startswith(f'| `{k}`')), None); self.assertIsNotNone(row, k)
            for j in ('heavy', 'arm', 'finger'):
                x = spec.settings(j).get(k)
                if x and x[0] != 'NaN': self.assertIn(f'{x[0]:g}', row, (k, j))

    def test_quoted_numbers(self):
        t = DOC.read_text().replace(',', ''); s = load('stretch.json'); c = s['chosen']; r = s['reach']; u = load('runs.json'); q = load('supply.json')['rows']['9']; w = load('sweep.json')['classes']
        for text in (f"{100 * c['heavy | expected']['least']:.0f}%", f"{100 * c['heavy | bad day']['least']:.0f}%", f"{100 * c['arm | bad day']['least']:.0f}%", f"{q['clamp']:.1f} V", f"{q['diodes, 85 C']:.1f} V", f"{w['heavy']['expected']['passed']} of {w['heavy']['expected']['tried']}", f"{w['heavy']['expected']['passed_with_the_clamp_dead_too']}", f"{w['arm']['expected']['passed_with_the_clamp_dead_too']}", f"{q['clamp 1.5 ohm']:.1f} V",
                     f"{w['arm']['expected']['passed']} of {w['arm']['expected']['tried']}", f"{r['heavy | expected | hold']['value']:.1f}", f"{r['heavy | bad day | hold']['value']:.1f}", f"{r['heavy | expected | w']['value']:.1f}", f"{r['heavy | bad day | w']['value']:.1f}",
                     f"{r['arm | bad day | hold']['value']:.1f}", f"{math.degrees(u['encoder']['heavy | lowering | encoder slipped half a turn']['out_rad']):.0f}°", f"{u['coast']['heavy | 50 turns/s2 | lowering']['beyond_deg']:.0f}°", f"{u['coast']['heavy | 223 turns/s2 | lowering']['beyond_deg']:.0f}°"):
            self.assertIn(text, t)


if __name__ == '__main__': unittest.main()
