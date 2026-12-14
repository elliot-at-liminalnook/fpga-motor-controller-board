"""Inject wrong ground construction, hidden drill, missing and shorted pairs."""
from copy import deepcopy
import unittest

import shapely as s
from shapely import affinity as move

from ethernet_art import read_art,closed
from ethernet_lands import LIVE,ORDER,ORIGIN,physical,compare,read,validate
from ethernet_plot import reconcile,Plot
from cam_dimensions import drills


def fixture():
    # Deliberately simple top artwork with five full-width straight traces.
    layer={}
    openings=[]
    stencil=[]
    for j,key in enumerate(ORDER[:5]):
        y=-1.+.5*j
        w=.26 if j==2 else .12
        layer[key]=s.box(-.9,y-w/2,.9,y+w/2)
        for side in (-1,1):
            x=.4175*side
            def rect(h):
                return s.box(x-.2325,y-h/2+.05,x+.2325,y+h/2-.05).buffer(.05,quad_segs=64)
            g=rect(.4 if j==2 else .2)
            layer[key]=layer[key].union(g)
            openings.append(g.buffer(.025))
            stencil.append(rect(.36 if j==2 else .2))
    return layer,s.union_all(openings),s.union_all(stencil),[(-1.48,0.,.2),(1.12,0.,.2)]


def measure(layer,mask,paste,holes):
    def place(g):
        return move.translate(g,*ORIGIN)
    return physical({k:place(v) for k,v in layer.items()},place(mask),place(paste),
                    [(x+ORIGIN[0],y+ORIGIN[1],d) for x,y,d in holes])


class Drawings(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.datum,cls.targets=read_art(read(LIVE/'ti.json')['devices'])

    def test_body_edge_dimension(self):
        q=self.datum
        self.assertAlmostEqual(q['first_leader_pt'],q['body_edge_pt'],3)
        self.assertGreater(q['inset_edge_pt']-q['first_leader_pt'],2.)
        self.assertAlmostEqual(q['metal_depth_mm'],.2,2)

    def test_missing_segment(self):
        with self.assertRaises(ValueError):
            list(closed([[(0.,0.),(1.,0.)],[(1.,0.),(1.,1.)]]))

    def test_assembly_mapping(self):
        part=read(LIVE/'board.json')['U2402']
        validate(part)
        bad=deepcopy(part)
        next(p for p in bad['pads'] if p['pin']=='7')['net']='GND'
        for case in (bad,dict(part,deg=180.),dict(part,dnp=True)):
            with self.assertRaises(ValueError):
                validate(case)

    def test_different_drawings(self):
        a,b,c,d=compare(measure(*fixture()),self.targets,'source')
        self.assertGreater(float(b['common_pct']),99.9)
        self.assertLess(float(d['common_pct']),90.)
        self.assertAlmostEqual(c['center_hole_mm'],.2,3)
        self.assertEqual(a['center_hole_mm'],0.)
        self.assertAlmostEqual(c['full_center_height_mm'],.4,3)
        self.assertAlmostEqual(c['outer_height_mm'],.3,3)
        self.assertAlmostEqual(a['outer_height_mm'],.4,3)

    def test_open_and_short(self):
        layer,m,p,h=fixture()
        cut=s.box(-.02,-1.1,.02,-.9)
        bridge=s.box(-.05,-1.,.05,0.)
        for g in (layer['MDI_TP'].difference(cut),layer['MDI_TP'].union(bridge)):
            with self.assertRaises(ValueError):
                measure(dict(layer,MDI_TP=g),m,p,h)

    def test_bridge_drill_or_missing_aperture(self):
        a,m,p,h=fixture()
        center=s.box(-.20,-.04,.2,.04)
        for case in ((a,m,p,h+[(0.,0.,.20)]),(a,m.union(center),p,h),
                     (a,m,p.union(center),h),(a,m,p.difference(s.box(-1.,-1.3,0.,-0.8)),h)):
            with self.assertRaises(ValueError):
                measure(*case)

    def test_changed_archive_value(self):
        src=compare(measure(*fixture()),self.targets,'source')
        plot=[dict(q,origin='archive') for q in src]
        reconcile(plot,src)
        for change in (dict(bridge_mm=.24),dict(layer='paste'),dict(nearest_drill_edge_mm=.7),
                       dict(common_mm2=.30),dict(package='DQA0010B')):
            with self.assertRaises(ValueError):
                reconcile([dict(plot[0],**change)]+plot[1:],src)

    def test_via_drill_callback_includes_non_component_hit(self):
        t=Plot()
        a=['; #@! TF.FileFunction,Plated,1,6,PTH','M48','FMAT,2','METRIC',
             '; #@! TA.AperFunction,ViaDrill','T1C0.20','%','G90','G05','T1','X268.7Y-120.5','M30']
        self.assertEqual(drills(a,True,record=t.drill),[])
        self.assertEqual(t.holes,[(268.7,120.5,.2)])


if __name__=='__main__':
    unittest.main()
