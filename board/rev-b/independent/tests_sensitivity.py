"""Known answers and failure controls for the independent rankings."""
import math
import unittest
import numpy as np
from sensitivity_models import assess,detect,loop,projected,assisted


class Controls(unittest.TestCase):
    def test_analytic_split(self):
        row=[48.,6.,6.,1.,22.,.5,0.,9.15,1000.]
        total=83.
        for remote,far in [(True,55.),(False,1.)]:
            # The near and far capacitances see a common ramp after many
            # time constants. Charging current is in mA, capacitance in pF.
            analytic=200.+total*9.15/.50-far**2/total
            self.assertAlmostEqual(float(1000*detect(np.array([row]),remote)[0]),analytic,5)
        row[6]=-.5
        with self.assertRaises(ValueError):
            detect(np.array([row]))

    def test_external_path(self):
        values=np.array([[48.,6.,6.,1.,330.,.5,0.,9.15,1000.,3900.,15.275,400.]])
        self.assertAlmostEqual(assisted(values)[0],1.43952931718,8)
        values[0,9]=0.
        with self.assertRaises(ValueError):
            assisted(values)

    def test_one_more_sample(self):
        cfg=dict(hz=20000,scale=519,kp=1285,ki=1333,span=80)
        args=np.array([[16.,39.,48.,1.]])
        first=loop(args,cfg,1)
        late=loop(args,cfg,2)
        # Each extra sample removes 360f/fs degrees of phase.
        self.assertAlmostEqual(float((first['margin_deg']-late['margin_deg'])[0]),
                               360*float(first['crossover_Hz'][0])/20000,9)
        self.assertGreater(late['overshoot_pct'][0],first['overshoot_pct'][0])
        with self.assertRaises(ValueError):
            loop(args*0,cfg,1)
        with self.assertRaises(ValueError):
            loop(args,cfg,0)

    def test_heat_series(self):
        # One 5 W die, 3 K/W pad and 1 K/W heatsink to 40 °C, no air link.
        table=dict(probes=['point'],contact=[10.,20.],
                   curves=[[[15.,0.,0.,0.,5.,0.,0.,0.,0.,1.]]]*2)
        point=np.array([[15.,1.,40.,1.,1.,1.,1.]])
        self.assertAlmostEqual(projected(point,table)['point'][0],60.)
        point[0,0]=5.
        with self.assertRaises(ValueError):
            projected(point,table)

    def test_missing_estimates(self):
        for wrong in ([],[.1,.4],[math.nan],[math.inf]):
            with self.assertRaises(ValueError):
                assess([.1],wrong,[.01])
        self.assertGreater(assess([.1],[.24],[.01])[0],.04)


if __name__=='__main__':
    unittest.main()
