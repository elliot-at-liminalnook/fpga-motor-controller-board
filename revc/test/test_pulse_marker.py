import unittest
from fractions import Fraction as F
from dataclasses import replace
from revc import marker_limit as limits,pulse_marker as mark
from revc.held import Mismatch


class Marker(unittest.TestCase):
    def test_delay(self):
        self.assertEqual(mark.PATTERN,tuple((0xe72d8d24>>(2*i))&3 for i in range(16)))
        self.assertEqual(max(map(max,(limits.slips(k) for k in range(1,16)))),3)
        for k in (1,2):
            self.assertEqual(limits.slips(k),(1,)*16)
        self.assertEqual(limits.slips(16),(0,)*16)
        with self.assertRaises(Mismatch):limits.slips(0)

    def test_each_code(self):
        for i,digit in enumerate(mark.PATTERN):
            for period in (3733,3867,4001):
                pair=round((2816-24*digit)*period/8400)
                widths=(400,600,pair-400)
                self.assertEqual(mark.verdict(period,i,7,widths)[0],0)
                self.assertEqual(mark.verdict(period,(i-1)%16,7,widths)[0],2)
                self.assertEqual(mark.verdict(period,i,7,widths),
                                 mark.verdict(period,i,7,(widths[2],521,widths[0])))
                for invalid in (0,3,5,6,8):
                    self.assertEqual(mark.verdict(period,i,invalid,widths),(1,0))
                for value in (0,1335):
                    self.assertEqual(mark.verdict(period,i,7,(400,value,900)),(1,0))
        for period in (3732,4002):
            self.assertEqual(mark.verdict(period,0,7,(400,600,900)),(1,0))

    def test_independent_epoch(self):
        self.assertEqual(mark.interval_clocks(4000.99,.02,603),4000)
        for period,phase in ((3733.01,.98),(3866.666667,.51),(4000.99,.02)):
            cursor=F(str(phase))
            for k in range(1,3201):
                nxt=cursor+F(str(period))
                self.assertEqual(mark.interval_clocks(period,phase,k),int(nxt)-int(cursor))
                cursor=nxt

    def test_capture_budget(self):
        for kind in ('marker','direct'):
            self.assertGreater(limits.bound(kind,6,3)['reserve'],0)
            self.assertLess(limits.bound(kind,8)['reserve'],0)
            self.assertLess(limits.bound(kind,6,100,8)['reserve'],0)
            self.assertGreater(limits.bound(kind,6,100,32)['reserve'],0)
            with self.assertRaises(Mismatch):limits.bound(kind,6,-1)
        self.assertGreater(F(24*3733,8400),2*limits.bound('marker',6)['limit'])

    def test_constrains_stimuli(self):
        jobs=list(mark.trials())
        self.assertEqual(len(jobs),151)
        self.assertEqual(sum(bool(x.delay or x.fault!='ok') for x in jobs),63)
        for values in (dict(delay=17),dict(mask=8),dict(start=1),dict(fault='unseen'),
                       dict(interval=3732),dict(phase=1.),dict(division=8)):
            with self.assertRaises(Mismatch):replace(jobs[0],**values).line()
