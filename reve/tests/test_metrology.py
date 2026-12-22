"""Angle integration, zero return and calibration information boundaries."""
from dataclasses import replace
import unittest
import numpy as np
from scipy.integrate import quad

from ..lab import moment as v
from ..controller.identify import Refusal
from .test_balance import EVIDENCE,manifest,rows,json


class Scale(unittest.TestCase):
    def setUp(self):
        self.sample=v.j.Setting('H',condition='small')
        self.g,self.a,self.arm,self.ref,self.values,_=v.installation(self.sample,'paired',
                                                               'challenge',8803,2)

    def test_integrate_horizontal(self):
        for k in ('paired','bent','gravity'):
            _,u,_=v.stage(self.sample,k,'challenge',8805)
            for x in (0.,-.9,70.,-140.,142.):
                q,bend=v.distance(x,u)
                slope=u.pitch-u.tilt*np.sign(x)
                # Separate expression of an Euler-Bernoulli beam under load.
                def horizontal(t):
                    local=t*(abs(x)-t/2.)*u.force/(u.spring*(20.*u.height**3)/12.)
                    return np.cos(slope-np.sign(x)*local)
                expected=quad(horizontal,0.,abs(x))[0]*np.sign(x)
                self.assertLess(abs(q-expected),2.e-6)

    def test_center_error_and_force_are_distinct(self):
        initial=self.g
        s=replace(self.arm,center=2.3)
        readings,_=v.generate(self.sample,self.a,s,'challenge',8803,2)
        new=v.host.fit(self.ref,readings)
        self.assertLess(abs(new.slope-initial.slope),5.e-6)
        self.assertGreater(abs(new.single-initial.single),.006)
        self.assertAlmostEqual(new.displacement_mm,-2.3,delta=.03)
        self.assertAlmostEqual(initial.apply(initial.zero),0.)
        # Imposed uncertainty must follow the known reference,
        # including a declaration that makes the grade impossible.
        wrong=v.host.fit(replace(self.ref,force_uncertainty=.012),readings)
        self.assertGreater(wrong.allowance,.012)
        self.assertTrue(wrong.issues)
        self.assertEqual(wrong.slope,new.slope)

    def test_verification_and_freshness(self):
        for ref in (replace(self.ref,anchored=False),replace(self.ref,force_checked=False),
                    replace(self.ref,span_mm=np.nan),replace(self.ref,weight_N=-10.),
                    replace(self.ref,position_mm=-.1)):
            with self.assertRaises(Refusal):v.host.fit(ref,self.values)
        bad=self.values.mounted.copy()
        bad[5]=bad[5,1]
        for data in (replace(self.values,mounted=bad),replace(self.values,pose=v.host.LEVELS[1:]),
                     replace(self.values,mounted=-self.values.mounted),replace(self.values,clear=False),
                     replace(self.values,fresh=False),replace(self.values,empty_before=np.ones(6))):
            with self.assertRaises(Refusal):v.host.fit(self.ref,data)

    def test_analytical_counterexample(self):
        bad=rows('moment-alias')
        self.assertEqual(len(bad),4)
        self.assertEqual({u['task'] for u in bad if float(u['points_pct'])>50.},{'H'})
        self.assertGreater(float(bad[-1]['points_pct']),500.)

    def test_scope_and_blind_modes(self):
        source=json.loads((EVIDENCE/'moment.json').read_text())
        for k in ('inputs','outputs'):self.assertEqual(manifest(source[k]),source[k])
        all_data=rows('moment-static')
        self.assertEqual(len(all_data),4352)
        for case in rows('moment-risk'):
            a=[r for r in all_data if (r['method'],r['task'])==(case['method'],case['task'])]
            self.assertEqual(len(a),128)
            self.assertEqual(sum(int(r['usable']) for r in a),int(case['suggested']))
            self.assertEqual(sum(int(r['usable']) and float(r['pair'])>50. for r in a),int(case['fail']))
            if case['method']=='paired':
                self.assertEqual(int(case['paired']),128)
                self.assertLess(int(case['single']),35)
                self.assertEqual(int(case['suggested']),128)
            if case['method']=='biased':
                self.assertEqual(int(case['fail']),128)
            if case['method'] in ('undersized','declared','zero'):
                self.assertEqual(int(case['suggested']),0)
