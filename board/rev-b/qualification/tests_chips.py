"""Use maker and as-built evidence as separate fixtures. Units are millimeters."""
import json
import unittest
from chips import inspect,axis_overlap,intervals,read_sheet,OUT


def pair(ref,x,w,h):
    # Isolated footprint specimen, keeping the observed package and layer fields.
    sample=json.loads((OUT/'live'/'board.json').read_text())[ref]
    for p in sample['pads']:
        p['xywh']=[-x if p['pin']=='1' else x,0.,w,h]
    return sample,read_sheet(sample['maker'],sample['mpn'])


class Chips(unittest.TestCase):
    def test_flexible(self):
        for ref,pre,now in [('C105',(1.475,1.15,2.7),(1.49,1.42,2.91)),
                            ('C111',(.95,1.,1.45),(.95,1.24,1.56))]:
            bad=inspect(*pair(ref,*pre))
            self.assertEqual(bad['result'],'discrepancy')
            good=inspect(*pair(ref,*now))
            self.assertGreaterEqual(good['gap_mm'],.60)
            self.assertFalse(good['problems'])
        preferred=inspect(*pair('C111',.89,1.24,1.56))
        self.assertIn('traction separation',preferred['problems'])
        self.assertEqual(good['result'],'partial')
        self.assertEqual(good['center_delta_mm'],.06)

    def test_1206(self):
        for ref in ['C102','C2412']:
            self.assertEqual(inspect(*pair(ref,1.475,1.15,1.8))['result'],'discrepancy')
            self.assertEqual(inspect(*pair(ref,1.5,1.15,1.8))['result'],'verified within scope')

    def test_overlap(self):
        p,s=pair('C111',.95,1.24,1.56)
        loc=next(q for q in p['pads'] if q['pin']=='2')
        d=s['dims_mm']
        self.assertEqual(axis_overlap(loc,d,1,.10),(.25,.42,.01))
        loc['xywh'][0]=1.58
        self.assertLess(axis_overlap(loc,d,1)[0],0.)
        self.assertIn('lost contact',inspect(p,s)['problems'])

    def test_missing_layer_or_wrong_source(self):
        f,d=pair('C105',1.49,1.42,2.91)
        f['pads'][0]['layers'].remove('F.Paste')
        self.assertIn('layer',inspect(f,d)['problems'])
        with self.assertRaises(ValueError):
            intervals('L 1mm +/-2mm')
        with self.assertRaises(ValueError):
            read_sheet('Yageo','C1210J155K1RACAUTO')


if __name__=='__main__':
    unittest.main()
