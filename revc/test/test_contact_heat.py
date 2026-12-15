"""Check single-source transients, interface layers and periodic upper limits."""
import math
import unittest
import numpy as np
from revc import contact_heat as ch
from revc.held import Mismatch
from revc.thermal import Heat


class Contact(unittest.TestCase):
    def test_steady_fit(self):
        self.assertAlmostEqual(ch.device('board',0.,1.,1.,1.),1.5103)
        self.assertAlmostEqual(ch.device('case',0.,1.,1.,1.),.2398)
        self.assertEqual(len(list(ch.reference())),32)
        self.assertLess(ch.device('case',0.,1.,1.e-3,math.inf),.19)

    def test_repeated(self):
        # Independently solve the periodic state of three first order filters.
        for path in ('case','board'):
            r,c=zip(*ch.FOSTER[path])
            h=Heat.physical(c,[1./x for x in r],[])
            for dt,period in [(.0001,.015),(.01,.015),(.2,10.)]:
                raw=h.periodic([dt,period-dt],[np.full(3,5.),np.ones(3)])
                self.assertAlmostEqual(ch.device(path,1.,5.,dt,period),raw[1].sum(),places=7)

    def test_interface_impedance(self):
        q={p['code']:p for p in ch.interfaces()}
        self.assertAlmostEqual(q['TGP20']['area_scaled_K_W'],16.0985,places=4)
        self.assertAlmostEqual(q['TSP50']['force_N'],4.00654,places=5)
        self.assertGreater(ch.pad_K_W('TSP50'),ch.pad_K_W('TGP20'))
        for p in q.values():
            self.assertGreater(p['area_scaled_K_W'],p['bulk_K_W'])

    def test_transient_slab(self):
        # Centered finite volumes across a 0.8128 mm layer. Include half
        # a cell at both ends and the separate excess impedance at input.
        n=48
        d=.8128e-3
        area=ch.AREA*1.e-6
        r=d/(n*6*area)
        c=3200000.*d*area/n
        h=Heat.physical([c]*n,[0.]*(n-1)+[2./r],
            [(i,i+1,1./r) for i in range(n-1)],np.eye(n)[:,:1])
        for dt,period in [(.001,1.),(.02,1.),(.2,.5),(.2,10.)]:
            mean=h.periodic([dt,period-dt],[np.ones(1),np.zeros(1)])
            surface=mean[1,0]+.5*r+ch.pad_K_W('TGP20')-n*r
            exact=ch.slab('TGP20',dt,period)
            self.assertLess(abs(surface-exact),.017)
            self.assertLess(abs(exact-ch.slab('TGP20',dt,period,128)),1.e-8)

    def test_no_silent_aggregation(self):
        for args in [(0.,1.,.2,10.),(1.,-1.,.2,10.),(1.,1.,.2,.1)]:
            with self.assertRaises(Mismatch):ch.gain(*args)
        with self.assertRaises(Mismatch):ch.device('parallel',1.,2.,.01,1.)
        self.assertEqual(ch.maximum_R(-.1,10,5,10,.2,10.),'')

    def test_cooling_threshold(self):
        for c in (5.,40.):
            for d in (.2,.5,2.,10.):
                r=ch.maximum_R(35.,c,30.,65.,.2,d)
                self.assertAlmostEqual(ch.reservoir(r,c,30.,65.,.2,d),35.,places=7)
                self.assertLessEqual(r,35./(30.+35.*.2/d)+1.e-8)
                self.assertGreaterEqual(r,35./65.-1.e-8)

    def test_card_accounting(self):
        s=ch.ins.Installation('region',24,ch.ins.rail.LIMITS['9'],8,extra='both')
        hold=ch.regional(s,37.8,False,False)
        pulse=ch.regional(s,37.8,False,True)
        self.assertAlmostEqual(pulse.sensing,11.88)
        self.assertAlmostEqual(pulse.conversion,17.3/9.)
        self.assertAlmostEqual(pulse.bank-hold.bank,2.*(pulse.card-hold.card))
        self.assertGreater(ch.steady_bypass(70.,pulse.chip),.38)
        self.assertGreater(ch.surface('TGP20-slab',hold.chip,pulse.chip,.2,10.),80.)
        self.assertLess(ch.surface('board+5',hold.chip,pulse.chip,.2,10.),36.)
