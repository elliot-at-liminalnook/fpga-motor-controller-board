import math
import unittest

from revc import ranges,precision
from revc.held import Mismatch


class RangeCheck(unittest.TestCase):
    def test_converter_scale_and_limit(self):
        # Independent reference from the actual sensor spans. These are
        # counts for 1 A, the scenario limit and the rigid ratio.
        for name,amp,cap,gear in [('P',4096.,20480,10),('arm',819.2,24576,8),('H',409.6,24576,8)]:
            r=ranges.Rig(name).params()
            self.assertAlmostEqual(r['shunt']*.001*1.e6,amp/819.2)
            self.assertEqual(round(r['peak']*amp),cap)
            self.assertEqual(r['gear10'],int(gear==10))
            # Independent discrete RL response, in amperes per word.
            R=r['R']+r['shunt']+r['wire']+r['Ron']
            a=math.exp(-R*50./r['L_uH'])
            scale=(519./900.)*r['volts']/r['span']
            self.assertAlmostEqual(scale*r['ki']/32768./R,.31,delta=.0002)
            self.assertAlmostEqual(scale*r['kp']/4096.*(1.-a)/(R*a),.31,delta=.0002)
        with self.assertRaises(Mismatch):ranges.Rig('P',part='small').line()

    def test_matched_revolutions(self):
        for name in ('H','P','arm'):
            r=ranges.Rig(name)
            trace,windows=precision.plan('flip',r,True)
            for code,begin,start,n in windows:
                w=trace.values[start][2]
                self.assertAlmostEqual(w*precision.TICK*n*r.p['gear']*7,2.*math.pi)
                self.assertEqual(start-begin,100)
                self.assertTrue(all(a==-b for a,b,s in trace.values[start:start+n]))
                self.assertLess(abs(w/r.p['speed']-1.),.002)
