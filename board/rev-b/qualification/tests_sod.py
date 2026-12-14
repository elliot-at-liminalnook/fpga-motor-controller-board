"""Check manufacturer readout and prove wrong footprints fail."""
import unittest
from copy import deepcopy

from sod_mask import wet,MPN,reference,edges,land,LIVE,read


class Diode(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.board=read(LIVE/'board.json')

    def test_vector(self):
        _,q=reference()
        for k,v in [('copper',1.2),('paste',1.1),('resist',1.4)]:
            self.assertLess(abs(q[k+'_mm']-v),.003)
        for a,b in zip(q['occupied_mm'],[4.4,2.1],strict=True):
            self.assertLess(abs(a-b),.003)

    def test_all(self):
        self.assertEqual(sum(len(land(q)) for q in self.board.values() if q['mpn']==MPN),24)

    def test_shift(self):
        self.assertAlmostEqual(edges(.025)['over_print_mm'],-.025)
        self.assertAlmostEqual(edges(.050)['over_copper_mm'],0.)
        self.assertAlmostEqual(edges(.10)['over_print_mm'],.05)

    def test_wide_mask_exposes_more_trace(self):
        import shapely as s
        land=s.box(-.6,-.6,.6,.6)
        paste=s.box(-.55,-.55,.55,.55)
        copper=land.union(s.box(.4,-.15,.9,.15))
        small=wet(land,land.buffer(.025),copper,paste)
        wide=wet(land,land.buffer(.100),copper,paste)
        self.assertAlmostEqual(small['extra_metal_mm2'],.025*.3)
        self.assertAlmostEqual(wide['extra_metal_mm2'],.100*.3)
        self.assertAlmostEqual(wide['least_print_mm2'],1.21)
        self.assertGreater(small['print_loss_pct'],4.)

    def test_wrong_size_or_cathode(self):
        q=self.board['D102']
        for feature in ('F.Paste','F.Mask'):
            p=deepcopy(q)
            next(a for a in p['pads'] if feature in a['layers'])['xywh'][3]+=.05
            with self.assertRaises(ValueError):
                land(p)
        with self.assertRaises(ValueError):
            land(dict(q,deg=-q['deg']))
        p=deepcopy(q)
        for item in p['pads']:
            if item['pin']:
                item['pin']=str(3-int(item['pin']))
        with self.assertRaises(ValueError):
            land(p)


if __name__=='__main__':
    unittest.main()
