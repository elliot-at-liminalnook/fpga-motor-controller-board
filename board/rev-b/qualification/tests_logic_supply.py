"""Reproduce the capacitor violation and discriminate two startup paths."""
import json
import unittest
import numpy as np
from logic_supply import (OUT,range_check,counts,SLOW,LATCH,OLD,sequencer,
                          slopes,startup,topology,Demand,stages,TIMES)


class LogicSupply(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pcb,cls.cap,cls.docs=[json.loads((OUT/'live'/(f+'.json')).read_text())
            for f in ('board','bias-curves','chip-sources')]
        cls.groups=counts(cls.pcb)

    def test_wrong_sequence(self):
        self.assertEqual(len(topology(self.pcb)),16)
        for ref,change in [('C911',dict(dnp=True)),('U902',dict(mpn=LATCH)),
                           ('R909',dict(mpn='RC0603FR-071KL')),
                           ('U903',dict(pads=[]))]:
            with self.assertRaisesRegex(ValueError,ref):
                topology({**self.pcb,ref:{**self.pcb[ref],**change}})
        pads=[{**p,'net':'GND' if p['pin']=='5' else p['net']}
              for p in self.pcb['U902']['pads']]
        with self.assertRaisesRegex(ValueError,'U902'):
            topology({**self.pcb,'U902':{**self.pcb['U902'],'pads':pads}})
        with self.assertRaisesRegex(ValueError,'Unmodeled'):
            topology({**self.pcb,'C912':self.pcb['C911']})

    def test_excess_and_alternate(self):
        old=range_check(self.groups,OLD,self.cap,self.docs)
        self.assertAlmostEqual(old['direct_nominal_uF'],67.91)
        self.assertAlmostEqual(old['all_nominal_uF'],79.02)
        self.assertGreater(old['direct_biased_uF'],47.*1.2)
        self.assertFalse(old['fits'])
        alt=range_check(self.groups,SLOW,self.cap,self.docs)
        self.assertTrue(alt['fits'])
        self.assertAlmostEqual(alt['all_nominal_uF'],91.02)
        wrong={**self.cap}
        for code,d in wrong.items():
            if code=='CC1210KKX7R8BB226':
                wrong[code]={**d,'fraction':list(.40*np.array(d['fraction']))}
        self.assertFalse(range_check(self.groups,SLOW,wrong,self.docs)['fits'])

    def test_ramp(self):
        # The second source starts at t=400, catches its input at t=500,
        # tracks up to 3 V at t=600, then regulates.
        a,da,b,db=slopes(np.array([0.,200.,450.,550.,700.,1100.]),5.,1000.,
                         3.,114.,1.5,100.)
        np.testing.assert_allclose(a,[0.,1.,2.25,2.75,3.5,5.])
        np.testing.assert_allclose(da,[.005]*5+[0.])
        np.testing.assert_allclose(b,[0.,0.,1.25,2.75,3.,3.])
        np.testing.assert_allclose(db,[0.,0.,.025,.005,0.,0.])

    def test_enable(self):
        z=sequencer()
        self.assertGreater(z['start_min_V'],4.1)
        self.assertLess(z['start_max_V'],4.5)
        self.assertLess(z['reset_sink_max_mA'],1.)
        self.assertLess(z['en_off_max_V'],.35)
        self.assertGreater(z['en_on_min_V'],.8)
        # 3.255 V in 180 µs to 95% would exceed the Gowin 15 mV/µs ramp.
        self.assertGreater(.95*3254.902/180,15.)
        self.assertLess(.95*3254.902/530,15.)

    def test_sequencing(self):
        s=sequencer()
        loads=Demand(1).all_loads().totals
        def run(chip,start,v,delay,dt=.5):
            return startup(chip,self.groups,self.cap,self.docs,
                loads['5V'][0]-loads['3V3'][1]+.001,loads['3V3'][0],stages['3V3'].efficiency[1],
                'full',TIMES['5V'][-1],start,v,delay,1.10,dt)
        first=run(SLOW,530.,2.05,120.)
        self.assertGreater(first['peak5_A'],3.)
        valid=(s['start_min_V'],s['delay_min_us']+120.)
        second=run(SLOW,530.,*valid)
        self.assertLess(second['peak5_A'],3.)
        self.assertLess(abs(second['peak5_A']-run(SLOW,530.,*valid,.1)['peak5_A']),.002)
        self.assertGreater(run(LATCH,180.,*valid)['peak5_A'],3.)


if __name__=='__main__':
    unittest.main()
