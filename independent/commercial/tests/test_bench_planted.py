"""Plant bugs on purpose and prove the checks notice. SPDX-License-Identifier: MIT
Each mutant is one line of a COPY of the plant or runner, compiled under build/."""
import math
import subprocess as sp
import unittest
import numpy as np
from bench import bm
from tests.test_bench_independent import compare

MUTANTS = {  # name: (file, original text, planted text)
    'back-EMF sign': ('plant.hpp', 'rq = vq - R * s[1] - we * (ld + eq)', 'rq = vq - R * s[1] + we * (ld + eq)'),
    'cross-coupling sign': ('plant.hpp', 'rd = vd - R * s[0] + we * (lq - ed)', 'rd = vd - R * s[0] - we * (lq - ed)'),
    'dead-time diode sign': ('plant.hpp', 'i > 1e-9 ? DLO : i < -1e-9 ? DHI', 'i > 1e-9 ? DHI : i < -1e-9 ? DLO'),
    'edge 100 ns late, one leg': ('runner.cpp', 'ta + (1 - duty[l]) * half', 'ta + (1 - duty[l]) * half + (l == 1) * 1e-7'),
    'no zero-current clamp': ('plant.hpp', 'if (who >= 0) { ++crossings; h = best;', 'if (who >= 9) { ++crossings; h = best;'),
}


def mutant(name):
    file, old, new = MUTANTS[name]
    d = bm.TOP / 'build' / 'bench' / 'mutant' / str(sorted(MUTANTS).index(name))
    d.mkdir(parents=True, exist_ok=True)
    for f in ('plant.hpp', 'runner.cpp', 'json.hpp', 'bm_api.h', 'bm_ext.h', 'bm_sup.h'):
        text = (bm.HERE / f).read_text()
        if f == file:
            if text.count(old) != 1:
                raise AssertionError(f'{name}: planted line moved; update the mutant')
            text = text.replace(old, new)
        (d / f).write_text(text)
    sp.run(['g++', '-std=c++17', '-O1', str(d / 'runner.cpp'), '-o', str(d / 'bm_run'), '-ldl'], check=True)
    return d / 'bm_run'


class Planted(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        bm.build()

    def gap(self, exe=None, **kw):
        try:
            a, b = compare(exe=exe, **kw)
        except AssertionError:
            return math.inf  # the mutant could not even run
        return float(np.abs(a - b).max())

    def test_reference_catches_plant_bugs(self):
        moving = dict(vq=11.5, speed=192, periods=6, ld=14e-6, lq=20e-6)
        clamp = dict(vq=7.5, speed=96, periods=5, dead=1.5e-6, ld=8e-6, lq=8e-6, steep=True)
        self.assertLess(self.gap(**moving), 1e-4)
        self.assertLess(self.gap(**clamp), 5e-3)
        for name in MUTANTS:
            case, tol = (clamp, 5e-3) if name in ('dead-time diode sign', 'no zero-current clamp') else (moving, 1e-4)
            with self.subTest(name):
                self.assertGreater(self.gap(mutant(name), **case), 10 * tol)

    def test_controller_sign_error(self):
        # Feedback sign planted in the smoke controller: the current screen must fail.
        self.assertTrue(bm.current('smoke', 'H', 10, 96, more={'sense': {'noise_codes': .6}})['mean_pass'])
        r = bm.current('smoke', 'H', 10, 96, more={'options': {'planted_sign': 1}})
        self.assertFalse(r.get('mean_pass', False))

    def test_controller_timing_error(self):
        # Two extra half-periods of latency cost 360 * fc * 33.3 us = 13 degrees of margin at 1.1 kHz.
        a = bm.bandwidth('smoke', 'H')
        b = bm.bandwidth('smoke', 'H', more={'board': {'latch_halves': 4}})
        self.assertAlmostEqual(a['phase_margin_deg'] - b['phase_margin_deg'], 360 * b['crossover_hz'] / 30000, delta=2.5)

    def test_controller_angle_error(self):
        # 0.35 rad planted in the controller's angle: torque drops to cos(0.35) = 0.939.
        w = {'windows': [{'t0': .03, 't1': .05}], 'sense': {'noise_codes': .6}}
        t = [bm.run(bm.case('smoke', 'H', iq=10, duration=.05, more={**w, 'options': {'planted_phase_rad': p}})).win()['torque'] for p in (0, .35)]
        self.assertAlmostEqual(t[1] / t[0], math.cos(.35), delta=.004)


if __name__ == '__main__':
    unittest.main()
