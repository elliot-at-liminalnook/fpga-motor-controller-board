"""Checks for studies/regen (bus energy). SPDX-License-Identifier: MIT"""
import csv, json, math, sys, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from studies.regen import bus, spice
S = TOP / 'studies/regen'; J = json.loads((S / 'bus.json').read_text())


class Hand(unittest.TestCase):
    def test_project_number(self):
        self.assertAlmostEqual(bus.power(bus.HEAVY, 60.), 250.2, 3)
        h = bus.rise_time(470e-6, 250.2, 50.4, 54.); self.assertAlmostEqual(h * 1e6, 353.0, 1)
        self.assertAlmostEqual(spice.example() / h, 1, 4)

    def test_no_current_beats_the_ceiling(self):
        for j in (bus.HEAVY, bus.ARM, bus.FINGER):
            best = max(bus.power(j, .01 * k) for k in range(20000)); self.assertAlmostEqual(best / bus.ceiling(j), 1, 4)

    def test_stop_energy_closed_form(self):
        """Constant current from w to 0: returned = J kt w^2/2 less copper over the time, counted only while positive."""
        h, i = bus.HEAVY, 60.; w0 = 1.5 * h['r'] * i / h['kt']; a = h['kt'] * i / h['j']
        self.assertAlmostEqual(bus.stop_energy(h, i)[0] / (h['kt'] * i * (h['w'] - w0)**2 / 2 / a), 1, 3)


class Solver(unittest.TestCase):
    def test_against_ngspice(self):
        for v in (25.2, 50.4):
            for how in ('bare', 'board diodes', 'added diodes', 'clamp'):
                d = bus.robot(v, tend=2e-3, **(bus.tvs(v, 16, temp=85.) if how == 'added diodes' else dict(own_n=0.) if how == 'bare' else {}))
                if how == 'clamp': d.update(bus.odrive_clamp(.7, 0.)); d['c0'] += 800e-6
                self.assertAlmostEqual(bus.run(d)['branch_peak'] / spice.robot(d), 1, delta=.003)

    def test_energy_balance_without_a_fix(self):
        """Every returned joule must be in the capacitors at the peak."""
        d = bus.robot(37.8, own_n=0.); r = bus.run(d); e = r['returned_J']
        c = d['c0'] + d['nb'] * d['cb']; self.assertAlmostEqual(math.sqrt(37.8**2 + 2 * e / c) / r['branch_peak'], 1, delta=.01)

    def test_step_size(self):
        a = bus.robot(50.4, tend=3e-3, **bus.odrive_clamp(.7)); b = dict(a, dt=2.5e-8)
        self.assertAlmostEqual(bus.run(a)['branch_peak'] / bus.run(b)['branch_peak'], 1, delta=.002)

    def test_drives_stop_on_an_empty_bus(self):
        """Found here: slow joints draw power, and without an undervoltage stop the solver took the bus to -10,000 V."""
        self.assertGreater(bus.run(bus.robot(25.2, **bus.odrive_clamp(.7)))['low'], 8.)

    def test_planted_missing_clamp(self):
        self.assertLess(bus.run(bus.robot(37.8, c0=1.5e-3, **bus.odrive_clamp(.7)))['branch_peak'], 54.)
        self.assertGreater(bus.run(bus.robot(37.8, c0=1.5e-3, own_n=0.))['branch_peak'], 150.)

    def test_tracked_file_matches_code(self):
        for row in J['robot']:
            if row['fix'] == 'nothing (no trip)':
                v = bus.SYSTEMS[row['system']]; self.assertAlmostEqual(bus.run(bus.robot(v))['branch_peak'] / row['branch_peak'], 1, 2)


class Claims(unittest.TestCase):
    def peak(self, v, fix, joints=24):
        return next(r['branch_peak'] for r in J['robot'] if r['system'].startswith(v) and r['fix'].startswith(fix) and r['joints'] == joints)

    def test_lower_voltage_does_not_remove_it(self):
        for v in ('24', '36', '48'): self.assertGreater(self.peak(v, 'nothing (no trip)'), 54.); self.assertLess(self.peak(v, 'battery stays'), 54.)

    def test_diodes_by_voltage(self):
        """Hot (85 C): under the c1's 51 V at 24 and 30 V. At 36 V over it, under the x1's 54 V. At 48 V over everything."""
        hot = {v: self.peak(v, f'suppressor diodes {p}, 64 a robot, at 85 C') for v, p in (('24', 'SMCJ26A'), ('30', 'SMCJ36A'), ('36', 'SMCJ40A'), ('48', 'SMCJ51A'))}
        self.assertLess(hot['24'], 35.); self.assertLess(hot['30'], 48.); self.assertTrue(51. < hot['36'] < 54.); self.assertGreater(hot['48'], 60.)

    def test_heat_by_count(self):
        """64 diodes pass the extrapolated pulse rating at 60 C and fail it at 85 C. 128 pass both."""
        q = {(r['part'], r['diodes'], r['start_C']): r for r in J['hot_diodes'] if 'note' not in r}
        for p in ('SMCJ26A', 'SMCJ36A'):
            ok = lambda n, c: q[p, n, c]['hottest_peak_W'] < q[p, n, c]['extrapolated_rating_W'] and q[p, n, c]['hottest_junction_C'] < 150
            self.assertEqual([ok(64, 60.), ok(64, 85.), ok(128, 60.), ok(128, 85.)], [True, False, True, True])

    def test_bundled_resistor_is_too_weak(self):
        for v in ('24', '36', '48'): self.assertGreater(self.peak(v, 'ODrive clamp 2.0'), 54.); self.assertLess(self.peak(v, 'ODrive clamp 0.7 ohm'), 54.)

    def test_vendor_file(self):
        rows = json.loads((S / 'vendor.json').read_text())['rows']; self.assertFalse([r for r in rows if 'error' in r])
        pk = lambda name, lo=0., hi=99.: [r['peak_V'] for r in rows if name in r['setup'] and lo < r['battery_V'] < hi]
        for v, top in ((25.2, 43.), (33.6, 48.), (37.8, 52.)): self.assertLess(max(pk('lower trip', v - 1, v + 1)), top)
        self.assertGreater(max(pk('lower trip', 50)), 62.); self.assertLess(max(pk('backup trip')), 48.)
        self.assertTrue(all(r['reported_fault'] != 34 for r in rows if 'backup trip' in r['setup']))      # the diodes act, the trip does not
        s = [r for r in rows if r['setup'] in ('moteus x1 stock', 'moteus n1 stock')]; self.assertTrue(all(66. < r['peak_V'] < 69.2 for r in s))
        for r in rows:
            if 'voltage ramp' in r['setup']: self.assertLess(r['peak_V'] - r['battery_V'], 2.6)

    def test_costs_add_up(self):
        for r in csv.DictReader((S / 'costs.csv').read_text().splitlines()):
            rate = 1.17 if r['currency'] == 'EUR' else 1.
            self.assertAlmostEqual(float(r['quantity']) * float(r['unit price']) * rate, float(r['parts per robot USD']), delta=.02)


class Review(unittest.TestCase):
    """One small case for each fault an independent reviewer found."""
    def test_trip_below_the_diodes_makes_them_useless(self):
        """The first report added 'two settings' to 'diodes' without running both. At 36 V a 46 V trip acts first: joints let go and the diodes take under 2 % of the energy."""
        a = bus.run(bus.robot(37.8, vtrip=46., **bus.tvs(37.8, 16))); b = bus.run(bus.robot(37.8, **bus.tvs(37.8, 16)))
        self.assertGreater(a['wh_end'], 95.); self.assertLess(a['tvs_J'], .02 * b['tvs_J'])

    def test_backup_trip_stays_out_of_the_way(self):
        for v in bus.BACKUP:
            r = bus.run(bus.robot(v, vtrip=bus.BACKUP[v], **bus.tvs(v, 16, temp=85.))); self.assertEqual(r['t_trip'], -1.); self.assertLess(r['wh_end'], 45.)

    def test_board_diode_holds_at_its_hand_value(self):
        """All 16 boards share the returned power: v = vbr + rd * (P / 16 / v), P just after the start."""
        _, _, hi, vc, ic, _ = bus.TVS_BOARD['x1']; P = 8 * bus.power(bus.HEAVY, 60.) + 8 * bus.power(bus.ARM, 16.); v = hi
        for _ in range(50): v = hi + (vc - hi) / ic * P / 16 / v
        self.assertAlmostEqual(bus.run(bus.robot(50.4))['branch_peak'] / v, 1, delta=.01)

    def test_board_parts_in_maker_files(self):
        h = TOP / 'vendor/moteus/hw'
        for f, part in (('x1/power_input.kicad_sch', 'SMBJ51D'), ('n1/moteus_n1.sch', 'SMBJ51D'), ('c1/power_input.kicad_sch', 'SMBJ48D'), ('r5/power_input.kicad_sch', 'SMBJ33D')): self.assertIn(part, (h / f).read_text(errors='replace'))

    def test_winding_energy_after_a_trip(self):
        """Hand: trip, 100 us more braking, then .75 L i^2 per joint into the branch capacitor. An instant stop gave 46.0 V here."""
        d = bus.robot(37.8, vtrip=46., lh=1e-3, own_n=0.); r = bus.run(d); P = 2 * bus.power(bus.HEAVY, 60.) + 2 * bus.power(bus.ARM, 16.)
        E = .75 * (2 * 16e-6 * 76**2 + 2 * 50e-6 * 16**2); hand = math.sqrt(46**2 + 2 * (P * 1e-4 + E) / d['cb'])       # 1 mH wiring isolates the branch
        self.assertAlmostEqual(r['branch_peak'] / hand, 1, delta=.02)

    def test_diode_temperature(self):
        self.assertAlmostEqual(bus.tvs(37.8, 16, temp=85.)['tvs_vbr'], 49.1 * 1.0606, 3)
        self.assertLess(bus.tvs(25.2, 16, worst=False, temp=-20.)['tvs_vbr'], 28.15)      # a cold SMCJ26A can conduct in ordinary braking with the battery attached

    def test_thermal_fit_and_one_diode(self):
        for t, z in bus.ZTH: self.assertAlmostEqual(bus.zth(t) / z, 1, delta=.12)
        r = bus.hot_diodes(33.6, 64, 25., trials=1, band=(42., 42.)); self.assertAlmostEqual(r['hottest_J'] * 64 / r['absorbed_J'], 1, 3); self.assertAlmostEqual(r['absorbed_J'], 41.2, delta=.8)

    def test_maker_advises_eight_cells(self):
        self.assertIn('8S (33.6V peak)', (TOP / 'vendor/moteus/docs/guides/electrical-setup.md').read_text())


class Vendor(unittest.TestCase):
    """Makers' own code on the shared bench. Skipped if the libraries are not built."""
    def setUp(self):
        if not (TOP / 'build/moteus/libmoteus_x1.so').exists(): self.skipTest('moteus library not built')

    def test_moteus_keeps_pumping_after_its_fault(self):
        from studies.regen import vendor_check as v
        a, b = (v.one((n, 37.8, 60., 'diode')) for n in ('moteus x1 stock, no board diode', 'moteus x1 quiet fault'))
        self.assertEqual((a['reported_fault'], b['reported_fault']), (34, 34)); self.assertAlmostEqual(a['trip_s'], b['trip_s'], 5)
        self.assertAlmostEqual(a['gates_off_s'] - a['trip_s'], 192 / 15000, delta=3e-4)
        self.assertGreater(a['peak_V'], 90.); self.assertLess(b['peak_V'], 58.)
        c = v.one(('moteus x1 stock', 37.8, 60., 'diode')); self.assertTrue(66. < c['peak_V'] < 69.); self.assertGreater(c['board_diode_J'], 1.5)      # as built, with the board's own diode

    def test_lost_messages_as_shipped_and_shorted(self):
        from studies.regen import vendor_check as v
        a, b = (v.one((n, 25.2, 60., 'open')) for n in ('moteus x1 timeout as shipped', 'moteus x1 timeout shorts windings'))
        self.assertGreater(a['peak_V'], 66.); self.assertLess(b['peak_V'], 25.4); self.assertLess(b['speed_left_rad_s'], 5.)

    def test_after_trip_rise_by_hand(self):
        """n1 at 25.2 V with its real share of capacitance: one control period of braking plus the winding energy, on top of the trip."""
        from studies.regen import vendor_check as v
        # The current at the trip is not the commanded 60 A: the loop overshoots. Using 60 A failed once the trip was lowered into the overshoot.
        r = v.one(('moteus n1 quiet + lower trip', 25.2, 60., 'open', v.SHARE[25.2])); self.assertNotIn('error', r); i = abs(r['q_current_at_trip_A']); self.assertGreater(i, 65.)
        hand = math.sqrt(r['bus_at_trip_V']**2 + 2 * (.75 * 16e-6 * i**2 + bus.power(bus.HEAVY, i) / 20000) / v.SHARE[25.2])
        self.assertAlmostEqual(r['peak_V'] / hand, 1, delta=.02)

    def test_shared_bench_false_alarm(self):
        """This case stopped with 'diode commutation did not settle': tiny steps were counted even with full steps between them."""
        from studies.regen import vendor_check as v
        r = v.one(('moteus x1 quiet + lower trip', 25.2, 60., 'open', v.SHARE[25.2])); self.assertNotIn('error', r); self.assertLess(r['peak_V'], 43.)

    def test_robot_model_against_vendor_code(self):
        """Settings only, same capacitance, one heavy joint: our trip model stays within 5 % of the maker's code."""
        from studies.regen import vendor_check as v
        for u in (25.2, 33.6, 37.8):
            m = bus.run(bus.robot(u, nb=1, active=1, nh=1., na=0., c0=1e-6, cb=v.SHARE[u], lh=1e-6, vtrip=bus.TRIP[u]))['branch_peak']
            r = v.one(('moteus x1 quiet + lower trip', u, 60., 'open', v.SHARE[u]))['peak_V']; self.assertLess(abs(m / r - 1), .05, (u, m, r))

    def test_makers_own_regeneration_features(self):
        from studies.regen import vendor_check as v
        if not all((TOP / 'build' / p).exists() for p in ('odrive/libodrive56.so', 'vesc/libvesc.so')): self.skipTest('ODrive or VESC library not built')
        a, b, c = (v.one((n, 50.4, 60., 'open', v.SHARE[50.4])) for n in ('ODrive 0.5.6, 2 ohm brake resistor', 'ODrive 0.5.6, 2 ohm brake resistor + voltage ramp', 'VESC regen cut-off on'))
        self.assertGreater(a['peak_V'], 60.); self.assertLess(b['peak_V'], 53.); self.assertGreater(b['brake_resistor_J'], 3.); self.assertGreater(c['peak_V'], 60.)

    def test_source_still_says_so(self):
        t = (TOP / 'vendor/moteus/fw/bldc_servo_structs.h').read_text()
        for s in ('cooldown_cycles = 256', 'cooldown_brake = 64'): self.assertIn(s, t)
        self.assertIn('cooldown_count > self().config_.cooldown_brake', (TOP / 'vendor/moteus/fw/bldc_servo_control.h').read_text())


if __name__ == '__main__': unittest.main()
