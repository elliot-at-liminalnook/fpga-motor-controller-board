"""Placement margin controls, including a reversed terminal and a rounded corner."""
import json
import math
import unittest
import shapely as sh
from shapely import affinity
from alignment import (OUT,TRIALS,intersects,assess,chip_strip,ti_strip,socket_strip)
from corner_fit import evaluate,land,shape


class Alignment(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        def obj(file):
            return json.loads((OUT/'live'/(file+'.json')).read_text())
        cls.board=obj('board')
        cls.dims=obj('chip-sources')

    def test_minimum(self):
        self.assertAlmostEqual(intersects(1.,.5,0.,(.95,1.25),.2)[0],.2)
        self.assertAlmostEqual(intersects(1.,.5,.35,(.95,1.25),.2)[0],.1)
        self.assertEqual(intersects(1.,.5,.5,(.95,1.25),.2)[0],0.)
        with self.assertRaises(ValueError):
            intersects(1.,.5,-.01,(1.,),.2)

    def test_ten_exceptions(self):
        which=[q for q in self.board.values() if q['mpn']=='C0805J104K1RACAUTO']
        self.assertEqual(len(which),10)
        for part in which:
            for pad in part['pads']:
                n=int(pad['pin'])
                g=chip_strip(self.dims[part['mpn']],n)
                wrong=chip_strip(self.dims[part['mpn']],3-n)
                z=assess(part,pad,g,TRIALS['loose'],True)
                self.assertAlmostEqual(z['area_mm2'],.25*.95)
                self.assertEqual(assess(part,pad,wrong,TRIALS['center'])['area_mm2'],0.)

    def test_rotated_and_large_terminals(self):
        part=self.board['U2401']
        for p in part['pads']:
            if not p['pin']:
                continue
            n=int(p['pin'])
            s=ti_strip('RMQ0024A',n,25)
            if n in (3,9,15,21):
                self.assertEqual(max(s.h,s.w),.35)
            if n!=25:
                opposite=ti_strip('RMQ0024A',(n-1+12)%24+1,25)
                self.assertEqual(assess(part,p,opposite,TRIALS['center'])['area_mm2'],0.)
            self.assertGreater(assess(part,p,s,TRIALS['center'],True)['area_mm2'],0.)

    def test_fixed_toe(self):
        part=self.board['J2501']
        for p in part['pads']:
            if not p['pin']:
                continue
            n=int(p['pin'])
            g=socket_strip(n)
            self.assertAlmostEqual(assess(part,p,g,TRIALS['center'])['area_mm2'],.005)
            self.assertEqual(assess(part,p,socket_strip(61-n),TRIALS['center'])['area_mm2'],0.)

    def test_rectangle_lower_bound(self):
        # Exhaust yaw, both end lengths, eight shift directions and two sides
        # of a rounded resistor land using direct intersection in board axes.
        part=self.board['R1317']
        p,=[q for q in part['pads'] if q['pin']=='1']
        x,y,w,h=p['xywh']
        r=p['corner_mm']
        t=TRIALS['loose']
        metal=sh.box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r-t.edge,quad_segs=64)
        lead=chip_strip(self.dims[part['mpn']],1)
        bound=assess(part,p,lead,t)['area_mm2']
        self.assertGreater(bound,0.)
        for length in lead.ends_x:
            band=sh.box(-length,-lead.h/2,-length+lead.w,lead.h/2)
            for yaw in (-t.yaw,0.,t.yaw):
                for a in range(8):
                    u=math.pi*a/4.
                    moved=affinity.translate(affinity.rotate(band,yaw,origin=(0.,0.)),
                                             t.radius*math.cos(u),t.radius*math.sin(u))
                    self.assertGreaterEqual(moved.intersection(metal).area+1.e-8,bound)

    def test_chord(self):
        for r in (0.,.5,1.):
            direct=evaluate(3.1,.15,'edge',r,0.,0.,0.,steps=96)
            self.assertAlmostEqual(direct['area_mm2'],math.pi*.05**2/4,delta=1.e-7)
            tangent=evaluate(3.1,.15,'edge',r,.05,0.,0.)
            self.assertLess(tangent['area_mm2'],1.e-12)
            bare=evaluate(3.1,.15,'edge',r,.05,0.,.01)
            self.assertAlmostEqual(bare['gap_mm'],.01)
            grown=evaluate(3.1,.15,'edge',r,.05,0.,.01,.1)
            self.assertGreater(grown['area_mm2'],.003)

    def test_corner_interpretations(self):
        self.assertEqual(shape(3.,.25,'edge',0.,12).bounds,(1.25,1.25,1.45,1.45))
        self.assertEqual(shape(3.,.25,'metal',0.,12).bounds,(1.2,1.2,1.45,1.45))
        self.assertGreater(land(.05,.10,0.,12).area,land(.05,0.,0.,12).area)
        with self.assertRaises(ValueError):
            shape(3.,.25,'missing',1.,12)


if __name__=='__main__':
    unittest.main()
