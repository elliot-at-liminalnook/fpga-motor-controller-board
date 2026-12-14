"""Challenge a misplaced power lead, wrong opening and impossible fit claims."""
from copy import deepcopy
import math
import random
import unittest

import socket_seating as s


class SocketFoot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        board=s.read(s.LIVE/'board.json')
        cls.parts={r:board[r] for r in ('J2501','J2502')}
        cls.positions=list(s.observations(cls.parts))

    def test_wrong_opening(self):
        for name in ('x','paste_margin_mm','shape','xywh'):
            board=deepcopy(self.parts)
            pad=next(p for p in board['J2502']['pads'] if 'F.Paste' in p['layers'])
            change={'x':pad['x']+.1,'shape':'CIRCLE','paste_margin_mm':[.005,0.],
                    'xywh':[pad['xywh'][0],pad['xywh'][1],.17,.62]}
            pad[name]=change[name]
            with self.subTest(name=name):
                self.assertRaisesRegex(ValueError,'Socket opening',list,s.observations(board))

    def test_missed_print_reproduces(self):
        for pin,x in ((50,3.8),(52,4.2)):
            cases=s.witness(self.positions,s.TRACES['study'],pin)
            self.assertEqual(len(cases),6)
            for v in cases:
                theta=math.radians(.5)
                # Closest corner, with a 0.10 mm terminal shifted +0.05 mm.
                gap=x*(math.cos(theta)-1)+(v['span_mm']/2-.22)*math.sin(theta)-.010
                self.assertGreater(gap,0.)
                self.assertAlmostEqual(gap,v['gap_mm'],places=10)
                self.assertGreater(v['copper_mm2'],0.)
                self.assertEqual(v['paste_mm2'],0.)
        for v in s.witness(self.positions,s.TRACES['adjusted']):
            self.assertGreater(v['paste_mm2'],.006)

    def test_interval_against_independent_geometry(self):
        rng=random.Random(817)
        for case,c in s.TRACES.items():
            for p in self.positions:
                low=s.limits(p,c)
                if case in ('tight','adjusted'):
                    self.assertGreater(low['paste_min_mm2'],.006)
                for k in range(4):
                    # Sample full-radius displacements and signed extrema.
                    r=rng.uniform(-math.pi,math.pi)
                    angle=rng.choice([-c.yaw,c.yaw])
                    lead=rng.choice([-c.lead,c.lead])
                    pair=[rng.choice([-c.paste,c.paste]) for _ in range(2)]
                    measured=s.place(p,c.radius*math.cos(r),c.radius*math.sin(r),angle,
                                    rng.choice([3.18,3.58]),lead,*pair,c.edge)
                    for q in ('copper','paste'):
                        self.assertGreaterEqual(measured[q+'_mm2']+1.e-11,low[q+'_min_mm2'])

    def test_pair_bound(self):
        self.assertEqual(s.pairs(.025,0.,.10)['total_bound_mm'],.10)
        self.assertAlmostEqual(s.pairs(.025,.25,0.)['total_bound_mm'],.10330364)
        self.assertIsNone(s.pairs(0.,0.,0.)['allowed_mm'])
        self.assertRaises(ValueError,s.pairs,-.025,0.,0.)

    def test_power_contact_swap(self):
        data=deepcopy(self.positions)
        next(r for r in data if r['ref']=='J2501' and r['pin']==50)['net']='5V'
        self.assertRaisesRegex(ValueError,'both power',s.witness,data,s.TRACES['study'])


if __name__=='__main__':
    unittest.main()
