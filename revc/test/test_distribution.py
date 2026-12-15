from dataclasses import replace
import unittest
from revc import distribution as dc
from revc.held import Mismatch


class Protection(unittest.TestCase):
    def test_driver_count_and_series_path(self):
        a=dc.REFERENCE
        self.assertEqual([a.contacts(k) for k in dc.pop.JOBS],[2,4,8])
        for k,r in zip(dc.pop.JOBS,(20.,10.,5.)):
            self.assertAlmostEqual(a.branch_ohms(k)*1.e3,r)
        n,price,total=dc.material(dc.pop.System(),a)
        self.assertEqual((n,price),(112,100))
        self.assertAlmostEqual(total,112*1.494)
        with self.assertRaises(Mismatch):
            replace(a,power=0)

    def test_heat_sum_and_conductance(self):
        base=dc.pop.System()
        row=dc.wired(base,dc.REFERENCE)
        self.assertGreater(row['run_branch_W'],row['run_switch_W'])
        self.assertGreater(row['peak_branch_W'],row['run_branch_W'])
        self.assertLess(row['peak_dc_drop_pct'],5.)
        thin=dc.wired(base,replace(dc.REFERENCE,power=1))
        self.assertGreater(thin['wire_g'],row['wire_g'])
        self.assertGreater(thin['peak_worst_device_W'],row['peak_worst_device_W'])

    def test_brake_surge(self):
        s=dc.pop.System()
        closed=dc.release(s,dc.REFERENCE,0)
        self.assertEqual(closed['min_for_24V'],'')
        all_open=dc.release(s,dc.REFERENCE,16)
        self.assertAlmostEqual(all_open['peak_additional_W'],816.)
        self.assertGreater(all_open['total_W'],closed['total_W']+816.)
        self.assertLess(all_open['min_for_24V'],0.)
        self.assertGreater(dc.release(replace(s,cells=10),dc.REFERENCE,16)['min_for_24V'],0.)
        with self.assertRaises(Mismatch):
            dc.release(s,dc.REFERENCE,17)
