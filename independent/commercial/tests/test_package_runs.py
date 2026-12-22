"""The chosen settings run in the bench: a few short runs with hand answers, and planted wrong settings that must fail."""
import json, math, sys, unittest
from pathlib import Path
TOP = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(TOP))
from tests.test_package import CHANGED, P
READY = (TOP / 'build/moteus/libmoteus_x1.so').exists() and (TOP / 'build/moteus/libmoteus_n1.so').exists()
D = json.loads((P / 'runs.json').read_text())


@unittest.skipIf(CHANGED or not READY, f'moteus builds missing or inputs changed: {CHANGED}')
class Live(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """runs.py replaces two shared example joints; put them back so other suites in the same process are not touched."""
        import copy
        from studies.faults import joints as jt
        cls.jt = jt; cls.keep = copy.deepcopy(jt.JOINTS), dict(jt.LIMITS), jt.settings, jt.gains
        from studies.package import runs
        if 'spec' not in jt.JOINTS['heavy']: runs.install()
        cls.R = runs

    @classmethod
    def tearDownClass(cls): jt = cls.jt; jt.JOINTS.clear(); jt.JOINTS.update(cls.keep[0]); jt.LIMITS.clear(); jt.LIMITS.update(cls.keep[1]); jt.settings, jt.gains = cls.keep[2:]

    def test_burst_torque(self):
        g = self.R.burst('heavy')
        for k, r in g.items():
            self.assertEqual(r['code'], 0, k); self.assertAlmostEqual(r['got_a'], r['asked_a'], delta=.02 * r['asked_a'], msg=k)
        # .083*33.52/(1+(33.52/258)^2) = 2.736 N.m; *14 = 38.30; (38.30-.4057)/1.0965 = 34.56 N.m
        self.assertAlmostEqual(g['heavy | expected | standing']['torque_nm'], 2.736, delta=.02); self.assertAlmostEqual(g['heavy | expected | standing']['joint_nm'], 34.56, delta=.2)

    def test_braking_at_the_limit_with_the_old_and_new_clamp(self):
        """Maker's code. 647 W a leg into the branch's 1.5 ohm: sqrt(1352 x 1.5) = 45.0 V. With 1 ohm the clamp holds its threshold."""
        g = self.R.brakehard('heavy'); self.assertAlmostEqual(g['heavy | 1.5 ohm | 1 x speed']['vbus_settled'], 45.03, delta=.6); self.assertLess(g['heavy | 1 ohm | 1 x speed']['vbus_max'], 41.2)

    def test_clamp_holds_and_its_absence_drops_the_leg(self):
        g = self.R.regen('heavy'); self.assertAlmostEqual(g['heavy | clamp | settings as chosen']['vbus_max'], 40.8, delta=.3); self.assertEqual(g['heavy | clamp | settings as chosen']['code'], 0)
        self.assertEqual(g['heavy | nothing | settings as chosen']['code'], 34)                    # planted: no clamp. The drive trips on voltage and lets go

    def test_too_tight_a_speed_limit_stops_a_healthy_leg(self):
        J = self.jt.JOINTS['heavy']; run = lambda v: self.jt.run_many([self.jt.case('heavy', self.R.WHO, moving=True, more={'options': {'servo.fault_velocity_error': v}})])[0]
        self.assertEqual(run(14.)['tele_fault'], 0); self.assertEqual(run(6.)['tele_fault'], 50)     # 6 is what the true motor speed suggested; the drive's own estimate jumps


class Tracked(unittest.TestCase):
    def test_lost_commands_by_hand(self):
        # v = 6.25 rad/s: 50 ms at speed, then v^2/2a. a = 22.4 gives .31+.87 rad = 68 deg; a = 100 gives .31+.195 = 29 deg. Gear play and gravity add the rest
        for k, v in D['coast'].items(): self.assertAlmostEqual(v['on_deg'], v['hand_deg'], delta=10, msg=k)

    def test_nothing_failed_silently(self):
        for part, rows in D.items():
            if part == 'label': continue
            for k, v in rows.items(): self.assertIsNone(v.get('error'), (part, k))
        for j in ('heavy', 'arm'): n = D['normal'][f'{j} | varied units with supervisor']; self.assertEqual((n['runs'], n['errors'], n['own_faults'], n['false_stops']), (16, 0, 0, 0))
        for k, v in D['encoder'].items(): self.assertLess(v['still_moving'], .2, k)

    def test_cautious_start_is_brief(self):
        r = D['hotstart']['heavy | asked 60 A']; self.assertLess(r['0.1 s'], 50); self.assertAlmostEqual(r['1 s'], 60, delta=.5); self.assertAlmostEqual(1 - r['0.1 s'] / 60, .24, delta=.01)

    def test_freeze_near_the_top_of_a_lift_is_missed(self):
        """Known gap, left out of the first report: an encoder that freezes three-quarters of the way up is not noticed, on either joint. At a quarter, half and 85 % it is."""
        for j in ('heavy', 'arm'):
            for f in (25, 50, 75, 85): self.assertEqual(D['rise'][f'{j} | frozen at {f}% of the lift']['tripped'], int(f != 75), (j, f))
        self.assertAlmostEqual(math.degrees(D['rise']['heavy | frozen at 75% of the lift']['forward_rad']), 4.3, delta=.2)

    def test_field_weakening_trades_torque_for_speed(self):
        """Maker's code, 8 cells, 14:1. Off: the full current at job speed, about half of it 10 % faster. On, with the maker's 15 % voltage reserve: less at job speed, more above it."""
        g = lambda sp, w: D['weaken'][f'heavy | 8 cells | 14:1 | expected | {sp} x speed | {w}']['share']
        self.assertGreater(g('1', 'as delivered'), .97); self.assertLess(g('1', 'field weakening'), .9); self.assertGreater(g('1.1', 'field weakening'), g('1.1', 'as delivered') + .2)

    def test_known_gap_is_kept(self):
        """An encoder that freezes while the joint stands still is not noticed by anything. Kept as a known answer."""
        for j in ('heavy', 'arm'): self.assertEqual(D['encoder'][f'{j} | holding | encoder frozen']['tripped'], 0)


if __name__ == '__main__': unittest.main()
