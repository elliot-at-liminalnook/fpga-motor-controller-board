import csv
import json
import math
import unittest

from revc import influence as s
from revc.held import Mismatch


class InfluenceTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.study=json.loads(s.canonical(s.cases()))

    def test_documented_reference(self):
        errors=s.check_references(self.study)
        self.assertEqual(len(errors),16)
        self.assertLess(max(errors.values()),.00001)

    def test_corrupted_reference(self):
        c=s.joint(12,True)
        c['peak_A']=60.
        with self.assertRaises(Mismatch):s.check_references({'incorrect gear':c})

    def test_current_domain(self):
        c=s.source(9,12,'P50B')
        c['ranges']['reserve_A'][1]=151.
        with self.assertRaises(ValueError):s.worker.margins(c,s.worker.extremes(c))

    def test_motor_speed_domain(self):
        c=s.disconnected(9,12,True)
        c['ranges']['rad_s'][1]=48.
        with self.assertRaises(ValueError):s.worker.margins(c,s.worker.extremes(c))

    def test_corner_versus_baseline(self):
        for key in ('island_9s_g12_ordinary','x1_10s_g8','joint_g12_slow'):
            c=self.study[key]
            self.assertGreater(c['recorded'],0.)
            self.assertLess(min(s.worker.margins(c,s.worker.extremes(c))),0.)

    def test_stationary_corners(self):
        k=s.angular_check(self.study['x1_10s_g8'])
        self.assertEqual(k['corners'],64)
        self.assertEqual(k['angles_deg'],[254,255])
        self.assertLess(k['max_diff_K'],.006)

    def test_ishigami_terms(self):
        main,total=s.control()
        self.assertAlmostEqual(main[1],total[1])
        self.assertAlmostEqual(main.sum()+total[2],1.)
        self.assertAlmostEqual(total[2],.243684,places=6)
        self.assertAlmostEqual(s.worker.ishigami({},dict(a=math.pi/2,b=math.pi/2,c=1)),8.1)

    def test_seeded_study(self):
        with (s.EVIDENCE/'influence.csv').open() as f:
            rows={r['case']:r for r in csv.DictReader(f)}
        self.assertEqual(set(rows),set(self.study))
        for r in rows.values():
            self.assertIn(r['convergence'],('overlap','distinct'))
            self.assertLess(float(r['maximum_change']),.03)
        self.assertEqual(rows['joint_g12_fast']['largest'],'load_J')
        self.assertEqual(rows['island_9s_g12_forced']['largest'],'rad_s')
        self.assertEqual(rows['island_9s_g12_ordinary']['largest'],'trip_V')
        self.assertEqual(rows['source_9s_g12_P50B']['largest'],'removed')
