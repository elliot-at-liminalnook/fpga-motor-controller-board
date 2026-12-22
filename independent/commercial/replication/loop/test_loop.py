#!/usr/bin/env python3
"""Each check fails outside a stated tolerance. Run after building build/sim (see run.sh)."""
import math, unittest
from loop import *
from bandwidth import sim
from lowcurrent import B, hand, point
class T(unittest.TestCase):
    def test_phase_margin_hand(self):
        # w/s with delay (D+1/2)T gives 90 - 360 fc (D+1/2) T.  Both vendors update the integrator before using it, so the
        # controller zero 1/(1+RT/L) misses the motor pole exp(-RT/L) slightly; add that lead.  Tolerance 0.5 degree.
        for bw, T_, D in ((1000, 1/30e3, 1), (20000/30, 1/20e3, .5), (500, 1/15e3, .5)):
            R, L = MOTORS['ref'][:2]; m = metrics(R, L, T_, D, *moteus(R, L, bw)); fc, x, z = m['crossover_hz'], R*T_/L, zz(m['crossover_hz'], T_)
            lead = math.degrees(cmath.phase((z-1/(1+x))/(z-math.exp(-x))))
            self.assertAlmostEqual(m['phase_margin_deg'], 90 - 360*fc*(D+.5)*T_ + lead, delta=.5)
    def test_simulation_matches_analysis(self):
        for sw, tolp, tolh in ((0, .3, .005), (1, 1.0, .02)):
            for R, L, V, _ in MOTORS.values():
                T_ = 1/30e3; kp, ki, ff = moteus(R, L, 1000); m = metrics(R, L, T_, 1, kp, ki, ff)
                k = dict(R=R, L=L, V=V, T=T_, D=1, kp=kp, ki=ki, Rff=ff, adc=0, perfect_offset=1, td=0, switched=sw, quant=sw, theta=.26, tskip=.05)
                f, fc = m['bw_cmd_hz'], m['crossover_hz']
                self.assertAlmostEqual(sim(**k, finj=f, Acmd=1.5, tend=.05+200/f)['Hmag'], 2**-.5, delta=tolh)
                r = sim(**k, finj=fc, Avolt=.02*V, tend=.05+200/fc)
                self.assertAlmostEqual(180-abs(r['Larg']), m['phase_margin_deg'], delta=tolp); self.assertAlmostEqual(r['Lmag'], 1, delta=.02)
    def test_truncated_offset(self):
        b = 'moteus r4 (0.5 mOhm x20)'      # 80 units, one count of noise, tolerance 20 % (sampling error of an RMS is about 8 %)
        r = point(b, 'ref', .05, 1, 0, units=80, tskip=.2, tend=.5); self.assertAlmostEqual(r['static_err_rms_mA']/hand(b, 1), 1, delta=.2)
    def test_float_offset(self):
        b = 'VESC EDU (0.5 mOhm x50)'
        r = point(b, 'ref', .05, 2, 0, units=80, tskip=.2, tend=.7); self.assertAlmostEqual(r['static_err_rms_mA']/hand(b, 2), 1, delta=.3)
    def test_counts(self):
        self.assertAlmostEqual(B['moteus r4 (0.5 mOhm x20)'][5], .08057, delta=1e-4); self.assertAlmostEqual(B['VESC EDU (0.5 mOhm x50)'][5], .03223, delta=1e-4)
    def test_dead_time_voltage(self):
        # at large current each phase loses V td / T; open loop, tolerance 5 %
        R, L, V, T_, td, th, I = .35, 900e-6, 24., 1/15e3, 5e-7, .26, 5.
        r = sim(R=R, L=L, V=V, T=T_, D=.5, kp=0, ki=0, Rff=R, adc=0, quant=0, perfect_offset=1, td=td, C=1e-12, iq=I, theta=th, tskip=.05, tend=.1)
        s = [math.copysign(1, -math.sin(th-x*2*math.pi/3)) for x in range(3)]
        a, b = (2*s[0]-s[1]-s[2])/3, (s[1]-s[2])/3**.5
        self.assertAlmostEqual(r['mean_err'] / (-(math.cos(th)*b-math.sin(th)*a)*V*td/T_/R), 1, delta=.05)
    def test_dead_time_is_not_a_model_oscillation(self):
        # found failure: a lumped dead-time delay oscillated once td > 2 sqrt(L C) (297 ns here). Node dynamics must stay quiet and converge.
        k = dict(R=.047, L=22e-6, V=24, T=1/15e3, D=.5, kp=.022, ki=47, adc=0, quant=0, perfect_offset=1, td=360e-9, C=1e-9, iq=.05, theta=.26, tskip=.4, tend=.5)
        a, b = sim(**k), sim(**k, substep=3e-9)
        self.assertLess(a['rms'], 1e-4); self.assertAlmostEqual(a['mean_err'], b['mean_err'], delta=2e-3)
if __name__ == '__main__': unittest.main()
