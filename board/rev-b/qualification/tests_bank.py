"""Hand checks, structural errors and failure injections for capacitor sharing."""
from dataclasses import replace
import unittest
from unittest.mock import patch
import numpy as np

from bank_motion import source,envelope
from bank_cycle import Scenario,divider,currents,interval,initial,M,N,evolve
from bank_ports import verify,terminals,CAPS,OUT
from bank_ripple import cycle,evaluate


class Sharing(unittest.TestCase):
    def test_refinement_must_be_resolved(self):
        from bank_ripple import screen
        x=dict(branch_max_V=.01,max_ac_A=.01,D1_Hz=15.,D2_Hz=1.,D1_resistor_W=1.,D2_resistor_W=0.)
        mesh,time=dict(x,test='mesh'),dict(x,test='time')
        screen([mesh,time])
        for bad in [[time],[mesh,dict(time,max_ac_A=.012)],[mesh,dict(time,D1_Hz=float('nan'))]]:
            with self.assertRaises(ValueError):
                screen(bad)

    def test_unequal_esr_and_equal_storage(self):
        # With 11 and 22 mΩ the first cap takes twice the charging current.
        z=np.array([[.011,0.],[0.,.022]])
        ref,i=currents(z,-np.array([[50.],[50.]]),np.array([30.]))
        np.testing.assert_allclose(ref,[50.22],rtol=0.,atol=1.e-12)
        np.testing.assert_allclose(i[:,0],[20.,10.],rtol=0.,atol=1.e-10)
        # With no applied current and two different voltages, 1 A must flow
        # from the high to the low voltage capacitor.
        ref,i=currents(z,-np.array([[50.033],[50.]]),np.array([0.]))
        np.testing.assert_allclose(i[:,0],[-1.,1.],rtol=0.,atol=1.e-10)
        with self.assertRaises(ValueError):
            currents(z-np.eye(2),np.zeros((2,1)),np.zeros(1))

    def test_matrix_rejects_nonphysical(self):
        for a in [[[1.,2.],[2.,1.]],[[1.,.01],[0.,1.]],[[1.,0.],[0.,np.nan]],[[1.]]]:
            with self.assertRaises(ValueError):
                verify(['A','B'],a)
        verify(['A','B'],[[1.,.5],[.5,1.]])
        a=terminals('LINK')
        b=terminals('GND')
        self.assertEqual(len(CAPS),16)
        self.assertEqual(a['D1.CL'],['C1101.1'])
        self.assertEqual(b['D1.CL'],['C1101.2'])

        self.assertEqual(a['IN.CL1'],['C1001.1'])
        self.assertEqual(b['IN.CL2'],['C1002.2'])

    def test_cannot_omit_input_pair(self):
        from bank_ports import population
        import json
        board=json.loads((OUT/'live/board.json').read_text())
        population(board)
        with self.assertRaisesRegex(ValueError,'Missing or extra'):
            population(board,tuple(k for k in CAPS if not k.startswith('IN.')))
        board['C1001']['pads'][0]['net']='FEED'
        with self.assertRaisesRegex(ValueError,'polarity'):
            population(board)

    def test_independent_threshold(self):
        # 12 V through 4700 ohms into 44 ohms and 100 kΩ. Divider values in kΩ.
        for k,r in enumerate((205.,210.)):
            for high in (False,True):
                g,t,call,shunt=divider(Scenario(),k,high)
                out=1./(1./4.7+.01+(0. if high else 1./.044))
                v=12.*out/4.7
                trigger=2.5+r*(2.5/10.+(2.5-v)/(1210.+out))
                self.assertAlmostEqual(call,v,places=11)
                self.assertAlmostEqual(trigger,(2.5-g[2]*call)/g[0],places=10)
                self.assertTrue(.94<t<.96)

    def test_discrete_window_keeps_complete_cycles(self):
        pulses=np.array([0,1,0,1,1,0,1,0,1,0,0,1,0,0,0])
        w,count=cycle(pulses)
        self.assertEqual((w.start,w.stop,count),(6,11,2))
        self.assertEqual(cycle(np.ones(8,dtype=int)),(slice(4,8),0))

    def test_power_direction(self):
        from brake_margin import backdrive,compare
        gross=backdrive(12.,60.,False,eff=1.,load=0.)
        self.assertAlmostEqual(gross[2],28.8,places=9)
        self.assertAlmostEqual(gross[0],921.6,places=9)
        realistic=backdrive(12.,60.,False,eff=.9,load=0.)
        self.assertAlmostEqual(realistic[2],.9*28.8,places=9)
        self.assertAlmostEqual(realistic[0],gross[0])
        # Same start speed and rotor current. The gearbox also slows
        # the joint down, leaving less total energy for the load.
        self.assertLess(realistic[3],gross[3])
        self.assertTrue(compare(24.,60.,False,1.,1,3.,1)['over_storage'])
        self.assertFalse(compare(12.,60.,False,1.,1,3.,1)['over_storage'])
        with self.assertRaises(ValueError):
            backdrive(12.,10.,False)

    def test_installation_domains(self):
        from brake_margin import compare
        for n in (1,2,12,24):
            row=compare(12.,60.,False,1.,n,.9,1)
            self.assertAlmostEqual(row['ideal_bank_to_trip_J'],.5*.0016*(58.05**2-50.4**2))
            self.assertAlmostEqual(row['parallel_banks_to_trip_J'],n*row['ideal_bank_to_trip_J'])
            self.assertEqual(row['sections_54_plus_spare'],int(np.ceil(n*921.6/2916.))+1)
            self.assertAlmostEqual(row['energy_J'],n*.5*921.6*12.*.2/(38.4-9.))
        for n,r,count in [(0,.9,1),(1,-.9,1),(1,.9,0),(1,.9,3),(1.5,.9,1),(1,np.nan,1)]:
            with self.assertRaises(ValueError):
                compare(12.,60.,False,1.,n,r,count)

    def test_motion_refinement(self):
        from bank_motion import converged
        a=dict(energy_J=40.,D1_J=39.,D2_J=0.,branch_V=54.,cap_bin_rms_A=1.92,cap_rms_A=1.4)
        self.assertLess(converged(a,dict(a,D1_J=39.13))['D1_J'],.2)
        with self.assertRaisesRegex(ValueError,'changing stop'):
            converged(a,dict(a,D1_J=39.23))

    def test_energy_and_generator_root(self):
        # 0.2 kg m² per axis. Two joints starting at 12 rad/s store 28.8 J.
        peak,width,energy,stop=envelope(60.,0.,False)
        self.assertAlmostEqual(energy,28.8,places=9)
        self.assertAlmostEqual(stop,width,places=10)
        self.assertAlmostEqual(peak,2*60.*.08*8*.9*12.,places=10)
        self.assertAlmostEqual(source(50.,.01,1509.),30.,places=11)
        self.assertEqual(source(50.,.01,0.),0.)
        with self.assertRaises(ValueError):
            source(50.,0.,24.)

    @unittest.skipUnless((OUT/'live/bank-GND-0.07.json').exists(),'extract both sheets first')
    def test_known_ramp_and_open_brakes(self):
        s=Scenario()
        # The mean of sixteen 100 µF cap voltages must rise by exactly
        # 1 V after 50 µs at 32 A before the first comparator trip.
        power,w,c,d=evolve(s,.07,.1,32.,50.1)
        self.assertEqual((max(c),max(d)),(0,0))
        self.assertAlmostEqual(w[-1,:N].mean(),51.4,places=8)
        with self.assertRaises(ValueError):
            evolve(s,.07,.13,28.,1.)
        # Matched caps and 30 A regeneration keep the solved driver near
        # a half-duty split. This should circulate close to 30/16 A per can.
        row,parts=evaluate(s,30.,duration=1600.)
        self.assertTrue(.48<row['D1_duty']<.56)
        self.assertEqual(row['D2_Hz'],0.)
        self.assertLess(abs(row['max_ac_A']-30./16.),.10)
        self.assertEqual(len(parts),16)
        # 120 A into two 1 Ω branches after turn-on requires at least
        # 60 V. The high-side regulator shutoff is outside this model.
        weak=replace(s,load=.99)
        row,parts=evaluate(weak,120.,duration=4000.)
        self.assertAlmostEqual(row['branch_max_V'],60.,delta=.15)
        self.assertTrue(row['excess58'])


if __name__=='__main__':
    unittest.main()
