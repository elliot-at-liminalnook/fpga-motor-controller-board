import csv
import json
import unittest
from ..lab.records import EVIDENCE,manifest
from ..lab import approval
from ..lab.retreat import cases as retreat_cases
from ..lab.thresholds import cases as early_cases
from ..lab.pad_check import cases as damping_cases
from ..lab.compliance import cases as main_cases


def rows(name):
    with (EVIDENCE/(name+'-cases.csv')).open() as f:return list(csv.DictReader(f))


class Approaches(unittest.TestCase):
    def test_release_and_conservation(self):
        for name,choices,n in [('compliance',main_cases,72),('pad',damping_cases,48),
                               ('retreat',retreat_cases,72),('thresholds',early_cases,40)]:
            r=rows(name)
            self.assertEqual(len(r),n)
            info=json.loads((EVIDENCE/(name+'.json')).read_text())
            for group in ['inputs','outputs']:self.assertEqual(info[group],manifest(info[group]))
            self.assertEqual(len(info['results']['history']),n)
            for k,v in zip(choices(),r,strict=True):
                self.assertEqual((float(v['height_mm']),float(v['spring_Nmm'])*1000,int(v['stroke_mm']),
                                  v['case'],v['variation']),(k[1],k[3],k[4],k[-2],k[-1]))
                self.assertLess(float(v['balance_mJ']),.05)
                self.assertLessEqual(float(v['pad_mm']),float(v['stroke_mm']))
                stop=int(v['trip'])
                if stop>=0:
                    self.assertEqual(int(v['cut']),stop+2)
                    self.assertEqual(int(v['complete']),0)
                else:
                    self.assertLessEqual(abs(int(v['reported'])-int(v['witness'])),10)
                if int(v['complete']):
                    self.assertGreaterEqual(int(v['reported']),int(v['first_touch']))
                    self.assertGreaterEqual(int(v['first_touch']),0)
                    self.assertEqual(int(v['bottom']),0)
                    self.assertLessEqual(float(v['final_N']),1.)
                if int(v['discrepancy']) in (3,4):
                    self.assertEqual(stop-max(int(v['reported']),int(v['witness'])),10)

    def test_contact_mechanics(self):
        r=rows('compliance')
        for profile,success in [('slow',6),('sweep',0),('fast',2)]:
            s=[t for t in r if t['profile']==profile and t['stroke_mm']=='6']
            self.assertEqual(sum(int(x['complete']) for x in s),success)
            for t in s:
                # Equivalent energy in two physical springs.
                clearance=float(t['peak_depth_mm'])
                wall=float(t['wall_Nmm'])
                pad=min(clearance/(1+2/wall),6.)
                self.assertAlmostEqual(pad,float(t['pad_mm']),7)
                force=float(t['energy_peak_N'])
                elastic=min(force/2,6)
                self.assertAlmostEqual(float(t['hit_mJ']),.5*force**2/wall+elastic**2,6)
            if profile=='fast':self.assertEqual(sum(int(t['bottom']) for t in s),3)

    def test_diagnosis_and_selection(self):
        s=rows('retreat')
        self.assertEqual(sum(int(t['replayed']) for t in s),12)
        self.assertEqual(sum(bool(int(t['H_flags'])) for t in s),13)
        for t in s:
            self.assertEqual(int(t['tol']),2548)
            if int(t['H_flags']):
                self.assertTrue(int(t['H_flags'])&512)
                self.assertEqual(t['H_first'],t['trip'])
                self.assertEqual(t['H_sensor_first'],t['trip'])
                self.assertGreater(int(t['H_sensor_peak']),2548)
        self.assertEqual(approval.choose(),('2','1.1'))
        self.assertEqual([sum(int(t['complete']) for t in rows('thresholds')
            if '_base_' in t['variation'] and float(t['hand_N'])==k) for k in [1,1.1,2]],[11,12,3])
