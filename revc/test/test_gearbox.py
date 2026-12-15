from dataclasses import replace
import math
import unittest

from revc import gearbox as g, hold_position as h
from revc.held import Mismatch


class GearRatio(unittest.TestCase):
    def test_same_rotor(self):
        small,big=(g.Move(actual=i) for i in (8,12))
        self.assertAlmostEqual(small.rotor/64,big.rotor/144)
        self.assertAlmostEqual(small.inertia,.2)
        self.assertAlmostEqual(big.inertia,.225)
        self.assertAlmostEqual(small.natural,175.)
        self.assertAlmostEqual(big.natural,175.*math.sqrt(.5))
        self.assertEqual(small.excursion,big.excursion)
        self.assertAlmostEqual(g.budget(big)['max_steady_Nm'],34.56)
        self.assertAlmostEqual(g.budget(replace(big,gravity=1.))['room_at_peak_Nm'],-5.22)
        self.assertAlmostEqual(g.budget(replace(small,gravity=1.))['room_at_peak_Nm'],-2.72)
        self.assertEqual(g.budget(replace(big,gap_deg=.33))['hold_fit'],0)
        self.assertEqual(g.budget(replace(small,gap_deg=.33))['hold_fit'],1)
        with self.assertRaises(Mismatch):replace(big,select=11).line()
        with self.assertRaises(Mismatch):replace(big,actual=10).line()

    def test_angle_coverage(self):
        # The output pitch is 12 counts on the motor scale and a rotor
        # increment is 16. Verify the realizable boundary after wrapping.
        choices={((16*i-12*j+32768)%65536)-32768 for i in range(3) for j in range(65536)}
        self.assertIn(364,choices)
        self.assertIn(-364,choices)
        self.assertNotIn(365,choices)
        self.assertEqual(min(x for x in choices if x>364),368)
        self.assertLess(4*g.Move(acceleration=.05).excursion,364*math.tau/65536)
        self.assertGreater(4*g.Move().excursion,364*math.tau/65536)
        rtl=g.design()
        self.assertIn(g.RATIO,rtl)
        for p in rtl:
            if p.name in ('node.sv','machine.sv'):
                self.assertIn('trial_twelve',p.read_text())
            if p.name=='serial.sv':
                self.assertIn('ratio_check relation',p.read_text())
                self.assertIn('crc_next != 0',p.read_text())

    def test_gear_variants(self):
        cases=list(g.jobs())
        self.assertEqual(len({c.key for c in cases}),51)
        nominal=cases[0]
        other=replace(nominal,select=12)
        self.assertNotEqual(other.line(),nominal.line())
        self.assertEqual(other.rig.params(),nominal.rig.params())
        self.assertTrue(all(c.rig.params()['span']==80 for c in cases))


class StaticCorrection(unittest.TestCase):
    def test_no_load_motion_reversal_band(self):
        # With no correction, forward conversion maps the holding torque
        # exactly to breakaway in one direction and eta^2 in the other.
        k=.2*(2*math.pi*12)**2
        lo,hi=h.error(17.28,k,.9,.9,0.,0.)
        self.assertAlmostEqual(lo,17.28*(.9**2-1)/k)
        self.assertAlmostEqual(hi,0.)
        lo2,hi2=h.error(17.28,k,.9,.9,0.,.001)
        self.assertLess(lo2,0.)
        self.assertGreater(hi2,0.)
        self.assertLess(max(-lo2,hi2),.00062)
        # Independent balance of torque at the two stiction boundaries.
        self.assertAlmostEqual((17.28+lo2*k)*(1.+100*lo2),17.28*.9)
        self.assertAlmostEqual((17.28+hi2*k)*(1.+1000/9*hi2),17.28/.9)
        with self.assertRaises(Mismatch):h.error(0.,k,.9,.9,0.,0.)

    def test_no_change_in_an_ideal_gear(self):
        for x in h.BANDS:
            a,b=h.error(17.28,1100.,1.,1.,.8,x)
            self.assertAlmostEqual(a,-.8/1100.)
            self.assertAlmostEqual(b,.8/1100.)
        self.assertEqual(len({j.key for j in h.jobs()}),48)
        self.assertEqual(len(list(h.static_cases())),288)
        with self.assertRaises(Mismatch):h.Correction(band=-1.).line()
