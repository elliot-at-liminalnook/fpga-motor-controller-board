"""Distinguish actual measured reaction from commanded motor effort."""
from dataclasses import replace
import math
import unittest
from revc import dyno as d
from revc.held import Mismatch


class Fixture(unittest.TestCase):
    def test_demand(self):
        for case in d.cases():
            self.assertEqual(case.reference(0,0),0.)
            self.assertEqual(case.reference(100,1),0.)
            self.assertAlmostEqual(case.reference(450,0),case.weight*case.rating/2)
            self.assertAlmostEqual(case.reference(800,1),-case.weight*case.rating)
            self.assertAlmostEqual(case.reference(1300,0),(case.weight+case.amplitude)*case.rating)
            self.assertEqual(case.task(0).split()[-3],case.event)
            self.assertEqual(case.task(1).split()[-3],'ok')
            self.assertEqual(len(case.arm().splitlines()),4)
            self.assertEqual(len(case.fpga().splitlines()),3)
        for failed in (d.Exercise(event='ignore'),d.Exercise(frames=2700),d.Exercise(hz=39)):
            with self.assertRaises(Mismatch):failed.task(0)

    def test_tone(self):
        for axis in range(2):
            case=d.Exercise('H')
            sign=1.-2.*axis
            # The output is offset by 1 Nm. It has 60 percent amplitude
            # and a 37 degree lag. Impose a larger independent harmonic.
            data=[]
            for k in range(1600,3200):
                x=math.tau*50.*(k+.5)*.00005
                y=1.+sign*8.64+sign*3.456*.6*math.sin(x-math.radians(37))+4.*math.cos(2*x)
                data.append(dict(frame=k,load_Nm=y))
            found=d.tone(case,axis,data)
            self.assertAlmostEqual(found['angle_deg'],-37.)
            self.assertAlmostEqual(found['gain'],.6)
            self.assertAlmostEqual(found['other_Nm'],4.*math.sqrt(.5))
            self.assertAlmostEqual(found['error_Nm'],1.)

    def test_corrupt_records(self):
        for one in (True,False):
            for injection in (dict(iu=.01),dict(hu=.3,lu=.71),dict(target_Nm=.01),
                              dict(frame=3),dict(axis=1),dict(signal_Nm=math.nan)):
                t=replace(d.Exercise(),frames=1)
                row=dict.fromkeys(d.FIELDS,0)
                row.update(injection)
                line=t.key+' '+' '.join(map(str,row.values()))
                with self.assertRaises(Mismatch):list(d.trace([t],line,one))
