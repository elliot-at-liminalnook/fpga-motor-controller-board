"""Small switching-deck regressions use the saved field coefficients."""
import unittest
from pathlib import Path
import tempfile
import numpy as np
from edge_deck import Pulse,Transistor,build,run
from edge_measure import measure
from edge_sweep import strong


class Switching(unittest.TestCase):
    def test_ground_observable(self):
        # Nutmeg treats a literal 0 in a differential trace as a vector name.
        deck,items,*_=build(Pulse(freeze=10.))
        self.assertNotIn(',0)',deck.split('wrdata wave.dat ',1)[1].splitlines()[0])
        self.assertEqual(items['Lv'],'v(sw)')

    def test_dc_before_motion(self):
        # Previous solver settings stopped at 0.0275 ns. Before the
        # command the motor load must freewheel without moving the DC link.
        with tempfile.TemporaryDirectory() as td:
            for a,k in [(a,k) for a in [60.,-60.] for k in ['sharp','diffuse']]:
                p=Pulse(amp=a,power=Transistor.case(k),freeze=10.,step=1.)
                w=run(p,Path(td))
                mask=w['t']<90.
                self.assertGreater(mask.sum(),80)
                np.testing.assert_allclose(w['dc'][mask],p.bus,atol=1.e-4)
                np.testing.assert_allclose(w[p.other+'diode'][mask],abs(a),atol=.001)
                self.assertGreater(w['t'][-1],p.stop-.0001)
                self.assertGreater(w[p.first+'channel'].max(),.95*abs(a))


    def test_driver_output_capacitance(self):
        # The positive phase on the coarse field grid used to stop at
        # 1710.52 ns or before the first command in the alternate solver.
        from drive_cases import driver
        p=dict(driver())['p_normal_mid']
        self.assertEqual(p.pin_pf,20.)
        with tempfile.TemporaryDirectory() as td:
            f=measure(p,run(p,Path(td)))
            self.assertAlmostEqual(f['maxV'],75.77,delta=.9)
            self.assertAlmostEqual(f['stepExcess_uJ'],292.46,delta=3.)
            self.assertLess(f['maxKCLA'],.0001)
            self.assertLess(f['capError_pct'],.05)

    def test_soft_cutoff_balance(self):
        # 0.75 ns / 2e-5 had 1.251 mA current mismatch in this
        # sensitivity. Keep the 1 mA limit with a finer integration.
        from drive_cases import driver
        p=dict(driver())['n_loose_soft']
        self.assertEqual(p.soft_sink,.25)
        with tempfile.TemporaryDirectory() as td:
            f=measure(p,run(p,Path(td)))
            self.assertLess(f['maxKCLA'],.001)
            self.assertTrue(110.<f['maxV']<127.)
            self.assertLess(f['capError_pct'],.1)

    def test_plot_labels_both_peaks(self):
        # A single 85.58 V label was previously applied to the idle
        # transistor. Its own peak was 61.64 V at a different edge.
        from drive_plots import peak_pair
        a,b=peak_pair({'Hv':np.array([60.,.3,85.58]),'Lv':np.array([0.,61.64,.25])},
                      {'maxV':85.58,'upperV':85.58,'lowerV':61.64})
        self.assertEqual((a,b),(1,2))

    def test_earlier_results(self):
        from screen_results import added_cap
        self.assertEqual(added_cap("pilot",{}),"0.0")
        self.assertEqual(added_cap("options",{"extra_nf":"3.3"}),"3.3")
        with self.assertRaises(KeyError):
            added_cap("options",{})

    def test_high_side_spike(self):
        # Original 15/15 Ω, 60.3 V and +60 A. Infineon table 7 gives
        # 678 nC as an upper point at its test conditions. A sharp return
        # of that charge made the model exceed the device voltage.
        with tempfile.TemporaryDirectory() as td:
            for shape,lo,hi in [('sharp',225.,265.),('diffuse',70.,89.)]:
                p=Pulse(amp=60.,bus=60.3,power=Transistor.case(shape,factor=2.),
                        freeze=10.,step=1.,reltol=5.e-5,tail=850.,on=15.,off=15.)
                f=measure(p,run(p,Path(td)))
                self.assertLess(lo,f['maxV'])
                self.assertLess(f['maxV'],hi)
                self.assertLess(f['maxKCLA'],.0001)
                self.assertLess(f['activeEnergyError_pct'],.25)
                self.assertLess(f['idleEnergyError_pct'],.25)

    def test_undesired_conduction(self):
        # In the combined sensitivity case 68 Ω did not prevent a
        # pulse of current through the nominally off device.
        p=strong(Pulse(amp=60.,bus=60.3,board='eddy_tall',on=68.,off=6.8,
                       freeze=10.,step=1.,reltol=5.e-5,tail=850.))
        with tempfile.TemporaryDirectory() as td:
            f=measure(p,run(p,Path(td)))
            self.assertTrue(150.<f['maxV']<180.)
            self.assertTrue(3.<f['peakIdleA']<17.)
            self.assertGreater(f['idleChannel_uJ'],.25)
            self.assertGreater(f['clampA'],4.)


if __name__=='__main__':
    unittest.main()
