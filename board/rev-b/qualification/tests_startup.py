"""Run with the current design observations, including deliberately damaged copies."""
from copy import deepcopy
import unittest

import startup as s


class Configuration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts=s.read(s.LIVE/'board.json')

    def test_intact(self):
        actual=s.inputs(self.parts)
        self.assertEqual(26,len(actual))
        self.assertEqual(12,sum(p.family=='PWM' for p in actual))
        self.assertEqual(25,sum(bool(p.port) for p in actual))
        self.assertEqual(8,sum(p.int_pd for p in actual))

    def test_incorrect_straps_and_open_returns(self):
        for key,field,value in [('R2415','mpn','RC0603FR-0710KL'),('R2408','dnp',True),
                                ('R2623','dnp',True),('R2618','dnp',True),('U1503','mpn','bad'),
                                ('U2601','dnp',True),('R904','mpn','RT0603BRD0710KL')]:
            defective=dict(self.parts)
            defective[key]=dict(defective[key],**{field:value})
            with self.subTest(key=key),self.assertRaises(ValueError):
                s.inputs(defective)

    def test_polarity_or_port_change(self):
        for key,pin,net in [('R126','2','3V3'),('U1501','4','3V3'),('U1501','5','5V'),
                            ('U1506','1','AU_PWMH'),('J2502','33','TX_EN'),('U2401','22','TX_D0')]:
            defective=dict(self.parts)
            defective[key]=deepcopy(defective[key])
            pad,=[p for p in defective[key]['pads'] if p['pin']==pin]
            pad['net']=net
            with self.subTest(key=key),self.assertRaises(ValueError):
                s.inputs(defective)

    def test_external_and_internal_pull_interact(self):
        self.assertAlmostEqual(s.level(2.,0.,150.,10.),310.)
        self.assertAlmostEqual(s.level(2.,2.,150.,10.),155.)
        self.assertGreater(s.level(4.7*s.RES_HIGH,0.,175.,0.),800.)
        self.assertLess(s.level(4.7*s.RES_HIGH,13.,175.,0.),800.)
        self.assertGreater(s.level(2.49*s.RES_HIGH,13.,425.,0.),600.)
        with self.assertRaises(ValueError):
            s.level(0.,0.,175.,0.)

    def test_boot_ramp_and_faults_are_distinct(self):
        self.assertAlmostEqual(s.FALL,3116.05)
        self.assertAlmostEqual(s.RISE,3193.95125)
        self.assertAlmostEqual(s.ADDITIVE,3192.8)
        self.assertLess(s.reset_sink(3465.,3465.,400.),1000.)
        self.assertGreater(s.reset_sink(3465.,3465.,400.,module=410.),1000.)
        self.assertGreater(s.reset_sink(1799.,1799.,300.),400.)
        self.assertLess(s.reset_sink(1799.,1799.,300.,module=0.),400.)
        r=s.timing(3250.,530.)
        self.assertGreater(r['clock_setup_margin_us'],6900.)
        self.assertGreater(r['access_no_lag_us'],50000.)
        self.assertIsNone(s.timing(3193.,530.)['last_release_us'])
        self.assertLess(s.timing(3250.,450.)['linear_ramp_margin_us'],0.)
        with self.assertRaises(ValueError):
            s.timing(2900.,1300.)

    def test_documented_pair_includes_installed_resistors(self):
        self.assertAlmostEqual(s.predicted(56.2,10.2,0.,0.,0),3254.9019607843)
        self.assertLess(s.predicted(56.2,10.2,0.,0.,-1),s.predicted(55.6,10.,0.,0.,-1))


if __name__=='__main__':
    unittest.main()
