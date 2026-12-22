"""Protect closed-loop scores, numerical limits and counterexamples."""
import unittest
from dataclasses import replace
import json
import numpy as np

from .test_balance import EVIDENCE,manifest,rows,Counter
from ..lab import rock,height_control as k


def validate(test,*names):
    for s in names:
        receipt=json.loads((EVIDENCE/(s+'.json')).read_text())
        for what in ('inputs','outputs'):
            test.assertEqual(receipt[what],manifest(receipt[what]),s+' '+what)


class Installation(unittest.TestCase):
    def test_ambiguity_and_missing_samples(self):
        m,_=rock.ground('development',8304,'tall')
        honest=rock.observation('development',8304,m,'tall')
        corrupt=rock.observation('development',8304,m,'slip')
        # Both have exactly the same gyroscope and accelerometer.
        np.testing.assert_array_equal(honest.rad_s,corrupt.rad_s)
        np.testing.assert_array_equal(honest.forward,corrupt.forward)
        a,b=map(rock.z.height,(honest,corrupt))
        self.assertAlmostEqual(a.lever,m.lever,delta=.004)
        self.assertAlmostEqual(a.lever-b.lever,.115,delta=.004)
        self.assertFalse(a.warning() or b.warning())
        for row in (replace(honest,valid=False),
                    replace(honest,counts=np.roll(honest.counts,10)),
                    replace(honest,clock=np.roll(honest.clock,10)),
                    replace(honest,rad_s=honest.rad_s[:-4]),
                    replace(honest,forward=np.full_like(honest.forward,np.nan))):
            with self.assertRaises(rock.identify.Refusal):rock.z.height(row)

    def test_slow_fusion_and_measurement_conflict(self):
        validate(self,'height','mount_selection','mount_challenge')
        source=rows('mount_selection-cases')
        self.assertEqual(set(map(int,(x['index'] for x in source))),set(k.SELECT))
        self.assertEqual(len(source),896)
        totals=rows('mount_selection-ranked')
        self.assertEqual(len(totals),14)
        def rank(v):
            dur=[float(v[name]) for name in ['max_m','mean_J','max_error']]
            return -int(v['passes']),*dur,v['law']
        self.assertEqual(min(totals,key=rank)['law'],'fixed_0.34_0.6')
        self.assertEqual(sum(x['passes']=='64' for x in totals),8)
        data=rows('mount_challenge-cases')
        self.assertEqual(len(data),3072)
        self.assertEqual({int(x['index']) for x in data},set(k.CHALLENGE))
        self.assertFalse(set(k.CHALLENGE)&set(k.SELECT))
        for label in ('chosen','gyro','ruler'):
            observed=[x for x in data if x['law']==label]
            self.assertEqual(Counter(x['outcome'] for x in observed),{'pass':383,'traction':1})
            for x in observed:
                if x['outcome']=='traction':
                    self.assertEqual((x['case'],x['index']),('collision','8354'))
                    self.assertGreater(float(x['friction_required']),float(x['grip']))
        for law,yes,no in [('estimate',8,0),('cross_check',0,32)]:
            observed=[x for x in data if x['law']==law and x['case']=='slip']
            self.assertEqual(sum(x['passed']=='1' for x in observed),yes)
            self.assertEqual(sum(x['refused']=='1' for x in observed),no)


class LoadedWheel(unittest.TestCase):
    def test_same_command_different_magnetic_model(self):
        validate(self,'rotary','wheel_feedback','wheel_limit')
        runs=rows('rotary-match')
        self.assertEqual(len(runs),16)
        self.assertEqual(sum(int(v['carrier_codes']) for v in runs),95040)
        self.assertEqual(sum(int(v['errors']) for v in runs),0)
        self.assertLess(max(float(v['field_difference']) for v in runs),2.e-15)
        self.assertLess(max(float(v['torque_Nm']) for v in runs),1.e-12)

    def test_unqualified_speed_and_slip_boundary(self):
        results=rows('wheel_feedback-results')
        self.assertEqual(len(results),126)
        delta=rows('wheel_feedback-differences')
        self.assertEqual(len(delta),86)
        self.assertTrue(all(x['feedback']==x['coarse'] for x in delta))
        for s in ('reduced','S','I'):
            group=[x for x in results if x['model']==s and x['accel']=='1']
            self.assertEqual(len(group),40)
            self.assertEqual(sum(x['passed']=='1' for x in group),39)
            self.assertEqual([x['estimator'] for x in group if
                  x['above_rated']=='1' and x['passed']=='1'],['offset'])
        for x in results:
            self.assertLess(float(x['floor_mu']),float(x['friction_required'])+1.e-6)
            self.assertGreater(float(x['grip']),float(x['cap_mean_mu']))
            self.assertLess(float(x['shaft_gap_J']),.006)
            self.assertEqual(x['reduced_delta_A']=='',x['model']!='reduced')
            self.assertEqual(x['peak_torque_excess_Nm']=='',x['model']=='reduced')

    def test_mechanical_step_and_installation(self):
        history=rows('wheel_limit-study')
        base=rows('wheel_feedback-results')
        self.assertEqual(len(history),44)
        for x in history:
            self.assertLess(float(x['impulse_Nm']),1.e-12)
            if x['scenario']=='original':
                self.assertEqual(x['passed'],str(int(x['estimator']=='offset')))
            if x['slots']=='1':
                original=next(y for y in base if y['scenario']=='force' and all(
                    x[k]==y[k] for k in ('index','estimator','model')))
                for k in ('peak_deg','drive_J','winding_J'):
                    self.assertAlmostEqual(float(x[k]),float(original[k]),delta=1.e-8)
            if x['scenario']=='load-1':self.assertEqual(x['passed'],'1')
            if x['scenario']=='mount1':self.assertEqual(x['passed'],'0')
