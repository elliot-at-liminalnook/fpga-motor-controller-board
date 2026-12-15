import unittest

import numpy as np
from revc.held import Mismatch
from ..wrist_source import load_array, ROTATION
from ..wrist import (affine, average, calibration, contact, held,
                     linear, mapper, mass_and_balance, point_map, R_FA, TIP, ZONES,
                     Residual, detections)


class WristTests(unittest.TestCase):
    def setUp(self):
        # Six independent poses and four rotations about each gravity vector.
        self.rng = np.random.default_rng(1314)
        eye = np.eye(3)
        g = np.vstack([eye, -eye] * 4)*9.8
        self.r = np.array([-.024, .015, .11])
        self.cal = np.column_stack([.8*g+[12., -10., 2.], np.cross(self.r, .8*g)+.2,
                                    -g@R_FA.T/9.8+.02, g, np.zeros((24, 6)), -g/9.8])

    def test_identification(self):
        mass, com = mass_and_balance(self.cal)
        self.assertAlmostEqual(mass, .8)
        np.testing.assert_allclose(com, self.r)
        data = calibration(self.cal)
        self.assertLess(data["held_pose_rms_N"], 1.e-12)
        self.assertLess(data["row_rms_m_s2"], 1.e-12)
        self.assertGreater(data["column_rms_m_s2"], 10.)
        with self.assertRaises(Mismatch):
            affine(np.ones((6, 3)), np.ones((6, 2)))
        # Change the coordinate convention. The static measurements must disagree.
        self.cal[:, 6:9] = -self.cal[:, 9:12]@R_FA/9.8
        with self.assertRaises(Mismatch):
            calibration(self.cal)

    def test_past(self):
        raw = np.array([[0., 1.], [4., 3.], [9., 98.]])
        self.assertEqual(held(np.array([5]), raw)[0, 0], 3.)
        v, ready = linear(np.array([5]), raw)
        self.assertEqual(v[0, 0], 22.)
        self.assertEqual(ready[0], 9)
        with self.assertRaises(Mismatch):
            linear(np.array([10]), raw)
        with self.assertRaises(Mismatch):
            held(np.array([-10]), raw)
        np.testing.assert_allclose(average(raw[:, 1:], 2), [[2.], [50.5]])

    def test_bad_csv(self):
        for b in [b"t,x\n3,4\n2,3\n", b"t,x\n2,1\n2,nan\n",
                  b"t,y\n1,5\n2,4\n", b"t,x\n1,3\n2.5,4\n"]:
            with self.assertRaises(Mismatch):
                load_array(b, "t,x")
        h = "t,"+ROTATION
        with self.assertRaises(Mismatch):
            load_array((h+"\n1,1,0,0,0,1,0,0,0,-1\n").encode(), h)

    def test_blind_spot(self):
        # Training is almost entirely inertial motion with centre at z=44 mm.
        r = np.array([0., 0., .044])
        noise = self.rng.normal(size=(500, 3))
        samples = np.column_stack([noise, np.cross(r, noise)]) + 1.e-5*self.rng.normal(size=(500, 6))
        point = point_map(samples, TIP)
        new_force = np.array([2., -3., 10.])
        observed = np.r_[new_force, np.cross(TIP, new_force)]
        np.testing.assert_allclose(point@observed, new_force)
        self.assertLess(abs((point@contact(r))[0, 0]), .10)
        _, mix, _ = list(mapper(samples))[2]
        for p in ZONES+(r,):
            self.assertLessEqual(np.linalg.norm(mix@contact(p)-np.eye(3), 2), .2000000001)
        t = np.arange(181000., 6150000., 1433.)
        a = Residual(t, t, np.zeros((len(t), 6)))
        self.assertEqual(detections(a, 7, point, TIP, 1.)["hits"], 114)
        self.assertEqual(detections(a, 7, point, r, 1.)["misses"], 114)
        self.assertEqual(detections(a, 7, mix, r, 1.)["hits"], 114)
        with self.assertRaises(Mismatch):
            point_map(np.zeros((500, 6)), TIP)

    def test_burst_and_wait(self):
        from ..wrist_pair import threshold, median, build_input, experiment, AXES
        a = np.eye(3)[0]
        self.assertEqual(2, sum(threshold(np.tile(a, (5, 1)))))
        self.assertEqual(0, sum(threshold(np.vstack([a, -a, a, a, a]))))
        self.assertEqual(0, sum(threshold(np.vstack([a, a, a, np.eye(3)[1]]))))
        self.assertEqual(0, sum(threshold(np.tile(a*.5, (6, 1)))))
        np.testing.assert_equal(median(np.array([[2.], [7.], [4.]]), 3), [[4.]])
        pulse = build_input(np.arange(0, 10001, 2500), 0, 10000, 1., a)
        np.testing.assert_allclose(pulse[:, 0], [0., .5, 1., .5, 0.])
        t = np.arange(181000., 6150000., 1433.)
        z = np.zeros((len(t), 3))
        # The slow path alone can see axial force. With added transport
        # time every response misses the deadline, even with no noise.
        ideal = experiment((t, t, t, z, z), np.eye(6)[:3], TIP, AXES['Z'], 1., 85000)
        delayed = experiment((t, t, t+30000, z, z), np.eye(6)[:3], TIP, AXES['Z'], 1., 85000)
        self.assertEqual((ideal['fast_hits'], ideal['slow_hits']), (0, 114))
        self.assertEqual((delayed['slow_hits'], delayed['missed']), (0, 114))
