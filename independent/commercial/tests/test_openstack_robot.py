"""Robot engine: hand-checked answers, other formulations, and mistakes planted on purpose. SPDX-License-Identifier: MIT"""
import json, math, tempfile, unittest
from pathlib import Path
import numpy as np
from independent.commercial.openstack import robot
from independent.commercial.openstack.robot import HERE, Robot, bullet, gates, make, urdf
G = 9.81


class Accelerations(unittest.TestCase):
    def test_g5(self):
        e = gates.g5(5)
        self.assertLess(e['two_link_closed_form'], 1e-9); self.assertLess(e['arm3_capstone'], 1e-8)
        for n in make.ROBOTS: self.assertLess(e[n + '_loose_bodies'], 1e-8, n); self.assertLess(e[n + '_inverse_undoes_forward'], 1e-8, n)
        for k, v in e.items():
            if k.endswith('_bullet'): self.assertLess(v, 1e-4, k)

    def test_drag_counts_in_inverse(self):
        """Found by the comparison above: inverse() first left out bearing drag and robot48's fingers disagreed by 17 %."""
        r = Robot(make.path('robot48'), True); v = np.zeros(48); k = r.names.index('left_f0_base'); v[k] = 1.
        self.assertAlmostEqual(r.inverse(r.q, v, v * 0)[k] + r.inverse(r.q, -v, v * 0)[k] * -1, 2 * .002, 6)

    def test_slider_and_fixed(self):
        """A 2 kg slider on a free 6 kg base in free fall: force F splits by reduced mass 1.5 kg. A 1 kg fixed link joins the base."""
        d = make.Doc('slide'); d.link('a', make.slab(5, (.2, .2, .2))); d.link('extra', make.slab(1, (.1, .1, .1))); d.link('b', make.slab(2, (.1, .1, .1))); d.joint('f', 'a', 'extra', (0, 0, 0), make.X); d.joint('s', 'extra', 'b', (0, 0, 0), make.X, -5, 5)
        t = d.text().replace('name="f" type="revolute"', 'name="f" type="fixed"').replace('name="s" type="revolute"', 'name="s" type="prismatic"'); p = gates.WORK / 'slide.urdf'; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(t); r = Robot(p, True)
        a, b = r.accel([3.]); self.assertEqual(r.names, ['s']); self.assertAlmostEqual(a[0], 3 / 1.5, 9); np.testing.assert_allclose(b, [-.5, 0, -G, 0, 0, 0], atol=1e-9)
        g = np.random.default_rng(1); r.reset([.7], [2.], np.r_[0, 0, 0, .5, .5, .5, .5], g.normal(size=6)); x = gates.loose(r, [3.]); np.testing.assert_allclose(np.r_[r.accel([3.])], np.r_[x], rtol=1e-9)


class Motion(unittest.TestCase):
    def test_pendulums(self):
        self.assertLess(abs(gates.pendulum()['error']), 1e-6); a, b = gates.double_pendulum(h=1e-4, T=1.), gates.double_pendulum(h=5e-5, T=1.)
        self.assertLess(b['angle_error_rad'], 1e-6); self.assertLess(b['angle_error_rad'], a['angle_error_rad'] / 3)

    def test_energy_and_momentum(self):
        a = gates.floating_books(T=.25); self.assertLess(a['relative'], 1e-4); self.assertLess(a['momentum_error'], .01); self.assertLess(a['turning_error'], .005)
        b = gates.floating_books(T=.25, h=2.5e-5); self.assertLess(b['momentum_error'], a['momentum_error'] / 3)

    def test_speed_first_update_misses_the_energy_gate(self):
        """Kept negative result: the update order written in SPEC 4.2 fails SPEC's own 1e-4 energy gate. Second order passes."""
        self.assertGreater(gates.land(order=1, T=.3)['relative'], 1e-3); g = gates.land(T=.3); self.assertLess(g['relative'], 1e-4); self.assertLess(abs(g['speed'] / g['exact'] - 1), .01)

    def test_seam_adds_no_damping(self):
        a, b = gates.gear_ring(1), gates.gear_ring(2); self.assertAlmostEqual(a['damping_ratio'] / a['hand'], 1, 1); self.assertLess(abs(b['damping_ratio']), 1e-5)

    def test_limb(self):
        a = gates.limb(T=.5); self.assertLess(a['open_loop_error_rad'], 1e-5); self.assertLess(abs(a['energy_error_j']) / a['exchanged_j'], 1e-6)


class Contact(unittest.TestCase):
    def test_bounce(self): self.assertLess(abs(gates.bounce()['error']), 1e-3); self.assertLess(abs(gates.bounce(b=.3)['error']), 1e-3)

    def test_slope(self):
        a, b = gates.slope(20, T=2.), gates.slope(35, T=1.); self.assertLess(abs(a['creep_m_s']), 1e-6); self.assertLess(a['moved_m'], 1e-3); self.assertLess(abs(b['acc'] / b['exact'] - 1), .01)

    def test_step_limit(self): self.assertLess(gates.step_limit(.9), 2); self.assertGreater(gates.step_limit(1.1), 100)

    def test_box_floor_matches_flat_floor(self):
        """The same ball drops on the floor and on a 0.3 m box. Rest height differs by exactly 0.3 m."""
        p = gates.block('ball', (.1, .1, .1), 1., balls=[((0, 0, 0), .05)]); z = []
        for c, up in (({'floor': True}, 0), ({'boxes': [((0, 0, .15), (1, 1, .3))]}, .3)):
            r = Robot(p, True, c); r.reset([], base=[.1, .1, up + .06, 0, 0, 0, 1])
            for _ in range(4000): r.step(5e-5, np.zeros(0))
            z.append(r.base()[2] - up)
        self.assertAlmostEqual(*z, 9); self.assertLess(z[0], .05)

    def test_stand_and_foot_sink(self):
        a = gates.stand(T=.9); self.assertLess(abs(a['floor_n'] / a['weight_n'] - 1), .01); self.assertLess(a['tilt_deg'], 5); s = gates.foot_sink(2e3); self.assertLess(abs(s['mean_sink_m'] / s['hand_m'] - 1), .02)

    @unittest.skipUnless(bullet.available(), 'run openstack/robot/fetch.sh for Bullet')
    def test_bullet_agrees_only_for_a_stiff_floor(self):
        """Kept negative result: Bullet ignores the stiffness we ask for on a jointed robot, so its feet are rigid."""
        s = gates.foot_sink(2e3, 'bullet'); self.assertLess(s['mean_sink_m'], .01 * s['hand_m'])
        b = gates.stand(engine='bullet', T=.9)['tilt_deg']; self.assertLess(abs(gates.stand(contact=dict(k=3e5, kt=3e5, ct=100.), T=.9)['tilt_deg'] / b - 1), .1); self.assertGreater(gates.stand(T=.9)['tilt_deg'] / b, 1.3)


class Files(unittest.TestCase):
    def test_refusals(self):
        t = make.path('mj5208_arm').read_text()
        for a, b in (('damping=', 'dampling='), ('type="revolute"', 'type="ball"'), ('<sphere radius="0.02"/>', '<cylinder radius="1" length="1"/>'), ('lower="-2" ', ''), ('<axis xyz="0 -1 0"/>', '<axis xyz="0 0 0"/>'), ('<mass value="0.35"/>', '<mass value="-1"/>'), ('<child link="arm"/>', '<child link="arn"/>'), ('</robot>', '<transmission/></robot>'), ('ixx="', 'ixx="9')):
            self.assertIn(a, t); f = Path(tempfile.mkdtemp(dir=gates.WORK)) / 'x.urdf'; f.write_text(t.replace(a, b)); self.assertRaises(urdf.Refused, urdf.read, f); f.unlink(); f.parent.rmdir()
        self.assertRaises(ValueError, Robot, make.path('arm3'), False, {'stiffness': 1})

    def test_robots_match_their_maker(self):
        for n, f in make.ROBOTS.items(): self.assertEqual(make.path(n).read_text(), f().text(), n)
        self.assertEqual([len(urdf.read(make.path(n)).names) for n in make.ROBOTS], [1, 3, 12, 24, 48])

    def test_capstone_numbers(self):
        from independent.commercial.studies.capstone.sim import ARM
        L = urdf.read(make.path('arm3')).links[1:]; self.assertEqual([l.m for l in L], ARM['m']); self.assertEqual([l.c[0] for l in L], ARM['c']); self.assertEqual([round(l.I[1, 1], 9) for l in L], ARM['i']); self.assertEqual([l.p[0] for l in L[1:]], ARM['l'][:2])

    def test_same_class_both_engines(self):
        need = 'names q qd reset step push inverse base contacts energy accel where sums ignored'.split(); r = Robot(make.path('arm3')); self.assertFalse([n for n in need if not hasattr(r, n)])
        with self.assertRaises(ValueError): r.q[0] = 1
        if bullet.available(): b = robot.open(make.path('arm3'), engine='bullet'); self.assertFalse([n for n in need if not hasattr(b, n)])

    def test_push_by_one_number(self):
        """SPEC 4.8 gives a push as one number along world x. A bare number once made C read past the end of it."""
        for e in ('own', 'bullet')[:1 + bullet.available()]:
            r = robot.open(gates.block('ball', (.1, .1, .1), 2., balls=[((0, 0, 0), .05)]), True, None, e); r.push('box', 4.); r.step(1e-3, []); self.assertAlmostEqual(r.base()[7], 2e-3, 9); self.assertRaises(ValueError, r.push, 'box', [1, 2])

    def test_report_numbers(self):
        r = json.loads((HERE / 'results.json').read_text()); self.assertLess(r['G6_fall_order2']['relative'], 1e-4); self.assertLess(r['G6_land_robot48']['relative'], 1e-4); self.assertLess(r['cpu_s_per_simulated_s']['robot48_own'], 5)


if __name__ == '__main__': unittest.main()
