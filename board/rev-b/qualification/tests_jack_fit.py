"""Mechanical faults on disposable copies of the jack and drawing data."""
from copy import deepcopy
import unittest

from jack_fit import (read,ROOT,SOURCE,HERE,LIVE,remaining,lateral,compare,vectors)


class Jack(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        source=read(HERE/'maker-sources.json')[SOURCE]
        cls.holes=vectors(ROOT/source['path'])
        cls.board=read(LIVE/'board.json')['J2401']

    def test_nominal_and_shifted(self):
        self.assertEqual(len(compare(self.board,self.holes)),16)
        self.assertAlmostEqual(remaining(.90,.10),.60)
        self.assertAlmostEqual(remaining(1.02,.15),.62)
        self.assertAlmostEqual(lateral(0.,0.)['side_mm'],.075)
        self.assertLess(lateral(.25,.05)['side_mm'],0.)
        self.assertGreater(lateral(.25,.05,16.8)['side_mm'],.07)
        self.assertLess(lateral(.50,.10,16.8)['side_mm'],0.)

    def test_shifted_wrong_or_too_small(self):
        for change in ('x','identifier','diameter'):
            p=deepcopy(self.board)
            pin=next(q for q in p['pads'] if q['pin']=='9')
            if change=='x':
                pin['x']+=.01
            elif change=='identifier':
                pin['pin']='10'
            else:
                pin['drill'][0]-=.10
            with self.assertRaisesRegex(ValueError,'Jack hole'):
                compare(p,self.holes)

    def test_drawing_disagrees(self):
        moved=[(x+.11,y,w,h) for x,y,w,h in self.holes]
        with self.assertRaisesRegex(ValueError,'linework'):
            compare(self.board,moved)
        with self.assertRaisesRegex(ValueError,'J2401'):
            compare(dict(self.board,deg=180.),self.holes)


if __name__=='__main__':
    unittest.main()
