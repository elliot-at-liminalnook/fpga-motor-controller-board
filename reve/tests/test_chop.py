"""Keep true peaks and grip success independent. One changed pulse may suffice."""
import unittest
from .test_balance import rows
from .test_brush import matches


class CurrentTiming(unittest.TestCase):
    def test_analytic_time(self):
        m=matches(self,'chop_time')
        cuts=rows('chop_time-crossings')
        self.assertEqual(sum(int(a['cases']) for a in cuts),22680)
        self.assertEqual(m['n'],22680)
        self.assertLess(max(float(a['error_ns']) for a in cuts),1.e-5)
        self.assertEqual(int(cuts[0]['cuts']),0)
        self.assertTrue(all(int(a['cuts'])>0 for a in cuts[1:]))

    def test_per_grasp(self):
        cases=[('chop_selection',80),('chop_challenge',200),('chop_confirmation',38),
               ('interrupt_selection',300),('interrupt_confirmation',253),
               ('series_selection',200),('series_confirmation',396)]
        for stem,n in cases:
            m=matches(self,stem)
            if stem=='chop_selection':self.assertEqual(m['nominations'],['r4120','x660'])
            if stem=='interrupt_selection':self.assertEqual(m['picks'],['r4990','x540'])
            if stem=='series_selection':self.assertEqual(m['selected'],'r4530_2')
            a=rows(stem+'-grips')
            enabled={(q['page'],q['pair']) for q in rows(stem+'-roster') if int(q['ready'])}
            self.assertEqual({(q['page'],q['pair']) for q in a},enabled)
            self.assertEqual(len(a),n)
            for q in a:
                self.assertEqual(int(float(q['pulses'])),896000)
                actual=max(float(q['cut_A']),float(q['control_A']))
                self.assertEqual(actual,float(q['physical_A']))
                self.assertEqual(actual>.75,bool(int(q['over'])))
                if 'invalid' in q:
                    denied=any(int(q[v]) for v in ('false','over','over_force','gated','trip'))
                    denied|=not int(q['control_valid'])
                    self.assertEqual(bool(int(q['invalid'])),denied)
                    label='passed' if 'passed' in q else 'credit'
                    self.assertEqual(bool(int(q[label])),int(q['correct']) and not denied)
                self.assertLessEqual(float(q['limited']),float(q['enabled']))
                self.assertGreaterEqual(float(q['time_removed_s']),0.)

    def test_adverse_devices(self):
        data=rows('interrupt_confirmation-grips')
        self.assertEqual(sum(int(t['over']) for t in data if t['device']=='r4990'),3)
        other=[t for t in data if t['device']=='x540']
        self.assertEqual(len(other),115)
        self.assertEqual(sum(int(t['over']) for t in other),0)
        a=[t for t in rows('series_confirmation-grips') if t['device']=='r4530_2']
        self.assertEqual(len(a),132)
        self.assertEqual(sum(int(t['over']) for t in a),0)
        self.assertEqual(sum(int(t['passed']) for t in a if t['stress']=='same'),1)

    def test_return_to_same_three(self):
        matches(self,'rechop')
        a=rows('rechop-tests')
        self.assertEqual(len(a),36)
        for t in a:
            danger=(t['setting']=='r4990' or t['setting']=='r4530' and float(t['extra_us'])>0.)
            self.assertEqual(bool(int(t['over'])),danger)
            self.assertEqual(danger,float(t['physical_A'])>.75)
