"""Check the board reference and reproduce the duplicate-channel scale error."""
import math
import unittest
from meter import decode


class BranchReadout(unittest.TestCase):
    def test_braking_with_open_branch(self):
        # A 40 mV shift during internal braking and zero branch current.
        # Ignoring the shift makes the one-ended 10 mV/A reading report
        # 1.976 A. The actual voltage is 48 V on the isolated local link.
        va=3.34
        vb=3.336
        a5=a6=(1.65+.04)/va
        b6=(1.65+.036)/vb
        b5=(48./21.+.036)/vb
        self.assertAlmostEqual((a6-.5)*330.,1.9760479042)
        v,i,d=decode(a5,a6,b5,b6)
        self.assertAlmostEqual(i,0.)
        self.assertAlmostEqual(v,48.)
        self.assertAlmostEqual(d,-.004)

    def test_physical_mapping(self):
        from design import circuit
        c=circuit()
        for k in 'AB':
            a=c.parts['SENS'+k+'.ADC']
            self.assertEqual(a.net(4),'SENS'+k+'_ADC5')
            self.assertEqual(a.net(5),'SENS'+k+'_ADC6')
        self.assertEqual(c.parts['SENSA.DRV6'].net(1),'IB_BUF')
        self.assertEqual(c.parts['SENSB.DRV6'].net(1),'SENSB_REF25')
        ref=c.parts['SENSB.REF']
        self.assertEqual(ref.mpn,'REF3425IDBVR')
        self.assertEqual([ref.net(i) for i in range(1,7)],
                         ['GND','GND','3V3','3V3','SENSB_REF25','SENSB_REF25'])
        for tag,rail in [('CREFI','3V3'),('CREFO','SENSB_REF25')]:
            cap=c.parts['SENSB.'+tag]
            self.assertEqual([cap.net(i) for i in (1,2)],[rail,'GND'])
            self.assertEqual(cap.value,'1u 25V')
        self.assertEqual(c.parts['SENSA.DRV5'].net(1),'BR_ZERO')
        self.assertEqual(c.parts['SENSB.DRV5'].net(1),'VB_BUF')
        self.assertEqual(c.parts['SENSA.LP5'].value,'47n 50V')
        for key,nets in [('ZH',['3V3','BR_ZERO']),('ZL',['BR_ZERO','GND'])]:
            p=c.parts['IN.'+key]
            self.assertEqual(p.mpn,'RT0603BRD07300RL')
            self.assertEqual([p.net(1),p.net(2)],nets)
        self.assertEqual(c.parts['LIMIT.IS'].net(1),'BR_I')
        self.assertEqual(c.parts['IN.CUR'].net(8),'BR_I')
        self.assertEqual(c.parts['IN.CUR'].net(6),'GND')

    def test_scale_and_calibration(self):
        for s in [3.20,3.30,3.43]:
            for v in [24.,36.,50.4,59.]:
                for amps in [-80.,-60.,-2.,0.,1.,40.,80.]:
                    for z in [.4995,.5,.5005]:
                        a,b=.029,-.045
                        ai=(s*.5+.01*amps-a)/(s-a)
                        bi=(s*.5+.01*amps-b)/(s-b)
                        av=(s*z-a)/(s-a)
                        bv=(v/21-b)/(s-b)
                        u,i,d=decode(av,ai,bv,bi,source_V=s,zero_fraction=z)
                        self.assertAlmostEqual(i,amps,places=9)
                        self.assertAlmostEqual(u,v,places=9)
                        self.assertAlmostEqual(d,a-b,places=9)

    def test_precision_reference_instead_of_duplicate(self):
        # No copper errors. A 3.2 V ADC supply is still about 3% below
        # the nominal 3.288 V. Both old estimates err by 2.75%.
        i=.5+.60/3.2
        v=48./(21*3.2)
        old,amps,_=decode(.5,i,v,i,source_V=3.288)
        self.assertAlmostEqual(old-48.,1.32)
        self.assertAlmostEqual(amps-60.,1.65)
        from meter import calibrated
        link,current,source=calibrated(.5,i,v,2.5/3.2)
        self.assertAlmostEqual(link,48.,places=9)
        self.assertAlmostEqual(current,60.,places=9)
        self.assertAlmostEqual(source,3.2)
        for z in [.4995,.5,.5005]:
            for current in [-80.,0.,40.,80.]:
                # 40 mV shift from amplifier ground to both ADCs.
                samples=((z*3.30-.04)/3.26,(.5*3.30+.01*current-.04)/3.26,
                         (48./21-.04)/3.26,2.5/3.26)
                v,i,src=calibrated(*samples,zero_fraction=z)
                self.assertAlmostEqual(v,48.,places=9)
                self.assertAlmostEqual(i,current,places=9)
                self.assertAlmostEqual(src,3.30,places=9)
        for x in (0.,1.,math.nan,-1.,math.inf):
            self.assertRaises(ValueError,calibrated,.5,.6,.65,x)
        for x in (0.,-1.,math.inf,math.nan):
            self.assertRaises(ValueError,calibrated,.5,.6,.65,.75,ref_V=x)

    def test_invalid_span(self):
        from meter import calibrated
        self.assertRaises(ValueError,calibrated,.5,.6,.65,.75,delta_ab_V=-4.)
        self.assertRaises(ValueError,calibrated,.5,.6,.65,1.e-317)
        self.assertRaises(ValueError,decode,.5,.6,.65,.75,source_V=1.e308)

    def test_invalid_input(self):
        for invalid in (0.,1.,math.nan,math.inf,-1.):
            for j in range(4):
                q=[.50]*4
                q[j]=invalid
                with self.assertRaises(ValueError):
                    decode(*q)


if __name__=='__main__':
    unittest.main()
