"""Distinguish cold gain, offset, drift, path spread and stale data."""
from copy import deepcopy
import unittest

from phase_trim import (Transfer,fixture,model,score,response,connections,PHASES,
                        COMPONENTS,PATHS,TEMP,LIVE,read,geometries,evaluate)


class Calibration(unittest.TestCase):
    def test_known_bipolar(self):
        real=Transfer(518.,-70.)
        self.assertEqual(fixture([real]),real)
        for a in (-60.,-.05,0.,12.):
            self.assertAlmostEqual(real.decode(real.voltage(a)),a)
        with self.assertRaises(ValueError):
            Transfer(-518.,0.).decode(100.)

    def test_return_and_differential_loading(self):
        t=response(0.,25.,'contact',-1.)
        self.assertAlmostEqual(t.voltage(0.),-4900./4920.)
        self.assertAlmostEqual(t.gain,500.*4900./4920.)
        self.assertGreater(response(30.,25.,'contact').gain,500.)

    def test_midpoint_cannot_train_its_own_slope(self):
        sample={(v,k):Transfer(500.+v+.5*(k=='upper'),v-10.) for v in TEMP for k in PATHS}
        base=model(sample,'upper',60.,'endpoints')
        sample[60.,'upper']=Transfer(700.,350.)
        self.assertEqual(model(sample,'upper',60.,'endpoints'),base)
        self.assertEqual(base,Transfer(560.25,50.))
        self.assertEqual(model(sample,'upper',60.,'paths'),Transfer(560.5,50.))
        self.assertEqual(model(sample,'upper',60.,'sensor_high'),Transfer(570.25,60.))
        self.assertEqual(model(sample,'upper',60.,'zero_at_test'),Transfer(560.25,350.))
        self.assertEqual(model(sample,'upper',60.,'cold'),Transfer(520.25,10.))

    def test_undetected_curve_when_only_endpoints_are_used(self):
        samples={(t,p):response(20.,t,'curved') for t in TEMP for p in PATHS}
        def test(t):
            return {z['strategy']:z for z in score('AU','reference','curved','lower',t,samples)}
        self.assertTrue(test(20.)['endpoints']['passes_static'])
        self.assertTrue(test(100.)['endpoints']['passes_static'])
        self.assertFalse(test(60.)['endpoints']['passes_static'])
        self.assertGreater(test(60.)['endpoints']['zero_mA'],100.)
        self.assertAlmostEqual(test(60.)['zero_at_test']['zero_mA'],0.)

    def test_pin_swap_or_omission_fails(self):
        p=read(LIVE/'board.json')
        for leg in PHASES:
            refs=connections(leg,p)
            self.assertEqual(set(refs),set(COMPONENTS))
        ref=connections('AU',p)['MOD']
        bad=deepcopy(p[ref])
        plus,minus=[v for v in bad['pads'] if v['pin'] in ('2','3')]
        plus['net'],minus['net']=minus['net'],plus['net']
        with self.assertRaises(ValueError):
            connections('AU',dict(p,**{ref:bad}))
        bad=dict(p[ref],dnp=True)
        with self.assertRaises(ValueError):
            connections('AU',dict(p,**{ref:bad}))

    def test_missing_or_duplicated_point(self):
        raw=[dict(leg=k,temperature_C=t,path=a,geometry=g.label,difference_uOhm=.4,fine_uOhm=30.)
             for k in PHASES for g in geometries() for t in TEMP for a in PATHS]
        for trial in (raw[1:],raw+[raw[0]],raw[:-1]+[dict(raw[-1],difference_uOhm=1.1)]):
            with self.assertRaises(ValueError):
                list(evaluate(trial,dict.fromkeys(PHASES,0.)))


if __name__=='__main__':
    unittest.main()
