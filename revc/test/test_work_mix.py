"""Check the source/load intersection without using its root finder as oracle."""
from dataclasses import replace
import unittest

from revc import work_mix as w
from revc.held import Mismatch


class WorkMix(unittest.TestCase):
    def test_voltage_drop(self):
        # A 32 V source loses 0.05 V/A. The load draws 75 - 1.5*V.
        d=w.Demand(20.,38.,(45.,31.5,18.))
        b=w.Line(((10.,31.5),(30.,30.5),(50.,29.5)),32.,.01)
        l,h=w.solve(d,b)
        self.assertAlmostEqual(l,(32.-75*.05)/(1.-1.5*.05))
        self.assertEqual(l,h)
        self.assertAlmostEqual(d.at(l),75.-1.5*l)

    def test_low_current_bracket(self):
        d=w.Demand(20.,40.,(8.,6.))
        b=w.Line(((10.,32.),(30.,31.)),40.,.01)
        l,h=w.solve(d,b)
        self.assertAlmostEqual(l,32.+.01*(10.-d.at(l)))
        self.assertAlmostEqual(h,40.-.01*d.at(h))
        for k in range(11):
            # Possible decreasing voltage below 10 A, meeting first point.
            def v(i):return 32.+(10.-i)*(.01+.07*k)
            trial=32./(1.-.1*(.01+.07*k))
            self.assertAlmostEqual(v(d.at(trial)),trial)
            self.assertLessEqual(l-1.e-8,trial)
            self.assertGreaterEqual(h+1.e-8,trial)

    def test_potential_second_intersection(self):
        d=w.Demand(20.,40.,(16.,9.))
        l,h=w.solve(d,w.Line(((10.,30.),(20.,29.)),40.,0.))
        self.assertLess(l,30.)
        self.assertEqual(h,40.)
        self.assertGreater(d.at(l),10.)

    def test_outside_domain(self):
        d=w.Demand(20.,38.,(45.,31.5,18.))
        b=w.Line(((10.,31.5),(30.,30.5),(50.,29.5)),32.,.01)
        for fn in [lambda:d.at(19.),lambda:d.at(38.1),
                   lambda:w.solve(d,replace(b,points=b.points[:-1])),
                   lambda:w.solve(d,replace(b,points=((10.,31.),(25.,12.),(45.,9.)))),
                   lambda:w.solve(d,replace(b,points=((10.,18.),(50.,16.)))),
                   lambda:replace(d,amps=(1.,2.))]:
            with self.subTest(check=fn),self.assertRaises(Mismatch):
                fn()

    def test_watt_peak(self):
        # Current = 50 - V. Both endpoints understate peak at 25 V.
        lo,hi=w.watts(w.Demand(20.,32.,(30.,24.,18.)),20.,32.)
        self.assertEqual(lo,576.)
        self.assertEqual(hi,625.)

    def test_missing_points(self):
        curves=w.sw.load_curves()
        e=w.sw.Exposure('P50B',5)
        b=w.supply(9,e,curves,3.)
        self.assertEqual(b.points[-1][0],150.)
        with self.assertRaises(Mismatch):
            b.dropped(151.)
        with self.assertRaises(Mismatch):
            w.supply(9,e,curves,4.41)

    def test_no_free_regeneration(self):
        self.assertEqual(w.weights({'run':(60.,60.,1800.,1800.)},
                    {'run':.5,'brake':.5}), (1./30.,1./30.,30.,30.))
        for share in w.SHARES.values():
            self.assertAlmostEqual(sum(share.values()),1.)
        with self.assertRaises(Mismatch):
            w.weights({},dict(run=.5))

    def test_constant_current_integral(self):
        s=w.ins.Installation('region',24,w.ins.rail.LIMITS['9'],12)
        e=w.sw.Exposure('P45B',5,0.)
        model=w.Demand(26.1,37.8,(35.,35.))
        loads=dict.fromkeys(w.JOBS,model)
        curves={'P45B':{4.5:[(.1,3.7),(3.,3.7)],10.:[(.1,3.7),(3.,3.7)]}}
        areas,slope=w.integrate(s,loads,e,curves,2.1,.17)
        self.assertEqual(slope,0.)
        for k,profile in w.SHARES.items():
            x,y,u,v=areas[k]
            self.assertAlmostEqual(x,2.*5./(35.*(1.-profile['brake'])))
            self.assertAlmostEqual(x,y)
            self.assertAlmostEqual(u,3.7*s.cells*5.*2.)
            self.assertAlmostEqual(u,v)

    def test_nonlinear_at_chart_intersection(self):
        s=w.ins.Installation('region',24,w.ins.rail.LIMITS['9'],12,extra='both')
        e=w.sw.Exposure('P45B',5)
        curves=w.sw.load_curves()
        f,_=w.floor_and_grant(s)
        model,_=w.survey(s,'help',f)
        paths=w.ip.sized(s,w.a).paths()
        for q in (.1,1.6,3.,4.):
            v,h=w.solve(model,w.supply(9,e,curves,q))
            self.assertAlmostEqual(v,h)
            i=w.ip.solve(s,*paths,'help',v,w.a)[0]['source_A']
            # Interpolate capacity against the two surrounding current curves
            # in the reverse order from the work-mix solver.
            cell=w.sw.interp(w.sw.combine(curves['P45B'],i/5.),q)
            self.assertLess(abs(v-(9.*cell-i*.003)),.001)
            self.assertLess(abs(model.at(v)-i),.03)
