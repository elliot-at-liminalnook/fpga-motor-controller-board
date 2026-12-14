"""Regression checks for U701 and U801. Keep both manufacturer's options."""
import copy
import unittest
from part_evidence import LIVE,read
from thermal_pad import EXAMPLES,check_features,board_measure,volumes,patches,area


class Center(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.real=read(LIVE/'board.json')['U701']
        cls.site=dict(ref='U701',mpn='LM5013DDAR',mask_w_mm=2.71,mask_h_mm=3.4,
                      print_area_mm2=area(2.71,3.4,.05),lead_area_mm2=area(1.55,.6,.05))

    def test_wrong_ground_or_opening(self):
        check_features(self.real)
        for key,field,new in [('9','net','LINK'),('1','xywh',[-2.875,-1.905,2.20,.5]),
                              ('F.Paste','xywh',[0,0,2.40,3.10]),('F.Mask','corner_mm',.0)]:
            p=copy.deepcopy(self.real)
            target,=[v for v in p['pads'] if v['pin']==key or v['layers']==[key]]
            target[field]=new
            with self.assertRaises(ValueError):
                check_features(p)

    def test_missing_ground_or_drill_in_opening(self):
        import shapely as sh
        x,y=self.real['x'],self.real['y']
        plane=sh.box(x-4.,y-4.,x+4.,y+4.)
        pin=[('GND',x,y-3.,.3)]
        clean,_=board_measure(self.real,pin,plane)
        self.assertAlmostEqual(clean['nearest_ground_drill_mm'],1.15)
        with self.assertRaisesRegex(ValueError,'broken top copper'):
            board_measure(self.real,pin,plane.difference(sh.Point(x,y).buffer(.02)))
        with self.assertRaisesRegex(ValueError,'Drill'):
            board_measure(self.real,pin+[('GND',x,y,.2)],plane)

    def test_matching_thickness_only(self):
        for name,ex in EXAMPLES.items():
            results={s['foil_um']:s for s in volumes(self.site,name,ex,'32–37')}
            self.assertEqual(results[90]['vs_example_pct'],'')
            if name=='4214849/B':
                self.assertEqual(results[125]['vs_example_pct'],0.)
                self.assertAlmostEqual(results[100]['vs_example_pct'],-19.9794,3)
                self.assertFalse(results[127]['example_foil'])
            else:
                self.assertEqual(results[125]['vs_example_pct'],'')
                self.assertAlmostEqual(results[127]['vs_example_pct'],23.81524,4)
                self.assertAlmostEqual(results[127]['example_mm3'],.94488)

    def test_older_window_fits_inside_mask(self):
        old='4206322-6/L'
        values=list(patches(self.site,old,EXAMPLES[old],'32–34'))
        self.assertEqual(len(values),8)
        self.assertEqual(sum(r['scenarios'] for r in values),50)
        for r in values:
            if r['size']=='minimum':
                self.assertEqual(r['joint_projection_mm2'],4.3725)
                self.assertGreater(r['print_outside_common_pct'],52.)


if __name__=='__main__':
    unittest.main()
