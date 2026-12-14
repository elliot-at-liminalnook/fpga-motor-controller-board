import unittest
from dataclasses import replace
from revc.held import Mismatch
from revc.trip import Path,VARIANTS,HALL,MODULE,EXT,limits,maximum,slope,resistive_width


class TripTest(unittest.TestCase):
    def test_straight_line(self):
        # Exact 10 mV/A transducer, 1 us lag. A threshold at 68 A
        # becomes a 72 A peak on a ramp at 4 A/us.
        p=Path('linear',0,0,10.,1.,reference=0,propagation=0,comparator=0,overdrive=0)
        r=limits(p,62.,72.,4.,veto_us=0)
        self.assertEqual((r['lower_A'],r['upper_A'],r['extra_disturbance_mV']),(62,68,30))
        self.assertEqual(maximum(p,68,4.,veto_us=0),(68,72))
        self.assertEqual(limits(p,62.,72.,4.,spike_mv=30,veto_us=0)['width_A'],0.)
        q=replace(p,overdrive=10.)
        self.assertEqual(maximum(q,68.,4.,veto_us=0),(68,73))
        self.assertEqual(slope(60.,10.,0.),4.)
        self.assertAlmostEqual(slope(50.4,8.8,12.),4.4)

    def test_threshold_inversion(self):
        for p in VARIANTS:
            with self.subTest(p.name):
                r=limits(p,62.,72.,4.,10.,reverse=5.)
                self.assertAlmostEqual(maximum(p,r['lower_A'],4.,10.,reverse=5.)[0],62.)
                self.assertAlmostEqual(maximum(p,r['upper_A'],4.,10.,reverse=5.)[1],72.)
                if r['width_A']>0:
                    self.assertAlmostEqual(limits(p,62.,72.,4.,10.+r['extra_disturbance_mV'],
                                                  reverse=5.)['width_A'],0.)

    def test_reverse_slew(self):
        q=replace(EXT,mismatch=.2,extra_lead=.2)
        base=limits(EXT,62.,72.,4.)
        r=limits(q,62.,72.,4.,reverse=5.)
        self.assertAlmostEqual(r['dynamic_budget_A']-base['dynamic_budget_A'],1.)
        self.assertGreater(r['lower_A'],base['lower_A']+.8)
        self.assertEqual(resistive_width(q,r,4.,8.8,.039,72.),'')

    def test_no_timing_can_resolve_tolerance(self):
        for p in VARIANTS[:2]:
            self.assertEqual(limits(p,62.,72.,0.)['result'],'static conflict')
            self.assertEqual(limits(p,52.,72.,0.)['result'],'timing or overdrive gap')

    def test_hold_and_ramp(self):
        p=replace(EXT,lag=1.16)
        r=limits(p,62.,72.,4.4)
        self.assertGreater(limits(EXT,62.,72.,4.4)['width_A'],4.)
        self.assertLess(r['width_A'],0.)
        width=resistive_width(p,r,4.4,8.8,.039,72.)
        self.assertTrue(.11<width<.12)
        threshold=width+r['lower_A']
        # Integrate dI/dt = 4.4 - 0.039 I / 8.8 from the comparator crossing.
        dt=r['delay_us']/10000.
        current=maximum(p,threshold,0.)[1]
        for _ in range(10000):
            current+=dt*(4.4-.039*current/8.8)
        self.assertAlmostEqual(current,72.,delta=.00001)

    def test_high_current_gain(self):
        # TI INA790A 5 A maximum misses even the 50 A row. Envelope
        # outside the tabulated range remains an extrapolation.
        self.assertGreaterEqual(MODULE.gain_error,.00725+.0035)
        self.assertGreaterEqual(MODULE.gain_error,.0035+.0035+72**2*1.5e-6)

    def test_nonphysical(self):
        for p in [replace(HALL,reference=1.),replace(MODULE,mV_A=0),
                  replace(HALL,extra_lead=.2),replace(MODULE,gain_error=-.1)]:
            with self.assertRaises(Mismatch):
                limits(p,62,72,4.4)
        with self.assertRaises(Mismatch):
            limits(HALL,62,72,4.4,reverse=4.)
        with self.assertRaises(Mismatch):
            slope(60,0,5)
