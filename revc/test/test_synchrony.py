import unittest
from revc import synchrony as s,clock_paths as p
from revc.held import Mismatch


class ClockTests(unittest.TestCase):
    def test_phase_geometry(self):
        best,records=s.select()
        self.assertEqual(len(records),257)
        self.assertEqual((best['difference'],best['maximum']),(244,244))
        # These 488 ticks between the final ADC holds have to be shared
        # between update spread and sample spread on the same two motors.
        for r in records:
            self.assertGreaterEqual(r['last']+r['application'],488)
        self.assertLess(min(x['margin_ns'] for x in s.bound(1200,0)),0)
        self.assertEqual(min(x['margin_ns'] for x in s.bound()),881)
        with self.assertRaises(Mismatch):s.bound(1201)

    def test_reference_and_aliases(self):
        self.assertEqual(p.stamp()['error_ns'],-4968)
        self.assertEqual(p.stamp(100)['error_ns'],0)
        for delta in (0,2399,2400,2401,123360):
            a=p.stamp(forward=delta,subtract=True)
            b=p.stamp(reverse=delta,subtract=True)
            self.assertEqual(a['error_ns'],-b['error_ns'])
            self.assertEqual(a['within_marker'],delta<=2400)
        self.assertEqual(p.stamp(forward=123360,subtract=True)['error_ns'],61680)

    def test_traffic_admission(self):
        occupied=p.t.STRESS[1]
        self.assertGreater(p.network(48,occupied)['spare_ns'],0)
        self.assertLess(p.network(48,occupied,1000,False)['spare_ns'],0)
        self.assertLess(p.network(48,p.t.STRESS[0],100)['spare_ns'],0)
        for count in (24,48):
            packets=s.traffic()
            self.assertGreater(int(packets[count,'occupied']['command_bound_ns']),
                               int(packets[count,'isolated']['command_bound_ns']))
