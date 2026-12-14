"""Independent charge and abbreviated branch tests."""
from copy import deepcopy
import math
import unittest
from isolated import (operation,divider,verify,surplus,excursion,PathCase,high,read,OUT)


class Local(unittest.TestCase):
    def test_applied_pin_map(self):
        board=read(OUT/'live/board.json')
        items={r['function']:r for r in board.values()}
        verify('AU',items)
        for name,number in [('BIAS',32),('FB1',1),('CMA',2),('REG',2),('MOD',1),('OC',1)]:
            k='AU.'+name
            bad=deepcopy(items[k])
            next(p for p in bad['pads'] if p['pin']==str(number))['net']='OTHER'
            with self.assertRaises(ValueError):
                verify('AU',dict(items,**{k:bad}))

    def test_conservation(self):
        # Without feed and load, 1 µF at 15 V and 2 µF at 4.5 V
        # would equalize at 8 V. No power component model is involved.
        r=surplus(lambda v:v,lambda v:2*v,15.,4.5)
        self.assertAlmostEqual(r['equalized_V'],8.,places=8)
        self.assertAlmostEqual(r['excess_uC'],4.5,places=8)
        # A quarter of the original charge cannot lift the passive pair
        # above 6.5 V. This checks the sign of both contributions.
        q=surplus(lambda v:v,lambda v:2*v,15.,4.5,.25,1.)
        self.assertLess(q['equalized_V'],6.5)
        self.assertLess(q['excess_uC'],0.)

    def test_short_matches_analytic(self):
        # Two 1 µF capacitors, 5 nH and 0.05 Ω, equal and opposite
        # current. Solve the damped difference voltage analytically.
        case=PathCase(initial_in=14.,initial_out=5.,loop_nH=5.,ohm=.05)
        z=excursion(case,lambda v:1.,lambda v:1.,isolate=True)
        self.assertLess(z['operating_ns'],z['limit_ns'])
        self.assertAlmostEqual(z['at_boundary_V'],12.5,places=9)
        alpha=.05/(2*.005)
        w=math.sqrt(1/(.005*.5)-alpha**2)
        for tag,limit in [('operating_ns',5.5),('limit_ns',6.5)]:
            t=z[tag]*.001
            d=9.*math.exp(-alpha*t)*(math.cos(w*t)+alpha/w*math.sin(w*t))
            self.assertAlmostEqual(.5*(19.-d),limit,places=9)
        slow=PathCase(initial_in=6.6,initial_out=5.,loop_nH=5.,ohm=1.)
        self.assertIsNone(excursion(slow,lambda v:.1,lambda v:1.,isolate=True)['limit_ns'])

    def test_voltage_margin_and_heat(self):
        self.assertAlmostEqual(divider(25,0)[0],15.275)
        self.assertLess(divider(125,-1)[0],15.)
        self.assertGreater(divider(25,-1)[0],15.)
        d=operation(high(0),0,45.,0)
        self.assertAlmostEqual(d['linear_475_W'],14.4318*.0124-4.75*.0104)
        self.assertAlmostEqual(d['load_mA'],high(0)['local_A']*1.e3)


if __name__=='__main__':
    unittest.main()
