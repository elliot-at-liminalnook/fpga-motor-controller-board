"""Reject incorrect power, missing pulses and swapped device roles."""
from copy import deepcopy
import json
import math
import unittest
from switch_duty import OUT,brakes,locations,verify,event,fitted,dose,summarize,expected_cases


class Pulses(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.parts={t['function']:t for t in json.loads((OUT/'live'/'board.json').read_text()).values()}
        cls.phase=next(locations())[1]
        cls.brake=next(brakes())[1]

    def test_rectangular_pulse(self):
        # 10 A for 20 ns, 2 ohms. 200 W peak and 4 µJ per pulse.
        r=event(10.,2.,2.,100.,20000)
        for k,v in dict(rect_ns=20.,peak_W=200.,energy_uJ=4.,repeat_W=.08,rms_A=.2).items():
            self.assertAlmostEqual(r[k],v)
        for args in [(0.,2.,2.,100.,1.),(10.,2.,2.,19.,1.),(1.,.2,1.,60000.,20000),
                     (10.,math.nan,2.,100.,5000.)]:
            with self.assertRaises(ValueError):
                event(*args)

    def test_wiring_and_population(self):
        visited=set()
        for case in (self.phase,self.brake):
            for dev in fitted(case.leg,case):
                value=self.parts[case.leg+'.'+dev.key]
                verify(value,dev,case.leg)
                visited.add(value['ref'])
                with self.assertRaises(ValueError):
                    verify(dict(value,dnp=True),dev,case.leg)
                wrong=deepcopy(value)
                next(p for p in wrong['pads'] if p['pin']=='1')['net']='moved'
                with self.assertRaises(ValueError):
                    verify(wrong,dev,case.leg)
        self.assertEqual(len(visited),26)

    def test_gate_inspection_covers_each_leg(self):
        from switch_duty import inspect_gates
        selected=inspect_gates(self.parts,'fixture')
        self.assertEqual(len(selected),36)
        self.assertIn('C603',{v['ref'] for v in selected})
        broken=dict(self.parts)
        broken['BW.GXL']=dict(broken['BW.GXL'],mpn='similar')
        with self.assertRaisesRegex(ValueError,'ordering code'):
            inspect_gates(broken,'fixture')

    def test_voltage_class_and_reverse(self):
        dev=next(t for t in fitted('AU',self.phase) if t.key=='BK')
        sol={'BK_I2us':1000.,'BK_peakA':55.,'BK_uJ':22.,'BK_peakV':82.,'BK_minV':-.2}
        load=dose(dev,self.phase,sol,{'BK':(100000.,.022)},20000)
        self.assertIn('polarity',load['flags'])
        self.assertIn('voltage',load['flags'])
        self.assertIn('ripple',load['flags'])
        self.assertAlmostEqual(load['comparison_Hz'],10240.)
        self.assertAlmostEqual(load['repeat_W'],.44)

    def test_series_loss_allocated_once(self):
        pair=[t for t in fitted('AU',self.phase) if t.branch=='DAMP']
        sol={'DAMP_I2us':.1,'DAMP_peakA':2.,'DAMP_uJ':.0352,'DAMP_peakV':60.,'DAMP_minV':16.}
        def loss(t):
            return dose(t,self.phase,sol,{'DAMP':(35.,.352)},20000)['energy_uJ']
        r,c=map(loss,pair)
        self.assertAlmostEqual(r,.033)
        self.assertAlmostEqual(c,.0022)
        self.assertAlmostEqual(r+c,.0352)
        sol['DAMP_uJ']=.033
        with self.assertRaises(ValueError):
            loss(pair[1])

    def test_brake_banks_have_distinct_cases(self):
        for leg in ('D1','D2'):
            selected={(k,hz,'brakes') for k,p in brakes() if p.leg==leg for hz in (1000,5000,9500)}
            for k,p in brakes():
                if p.leg==leg:
                    for name,hz,_ in selected:
                        if name==k:
                            self.assertLessEqual(p.stop*hz,1.e9)
            self.assertEqual(len(selected),48)
            self.assertEqual(selected,expected_cases(leg))
            sample=[dict(ref='C1101',leg=leg,case=k,rate_Hz=hz,batch=b) for k,hz,b in selected]
            sample[0]['rate_Hz']=2500
            with self.assertRaisesRegex(ValueError,'Unexpected'):
                summarize(sample)

    def test_missing_record(self):
        with self.assertRaises(ValueError):
            summarize([dict(ref='C1102',leg='D1')])


if __name__=='__main__':
    unittest.main()
