"""Require a measured benefit and retain both surviving trip mechanisms."""
import unittest
from revc.held import EVIDENCE,table,Mismatch
from revc.drive import Power


class SweptDrive(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        raw=table((EVIDENCE/'sweep.csv').read_bytes())
        cls.data={(r['variant'],r['case'],r['axis']):r for r in raw}
        if len(raw)!=len(cls.data) or not raw:
            raise ValueError("Missing or duplicate experiment")

    def test_actual_limits(self):
        for a in 'AB':
            capped=self.data['limited','capped',a]
            self.assertEqual(capped['result'],'command clipped')
            self.assertEqual(abs(float(capped['accepted_extreme_A'])),60.)
            self.assertEqual(abs(float(capped['limited_extreme_A'])),30.)
            self.assertAlmostEqual(abs(float(capped['q_A'])),30.,delta=.02)

    def test_saturation_and_real_trip(self):
        for a in 'AB':
            original=self.data['s16','rotate2',a]
            corrected=self.data['m2','rotate2',a]
            self.assertEqual(original['result'],'stopped')
            self.assertEqual(corrected['result'],'continued')
            self.assertAlmostEqual(abs(float(corrected['q_A'])),60.,delta=.02)
            self.assertLess(float(corrected['max_phase_A']),63.)
            for case in ['early55','low_L','rotate0','worst_hold']:
                trip=self.data['m2',case,a]
                self.assertEqual(trip['result'],'stopped')
                self.assertGreater(float(trip['first_trip_us']),0.)
                self.assertFalse(trip['q_A'])

    def test_held_angle(self):
        for a in 'AB':
            x=self.data['m2','hold1',a]
            y=self.data['m2','worst_angle',a]
            self.assertGreater(float(y['max_phase_A'])-float(x['max_phase_A']),6.)

    def test_bad_configuration(self):
        for spec in (Power('invalid',mult=0),Power('invalid',ceiling=72)):
            with self.assertRaises(Mismatch):
                spec.verify()
