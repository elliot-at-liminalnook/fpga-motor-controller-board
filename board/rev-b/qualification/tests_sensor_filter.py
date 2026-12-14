"""Tests for the unfitted second regulator comparison."""
import unittest

from sensor_filter import budget,window,static,transient,OUT,read,CAPS,SCALE


class Filter(unittest.TestCase):
    def test_sloping_capacitance(self):
        spec={'coefficient':'X7R','tolerance':'10%','DC_limit_V':8,'nominal':1.e-6}
        line={'x_V':[0.,2.,4.,8.],'fraction':[1.,.75,.5,0.]}
        c,q=window(1.,5.,['a','a'],{'a':line},{'a':spec})
        self.assertAlmostEqual(c,.75)
        self.assertAlmostEqual(q,5.)
        with self.assertRaises((ValueError,AssertionError)):
            window(1.,8.1,['a'],{'a':line},{'a':spec})

    def test_charge_steps(self):
        self.assertEqual(budget(10.,14.,5.,4.,1.,3.),(1.,2.))
        self.assertEqual(budget(10.,14.,5.,4.,4.,3.),(1.,0.))
        with self.assertRaises(ValueError):
            budget(0.,14.,5.,4.,1.,3.)

    def test_duty_and_fault_are_separate(self):
        sheets=[read(OUT/'live'/(k+'.json')) for k in ('bias-curves','chip-sources')]
        a,b,c=[static(33.,cap,*sheets) for cap in CAPS]
        self.assertLess(a['c_gap_uF'],.05)
        self.assertGreater(b['c_gap_uF'],1.)
        self.assertAlmostEqual(b['input_low_V'],4.75-.00885*33.*1.02)
        self.assertGreater(b['sudden_step_mA'],100.)
        self.assertLess(b['fault_Tj_at85_C'],125.)
        self.assertGreater(c['cold_total_uC'],b['cold_total_uC'])
        self.assertLess(static(56.,CAPS[1],*sheets)['line_margin_mV'],0.)
        base=transient(33.,b['fault_V'],[CAPS[1]],*sheets)
        worse=transient(33.,25.,[CAPS[1]],*sheets)
        self.assertLess(worse['to65_us'],base['to65_us'])
        self.assertGreater(base['to65_us'],base['to55_us'])
        self.assertGreater(base['to55_us'],0.)


if __name__=='__main__':
    unittest.main()
