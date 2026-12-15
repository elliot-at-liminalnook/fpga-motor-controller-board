"""A longer observation must contain the original interval at the original resolution."""
import unittest
from revc import horizon as h
from revc.held import Mismatch


def trial(**changes):
    row=dict(case='base_slow',source='standard',at_ms=189.05,step_us=4,stored_J=.916,crack_J=0.,
             window_ms=120.,peak_after_ms=105.,hand_motion_mm=20.,hand_rise_mm=0.,hand_drop_mm=18.,
             H_motion_deg=2.,arm_motion_deg=3.,work_J=1.,speed_fraction=.2,work_fraction=.1,
             balance_J=.0001,late_rad_s=1.)
    return {**row,**changes}


class Horizon(unittest.TestCase):
    def test_late_peak(self):
        v=h.compare(trial(),trial(window_ms=300.,peak_after_ms=156.,hand_motion_mm=22.))
        self.assertEqual(v['additional_mm'],2.)
        self.assertEqual(h.compare(trial(),trial(window_ms=300.))['additional_mm'],0.)

    def test_different_start_or_shorter_displacement(self):
        for change in (dict(source='standard_light'),dict(at_ms=189.3),dict(stored_J=0.),
                       dict(step_us=2),dict(hand_motion_mm=19.),dict(arm_motion_deg=0.),
                       dict(hand_motion_mm=24.),dict(peak_after_ms=101.),dict(peak_after_ms=301.)):
            with self.assertRaises(Mismatch):h.compare(trial(),trial(window_ms=300.,**change))

    def test_earlier_maximum_can_be_exceeded(self):
        rows=[]
        for j in range(1068):
            args=dict(at_ms=12.05+j*.25,peak_after_ms=120. if j%2 else 105.)
            rows.append(h.compare(trial(**args),trial(at_ms=args['at_ms'],window_ms=300.,
                        peak_after_ms=300. if j==0 else 165.,hand_motion_mm=30. if j==0 else 25.)))
        fine=trial(at_ms=12.05,window_ms=300.,hand_motion_mm=30.1,step_us=1)
        result=h.summarize(rows,fine)
        self.assertEqual((result['first_end'],result['long_end'],result['over_without_flag']),(534,1,534))
        self.assertAlmostEqual(result['mesh_mm'],.1)
        with self.assertRaises(Mismatch):h.summarize(rows,{**fine,'at_ms':12.3})
        with self.assertRaises(Mismatch):h.summarize(rows[1:]+rows[1:2],fine)
