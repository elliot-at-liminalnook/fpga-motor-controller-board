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

    def test_extended_contact_directions(self):
        from alignment import additional,complex_fit
        for ref,n in [('Q101','1'),('D101','1'),('D102','2'),('D103','2'),('U1101','7'),
                      ('U2103','6'),('R101','2'),('D701','1'),('L901','2'),('Y2401','4')]:
            q=self.board[ref]
            pad,=[p for p in q['pads'] if p['pin']==n]
            strip=additional(q['mpn'],n)
            wrong=additional(q['mpn'],'1' if n!='1' else '2')
            self.assertGreater(complex_fit(q,pad,strip,TRIALS['loose'],True)['area_mm2'],0.,ref)
            self.assertEqual(complex_fit(q,pad,wrong,TRIALS['center'],True)['area_mm2'],0.,ref)
        # No release inference from the total area of circular openings.
        q=self.board['Q101']
        pad,=[p for p in q['pads'] if p['pin']=='9']
        exposed=additional(q['mpn'],'9')
        self.assertAlmostEqual(complex_fit(q,pad,exposed,TRIALS['center'],True)['area_mm2'],.5)
        missing={**q,'pads':[p for p in q['pads'] if 'F.Paste' not in p['layers'] or p['shape']!='CIRCLE']}
        with self.assertRaises(ValueError):
            complex_fit(missing,pad,exposed,TRIALS['center'],True)

    def test_conditional_intervals(self):
        # Directly intersect a range of actual terminal positions with
        # inscribed stencil windows. Lower bound must never exceed the area.
        from alignment import additional,complex_fit
        from terminal_shapes import regions
        import itertools
        for ref,n in [('Q101','1'),('D103','1'),('C1001','2'),('R101','1'),('D101','1')]:
            part=self.board[ref]
            pad,=[p for p in part['pads'] if p['pin']==n]
            strip=additional(part['mpn'],n)
            for t in TRIALS.values():
                common=sh.union_all([sh.box(*bounds) for bounds in regions(part,pad,t,True)])
                low=complex_fit(part,pad,strip,t,True)['area_mm2']
                for x,y,a,dx,dy in itertools.product(strip.ends_x,strip.ends_y,(-1,1),(-1,1),(-1,1)):
                    u,v=strip.sign_x,strip.sign_y
                    lead=sh.box(u*x,v*y,u*(x-strip.w),v*(y-strip.h))
                    lead=affinity.translate(lead,dx*t.lead*('x' in strip.lead_axis),dy*t.lead*('y' in strip.lead_axis))
                    lead=affinity.rotate(lead,a*t.yaw,(0.,0.))
                    lead=affinity.translate(lead,dx*t.radius*.6,dy*t.radius*.8)
                    self.assertGreaterEqual(sh.area(sh.intersection(lead,common))+1.e-9,low)

    def test_independent_special_checks(self):
        from contact_checks import special
        from copy import deepcopy
        for ref,n in [('R101','3'),('J2401','SH'),('J1901','1'),('J1901','M2'),('L801','1')]:
            part=deepcopy(self.board[ref])
            pad=next(p for p in part['pads'] if p['pin']==n)
            self.assertTrue(special(part,pad,TRIALS)[1])
            if n=='SH':
                pad['drill']=[1.8,1.8]
            else:
                pad['xywh'][0]+=.6
            with self.assertRaises(ValueError):
                special(part,pad,TRIALS)

    def test_corner_interpretations(self):
        self.assertEqual(shape(3.,.25,'edge',0.,12).bounds,(1.25,1.25,1.45,1.45))
        self.assertEqual(shape(3.,.25,'metal',0.,12).bounds,(1.2,1.2,1.45,1.45))
        self.assertGreater(land(.05,.10,0.,12).area,land(.05,0.,0.,12).area)
        with self.assertRaises(ValueError):
            shape(3.,.25,'missing',1.,12)


if __name__=='__main__':
    unittest.main()
