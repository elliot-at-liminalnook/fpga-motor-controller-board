import csv
import unittest
import json

import numpy as np

from reve.controller import identify,thermal,station
from reve.lab import voltage,thermal_trim as lab
from reve.lab.records import EVIDENCE,digest


class HotShunt(unittest.TestCase):
    def test_ratio_limit(self):
        theta=2*np.pi*np.arange(719)/719
        direction=np.cos(theta[:,None]-2*np.pi*np.arange(3)/3)
        for job in ('P','H'):
            rule=lab.bound(job)
            delta=rule['allowed_K']*rule['ppm_per_K']*1e-6
            observed=rule['full_A']*direction*[1+delta,1.,1.]
            projection=np.sum(observed*direction,axis=1)*2./3
            self.assertAlmostEqual(np.std(projection),
                      lab.PLAN['signed_phase_peak_A'][job]['band_noise_A'],places=13)

    def test_disallow_missing_or_extrapolated_temperature(self):
        profile=station.Estimate(tuple(voltage.neutral()),np.ones(3),None)
        high=station.Estimate(tuple(voltage.neutral()),np.ones(3)*1.006,None)
        for sensor in [None,[10,12],[3,20,10],[50,50,42],[-2,23,23],[21,18,np.nan]]:
            with self.assertRaises(identify.Refusal):
                thermal.between(profile,high,23.,sensor)
        out=thermal.between(profile,high,25.,[22.,29.,25.])
        np.testing.assert_allclose(out.slopes,[1.0022,1.0029,1.0025])

    def test_evidence(self):
        stamp=json.loads((EVIDENCE/'thermal-trim.json').read_text())
        for group in ('inputs','outputs'):
            for path,d in stamp[group].items():self.assertEqual(digest(path),d)
        with open(EVIDENCE/'thermal-trim.csv') as f:
            rows=list(csv.DictReader(f))
        self.assertEqual(len(rows),30)
        for r in rows:self.assertEqual(int(r['trials']),72)
        worst=[r for r in rows if r['model']=='H' and float(r['extra_K'])==15.]
        self.assertEqual(len(worst),3)
        self.assertTrue(any(int(r['miss_band'])>0 for r in worst))
