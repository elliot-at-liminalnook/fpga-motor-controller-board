"""No output torque credit for a grant the electrical model cannot fund."""
import unittest
from revc.dispatch import Setting,fixture,size,allocation,assess,POLICIES
from revc.held import Mismatch


class Dispatch(unittest.TestCase):
    def test_reconcile_steady(self):
        for gear in [8,12]:
            s=Setting(gear=gear)
            for pack in ['local_bus','central']:
                sized=size(pack,s)
                for evt,tag in [('run','run'),('hold','hold'),('peak','all peak')]:
                    w=allocation(pack,s,23.2,tag,500.,'adaptive',sized)
                    r=assess(pack,s,sized,evt,23.2)
                    self.assertAlmostEqual(w['need_full_A'],r['source_A'],places=4)
                    self.assertEqual(w['status'],'full')

    def test_missed_floor(self):
        s=Setting()
        out=allocation('local_bus',s,23.2,'all peak',100.,'adaptive')
        self.assertEqual(out['status'],'floor unavailable')
        self.assertEqual(out['allocated_A'],'')
        with self.assertRaises(Mismatch):
            allocation('local_bus',s,23.2,'all peak',.1,'weighted')

    def test_two_catch(self):
        s=Setting()
        a,b,c=[allocation('local_bus',s,23.2,'two catch',150.,p) for p in POLICIES]
        # Increment requested on just two heavy motors.
        self.assertLess(a['H_highest_positive_A'],16.)
        self.assertLess(b['H_highest_positive_A'],33.)
        self.assertEqual(c['status'],'partial')
        self.assertGreater(c['H_highest_positive_A'],54.)
        self.assertEqual(c['H_lowest_positive_A'],30.)
        self.assertEqual(c['full_axes'],22)
        self.assertEqual(c['allocated_A'],150.)
        self.assertLess(c['need_floor_A'],120.)
        self.assertLess(b['allocated_A'],122.)

    def test_signs_and_quotas(self):
        for pol in POLICIES:
            s=Setting()
            r=allocation('local_bus',s,23.2,'mixed signs',120.,pol)
            self.assertGreater(r['return_W'],600.)
            self.assertLess(r['signed_source_A'],r['allocated_A'])
            self.assertLessEqual(r['allocated_A'],120.)
            self.assertNotEqual(r['status'],'full')
        # The 142 A gross request fits a 150 A cap even if every returning axis opens.
        self.assertEqual(allocation('local_bus',s,23.2,'mixed signs',150.,'adaptive')['status'],'full')
