"""Exercise dimensional extremes and reject stale chip land assumptions."""
from copy import deepcopy
import math
import unittest

from flex_fit import SMALL,LARGE,CASES,corners,inner,site,LIVE,read


class Flexible(unittest.TestCase):
    def test_all_three_small_land_examples_violate_link_rule(self):
        for row in CASES[SMALL][-1]:
            self.assertAlmostEqual(corners(SMALL,row)['gap_mm'],.54)
        self.assertAlmostEqual(corners(SMALL,CASES[SMALL][-1][-1])['court_end_mm'],-.10)

    def test_unequal_bands(self):
        self.assertAlmostEqual(inner((1.7,2.3),(.25,.75),.60),.10)
        # Increase S. The most encroaching end now occurs at an
        # intermediate length, not the shortest allowed chip length.
        self.assertAlmostEqual(inner((1.7,2.3),(.25,.75),1.),.25)
        with self.assertRaises(ValueError):
            inner((1.7,2.3),(.25,.75),2.)

    def test_board_bounds(self):
        board=read(LIVE/'board.json')
        catalog=read(LIVE/'chip-sources.json')
        targets=[p for p in board.values() if p['mpn'] in CASES]
        self.assertEqual(len(targets),34)
        for f in targets:
            a=catalog[f['mpn']]['dims_mm']
            grid=site(f,a)[-1]
            self.assertGreater(grid['gap_after_growth_mm'],.60)
            self.assertLess(grid['side_margin_mm'],0.)
            self.assertGreater(grid['opposite_print_mm'],.26)
            self.assertFalse(grid['gap_below_point6'])
            moved=deepcopy(f)
            moved['pads'][1]['xywh'][0]-=.06
            with self.assertRaisesRegex(ValueError,'geometry'):
                site(moved,a)
            wrong=deepcopy(a)
            wrong['B'][0]*=2
            with self.assertRaisesRegex(ValueError,'order drawing'):
                site(f,wrong)

    def test_rotation_and_etch(self):
        for code in (SMALL,LARGE):
            sheet=CASES[code]
            c,y,x,v,w=sheet[-1][1]
            q=corners(code,(c,y,x,v,w))
            for sign in (-1,1):
                for deg in (0.,.25,.5,1.):
                    a=sign*math.radians(deg)
                    for side in (-1,1):
                        u=sheet[0][1]*.5
                        z=sheet[1][1]*.5*side
                        toe=c+y*.5-.025-.1-(u*math.cos(a)+z*math.sin(a))
                        self.assertGreaterEqual(toe+1.e-10,q['toe_mm'])


if __name__=='__main__':
    unittest.main()
