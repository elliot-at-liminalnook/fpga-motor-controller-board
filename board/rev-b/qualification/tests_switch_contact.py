"""Compare STEP sections with analytic figures and perturbed PCB contacts."""
from copy import deepcopy
import math
from dataclasses import replace
import unittest
from unittest.mock import patch

import shapely as sh
from shapely.affinity import translate
import switch_contact as c


class SwitchContacts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.m=c.scene()
        cls.body,cls.raised,cls.features=c.surface(cls.m)
        cls.part=c.read(c.LIVE/'board.json')['Q101']

    def test_independent_circle(self):
        # Along the straight cut at x=5.5825 the far row's circle at x=5.83
        # has direct overlap equal to the area of one circular segment.
        apertures,_=c.nominal(self.part,self.body,self.raised,256)
        r=.5
        d=5.83-5.5825
        expected=r*r*math.acos(d/r)-d*math.sqrt(r*r-d*d)
        chosen=[a for a in apertures if a['local_x_mm']==5.83 and abs(a['local_y_mm']) in (1.8,3.)]
        self.assertEqual(len(chosen),4)
        for p in chosen:
            self.assertLess(abs(p['projected_mm2']-expected),5e-6)

    def test_misread_units_or_wrong_plane(self):
        for field in ('units','z','missing','area'):
            alt=deepcopy(self.m)
            if field=='units':
                alt['box'][0]*=25.4
            if field=='z':
                alt['solids'][22]['planes'][-1]['box'][2]=.01
            if field=='area':
                alt['solids'][21]['planes'][-1]['area']+=.01
            if field=='missing':
                alt['solids'].pop()
            with self.subTest(field=field):
                self.assertRaises(ValueError,c.surface,alt)

    def test_notch_changes_projected_area(self):
        data=c.lead_checks(self.body)
        self.assertTrue(all(t['old_outside_mm2']>.095 and t['inner_outside_mm2']==0 for t in data))
        original=c.additional
        def old(mpn,pin):
            new=original(mpn,pin)
            return replace(new,ends_x=(5.74,5.94),w=1.) if pin!='9' else new
        with patch.object(c,'additional',old):
            self.assertRaisesRegex(ValueError,'Expected metal',c.lead_checks,self.body)

    def test_shifted_tab_or_solder_at_wrong_corner(self):
        bad=dict(self.body,drain=translate(self.body['drain'],yoff=.45))
        self.assertRaisesRegex(ValueError,'mask',c.nominal,self.part,bad,self.raised)
        power=deepcopy(self.part)
        dot=next(t for t in power['pads'] if t['shape']=='CIRCLE')
        dot['y']+=.1
        self.assertRaisesRegex(ValueError,'datum',c.geometry,power,64)
        flipped=dict(self.part,deg=self.part['deg']+180.)
        self.assertRaisesRegex(ValueError,'datum',c.geometry,flipped,64)

    def test_old_openings_smaller_projected_contact(self):
        # A wrong print can still overlap some metal. Preserve the separate
        # manufacturer drawing test even when all 42 circles touch.
        from transistor_pdf import evaluate,vectors
        power=deepcopy(self.part)
        misplaced=[]
        for dot in power['pads']:
            if dot['shape']=='CIRCLE' and dot['xywh'][0]==1.03 and abs(dot['xywh'][1])==4.2:
                dot['xywh'][0]=4.63
                dot['y']-=3.60*math.sin(math.radians(power['deg']))
                misplaced.append(dot)
        self.assertEqual(len(misplaced),2)
        self.assertRaisesRegex(ValueError,'outside nominal mask',c.nominal,power,self.body,self.raised)
        for dot in misplaced:
            circle=sh.Point(*dot['xywh'][:2]).buffer(.5,quad_segs=256)
            frac=circle.intersection(self.body['drain']).area/circle.area
            self.assertGreater(frac,0.)
            self.assertLess(frac,.03)
        sheet=c.ROOT/c.read(c.HERE/'maker-sources.json')['HSOF8-1']['path']
        check=evaluate(power['pads'],vectors(sheet))
        self.assertFalse(check['passed'])
        self.assertEqual(check['matched'],48)

    def test_recess_union(self):
        f=self.body['drain']
        self.assertTrue(self.raised.intersection(f).area>46.)
        self.assertAlmostEqual(f.union(self.raised).area,62.6898,places=4)


if __name__=='__main__':
    unittest.main()
