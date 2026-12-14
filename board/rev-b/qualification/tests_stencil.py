"""A good volume estimate alone cannot identify a displaced or missing deposit."""
import copy
import json
import math
import unittest
from inventory import OUT
from stencil import alternate,aperture_set,metrics,neighbors,print_risk


class Printing(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board=json.loads((OUT/'live'/'board.json').read_text())

    def sample(self,*refs):
        return {r:copy.deepcopy(self.board[r]) for r in refs}

    def test_hirose_and_corners(self):
        a,idx,shapes=aperture_set(self.sample('J2501','U2401','C2406','C1001'))
        self.assertEqual(len(idx['J2501']),60)
        self.assertAlmostEqual(a[idx['J2501'][0]]['ratio_120um'],.18*.62/(1.6*.120))
        self.assertEqual(sum(print_risk(q,105) for q in a),4)
        self.assertEqual(sum(print_risk(q,100) for q in a),0)
        regions,risk=alternate(a,idx,shapes)
        self.assertAlmostEqual(a[idx['C1001'][0]]['short_volume_mm3'],1.6544)
        self.assertEqual(risk,{'J2501':60})
        self.assertEqual(regions[0]['nearest'],'C2406')
        self.assertEqual(regions[0]['overlap'],False)
        self.assertLess(next(q for q in neighbors(a,idx,shapes) if q['ref']=='U2401'
                                   and q['neighbor_um']==125)['remaining_mm'],0.)

    def test_round_windows(self):
        a,_,_=aperture_set(self.sample('Q101'))
        dots=[v for v in a if v['pin']=='9']
        self.assertEqual(len(dots),42)
        self.assertAlmostEqual(dots[0]['area_mm2'],math.pi/4.)
        self.assertAlmostEqual(dots[0]['ratio_125um'],2.)

    def test_regulator_recess(self):
        refs='U902 C906 C907 C908 L902 R903 R904 C905 L901'.split()
        a,idx,shapes=aperture_set(self.sample(*refs))
        trial=alternate(a,idx,shapes)[0][0]
        self.assertTrue(trial['overlap'])
        group=alternate(a,idx,shapes,group=True)[0][0]
        self.assertFalse(group['overlap'])
        self.assertEqual(group['nearest'],'C905')
        self.assertAlmostEqual(group['remaining_mm'],.23)
        self.assertEqual(a[idx['U902'][0]]['alternate_um'],95)
        self.assertEqual(a[idx['U902'][0]]['grouped_um'],100)
        other=self.sample(*refs)
        for p in other['C905']['pads']:
            p['x']+=.25
        a,idx,shapes=aperture_set(other)
        self.assertTrue(alternate(a,idx,shapes,group=True)[0][0]['overlap'])

    def test_rounding_matters(self):
        corner=next(p for p in self.sample('U2401')['U2401']['pads'] if p['pin']=='6')
        self.assertFalse(print_risk(metrics(corner),100))
        corner['corner_mm']=.04
        self.assertTrue(print_risk(metrics(corner),100))

    def test_omit_option(self):
        b=self.sample('R2304')
        self.assertFalse(aperture_set(b)[0])
        b['R2304']['pads'][0]['layers'].append('F.Paste')
        with self.assertRaisesRegex(ValueError,'unwanted'):
            aperture_set(b)

    def test_shifted_window(self):
        b=self.sample('Q101')
        dot=next(p for p in b['Q101']['pads'] if p['shape']=='CIRCLE')
        dot['x']+=20.
        with self.assertRaisesRegex(ValueError,'crosses copper'):
            aperture_set(b)

    def test_extra_window(self):
        b=self.sample('Q101')
        pads=b['Q101']['pads']
        pads.append(copy.deepcopy(next(p for p in pads if p['shape']=='CIRCLE')))
        with self.assertRaisesRegex(ValueError,'Overlapping deposits'):
            aperture_set(b)

    def test_missing_window(self):
        b=self.sample('J2501')
        pads=b['J2501']['pads']
        pads.remove(next(p for p in pads if 'F.Paste' in p['layers']))
        with self.assertRaisesRegex(ValueError,'unprinted solder pad'):
            aperture_set(b)

    def test_closed_mask(self):
        b=self.sample('U701')
        ep=next(p for p in b['U701']['pads'] if not p['pin'] and 'F.Mask' in p['layers'])
        ep['xywh'][2]-=.15
        with self.assertRaisesRegex(ValueError,'crosses mask'):
            aperture_set(b)
