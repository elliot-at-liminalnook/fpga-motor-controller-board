import unittest
from dataclasses import replace

from revc import rail_choice as rc
from revc.held import Mismatch


class MiddleRail(unittest.TestCase):
    def test_release_profile(self):
        s=rc.Loadout('region',24,rc.LIMITS['9'],8)
        result=rc.dist.release(s,rc.dist.REFERENCE,16)
        self.assertEqual(result['support'],'motor')
        self.assertAlmostEqual(result['supply_V'],26.1)
        self.assertGreater(result['min_for_24V'],0.)
        self.assertAlmostEqual(result['peak_additional_W'],816.)

    def test_branch_voltage_and_current(self):
        s=rc.Loadout('region',24,rc.LIMITS['9'],8)
        wire=rc.ip.sized(s,rc.dist.REFERENCE)
        self.assertEqual(s.wire.supply,(26.1,9*3.7,37.8))
        self.assertEqual(rc.booked(s,wire,60.,26.1),152.75)
        self.assertEqual(rc.first_floor(s,wire,142.5),27.98)
        self.assertGreater(rc.booked(s,wire,60.,27.97),142.5)
        self.assertLessEqual(rc.booked(s,wire,60.,27.98),142.5)
        self.assertEqual(rc.first_floor(s,wire,1.),'')
        with self.assertRaises(Mismatch):rc.booked(s,wire,60.,23.2)
        with self.assertRaises(Mismatch):replace(s.wire,cells=8)
        with self.assertRaises(Mismatch):replace(s.profile,trip=37.)

    def test_higher_charge_and_disconnect(self):
        v=rc.LIMITS['9']
        row=rc.bank('H',8,v)
        # Six 150 uF parts at 80 percent tolerance and another 20 percent
        # loss retain 576 uF with 5 milliohms after doubled ESR.
        self.assertEqual(row['installed'],6)
        self.assertAlmostEqual(row['sufficient_uF'],576.)
        e=row['emf_V']
        manual=e+((42.5+72.*5./576.-e)**2+2*row['energy_J']/.000576)**.5+2*72*.005/3**.5
        self.assertAlmostEqual(row['estimated_V'],manual)
        self.assertLess(manual,50.)
        self.assertEqual(rc.bank('H',8,v,'missing')['installed'],7)
        self.assertEqual(rc.bank('H',8,rc.LIMITS['9-low-budget'])['installed'],11)
        self.assertEqual(rc.bank('H',12,v,ratio=4.)['status'],'speed')
        self.assertEqual(rc.bank('H',8,rc.LIMITS['10-low-budget'])['installed'],12)

    def test_same_motion_different_gear(self):
        v=rc.LIMITS['9']
        old=rc.heat(v,8,15000)
        lower=rc.heat(v,12,15000)
        self.assertAlmostEqual(old['required_A']*8,lower['required_A']*12)
        self.assertGreater(old['motion_margin_W'],0.)
        self.assertEqual(old['trim_ms'],100.)
        self.assertLess(old['end_A'],60.)
        self.assertEqual(lower['three_screens'],1)
        self.assertEqual(lower['end_A'],40.)
