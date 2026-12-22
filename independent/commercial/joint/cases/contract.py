"""What cases/ must keep true. Run by tests/test_joint_core.py. SPDX-License-Identifier: MIT"""
import types, unittest
import numpy as np
from . import CASES, FAULTS, JOBS, KINDS, score, tally


def fake(q, plan, t0=1., stop=1.002):
    t = np.arange(0, 2, 1e-3); z = np.zeros_like(t); return types.SimpleNamespace(trace={'t': t, 'j0.q': q(t), 'j0.plan': plan(t), 'j0.rotor_rad': 15 * q(t), 'j0.peak_a': z, 'j0.gates': 1. * (t < 1.004), 'j0.brake': 4. * (t > 1.03)}, machines=[dict(load=dict(hand_m=.4), brake=dict(nm=4.), seed=1)], t_fault=t0, stopped_t=stop, log=[(stop, 0, 'x')], peak_v=38.)


class Cases(unittest.TestCase):
    def test_no_case_names_a_drive(self):
        for x in [*CASES.values(), *FAULTS.values(), *JOBS.values()]: self.assertNotRegex(repr(x).lower(), 'moteus|reve|chip|host drive')

    def test_every_fault_kind_is_explained(self):
        for c in CASES.values():
            for f, _ in c.faults: self.assertIn(f.kind, KINDS[f.part], c.name)

    def test_jobs_are_smooth_and_long_enough(self):
        for j in JOBS.values():
            for i in range(len(j.q0)): q = np.array([j.plan(i, t)[0] for t in np.arange(0, j.end, 1e-3)]); self.assertLess(np.abs(np.diff(q, 2)).max(), 1e-4)

    def test_distances_by_hand(self):
        """Plan: hold at 0.2 rad, then on to 0. The joint falls to -0.05 instead: 0.05 rad past the plan is 20 mm at 0.4 m, 0.25 rad moved is 100 mm. The healthy stop moved 0.1 rad, 40 mm."""
        plan = lambda t: np.clip(.2 - (t - 1) * .5, 0, .2); a = fake(lambda t: np.clip(.2 - (t - 1) * 5, -.05, .2), plan); h = fake(lambda t: np.clip(.2 - (t - 1) * 5, .1, .2), plan); z = score(a, h)
        self.assertAlmostEqual(z['past_plan_mm'], 20, delta=1e-6); self.assertAlmostEqual(z['moved_mm'], 100, delta=1e-6); self.assertAlmostEqual(z['beyond_healthy_mm'], 60, delta=1e-6); self.assertTrue(z['held']); self.assertAlmostEqual(z['noticed_ms'], 2, delta=1e-6); self.assertAlmostEqual(z['push_ended_ms'], 4, delta=1.1)

    def test_machines_are_counted_once(self): a = fake(lambda t: 0 * t, lambda t: 0 * t); a.stopped_t = None; self.assertEqual({k: v for k, v in tally([a, a]).items() if k != 'simulated_hours'}, dict(runs=2, stopped=0, machines=1)); self.assertAlmostEqual(tally([a, a])['simulated_hours'], 2 * 1.999 / 3600)

    def test_a_healthy_run_has_no_distance(self):
        with self.assertRaises(ValueError): score(fake(lambda t: 0 * t, lambda t: 0 * t, t0=float('nan')))
