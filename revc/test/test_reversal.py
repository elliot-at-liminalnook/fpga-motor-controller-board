import unittest
from revc import reversal as case
from revc.held import Mismatch


class Reversal(unittest.TestCase):
    def test_signed_area_can_hide_a_reaction(self):
        row=case.observation([2.,2.,-2.,-2.],.02,2)
        self.assertEqual(row['mean_A'],0.)
        self.assertEqual(row['peak_A'],2.)
        self.assertEqual(row['signed_Ams'],0.)
        self.assertEqual(row['absolute_Ams'],.4)
        self.assertEqual(row['highest_average_A'],2.)
        self.assertEqual(row['windows'],3)
        self.assertEqual(row['missed_windows'],2)
        self.assertEqual(row['settled_by_us'],'')

    def test_last_recurrence(self):
        self.assertEqual(case.observation([0.,0.,1.,0.,0.,0.],.02,2)['settled_by_us'],250)
        self.assertEqual(case.observation([0.,0.,0.],.02,2)['settled_by_us'],100)
        for bad in ([],[1.],[1.,float('nan')]):
            self.assertRaises(Mismatch,case.observation,bad,.02,2)

    def test_mixed_window_is_preserved(self):
        j=next(j for j in case.ar.tasks() if j.run.test=='reversal')
        z=[dict(frame=k,q=float(j.run.origin<=k<j.run.origin+120),active=1,peak=1.,
                request_uA=0.,fault=0,trip=0) for k in range(j.run.frames)]
        ref=dict(error_limit_A=.02,error_A=25./220.,screen='outside')
        y={x['phase']:x for x in case.split(j,z,ref)}
        self.assertEqual(y['original']['ramp_frames'],25)
        self.assertEqual(y['original']['mean_comparison'],'outside')
        self.assertEqual(y['late']['mean_comparison'],'inside')
        self.assertEqual(y['ramp']['inertial_Nm'],800.)
        self.assertRaises(Mismatch,list,case.split(j,z,{**ref,'screen':'inside'}))
        z[-1]['fault']=2
        self.assertRaises(Mismatch,list,case.split(j,z,ref))
