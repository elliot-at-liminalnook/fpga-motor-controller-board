import json
import unittest
from unittest.mock import patch

from reve.lab.magnetic_data import FILE,level
from reve.lab import magnetic as m


class MotorTest(unittest.TestCase):
    def setUp(self):
        self.fixtures=json.loads(FILE.read_bytes())['results']['fixtures']

    def test_offsets(self):
        trial=m.challenge()
        self.assertEqual([r[1] for r in trial],[2.5,2.5,2.7])
        self.assertGreater(trial[1][0],3.)
        with self.assertRaises(ValueError):
            level([10,10],[0,1],2.)

    def test_intercepts_and_scale(self):
        points=[]
        for d in [0,-1,-3,-7]:
            xs=[110,230,503]
            ys=[.1+d*.013+w*(.0023+14e-6*d-1.8e-6*d*d) for w in xs]
            points.append(level(xs,ys,d))
        for got,want in zip(m.fit(points),(.0023,14e-6,-1.8e-6),strict=True):
            self.assertAlmostEqual(got,want,places=12)
        with self.assertRaises(ValueError):
            m.fit(points[0:2])
        with self.assertRaises(ValueError):
            m.predict(points,'table',[-7.001])

    def test_fixtures(self):
        for k,z in self.fixtures.items():
            self.assertTrue(m.calibrate(k,z)['matched'])
        z=self.fixtures['hoverboard']
        self.assertEqual(m.calibrate('hoverboard',z)['rejected_levels'],'1')
        self.assertEqual(m.calibrate('hoverboard',z)['fallback'],1)

    def test_holdout_leak(self):
        q=self.fixtures['mj5208']['levels']
        for kind in m.TRAIN:
            def guess(levels):
                return [x['predicted_mWb'] for x in m.score('mj5208',levels,kind)]
            changed=[dict(d,flux_Wb=5,origin_Wb=9,spread=1,delta_V=0) if i in m.HIDDEN
                     else d for i,d in enumerate(q)]
            self.assertEqual(guess(q),guess(changed))
        with patch.dict(m.TRAIN,{'leak':(0,2,5)}):
            with self.assertRaises(ValueError):
                list(m.score('mj5208',q,'leak'))

    def test_spindle_miss_survives(self):
        z=self.fixtures['spindle']['levels']
        r=list(m.score('spindle',z,'curve'))[-1]
        self.assertGreater(abs(r['diff_percent']),15)
        self.assertGreater(abs(r['voltage_gap_mV']),130)
