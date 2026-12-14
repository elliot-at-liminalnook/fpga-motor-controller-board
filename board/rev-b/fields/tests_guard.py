"""Two independent pre-fix reproductions. Run before a board export."""
import math
import unittest
from guard_screen import OLD,TIGHT,actual,startup,idle_margin,model


class BeforeStart(unittest.TestCase):
    def test_both_threshold_probes(self):
        from rails import samples,ref,Demand
        d=Demand(0).all_loads()
        _,_,g=samples('GND',d)
        for rail,letter in [('3V3','V'),('5V','F'),('SAFE12','S'),('DRV15','D'),('LINK','L')]:
            ports,_,data=samples(rail,d)
            for edge in 'LH':
                self.assertIn(ref('LIMIT.'+letter+edge+'R',2),g)
                self.assertIn(ref('LIMIT.'+letter+edge+'0',1),data)

    def test_sequence_returns(self):
        # Independently move each return by 25 mV. A passive divider's
        # return is on a different device from its positive input.
        from rail_result import Operating
        from rail_budget import Demand
        for top,bottom,rail in [('FT','FB','3V3'),('UT','UB','5V'),('PU','ENL','5V')]:
            d=Demand(0).all_loads().ports
            self.assertGreater(d[rail]['DC.'+top,1],0)
            self.assertEqual(d['GND']['DC.'+bottom,2],-d[rail]['DC.'+top,1])
            op=object.__new__(Operating)
            op.case='study'
            op.get=lambda _rail,_key,_pin:3300.
            op.gnd=lambda key,num:25. if (key,num)==('DC.'+bottom,2) else 0.
            self.assertEqual(op.rails()[rail][:3],(3275.,'DC.'+top+'.1','DC.'+bottom+'.2'))

    def test_reference_load_and_ground_sense(self):
        from rails import samples,ref,Demand
        for level,draw in enumerate([.00008,.00011]):
            d=Demand(level).all_loads()
            _,gi,g=samples('GND',d)
            _,vi,v=samples('3V3',d)
            self.assertAlmostEqual(vi[v[ref('SENSB.REF',4)]],-draw)
            self.assertAlmostEqual(gi[g[ref('SENSB.REF',1)]],draw)
            self.assertNotEqual(g[ref('SENSB.REF',1)],g[ref('SENSB.REF',2)])
            self.assertEqual(gi.get(g[ref('SENSB.REF',2)],0.),0.)

    def test_spice_output(self):
        from brake_spice import clean
        self.assertTrue(clean('berror#branch     0\nngspice-47 done'))
        self.assertFalse(clean('Error: Tran: timestep too small'))
        self.assertFalse(clean('run simulation(s) aborted'))
        self.assertFalse(clean('Fatal error at voltage source'))

    def test_valid_supply_must_not_be_a_fault(self):
        # Legacy 3.318 V feedback versus the low end of the high voltage
        # threshold, with hot precision resistors and no ground shift.
        self.assertAlmostEqual(idle_margin(OLD),-3.68532317817,places=5)
        self.assertGreater(idle_margin(actual()),30.)

    def test_3v3_leakage(self):
        from guard_screen import feedback
        # Opposite errors on both RT0603 parts, 70 nA feedback leakage.
        for side,ref in ((-1,.495),(1,.510)):
            top=56200.*(1.+.0035*side)
            bottom=10200.*(1.-.0035*side)
            current=ref/bottom+side*70.e-9
            ratio,v=feedback(actual(),'3V3',side)
            self.assertAlmostEqual((1.+ratio)*v,ref+top*current,places=10)

    def test_brakes_must_not_start_early(self):
        # Fully charged disconnected link and 12 V in 2 ms.
        # At 4.5 V the old reference is still below the high input at
        # the comparator, so the driver can assert with valid supply.
        ref,ready,early,ends,lead,pulse=startup(OLD,.006)
        self.assertAlmostEqual(early,3800./6.)
        self.assertLess(ref,1.4)
        self.assertGreater(ends,850.)
        self.assertGreater(pulse,100.)
        test=startup(actual(),.006)
        self.assertEqual(test[-1],0.)
        self.assertGreater(test[-2],500.)

    def test_five_volt_sense_current(self):
        from guard_screen import feedback
        for side,ref in [(-1,.784),(1,.816)]:
            ratio,v=feedback(actual(),'5V',side)
            upper=53600*(1.+side*.0035)
            lower=10200*(1.-side*.0035)
            # Independent KCL at FB. Without leakage the high corner
            # would be understated by a little more than 8 mV.
            expected=ref+upper*(ref/lower+side*150.e-9)
            self.assertAlmostEqual((1+ratio)*v,expected,places=10)
            self.assertGreater(abs(expected-ref*(1.+ratio)),.008)

    def test_reference_after_the_ramp(self):
        # End the linear ramp at 12 V. For the old slow filter and a
        # 12 µs ramp the remaining 2.5 V settling interval is exponential.
        v12=12.+680.*math.expm1(-12./680.)
        t12=12.-680.*math.log((12.-2.5)/(12.-v12))
        self.assertAlmostEqual(startup(OLD,1.)[1],t12)
        # Above the brake release voltage the comparator must stay on.
        self.assertTrue(math.isinf(startup(actual(),.006,link=60.)[-1]))

    def test_late_driver_still_works_without_logic(self):
        c=model()
        for bank in ['D1','D2']:
            p=c.parts[bank+'.DRV']
            self.assertEqual(p.mpn,'2EDN8534FXTMA1')
            self.assertEqual(p.maker,'Infineon')
            self.assertEqual([p.net(n) for n in range(1,9)],
                             ['SAFE12',bank+'_CALL','GND','GND',None,'SAFE12',bank+'_OUT','GND'])
            self.assertEqual(c.parts[bank+'.CMP'].net(8),'SAFE12')
            self.assertEqual(c.parts[bank+'.PU'].net(1),'SAFE12')
        for bank in ['D1','D2','LIMIT']:
            z=c.parts[bank+'.REF']
            self.assertEqual(z.mpn,'LM4050AEM3-2.5/NOPB')
            self.assertEqual(z.net(1),c.parts[bank+'.ZB'].net(2))
            self.assertEqual(z.net(2),z.net(3))
            self.assertEqual(z.net(2),'GND')
            self.assertEqual(c.parts[bank+'.ZB'].mpn,'RT0603BRD0715KL')
            self.assertEqual(c.parts[bank+'.CZ'].mpn,'CC0603JRNPO9BN102')


if __name__=='__main__':
    unittest.main()
