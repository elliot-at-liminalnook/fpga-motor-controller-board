import math
from dataclasses import replace
import unittest
from revc.advance import (Test as Trajectory, coefficient, challenges, expected, STUDY, design)
from revc.held import Mismatch


class MovingVoltage(unittest.TestCase):
    def test_power_balance(self):
        # 4096 counted edges at the motor per turn. The drive evaluates
        # a new command once per 1800 clocks. Calculate the voltage that
        # would produce the same average power as the magnetic torque.
        for name in ('P','arm','H'):
            for ratio in (.2,1.,1.8):
                job=Trajectory(name,speed=ratio)
                p=job.rig.p
                v,d=expected(job)
                rotor_rps=20000/(job.revolution*7)
                true_torque=p['kt']*p['continuous']
                self.assertAlmostEqual(true_torque*2*math.pi*rotor_rps,
                                       1.5*p['continuous']*v)
                self.assertAlmostEqual(d,(2700-667)*65536/(1800*job.revolution))
                one=36.e6/(4096*rotor_rps)
                estimate=job.num/one/32768*p['bus']*519/900
                self.assertAlmostEqual(v,estimate,delta=2.e-6)
                self.assertGreater(one,64.)

    def test_integrity(self):
        cases=list(challenges())
        self.assertEqual(len(cases),len(set(t.name for t in cases)))
        for t in cases:
            params=t.line(STUDY).splitlines()
            length=len(params)-1
            self.assertEqual(length,len(t.motion()))
            if t.fault=='none':
                self.assertEqual(len(params[t.stable+1:t.back+1]),t.revolution)
                self.assertEqual(float(params[-1].split()[-1]),0.)
            else:
                self.assertLess(t.fail,length)
        for changes in [dict(method=20),dict(motor='unknown'),dict(uneven=.45),
                        dict(ramp=0),dict(fault='bad'),dict(wait=0),dict(speed=0.),
                        dict(fault='stop',uneven=.01),dict(ratio=1.51)]:
            with self.assertRaises(Mismatch):replace(Trajectory('H'),**changes).line(STUDY)
        with self.assertRaises(Mismatch):coefficient(.999,10.,1.5)

    def test_routing(self):
        design_files={p.name:p.read_text() for p in design()}
        pair=design_files['pair.sv']
        self.assertIn('.angle(active[O+3])',pair)
        self.assertIn('.angle_out(active[O+3]+shift_word[16*m+:16])',pair)
        self.assertIn('.ff(voltage_word[16*m+:16])',pair)
        self.assertIn('advance motion',design_files['node.sv'])
        self.assertNotIn('voltage_word',design_files['frame_pwm.sv'])
