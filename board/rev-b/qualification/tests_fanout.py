"""Independent unit examples for receiver delay and failed bias."""
from dataclasses import replace
import math
import unittest
from types import SimpleNamespace as NS

from fanout import Cache,MODELS,crossing,detached,trial,wire,logic,OUT,assure
import json


class Fanout(unittest.TestCase):
    def test_half_swing(self):
        # 10 kΩ and 100 pF give 1 µs. Offset the local return by a volt.
        for rise in (True,False):
            self.assertAlmostEqual(crossing(1.,5.,3.,10000.,100.,rise),1000.*math.log(2.))
        with self.assertRaises(ValueError):
            crossing(1.,5.,5.,10000.,100.,True)

    def test_only_12_drivers_and_6_resistors(self):
        x=trial('DRIVER_EN',(0.,0,0,0.),MODELS[1])
        self.assertAlmostEqual(x['load_low_mA'],1.08)
        self.assertAlmostEqual(x['load_high_mA'],1.08+6*3600./46060)
        self.assertAlmostEqual(x['load_pF'],120.)
        self.assertAlmostEqual(x['short_W'],3.6**2/(33*.98))
        self.assertGreater(x['short_W']*1000,x['hot_rating_mW'])
        y=trial('ALLOW_A',(0.,0,0,0.),MODELS[1])
        self.assertEqual(y['load_pF'],65.)
        z=trial('BLOCK_B',(0.,0,0,0.),MODELS[1])
        self.assertEqual(z['load_pF'],60.)
        self.assertLess(z['load_high_mA'],z['load_low_mA'])

    def test_weak_source_and_reversed_returns(self):
        op=NS(pin={'3V3':{'U1615.14':3300.,'U107.14':3300.},
                   'GND':{'U1615.7':10.,'U107.7':0.}},case='unit',name='a')
        row=trial('ALLOW_A',(0.,0,0,0.),MODELS[1])
        r=logic(row,op,0.,'U1615','U107.2')
        self.assertAlmostEqual(r['off_ground_mV'],10.)
        self.assertAlmostEqual(r['low_margin_V'],.26*3.3-.010-row['low_loss_V'])
        weak=replace(MODELS[1],up=5000.)
        with self.assertRaises(ValueError):
            logic(trial('ALLOW_A',(0.,0,0,0.),weak),op,0.,'U1615','U107.2')

    def test_open_common_resistor(self):
        cache=Cache()
        board=json.loads((OUT/'live'/'board.json').read_text())
        for n in ('DRIVER_EN','ALLOW_A','BLOCK_B'):
            assure(cache,n,board)
            metal=cache.read(n)
            group,=[i for i in detached(metal,MODELS[1]) if i['open']=='part']
            self.assertEqual(len(group['inputs'].split()),12)
            self.assertEqual(group['pulls'],6)
            self.assertLess(group['length_mm'],wire(cache,n)[0])
            if n=='DRIVER_EN':
                self.assertAlmostEqual(group['bias_ohm'],1./(6./47940.+12./50000.))
            else:
                self.assertAlmostEqual(group['bias_ohm'],7990.)
                self.assertAlmostEqual(group['adverse_leak_V'],12.e-6*7990.)
        with self.assertRaises(ValueError):
            assure(cache,'DRIVER_EN',dict(board,R1519={'mpn':'RC0805FR-0775RL'}))


if __name__=='__main__':
    unittest.main()
