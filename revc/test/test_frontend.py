"""Physical units and timing checks independent of the motor trial."""
from dataclasses import replace
import unittest
from revc import frontend as f,kelvin as k
from revc.held import Mismatch


class Receive(unittest.TestCase):
    def test_gain(self):
        for motor,work,mvolts,range_limit in [
                ('P',2.,300.,9.66666666667),('arm',10.,330.,46.),('H',30.,495.,92.)]:
            t=f.Test(f.drive(motor,'one',3,'work'),nH=.5,tune=1.)
            parts=t.line().split()
            self.assertAlmostEqual(float(parts[16]),t.R)
            self.assertAlmostEqual(float(parts[24]),work)
            self.assertAlmostEqual(t.scale*1000.*work,mvolts)
            self.assertAlmostEqual(t.primary_limit,range_limit)
            self.assertAlmostEqual(t.pole*t.R,.5)
            self.assertLess(t.run.request,t.primary_limit)
            self.assertGreaterEqual(t.run.frames-t.run.tail_n,200)
            self.assertEqual(t.sigmas(),(0.,0.))

    def test_timing(self):
        # 42 MHz readings alternate between the two midpoints of each
        # carrier. The shifted variant tests a further 6 converter clocks.
        for c in (3,5):
            for option,delta in [('middle',0),('later',6),('earlier',-6)]:
                t=f.drive('H','example',c,'pos',option)
                at=[round((j+.5)*2100/t.n)-t.shift//4 for j in range(t.n)]
                self.assertEqual(len({x%2100 for x in at}),2*c)
                self.assertTrue(all((x-delta)%(1050//c)==0 for x in at))

    def test_settled_ramp_and_reverse(self):
        for zero in (.2,1.,4.,5.8):
            for t in (0.,.9,1.,1.02,2.,3.,5.,7.,9.,10.,18.43):
                ref=sum(s*k.ramp(t-d,k.TAU) for d,s in k.RAMPS)
                self.assertAlmostEqual(k.receiver(t,zero,zero),ref,places=12)
            # One A/us between 1 and 3 us adds L/R amperes after settling.
            x=k.receiver(2.9,zero,0.)-k.receiver(2.9,zero,zero)
            self.assertAlmostEqual(x,zero,delta=2.e-5)

    def test_reject_ambiguous(self):
        t=f.Test(f.drive('P','one',3,'pos'))
        for bad in (replace(t,mode=3),replace(t,run=replace(t.run,test='step')),
                    replace(t,seed=0),replace(t,rearm=999.),replace(t,tune=-.1)):
            with self.assertRaises(Mismatch):bad.line()
        with self.assertRaises(Mismatch):k.receiver(2.,2.,k.TAU)

    def test_coverage(self):
        tests=list(f.trials())
        self.assertEqual(len(tests),len({t.name for t in tests}))
        self.assertEqual(set(t.run.motor for t in tests),set(f.SHUNT))
        self.assertTrue(all(t.line() for t in tests))
        self.assertEqual(len(set(k.cases())),80)
