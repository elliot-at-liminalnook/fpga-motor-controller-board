"""Switch-node capacitance in dead time: hand calculations, ngspice, Revision E's own formula, planted bugs.
SPDX-License-Identifier: MIT. OUR SIMULATION, no measurements."""
import math
import re
import shutil
import subprocess as sp
import unittest
import numpy as np
from bench import bm
from tests import bench_spice
from tests.test_bench import openloop

EDGE_PIN = 'e77d0b55911ec8ecc0bdb2764d9eac2b570b7374'
T, V, L = 1 / 30000, 42., 16e-6


def setUpModule():
    bm.build()


def node(vq, C, td=400e-9, *, duration=.02, exe=None, more=None):
    """q axis on phase A at rest: A carries +i, B and C carry -i/2 each."""
    base = {'bridge': {'deadtime_s': td, 'coss_f': C}, 'motor': {'theta_e0_rad': -math.pi / 2}, 'windows': [{'t0': duration - .005, 't1': duration}]}
    return bm.run(openloop(vq, duration=duration, more=bm.merge(base, more)), exe=exe)


def against_spice(vq, speed, C, td=400e-9, n=8, exe=None):
    c = bm.case('smoke', 'H', speed=speed, iq=0, duration=.001, more={'options': {'open_vq': vq}, 'bus': {'stiff': True}, 'motor': {'tc_r': 0},
                                                                    'bridge': {'deadtime_s': td, 'rds_tc': 0, 'coss_f': C}})
    r = bm.run(c, trace=True, exe=exe)
    if not r.ok:
        return math.inf, 0.
    on = int(np.argmax(r.tr['enabled'] > 0))
    s = slice(on, on + n)
    duty = np.stack([r.tr[k][s] for k in ('da', 'db', 'dc')], 1)
    ref, _ = bench_spice.simulate(duty, on, T, V=V, R=.039, L=L, flux=.08 / 10.5, pp=7, w=speed, th0=.705, ron=.005, dead=td, coss=C)
    return float(np.abs(np.stack([r.tr['id'][s], r.tr['iq'][s]], 1) - ref).max()), float(np.abs(ref).max())


def mutant(name, old, new):
    d = bm.TOP / 'build' / 'bench' / 'mutant' / name
    d.mkdir(parents=True, exist_ok=True)
    hits = 0
    for f in ('plant.hpp', 'runner.cpp', 'json.hpp', 'bm_api.h', 'bm_ext.h', 'bm_sup.h'):
        text = (bm.HERE / f).read_text()
        hits += text.count(old)
        text = text.replace(old, new)
        (d / f).write_text(text)
    if hits != 1:
        raise AssertionError(name + ': planted line moved')
    sp.run(['g++', '-std=c++17', '-O1', str(d / 'runner.cpp'), '-o', str(d / 'bm_run'), '-ldl'], check=True)
    return d / 'bm_run'


class Hand(unittest.TestCase):
    def test_idle_loss_is_cv2(self):
        # Zero current: nothing moves the node, so both edges of all three legs are hard: 3 C V^2 per period.
        r = node(0., 6e-9)
        self.assertAlmostEqual(r['energy']['node_charge_j'] / (r['hard_switchings'] / 2 * 6e-9 * V * V), 1, delta=1e-6)
        self.assertAlmostEqual(r['hard_switchings'], 6 * .02 / T, delta=8)

    def test_loaded_loss_is_half(self):
        # Plenty of current: it swings the node for free on one edge per leg. Loss C V^2/2 on the other,
        # plus C V Vf/2 from the diode's extra drop, on each of the two edges.
        r = node(3., 6e-9)
        n = r['hard_switchings']
        self.assertAlmostEqual(r['energy']['node_charge_j'] / (n * 6e-9 * V * V / 2), 1, delta=.05)
        self.assertAlmostEqual(r['soft_switchings'] / n, 1, delta=.01)

    def test_small_current_sees_a_resistance(self):
        # Under about 10 mA no diode turns on. All legs wait together and ring with the winding, w = 1/sqrt(L C),
        # so each edge multiplies the current by cos(w td). Each edge also adds the commanded v T / 2 L. Balance:
        #     i (1 - cos w td + R T / 2 L) = v T / 2 L
        # That is an added resistance 2 L (1 - cos w td) / T = 0.69 ohm, 16 times the winding and bridge.
        C, td, v = 6e-9, 400e-9, .005
        k = 1 - math.cos(td / math.sqrt(L * C))
        want = v * T / (2 * L) / (k + .044 * T / (2 * L))
        self.assertAlmostEqual(node(v, C).win()['iq'] / want, 1, delta=.03)
        # Above that, the diode of the leg pushed past its rail holds it at 0.8 V and the penalty falls.
        self.assertGreater(node(.05, C).win()['iq'] / (10 * want), 1.3)

    def test_ramp_ends_partway(self):
        # One leg, constant current: dV = i td / C, or the diode clamps. Checked for 120 combinations of current,
        # direction, capacitance and curvature against Revision E's charge formula (cross-check c).
        d = bm.TOP / 'build' / 'bench' / 'node'
        d.mkdir(parents=True, exist_ok=True)
        text = sp.check_output(['git', 'show', EDGE_PIN + ':reve/lab/terminal.hpp'], text=True, cwd=bm.TOP.parents[1])
        shape = re.search(r'struct Shape \{.*?\n\};\n', text, re.S).group(0)
        (d / 'shape.inc').write_text(shape)
        exe = d / 'node'
        sp.run(['g++', '-std=c++17', '-O2', f'-I{bm.HERE}', f'-I{d}', str(bm.TOP / 'tests/bench_node.cpp'), '-o', str(exe)], check=True)
        out = sp.check_output([str(exe), 'v'], text=True).split('\n')
        self.assertLess(float(out[-2]), .2e-9)  # seconds at the bus voltage; the sum below uses 1 ns slices
        # Pure hand case: C = 6 nF, 0.3 A leaving a high node: v = 42 - 0.3 t / C, 20 V lower after 400 ns.
        row = next(x.split() for x in out if x.startswith('0 6e-09 1 0.3 '))
        self.assertAlmostEqual(float(row[4]), 42 * 400e-9 - .3 * (400e-9)**2 / 2 / 6e-9, delta=1e-9)

    def test_ledger_closes(self):
        for more in ({}, {'bridge': {'coss_curve': .6}}, {'bus': {'stiff': False, 'esr_ohm': .01}}):
            r = bm.run(bm.case('smoke', 'H', speed=96, iq=1, duration=.05, more=bm.merge({'bridge': {'deadtime_s': 4e-7, 'coss_f': 6e-9}}, more)))
            self.assertTrue(r.ok, r.err)
            self.assertLess(abs(r['energy']['elec_residual_rel']), 2e-5)
            self.assertLess(abs(r['energy']['bus_residual_j']), 1e-4 * abs(r['energy']['bridge_in_j']))

    def test_vanishing_capacitance_recovers_clamp_rule(self):
        # 10 pF with diodes gives the old result where current is ample.
        a, b = node(1.5, 0), node(1.5, 1e-11)
        self.assertAlmostEqual(a.win()['iq'], b.win()['iq'], delta=.005)

    def test_disabled_bridge_rings_then_stops(self):
        # All off: the stored current rings briefly, then the simple rule ends it. No energy appears.
        r = bm.run(bm.case('smoke', 'H', speed=50, duration=.03, more={'commands': [{'t': 0, 'mode': 'current', 'iq_a': 5}, {'t': .02, 'mode': 'stop'}], 'bridge': {'deadtime_s': 4e-7, 'coss_f': 6e-9}}), trace=True)
        self.assertLess(abs(r.tr['iq'][-1]), 1e-9)
        self.assertLess(abs(r['energy']['elec_residual_rel']), 2e-5)


@unittest.skipUnless(shutil.which('ngspice'), 'ngspice not installed')
class Spice(unittest.TestCase):
    CASES = ((.05, 0, 6e-9), (.3, 0, 6e-9), (.9, 0, 6e-9), (7.5, 96, 6e-9), (5.2, 96, 3e-9, 1.5e-6), (1., 0, 1e-9))

    def test_three_phase_bridge(self):
        # Eight periods from rest. Agree within 1 mA whether nodes ring, stop partway or reach a diode.
        for c in self.CASES:
            gap, peak = against_spice(*c)
            self.assertLess(gap, 1e-3, c)
            self.assertGreater(peak, .09, c)

    def test_planted_bugs(self):
        for name, old, new, case in (
                ('node-slope-sign', '-i[x] / br.at(a / v)', 'i[x] / br.at(a / v)', self.CASES[1]),
                ('node-half-size', 'double at(double x) const { x = std::clamp(x, 0., 1.) - .5; return c *', 'double at(double x) const { x = std::clamp(x, 0., 1.) - .5; return .5 * c *', self.CASES[1]),
                ('node-no-diode', 'double fb = fl ? room(n) :', 'double fb = fl ? 1 :', self.CASES[4]),
                ('node-diode-never-opens', 'y[3 + who] = mode[who] == DLO ? -br.vf : vt + br.vf; mode[who] = FLT;', 'y[3 + who] = mode[who] == DLO ? vt : 0; mode[who] = FLT;', self.CASES[4])):
            with self.subTest(name):
                self.assertGreater(against_spice(*case, exe=mutant(name, old, new))[0], 1e-2)

    def test_planted_loss_bug(self):
        exe = mutant('node-loss', 'double qb = .5 * (hi', 'double qb = .4 * (hi')
        r = node(0., 6e-9, exe=exe)
        self.assertGreater(abs(r['energy']['node_charge_j'] / (r['hard_switchings'] / 2 * 6e-9 * V * V) - 1), .1)


if __name__ == '__main__':
    unittest.main()
