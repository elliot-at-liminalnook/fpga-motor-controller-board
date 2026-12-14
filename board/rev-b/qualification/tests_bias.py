"""Challenge numerical integration, axis checks and board population."""
import json
import unittest
import numpy as np
from bias import AXES,interpolate,recover
from rail_caps import OUT,integrate,bank,net,ramp,resonance


class Bias(unittest.TestCase):
    def test_constant(self):
        q,e=integrate(np.array([0.,1.,5.]),np.full(3,10.))
        self.assertEqual(q,50.)
        self.assertAlmostEqual(e,.125)

    def test_linear(self):
        # C = 10 - 2v. Q(4)=24, E(4)=(80-128/3) µJ
        v=np.array([0.,.14,.5,3.3,4.])
        q,e=integrate(v,10.-2.*v)
        self.assertAlmostEqual(q,24.)
        self.assertAlmostEqual(e*1000.,80.-128./3.)
        with self.assertRaises(ValueError):
            integrate(v[::-1],np.ones(5))
        with self.assertRaises(ValueError):
            integrate(v,np.zeros(5))

    def test_broken_plot(self):
        rgb=np.full((480,640,3),255)
        k=AXES['C1210J155K1RACAUTO']
        with self.assertRaises(ValueError):
            recover(rgb,k)
        rgb[[k[1],k[2]],79:560,:]=100
        rgb[34:431,k[4],:]=100
        rgb[35:37,80:k[4]+1,:]=[10,20,210]
        curve=recover(rgb,k)
        with self.assertRaises(ValueError):
            interpolate(curve,90.1)
        rgb[30:430,400,:]=255
        with self.assertRaises(ValueError):
            recover(rgb,k)

    def test_board(self):
        board,graphs,sheets=[json.loads((OUT/'live'/(n+'.json')).read_text())
                 for n in ('board','bias-curves','chip-sources')]
        for code,x in [('C1210J155K1RACAUTO',.507),('C0805J104K1RACAUTO',.035),
                       ('CC1210KKX7R0BB225',.816)]:
            y=interpolate(graphs[code],50.4)[0]*sheets[code]['nominal']*1.e6
            self.assertLess(abs(y/x-1.),.02)
        live=bank(board,graphs,sheets,[net('3V3')],3.254901960784314)
        self.assertAlmostEqual(live['nominal_uF'],79.91)
        old={**board,'C909':{**board['C909'],'mpn':'CC0805KKX7R7BB106'}}
        q=bank(old,graphs,sheets,[net('3V3')],3.288)
        self.assertAlmostEqual(q['nominal_uF'],67.91)
        self.assertTrue(q['final_uF']<q['avg_uF']<q['max_uF'])
        self.assertAlmostEqual(ramp(q,900.,0.)['average_cap_A'],.242,places=3)
        self.assertGreater(resonance(2.2,44.),resonance(2.2,q['final_uF']))
        board['C909']['mpn']='UNIDENTIFIED'
        with self.assertRaises(ValueError):
            bank(board,graphs,sheets,[net('3V3')],3.288)


if __name__=='__main__':
    unittest.main()
