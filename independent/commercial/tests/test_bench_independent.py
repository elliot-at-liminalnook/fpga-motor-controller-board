"""Bench against two other solvers. SPDX-License-Identifier: MIT"""
import math
import subprocess as sp
import unittest
import numpy as np
from bench import bm
from tests.bench_reference import simulate

PIN = 'b4a964611aa18faf94900b588df1fafdd03a2535'


def setUpModule():
    bm.build()
    sp.run(['python3', str(bm.TOP / 'adapters/reve/build.py')], check=True, stdout=sp.DEVNULL)


def compare(vq, speed, periods, *, dead=0., ld=16e-6, lq=16e-6, harm=(0, 0, 0, 0), steep=False, exe=None, info=None):
    c = bm.case('smoke', 'H', speed=speed, iq=0, duration=.002, more={
        'options': {'open_vq': vq}, 'bus': {'stiff': True}, 'motor': {'ld_h': ld, 'lq_h': lq, 'l_h': None, 'tc_r': 0, 'emf_harm': list(harm)},
        'bridge': {'deadtime_s': dead, 'rds_tc': 0}})
    r = bm.run(c, trace=True, exe=exe)
    if info is not None:
        info.update(r)
    if not r.ok:
        raise AssertionError(r.err)
    on = int(np.argmax(r.tr['enabled'] > 0))
    s = slice(on, on + periods)
    duty = np.stack([r.tr[k][s] for k in ('da', 'db', 'dc')], 1)
    ref = simulate(duty, on, 1 / 30000, V=42, R=.039, Ld=ld, Lq=lq, flux=.08 / 10.5, pp=7, w=speed, th0=.705, ron=.005, dead=dead, harm=harm, steep=steep)
    return np.stack([r.tr['id'][s], r.tr['iq'][s]], 1), ref


class Scipy(unittest.TestCase):
    def test_salient_harmonic_segments(self):
        # Ideal edges, 192 rad/s, 20% saliency, four EMF harmonics: agree within 0.1 mA in 30 A.
        # Each effect alone first, so two errors cannot cancel.
        for kw in ({}, dict(ld=14e-6, lq=20e-6), *(dict(harm=tuple(.05 * (i == k) for i in range(4))) for k in range(4))):
            a, b = compare(11.5, 192, 6, **kw)
            np.testing.assert_allclose(a, b, atol=1e-4, err_msg=str(kw))
        a, b = compare(11.5, 192, 12, ld=14e-6, lq=20e-6, harm=(.05, .03, .02, .01))
        self.assertGreater(np.abs(b).max(), 10)
        np.testing.assert_allclose(a, b, atol=1e-4)

    def test_dead_time_diodes_and_clamp(self):
        # Small voltage with 400 ns dead time: phases cross zero and stick. The reference's
        # 20 kohm leakage and rounded corner limit agreement to about 5 mA.
        info = {}
        a, b = compare(.9, 0, 5, dead=4e-7, steep=True, info=info)
        self.assertGreater(info['zero_crossings'], 10)
        self.assertGreater(np.abs(b).max(), .3)
        np.testing.assert_allclose(a, b, atol=5e-3)
        # Moving, long dead time: current dies out mid-interval and must stay at zero (see the clamp mutant).
        # The first version of the reference began with the low side already on and missed by 0.4 A:
        # enabling a turning motor starts one dead time later.
        a, b = compare(7.5, 96, 5, dead=1.5e-6, ld=8e-6, lq=8e-6, steep=True, info=info)
        self.assertGreater(info['zero_crossings'], 100)
        np.testing.assert_allclose(a, b, atol=5e-3)


class PinnedRevE(unittest.TestCase):
    """The Revision E team's own simulator (exact exponentials, their controller and
    ideal encoder) against this plant plus our adapter. Same C control code, two plants."""
    @classmethod
    def setUpClass(cls):
        out = bm.TOP / 'build' / 'reve' / 'pin'
        root = bm.TOP.parents[1]
        for f in ('controller/vector.h', 'controller/observe.h', 'controller/current.h', 'lab/switched.hpp', 'lab/transducer.hpp', 'lab/dynamometer.hpp', 'lab/feedback.cpp'):
            p = out / f
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(sp.check_output(['git', '-C', str(root), 'show', f'{PIN}:reve/{f}']))
        cls.exe = out / 'feedback'
        sp.run(['g++', '-std=c++20', '-O2', '-ffp-contract=off', str(out / 'lab/feedback.cpp'), '-o', str(cls.exe)], check=True)

    def theirs(self, speed, angle, before, request, ticks):
        us, ph = 1e-6, 6 / 42e6
        v = [.044, 16e-6, .08, 7, 42, speed, angle, 0, 0, .15 * us, 0, 3 * us, 0, 0, .15 * us, 100, 0, 0, 2048, 1, 0, 0, 0, 0, 0, 0,
             75, 50, 1, ph, ph, ph, .044, 16e-6, .08, 7, 1100, 60, 0, 3, 11, 0, 0, 0, 0, 0, 0, 0, 0, 0, 100, 0, ticks, 1, before, request, 0, 0]
        text = sp.run([str(self.exe)], input=' '.join(map(repr, v)), text=True, capture_output=True, check=True).stdout
        rows = [list(map(float, x.split()[1:])) for x in text.splitlines() if x.startswith('T ')]
        return np.array(rows)

    def test_same_step_at_rest(self):
        a = self.theirs(0, 0, 0, 10, 60)
        # Their q basis starts at `angle`; ours is theta_e0 + 90 degrees.
        r = bm.run(bm.case('reve_heavy', 'H', duration=.02, more={
            'commands': [{'t': 0, 'mode': 'current', 'iq_a': 0}, {'t': .01, 'mode': 'current', 'iq_a': 10}], 'host_hz': 20000,
            'motor': {'theta_e0_rad': -math.pi / 2, 'tc_r': 0}, 'bridge': {'rds_tc': 0}, 'bus': {'stiff': True},
            'encoder': {'mount_rad': 1e-9}, 'config': {'elec_offset_err_rad': -7 * math.pi / 16384},
            'sense': {'bandwidth_hz': 1 / (2 * math.pi * .15e-6)}}), trace=True)
        ref, mine = a[:, 4], r.tr['iq']
        k, j = int(np.argmax(ref > 1)), int(np.argmax(mine > 1))
        # Identical codes give identical current: the step itself agrees to 10 uA. Later one of the 225
        # noiseless codes per update rounds the other way; one 49 mA code then bounds the gap at 1.5 codes.
        np.testing.assert_allclose(mine[j:j + 7], ref[k:k + 7], atol=1e-5)
        np.testing.assert_allclose(mine[j:j + 40], ref[k:k + 40], atol=.075)

    def test_same_mean_at_speed(self):
        for w in (96, -96, 192):
            a = self.theirs(w, .705, 0, 10, 400)[300:, 4].mean()
            r = bm.current('reve_heavy', 'H', 10, w, more={'sense': {'bandwidth_hz': 1 / (2 * math.pi * .15e-6)}, 'bus': {'stiff': True}})
            self.assertAlmostEqual(r['iq'], a, delta=.01)


if __name__ == '__main__':
    unittest.main()
