import math
import unittest
import cmath
from revc import frequency as f
from revc import excite,tune
from revc.held import Mismatch
from revc.variants import SHORT,FULL,ALIGNED


class Response(unittest.TestCase):
    def test_centered_modulator(self):
        # duty 450 + floor(900/sqrt(3)) * a in clock units
        span=int(900/math.sqrt(3.))
        for v in (25.,33.6,50.4):
            computed=f.gains(4096,32768,v)
            for value in computed:
                self.assertAlmostEqual(value*80*900/v,span)
                self.assertGreater(value,1.15*v/160.)

    def test_independent_filter_property(self):
        # A whole carrier cancels a periodic input at arbitrary phase.
        for spec,center in [(SHORT,487),(FULL,-115),(ALIGNED,665)]:
            aperture=f.aperture(spec.average,spec.sample)
            total=sum(v for _,v in aperture)
            self.assertAlmostEqual(total,1.)
            self.assertAlmostEqual(sum(i*v for i,v in aperture),center)
            ratio=abs(sum(v*cmath.exp(1j*math.tau*i/1800) for i,v in aperture))
            if spec.average:
                self.assertLess(ratio,1.e-13)
            else:
                self.assertGreater(ratio,.89)

    def test_impulse_transform(self):
        # Difference the independent step response, transform the impulse,
        # then compare to the closed-loop complex formula including delay.
        for spec in (SHORT,FULL,ALIGNED):
            p=f.plant(spec.average,spec.sample,16.,.0472,3)
            g=f.gains(1285,1333,33.6)
            w=f.step(p,g,500)
            self.assertAlmostEqual(w[-1],1.)
            self.assertEqual(w[0],0.)
            for freq in (100.,1050.,2000.,6000.):
                delta=[y-x for x,y in zip([0.]+w,w)]
                z=sum(v*cmath.exp(-1j*math.tau*i*freq/20000) for i,v in enumerate(delta))
                self.assertLess(abs(z-f.discrete(p,freq,g)[1]),1.e-10)

    def test_pole_match(self):
        for r in (.027,.039,.077):
            expected=math.exp(-(r+.0082)*50/16)
            for volts in (25.,33.6,50.4):
                g=f.gains(*tune.coefficients(volts,r),volts)
                self.assertAlmostEqual(g[0]/sum(g),expected,delta=.00015)
        for args in ((0.,.039),(1.,.039), (30.,-.01)):
            with self.assertRaises(Mismatch):
                tune.coefficients(*args)

    def test_coherent_probe(self):
        wave=excite.tones()
        for u in zip(*wave):
            for k in excite.BINS:
                self.assertAlmostEqual(abs(excite.tone(u,k)),excite.AMPLITUDE)
            self.assertLess(abs(excite.tone(u,11)),1.e-12)
