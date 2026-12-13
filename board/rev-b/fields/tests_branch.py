"""Preserve the zero-leakage disconnect and ambiguous-low reproductions."""
import math
import unittest
from branch import Filter,ORIGINAL,fitted,hcs_min


class Branch(unittest.TestCase):
    def test_lost_drive(self):
        self.assertTrue(math.isinf(ORIGINAL.open_us(1644.,3288.*10/40.5)))
        self.assertEqual(ORIGINAL.open_us(1650.,800.,bias=-1.),85.)
        self.assertTrue(math.isfinite(fitted().open_us(1644.,3288.*10/40.5)))

    def test_sink(self):
        self.assertEqual(hcs_min(2000.),550.)
        self.assertEqual(hcs_min(4500.),1210.)
        self.assertAlmostEqual(hcs_min(3288.)-ORIGINAL.low,-9.968)
        self.assertGreater(hcs_min(3288.)-fitted().low,0.)

    def test_current_at_divider_taps(self):
        from trip_study import ladder
        # 3 equal 10 kΩ resistors at 3.0 V. A microampere injected
        # into each tap moves both tap voltages upwards by 10 mV.
        self.assertEqual(ladder(3000.,0.,10.,10.,10.),(1000.,2000.))
        self.assertEqual(ladder(3000.,0.,10.,10.,10.,1.,1.),(1010.,2010.))

    def test_comparator_assignment(self):
        from trip_study import contract,model,drive
        wired,netlist=contract(model())
        self.assertEqual(len(wired),6)
        self.assertEqual(len(drive(netlist)),18)

    def test_board_surface_leakage(self):
        # A 10 µA charging source can hold 1.0 V on the first 100 kΩ
        # candidate. The replacement should still discharge below 0.8 V.
        first=Filter(.33,100.,330.,'LM2901BIPWR')
        self.assertTrue(math.isinf(first.open_us(1600.,800.,10.)))
        self.assertTrue(math.isfinite(fitted().open_us(1600.,800.,10.)))

    def test_decay(self):
        q=Filter(.33,100.,330.,'LM2901BIPWR')
        self.assertAlmostEqual(q.open_us(1600.,800.),33.*math.log(2.))
        # 1 µA flows into the capacitor. Moving the starting point and
        # target by the resulting 100 mV leaves the time unchanged.
        self.assertAlmostEqual(q.open_us(1700.,900.,1.),33.*math.log(2.))
        self.assertTrue(math.isinf(q.open_us(1600.,800.,8.)))
        self.assertEqual(q.open_us(700.,800.,8.),0.)
        self.assertAlmostEqual(q.required(1000.,1.,100.),1002.64)


if __name__=='__main__':
    unittest.main()
