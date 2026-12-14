"""Hand checks and fault injections for the fitted desaturation network."""
from dataclasses import replace
import math
import unittest
from pathlib import Path
import tempfile
import numpy as np
from boost_screen import evolution,threshold,candidate
from desat import check_parts,analyse
from detect_fitted import actual,estimate,limits
from fault_supply import powerless


class Assisted(unittest.TestCase):
    def test_coupled_retries(self):
        import detect_joint as j
        from unittest.mock import patch
        p=dict(j.first())['p_normal']
        with patch.object(j,'run',side_effect=[RuntimeError('timestep too small'),{'peak_V':80.}]) as probe:
            row=j.solve(p,None,4.,Path('fixture'))
            self.assertEqual((row['backend'],row['retries'],row['failed']),('klu',1,'timestep'))
            args=[v.args[0] for v in probe.call_args_list]
            self.assertEqual(replace(args[0],backend='klu'),args[1])
        with patch.object(j,'run',side_effect=ValueError('Invalid freewheel state')):
            with self.assertRaisesRegex(ValueError,'freewheel'):
                j.solve(p,None,4.,Path('fixture'))
        with patch.object(j,'run',side_effect=ValueError('KCL .007 A')):
            self.assertIsNone(j.solve(p,None,4.,Path('fixture')))

    def test_distinct_capacitance_model(self):
        import detect_joint as j
        p=replace(dict(j.first())['p_normal'],pin_pf=5.)
        for label in ['study','late','cold','coupling','leak']:
            c=actual(label,check_parts())
            for l in (0,4):
                primary=j.deck(p,c,l)[0]
                alternate=j.deck(p,c,l,True)[0]
                self.assertEqual(primary.count('Csense '),2)
                self.assertNotIn('Csense ',alternate)
                self.assertEqual(alternate.count(f'cjo={c.sense}p m=0'),2)
                self.assertEqual(alternate.count('cjo=1e-16 m=0'),2)
                with self.assertRaises(ValueError):
                    j.junction_cards(alternate,c)

    def test_steady(self):
        # At DC no blanking, 0.5 mA flows through the two series resistors.
        # For discharge, these two and the 400 ohm switch form a divider.
        c=actual('study',check_parts())
        self.assertEqual((c.external,c.assist,c.remote),(330.,3900.,'NZ'))
        self.assertEqual((c.pf,c.far),(336.,54.))
        for active,target in [(True,[17.725,17.225]),
                              (False,[.4*15.275/5.3,1.4*15.275/5.3])]:
            fn=evolution(c,3.9,15.275,active,np.array([.5,.6]))
            np.testing.assert_allclose(fn(0.),[.5,.6],atol=1.e-12)
            np.testing.assert_allclose(fn(1.e6),target,atol=1.e-12,rtol=0.)

    def test_no_charge_path(self):
        # 9.15 V x 391 pF / 0.5 mA plus 200 ns, minus the split-capacitor term.
        c=actual('study',check_parts())
        self.assertAlmostEqual(threshold(c,math.inf,0.)[0],200.+9.15*391/.5-55**2/391,places=9)
        self.assertAlmostEqual(estimate(c),1439.55,delta=.1)
        self.assertGreater(estimate(replace(c,assist=0.)),5.*estimate(c))
        self.assertLess(estimate(replace(c,external=.02)),400.)

    def test_sign(self):
        c=actual('hot',check_parts())
        self.assertEqual(c.sense,1.5)
        self.assertGreater(estimate(c),estimate(replace(c,extra=0.)))
        self.assertGreater(estimate(replace(c,assist=0.)),15000.)
        self.assertLess(estimate(c),2610.)

    def test_stiff(self):
        c=actual('study',check_parts())
        with tempfile.TemporaryDirectory() as tmp:
            q=analyse(c,[0.,2000.],[60.3,60.3],100.,2500.,Path(tmp),steady=True)
        self.assertAlmostEqual(estimate(c),q['crosses_ns'],delta=.15)
        self.assertLess(q['balance_pct'],.01)

    def test_unpowered(self):
        with tempfile.TemporaryDirectory() as tmp:
            ref=candidate('cold',*check_parts())
            a=powerless(ref,10.,Path(tmp)/'high')
            b=powerless(actual('cold',check_parts()),10.,Path(tmp)/'low')
            self.assertAlmostEqual(a['high_V'],.67552,delta=.001)
            self.assertAlmostEqual(b['high_V'],.20502,delta=.001)
            self.assertTrue(a['above'])
            self.assertFalse(b['above'])

    def test_limits(self):
        # A brief absolute excursion can violate the IC limit regardless
        # of whether a comparator could react in time.
        nominal=dict(minV=-.3,maxV=15.3,bias_V=15.,commanded=True,above_ns=49.9,
                     peakSense_mA=625.,peakNeg_mA=300.)
        self.assertFalse(any(limits(nominal).values()))
        for k,bad,kind in [('minV',-.301,'negative'),('maxV',15.301,'positive'),
                           ('peakSense_mA',625.1,'sense_pulse'),('peakNeg_mA',301.,'clamp_pulse'),
                           ('above_ns',50.,'nuisance')]:
            self.assertEqual([name for name,v in limits({**nominal,k:bad}).items() if v],[kind])


if __name__=='__main__':
    unittest.main()
