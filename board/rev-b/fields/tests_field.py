"""Closed-form geometries and the minimal plated-contact regression."""
import unittest
import math
import numpy as np
import shapely as s
from metal import Metal,disk,FOIL,Z
from mesh import Mesh,form,ring_labels


def two_holes():
    a,b=disk(1,2,.15),disk(5,2,.15)
    land=s.box(0,0,6,4)
    drilled=land.difference(a.union(b))
    return Metal('two holes',[drilled]*6,[[x,2,.3,str(x),list(range(6))] for x in (1,5)])


class GeometryChecks(unittest.TestCase):
    def test_voltage_probe_does_not_bridge_copper(self):
        from sheets import Network
        from voltmeter import observe
        # Two end contacts on a uniform 10 x 1 mm strip. The test pad
        # covers 80% of the length. Making it equipotential is disruptive.
        pads={'a':s.box(-1,0,0,1),'b':s.box(10,0,11,1),
              'tap':s.box(1,0,9,1),'low':s.box(.5,.3,1.5,.8),
              'end':s.box(11.5,.2,12,.6),'off':s.box(7,4,8,5)}
        copper=Metal('strip',[s.box(-1,0,13,1)]+[s.Polygon()]*5,pads=pads)
        ports={'left':['a'],'right':['b']}
        net=Network(copper,ports,.25)
        mat=net.compile()
        amps={'left':1.,'right':-1.}
        before=mat.solve(amps)
        probes=observe(mat,['low','tap','end'])
        after=mat.solve(amps)
        np.testing.assert_array_equal(before.v,after.v)
        for key,t in [('low',.1),('tap',.5),('end',1.)]:
            v,w=probes[key]
            self.assertAlmostEqual(before.v[v]@w,before.port['right']*t,8)
        with self.assertRaisesRegex(ValueError,'conductor'):
            observe(mat,['off'])
        with self.assertRaises(KeyError):
            observe(mat,['missing'])
        bad=Network(copper,dict(ports,tap=['tap']),.25).compile().solve(amps)
        self.assertAlmostEqual(bad.watts/before.watts,.20,7)

    def test_hardware_over_trace(self):
        from fasteners import clearances
        # The earlier H19 sat above PG12 and AU_SD. Model 0.2 mm tracks.
        m=Metal('fixture',[s.box(74,86.87,80,87.07)]+[s.Polygon() for _ in range(4)]+
                [s.box(74,87.295,80,87.495)])
        r=clearances([m],[[77,85,3.2,'H19.'],[77,83,3.2,'H20.']])
        self.assertEqual([bool(q[-1]) for q in r],[False,False,True,True])
        np.testing.assert_allclose([q[-2] for q in r],[1.87,2.295,3.87,4.295])

    def test_underside_anchor_in_trial(self):
        # The isolated leg has temporary underside anchors. A production
        # board including one must fail the front-only assembly check.
        from layout import Layout,pt,k
        from metal import collect
        b=Layout(76,76)
        f=b.land('X11','trial','TestPoint:TestPoint_Pad_D1.0mm',20,30,0)
        f.SetBoardOnly(True)
        f.Flip(f.GetPosition(),k.FLIP_DIRECTION_LEFT_RIGHT)
        f.FindPadByNumber('1').SetNet(b.net('AU_MCLK'))
        with self.assertRaises(AssertionError):
            collect(b.pcb)
        nets,_=collect(b.pcb,only={'AU_MOTOR'})
        self.assertFalse(nets)

    def test_wrong_laminate(self):
        from metal import BOARD,stack
        from tempfile import TemporaryDirectory
        from pathlib import Path
        self.assertEqual(len(stack(BOARD)),11)
        with TemporaryDirectory() as folder:
            wrong=Path(folder)/'bad.kicad_pcb'
            with BOARD.open() as f:
                txt=f.read(16384)
            wrong.write_text(txt.replace('(thickness 0.035)','(thickness 0.070)',1))
            with self.assertRaises(AssertionError):
                stack(wrong)

    def test_ring_index(self):
        # Coincident outer and inner centers. Find only the drill wall.
        m=two_holes()
        for i in [0,4]:
            mesh=Mesh.build(m,i,[],.2)
            self.assertEqual(set(mesh.tag),{-1,0,1})
            for ix,x in enumerate((1,5)):
                rr=np.linalg.norm(mesh.pts[mesh.tag==ix]-[x,2],axis=1)
                self.assertLess(max(abs(rr-.15)),1.e-4)


    def test_sloping_board_entry(self):
        from mesh import boundary,triangulate,seeds
        # The branch corner produced a zero-area triangle between
        # collinear split points. A centroid test alone classified it inside.
        g=s.Polygon([(12,109),(20.81718,109.01891),(25.671,113.871),(25.,121.),(12,124.)])
        for h in [.25,.16]:
            xy,e,t=boundary(g,[-1],[],h,None)
            pts,tri,_=triangulate(g,xy,e,t,seeds(g,xy,h,None))
            a,_,_=form(pts,tri)
            self.assertGreater(a.min(),1.e-10)
            self.assertAlmostEqual(a.sum(),g.area)



from sheets import Network,Process


def top(g,pads):
    return Metal('top',[g]+[s.Polygon() for _ in range(5)],[],pads)


class FieldTests(unittest.TestCase):
    def test_rectangle(self):
        # 20 mm between the contact edges, 4 mm across, 35 um thick.
        # A 10 A current makes 71.42857 A/mm² and 322.377 mW at 100 C.
        copper=s.box(-1,0,21,4).union(s.box(-1,6,7,7))
        m=top(copper,{'L':s.box(-1,0,0,4),'R':s.box(20,0,21,4)})
        for h in [.4,.2,.1]:
            n=Network(m,{'plus':['L'],'minus':['R']},h)
            self.assertAlmostEqual(n.ignored,8.)
            mat=n.compile()
            sol=mat.solve({'plus':10.,'minus':-10.})
            stats=sol.summary()
            self.assertAlmostEqual(sol.watts,10**2*.0225664*20/(4*.035)*.001,places=9)
            self.assertAlmostEqual(stats['face_peak_Amm2'],10/(4*.035),places=6)
            sheet=n.sheets[0]
            self.assertLess(np.max(abs(sol.v[sheet.node]+sheet.mesh.pts[:,0]*10*.0225664/(4*.035))),1.e-7)
            self.assertRaises(AssertionError,mat.solve,{'plus':10,'minus':-9})

    def test_offset_current_divider(self):
        # An electrode 5 mm from the left and 15 mm from the right.
        # At the same potential the two ends receive a 3:1 split.
        m=top(s.box(0,0,23,5),dict(a=s.box(0,0,1,5),b=s.box(6,0,7,5),c=s.box(22,0,23,5)))
        n=Network(m,{'feed':['b'],'pair':['a','c']})
        sol=n.compile().solve({'feed':40.,'pair':-40.})
        d=sol.summary()['pin_A']
        self.assertAlmostEqual(d['a'],-30.,places=7)
        self.assertAlmostEqual(d['c'],-10.,places=7)
        self.assertAlmostEqual(sol.drop,30.*.0225664/.035,places=7)

    def test_axial_share(self):
        # Two barrels, unequal diameters and isolated flash rings. Each
        # ring meets one plated wall. The fraction scales as d - wall.
        holes=[[x,0,d,ref,list(range(6))] for x,d,ref in [(0.,.25,'a'),(2.,.35,'b')]]
        ring=s.union_all([disk(x,y,.4).difference(disk(x,y,d/2)) for x,y,d,*_ in holes])
        m=Metal('vertical',[ring]*6,holes)
        n=Network(m,{'F':['a','b'],'B':['@0/5','@1/5']},.15)
        for wall in [.020,.025]:
            sol=n.compile(Process(wall=wall)).solve({'F':12.,'B':-12.})
            p=sol.summary()
            self.assertAlmostEqual(sol.resistance,.0225664*1.565/(math.pi*wall*(.6-2*wall)),places=8)
            self.assertAlmostEqual(p['pin_A']['a'],12*(.25-wall)/(.6-2*wall),places=8)
            self.assertLess(np.abs(np.diff(sol.barrel,axis=1)).max(),1.e-9)
            self.assertAlmostEqual(sol.watts,sol.barrel_w.sum(),places=8)

    def test_spreading(self):
        # Two coaxial contacts, a factor of 8 in radius. For a disc of
        # thickness t the resistance is rho log(8)/(2 pi t).
        m=top(disk(0,0,5),dict(a=disk(0,0,.5),b=disk(0,0,5).difference(disk(0,0,4))))
        expected=.0225664*math.log(8)/(2*math.pi*.035)
        errors=[]
        for h in [.24,.12,.06]:
            n=Network(m,{'feed':['a'],'return':['b']},h,tol=.0001)
            sol=n.compile().solve({'feed':10.,'return':-10.})
            errors.append(abs(sol.resistance/expected-1))
            sol.summary()
        self.assertLess(errors[-1],.003)
        self.assertLess(errors[-1],errors[0]*.15)
        print('Radial resistance mOhm hand, relative errors',expected,errors)

    def test_gap(self):
        # A tiny real clearance must never conduct. Coincident x or y
        # alone is insufficient to join across either void.
        pts=s.union_all([s.box(0,0,4,2),s.box(4.015,0,8,2)])
        m=top(pts,dict(a=s.box(0,0,1,2),b=s.box(7,0,8,2)))
        with self.assertRaises(AssertionError):
            Network(m,{'feed':['a'],'return':['b']},.1).compile()


class Cuts(unittest.TestCase):
    def test_horizontal_flow_in_post_walls(self):
        # A row of four plated holes bypasses part of the foil. All
        # 10 A must still cross between the two adjacent pad edges.
        plate=s.box(0,0,6,1.5)
        posts=[[x,.75,.6,'',list(range(6))] for x in (1.5,2.5,3.5,4.5)]
        void=s.union_all([disk(x,y,d/2.) for x,y,d,*_ in posts])
        m=Metal('holes',[plate-void]*6,posts,dict(a=s.box(0,0,1,1.5),b=s.box(5,0,6,1.5)))
        from compare import compare
        for h in [.20,.10]:
            sol=Network(m,dict(left=['a'],right=['b']),h).compile().solve(dict(left=10.,right=-10.))
            r=compare(sol,(0,1.,5.))
            # Nodal projection accounts for the pair of slice edges.
            self.assertAlmostEqual(r[6]+r[-1],10.,places=7)
            self.assertLess(abs(r[6]-10.),.02)
            self.assertLess(r[-3],6.2)
            self.assertGreater(r[-2],3.8)
            self.assertRaises(AssertionError,compare,sol,(0,0.,5.))


    def test_floating_land_shunts_one_quarter(self):
        # With a perfectly conducting floating contact from x=2 to x=3
        # the horizontal foil sees current over just 3 of the 4 mm.
        from compare import compare
        m=top(s.box(0,0,6,2),dict(a=s.box(0,0,1,2),b=s.box(5,0,6,2),c=s.box(2,0,3,2)))
        sol=Network(m,dict(left=['a'],right=['b'],free=['c']),.15).compile().solve(dict(left=10.,right=-10.))
        r=compare(sol,(0,1.,5.))
        self.assertAlmostEqual(r[6],10.)
        self.assertAlmostEqual(r[-4],2.5)
        self.assertAlmostEqual(r[-3],7.5)
        self.assertAlmostEqual(r[-2],0.)

    def test_triangle(self):
        from compare import fraction
        x=np.array([[0.,0.,1.],[0.,1.,1.],[0.,.5,1.]])
        self.assertLess(max(abs(fraction(x,.5)-[.75,.25,.50])),1.e-12)
        self.assertTrue(np.array_equal(fraction(x,1.),[1.,1.,1.]))

    def test_heat_square(self):
        from windows import square
        # A 2 x 2 square, two triangles entirely covering it. Each
        # contributes 3 W/mm², so a 1 mm square contains exactly 3 W.
        a=np.array([[0.,0.],[2.,0.],[2.,2.],[0.,2.]])
        q=a[[[0,1,2],[2,3,0]]]
        best,xy,count=square(q,np.array([6.,6.]),np.array([2.,2.]))
        self.assertAlmostEqual(best,3.)
        self.assertTrue(all(.5<=v<=1.5 for v in xy))

    def test_primitive(self):
        from compare import compare,widths
        shape=s.box(0,0,20,4)
        q=shape.difference(s.box(5,1,6,2))
        self.assertTrue(np.allclose(widths(q,0,np.array([1.,5.5,11.])),[4.,3.,4.]))
        self.assertTrue(np.allclose(widths(q,1,np.array([.5,1.5,3.])),[20.,19.,20.]))
        m=top(shape,dict(a=s.box(0,0,1,4),b=s.box(19,0,20,4)))
        sol=Network(m,{'feed':['a'],'return':['b']},.27).compile().solve({'feed':10.,'return':-10.})
        row=compare(sol,(0,2.31,17.39))
        self.assertAlmostEqual(row[3],.0225664*(17.39-2.31)/(.035*4))
        self.assertAlmostEqual(row[3],row[5])
        self.assertAlmostEqual(row[6],10.)


if __name__=='__main__':
    unittest.main()
