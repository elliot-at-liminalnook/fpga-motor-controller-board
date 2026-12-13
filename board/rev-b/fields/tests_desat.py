"""Known answers for the external fault detector."""
import unittest
import tempfile
from pathlib import Path
from desat import Detector,check_parts,corners,replace,analyse


class Timing(unittest.TestCase):
    def test_twelve(self):
        check_parts()

    def test_charge(self):
        self.assertAlmostEqual(Detector().flat(),1718.9)
        self.assertAlmostEqual(Detector().reserve(1718.9),83.)
        self.assertTrue(corners()['late'].flat()>4300.)
        self.assertTrue(corners()['leak'].flat()<830.)

    def test_two_node_charge(self):
        # A single 33.02 pF capacitor predicted a threshold 0.741 ns
        # late for a stationary 60.3 V drain. The 990 ohm feed isolates
        # 5 pF and shifts the trigger about 0.750 ns earlier.
        c=replace(corners()['cold'],external=.02)
        self.assertAlmostEqual(c.flat()-c.split(),.7495457,delta=.0001)
        end=100.+c.flat()+175.
        with tempfile.TemporaryDirectory() as td:
            a=analyse(c,[0.,end],[60.3,60.3],100.,end+30.,Path(td),step=1.,steady=True)
            self.assertAlmostEqual(a['crosses_ns'],c.split(),delta=.05)

    def test_stop_boundary(self):
        # A rounded .tran end and an unrounded PWL break disagree by
        # 3.3e-20 s. The solver stepped past 616.666667 ns to 646.66 ns.
        p=replace(corners()['only'],external=9.5)
        end=100.+p.flat()+175.
        with tempfile.TemporaryDirectory() as td:
            a=analyse(p,[0.,end],[60.3,60.3],100.,end+30.,Path(td),step=1.,steady=True)
            self.assertAlmostEqual(a['crosses_ns'],341.666667,delta=.2)

    def test_idle_negative(self):
        # In normal positive-current commutation, the inactive device
        # experiences a rise then a fall in drain voltage. The first
        # placement violates the -0.3 V absolute rating on the return.
        from drive_cases import first
        from desat import reference
        p=dict(first())['p_normal_full']
        w=reference('p_normal_full',p)
        with tempfile.TemporaryDirectory() as td:
            inputs=(w['t'],w['Lv'],p.stop+500.,p.stop+1000.)
            d=analyse(Detector(),*inputs,Path(td))
            self.assertAlmostEqual(d['minV'],-.3568,delta=.004)

    def test_prior_charge(self):
        # A restart at +1 V must not put 60 V across the 0.3 pF
        # sense-junction capacitor in a single integration step.
        # Zero initial charge there gave 524.42 ns instead of 550.75.
        c=replace(corners()['start'],charge_start=0.)
        with tempfile.TemporaryDirectory() as td:
            d=analyse(c,[0.,800.],[60.,60.],0.,3000.,Path(td),step=1.,steady=True)
            self.assertAlmostEqual(d['crosses_ns'],550.74627,delta=.5)
            self.assertAlmostEqual(d['startV'],1.,delta=.001)


if __name__=='__main__':
    unittest.main()
