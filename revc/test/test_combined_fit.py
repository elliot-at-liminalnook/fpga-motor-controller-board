import unittest
from revc import combined_fit as c
from revc.held import Mismatch


class Combined(unittest.TestCase):
    def test_physical_conflicts(self):
        inputs=c.signals()
        c.map_check(inputs,c.TRANSFER)
        old={r['port'] for r in c.original.roles()}
        self.assertEqual(old&c.QUIET,{'PB13','PB14'})
        for pin in ('PB14','PB6','PC6','PA13','PF0'):
            swapped=[dict(x,port=pin) if x['role']=='Report clock' else x for x in inputs]
            with self.assertRaises(Mismatch):c.map_check(swapped,c.TRANSFER)
        for a,b in (('Gateway receive','Gateway reply'),('Rotor A','Rotor B'),
                    ('Phase U high','Phase U low'),('Phase W high','Phase V high')):
            swapped=[dict(x,role={a:b,b:a}.get(x['role'],x['role'])) for x in inputs]
            with self.assertRaises(Mismatch):c.map_check(swapped,c.TRANSFER)

    def test_resources(self):
        self.assertEqual([x['units'] for x in c.alternatives() if x['fits']],['BEF'])
        for options in (dict(encoder=3),dict(network=4),dict(adiv=1),dict(source=0x400)):
            with self.assertRaises(Mismatch):c.map_check(c.signals(),c.TRANSFER,**options)
        for bad in (dict(SPI2_RX=12),dict(TIM4_CH3=63),dict(SPI3_RX=15)):
            with self.assertRaises(Mismatch):c.map_check(c.signals(),{**c.TRANSFER,**bad})

    def test_trigger(self):
        for count,phase,want,latest in ((6,2068,343,5632),(7,1680,15,6120)):
            row=c.cadence(count,phase,60)
            self.assertEqual((row['cmp3'],row['last_window']),(want,latest))
            self.assertEqual(row['crossed'],1)
            for k in (0,4,12,16,60,64,108):
                test=c.cadence(count,phase,k)
                self.assertTrue(test['usable'])
                self.assertEqual((test['cmp3']*4+k)%(test['period']*4),test['first_hold'])
            self.assertFalse(c.cadence(count,phase,row['first_hold'])['usable'])
        with self.assertRaises(Mismatch):c.cadence(7,1681,60)
