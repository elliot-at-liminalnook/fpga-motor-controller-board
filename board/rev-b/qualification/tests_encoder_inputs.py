"""Fault injections on disposable copies of the two real signal paths."""
import unittest

import encoder_inputs as en
from revb.feedback import Encoder,absolute,differential


class EncoderInputs(unittest.TestCase):
    def setUp(self):
        self.board=en.read(en.LIVE/'board.json')
        self.pins=en.rows(en.LIVE/'observed-pins.csv')
        self.sockets=en.rows(en.LIVE/'module-check.csv')
        self.constraints=(en.ELEC/'module-locations.cst').read_text()

    def trace(self):
        return en.routes(self.board,self.pins,self.sockets,self.constraints)

    def test_header_reversal_both_sources(self):
        self.assertEqual(len(self.trace()),8)
        for seq in (self.board['J1901']['pads'],[r for r in self.pins if r['ref']=='J1901']):
            for t in seq:
                if t['pin'] in ('3','4'):
                    t['net']='A_RX_A'+('N' if t['pin']=='3' else 'P')
        self.assertRaises(ValueError,self.trace)

    def test_missing_termination(self):
        self.board['R2011']['dnp']=True
        self.assertRaises(ValueError,self.trace)

    def test_wrong_location(self):
        self.constraints=self.constraints.replace('"A_ENC_D" G4','"A_ENC_D" H8')
        self.assertRaises(ValueError,self.trace)

    def test_analog_information_lost(self):
        e=en.ready()
        e.edge((1.5,1.5),differential(0),differential(0))
        self.assertEqual(e.error,'line')
        for d in (-1,1):
            opened=en.exercise('idle_open',d)
            held=en.exercise('hold',d)
            for a,b in zip(opened,held,strict=True):
                self.assertTrue(a['ready'])
                self.assertEqual({k:v for k,v in a.items() if k!='case'},
                                 {k:v for k,v in b.items() if k!='case'})

    def test_unobservable_false_motion(self):
        for d in (-1,1):
            short=en.exercise('eight_counts',d)
            self.assertTrue(all(s['ready'] for s in short))
            self.assertEqual(short[-1]['error_counts'],8*d)
            long=en.exercise('false_count',d)
            self.assertEqual((long[-1]['fault'],long[-1]['time_us']),('angle mismatch',450))
            self.assertEqual(long[-1]['error_counts'],9*d)
            self.assertFalse(long[-1]['ready'])

    def test_real_motion_and_reversed_decode(self):
        for d in (-1,1):
            self.assertTrue(all(r['ready'] and not r['error_counts'] for r in en.exercise('moving',d)))
            self.assertEqual(en.exercise('reverse_wires',d)[-1]['time_us'],250)
            self.assertEqual(en.exercise('short_A',d)[-1]['fault'],'angle mismatch')

    def test_pin_types_and_fault_latch(self):
        for value in (True,1.,2,-1,'0',None):
            e=en.ready()
            e.pins(value,0,0)
            self.assertEqual(e.error,'pin')
            self.assertFalse(e.verify(absolute(5,0),5,0))
        self.assertFalse(Encoder(4096).reference_ready(0))

    def test_expiration_without_new_serial_data(self):
        for now in (101,99,None,True):
            e=en.ready()
            self.assertTrue(e.reference_ready(100))
            self.assertFalse(e.reference_ready(now))
            self.assertFalse(e.verify(absolute(120,16384),120,0))
        e=en.ready()
        self.assertTrue(e.reference_ready(70))
        self.assertFalse(e.verify(absolute(69,16384),69,0))

    def test_bias_under_load(self):
        cases=en.idle()
        self.assertEqual(len(cases),144)
        self.assertFalse(any(x['above_200mV'] for x in cases if x['bias_each_ohm'] in (0,1000)))
        for x in cases:
            # Current from the test source must reach either receiver or resistor.
            current=x['eight_pairs_mW']/8/x['supply_V']
            self.assertAlmostEqual(current,x['estimated_idle_mV']*(1/x['termination_ohm']+1/x['equivalent_input_ohm']))
            if x['bias_each_ohm']==680:
                self.assertGreater(x['estimated_idle_mV'],247)
                self.assertGreater(x['assumed_sink_mA_2V'],20)


if __name__=='__main__':
    unittest.main()
