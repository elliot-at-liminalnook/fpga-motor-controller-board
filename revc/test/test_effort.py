import math
import unittest
from dataclasses import replace
import numpy as np
from revc import effort,delivery
from revc.held import Mismatch
from revc.elastic import Policy,Loop,Mechanics


class ActuatorStudy(unittest.TestCase):
    def test_disabled_feedback_preserves_actuator(self):
        m=Mechanics()
        c=effort.Choice('drive',Policy())
        r=effort.metrics(c,m)
        self.assertEqual(r['stable'],1)
        self.assertEqual(r['meets50'],1)
        self.assertEqual(r['bounded'],0)
        self.assertEqual(r['peak_command'],1.)
        self.assertAlmostEqual(abs(1./(1.+.05j)*(m.K+2j*math.pi*50*m.C)/
                              (m.K+2j*math.pi*50*m.C-m.Jr*(2*math.pi*50)**2))*
                              np.sinc(50./2000),r['gain50'],places=6)

    def test_soft_contact(self):
        r=effort.metrics(effort.Choice('load',Policy()),Mechanics(fixture=25.))
        self.assertLess(r['gain50'],.5)
        self.assertEqual(r['meets50'],0)
        self.assertLess(r['phase50_deg'],-110.)

    def test_dc_bleed(self):
        policy=replace(effort.DAMP,method='wash')
        start=speed=0.
        for _ in range(3000):
            start,speed=policy.damping_input([1.5,0.,0.],1.,start,speed)
        self.assertAlmostEqual(start,5./(10.*math.pi),places=10)
        self.assertLess(abs(speed),1.e-11)
        x=Loop(Mechanics(),policy)
        self.assertAlmostEqual(abs(x.frequency(0.)[0][0]),1.,places=8)

    def test_zero_gain_equivalence(self):
        for point in ('reaction','link'):
            torque=replace(effort.DAMP,damper=0.,point=point)
            m=Mechanics(fixture=100.)
            ref=Loop(m,torque).frequency([0.,25.,50.,350.])[0]
            for method in ('twist','wash','balance'):
                result=Loop(m,replace(torque,method=method)).frequency([0.,25.,50.,350.])[0]
                np.testing.assert_allclose(ref,result,atol=1.e-11)

    def test_unstable_has_no_bandwidth(self):
        worst=next(c for c in effort.choices() if c.name=='remote_angle')
        r=effort.metrics(worst,Mechanics())
        self.assertEqual(r['stable'],0)
        self.assertEqual(r['first_low_Hz'],'')
        self.assertEqual(r['gain50'],'')

    def test_grid_and_experiments(self):
        parent=list(delivery.trials())
        self.assertEqual(len(parent),504)
        self.assertEqual(len(parent),len(set(t.name for t in parent)))
        self.assertEqual(sum(t.guard==7 for t in parent),168)
        with self.assertRaises(Mismatch):
            delivery.Trial(method='not_a_method').line()

    def test_one_count_scales(self):
        rows=[r for r in effort.steps() if r['mode']=='rapid' and r['motor']=='H']
        self.assertGreater(rows[0]['one_count_Nm'],rows[0]['work_Nm'])
        self.assertAlmostEqual(rows[0]['one_count_Nm']/rows[1]['one_count_Nm'],16.,places=5)
        self.assertLess(rows[-1]['one_count_Nm'],rows[-1]['tiny_Nm'])
