import csv
import unittest

from reve.lab import motor_screen as ms
from reve.lab import orbit


class Matching(unittest.TestCase):
    def test_work_current(self):
        x=ms.averaged(ms.Spec('H','D50',8,9,'rated inputs'))
        self.assertAlmostEqual(x['peak_A'],34.56/(8*.9*.031))
        self.assertEqual(x['motor_burst'],0)
        p=ms.averaged(ms.Spec('H','M83',8,9,'rated inputs'))
        self.assertAlmostEqual(p['peak_A'],60*.08/.083)
        self.assertEqual(p['free_air'],1)
        self.assertEqual(p['speed_known'],0)
        self.assertAlmostEqual(p['electrical_Hz'],20*96/(2*ms.pi))
        self.assertAlmostEqual(p['change_mA']*.083*.9*8,28.8)
        self.assertGreater(x['peak_copper_W'],8*p['peak_copper_W']*.9)

    def test_direct_only_and_sealed(self):
        for name in ['BW','XM','AK','C100']:
            with self.assertRaises(ValueError):
                ms.Spec('H',name,8,9,'rated inputs')

    def test_identity_independent_source(self):
        for s in ms.specs():
            p=ms.point(s,20,'move')
            v=orbit.inputs(s,20,'move',32,10)
            self.assertAlmostEqual(p.amps,v[6])
            self.assertAlmostEqual(p.axis.Rs,v[2])

    def test_same_delta_opposite_sign(self):
        row=ms.switched((ms.Spec('H','M83',8,9,'rated inputs'),20))
        self.assertGreater(row['fine_real_mA'],10)
        self.assertLess(row['fine_pair_mA'],-28)
        self.assertAlmostEqual(row['step_pair_mA'],row['change_mA'],delta=.03)

    def test_peak_in_time(self):
        sample=ms.switched((ms.Spec('H','M83',10,12,'combined'),15))
        self.assertLess(sample['burst_A'],60.)
        self.assertGreater(sample['burst_seen_A'],76.)
        with (ms.EVIDENCE/'orbits.csv').open() as f:
            values=list(csv.DictReader(f))
        self.assertEqual(len(values),69)
        self.assertLess(max(abs(float(r['mean_delta_mA'])) for r in values),.05)
        self.assertLess(max(abs(float(r['peak_delta_A'])) for r in values),.05)
        self.assertLess(max(abs(float(r['power_balance_mW'])) for r in values),.1)
