import unittest
from revc.grants import conservative
from revc.harness import Setting
from revc.held import Mismatch


class Reservations(unittest.TestCase):
    def test_cover_terminal_voltage_and_current_quantization(self):
        r=conservative(Setting(),'two catch',150.,.05)
        self.assertAlmostEqual(r['assumed_min_local_V'],22.04)
        self.assertEqual(r['available_A'],142.5)
        self.assertEqual(r['floor_grants_A'],124.)
        self.assertEqual(r['awarded_A'],142.5)
        self.assertLess(r['urgent_H_A'],46.)
        self.assertGreater(r['urgent_H_A'],45.)
        self.assertEqual(conservative(Setting(gear=12),'two catch',150.,.05)['decision'],'full')

    def test_no_silent_wrap_or_floor_loss(self):
        with self.assertRaises(Mismatch):
            conservative(Setting(axes=48),'all peak',512.,0.)
        r=conservative(Setting(),'two catch',150.,.20)
        self.assertEqual(r['decision'],'unavailable')
        self.assertEqual(r['urgent_H_A'],'')
