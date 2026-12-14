"""Verify the protection wiring survives an ADC driven in the wrong direction."""
import math
import unittest
import numpy as np
from thermistor import installed,ntc,node,model,LEGS
from buck import number


class Wiring(unittest.TestCase):
    def test_ntc(self):
        self.assertEqual(ntc(25.),10.)
        self.assertAlmostEqual(ntc(100.),.97381)
        self.assertAlmostEqual(ntc(-40.),190.03)
        self.assertAlmostEqual(node(3288.,0.,10.),1644.)
        self.assertAlmostEqual(node(3288.,0.,math.inf),3288.)
        # With a 10 kΩ NTC and 10 kΩ series pull, injecting 2 µA
        # through the 5 kΩ parallel resistance raises the input by 10 mV.
        self.assertAlmostEqual(node(3288.,0.,10.,injected=2.),1654.)

    def test_overtemperature_hidden_by_output(self):
        low=3288.*9.76/109.76
        hot=ntc(110.)
        self.assertLess(node(3288.,0.,hot),low)
        direct=node(3288.,0.,hot,injected=2000.)
        self.assertAlmostEqual(direct,1640.75308028)
        self.assertGreater(direct,low)
        for leg in LEGS:
            r,c=installed(leg)
            self.assertLess(node(3288.,0.,hot,drive=3288.,series=r),low,leg)
            self.assertAlmostEqual(r,590.)
            self.assertAlmostEqual(c,100.)

    def test_open_vs_cold(self):
        # At 0 V on a stuck output a 100 kΩ resistor and an open
        # sensor form a 10/100 kΩ divider. This falsely looks healthy.
        old=3288.*100./102.49
        self.assertLess(node(3288.,0.,math.inf,series=100.),old)
        p=model().parts
        bad=number(p['T.BADUP'].value)*.001
        high=3288.*100./(bad+100.)
        for leg in LEGS:
            r,c=installed(leg)
            self.assertGreater(node(3288.,0.,math.inf,series=r),high)
            self.assertLess(node(3288.,0.,ntc(-40.),drive=3288.,series=r),high)

    def test_no_gpio_on_reservoir(self):
        # 3.465 V / 47 Ω is 74 mA if two stiff sources disagree.
        # With a charged capacitor and no isolation resistor even
        # that 47 Ω path is not present at the converter contact.
        self.assertGreater(3.465/47.,.010)
        c=model()
        for name in ('SENSA','SENSB'):
            adc=c.parts[name+'.ADC']
            for ch,n in enumerate((15,16,1,2,3,4,5,6)):
                net=adc.net(n)
                attached=c.nets()[net]
                self.assertEqual(len(attached),2,net)
                p,k,_=next(t for t in attached if t[0]!=adc)
                self.assertEqual(p.key,name+'.LIM'+str(ch))
                self.assertEqual(p.mpn,'RC0402FR-07470RL')
                self.assertEqual(k,'2')
                self.assertFalse(p.dnp)
                self.assertLess(3.465/(number(p.value)*.98),.010)
                self.assertTrue(any(item.sym=='C' and item.net(2)=='GND'
                                    for item,k,z in c.nets()[p.net(1)]))


    def test_fast_scan_heats_reading(self):
        from meter_study import sample
        from thermistor import indicated
        prior=3.465
        disturbance=lambda c,p:sample(597065.,c*1.e-9,1.e-6,p,Rs=629.4,prior=prior)[0]*1.e3
        self.assertGreater(indicated(1627.450980392157-disturbance(5.,.00005)),40.)
        self.assertGreater(indicated(1627.450980392157-disturbance(50.,.00005)),39.)
        self.assertGreater(disturbance(5.,.05),8.2)
        self.assertLess(disturbance(50.,.10),.9)
        self.assertAlmostEqual(indicated(1644.,3288.),25.,places=7)
        self.assertAlmostEqual(indicated(1640.,3280.),25.,places=7)
        self.assertAlmostEqual(indicated(1627.450980392157),25.,places=7)
        self.assertTrue(math.isnan(indicated(4000.)))


if __name__=='__main__':
    unittest.main()
