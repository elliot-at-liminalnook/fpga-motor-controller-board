from dataclasses import replace
from itertools import product
import math
import unittest

import numpy as np

from revc import installed_power as ip, bus_pulses as bp
from revc.held import Mismatch


class Installation(unittest.TestCase):
    def test_no_inverse_power_or_edge_extrapolation(self):
        for v in (21.999,46.001):
            with self.assertRaises(Mismatch):
                ip.bracket(v)
        for v in (22.,23.1,23.2,23.4,33.6,33.61,46.):
            self.assertAlmostEqual(sum(a*b for a,b in ip.bracket(v)),v)
        with self.assertRaises(Mismatch):
            ip.Overhead(coil_efficiency=1.01)

    def test_charge_and_ripple(self):
        for k,g in bp.PROFILES:
            for speed in (-1,0,1):
                point=bp.job(k,g,23.2,'continuous',speed)
                first=np.array(bp.command(point,360))
                _,var,_=bp.constant(*first)
                estimate=ip.pulses(point.current,point.volts,
                    *point.axis().voltage(point.current,point.speed),speed==0)
                reference=math.sqrt(float(var.max() if not speed else var.mean()))
                self.assertAlmostEqual(estimate,reference,delta=1.e-4)
        self.assertEqual(ip.pulses(0.,30.,1.,3.,False),0.)

    def test_single_admissible_path_and_brute_minimum(self):
        h=ip.h
        s=h.Setting()
        tree=h.Tree([-1,0,0])
        edges=[h.Edge('p',.32,2,.0001,0),h.Edge('a',1.,2,.0005,0),h.Edge('b',.40,2,.0006,0)]
        fixed=[.0001,.002,.002]
        continuous=[12.,5.,7.]
        boost=[45.,30.,15.]
        actual,_=ip.minimum(tree,s,edges,fixed,continuous,boost)
        options=[]
        for e,c,b,r in zip(edges,continuous,boost,fixed):
            options.append([(x.grams,(2.*x.R(s)+r)*b)
                for i in range(len(h.CABLE)) for x in [replace(e,gauge=i)]
                if c*c*h.resist(s,i)<=h.guide(s,i)])
        possible=[d[0]+a[0]+b[0] for d,a,b in product(*options)
                  if d[1]+max(a[1],b[1])<=s.supply[0]*s.drop_target]
        self.assertAlmostEqual(sum(x.grams for x in actual),min(possible))
        with self.assertRaises(h.WireLimit):
            ip.minimum(tree,s,edges,[.03,0.,0.],continuous,boost)

    def test_additional_load_breaks_original_feeder_budget(self):
        s=ip.pop.System('buy')
        unchanged=ip.h.size(s.plan.layout,s.wire)
        row=ip.solve(s,*unchanged,s.wire,'peak',23.2)[0]
        self.assertGreater(row['max_drop_pct'],5.)
        increased=ip.case(s)
        self.assertLessEqual(increased['peak_drop_pct'],5.)
        self.assertGreater(increased['wire_g'],sum(x.grams for group in unchanged[1:] for x in group))

    def test_coils_and_signed_meter(self):
        s=ip.pop.System('region')
        wire=ip.sized(s)
        for event in ('hold','run','brake','exchange'):
            result,f,units,points=ip.solve(s,*wire.paths(),event,23.2)
            self.assertAlmostEqual(result['coil_W'],8.*(4.7+6.7)/.90)
            got=sum(x[0] for x in points)+sum(f.watts)+ip.shared_power(s,ip.NORMAL)
            self.assertAlmostEqual(got,result['source_W'],places=5)
            if event=='exchange':
                self.assertGreater(result['branch_draw_A'],0.)
                self.assertGreater(result['branch_return_A'],0.)
            if event=='brake':
                self.assertLess(result['source_W'],0.)
            if event=='run':
                self.assertAlmostEqual(result['shaft_W'],8.*(.8+20.+230.4))
                self.assertAlmostEqual(result['winding_W'],8.*(2.1+15.+52.65))
                self.assertAlmostEqual(result['joint_output_W'],8.*(.56+16.+207.36))
                self.assertLess(result['joint_eff_pct'],100.)
                for unit in set(units):
                    bound=ip.ceiling(unit,22.04,33.6)
                    self.assertGreaterEqual(bound,max(unit.point(v)[0]/v for v in np.linspace(22.04,33.6,13)))

    def test_branches_do_not_lose_custom_series_cost_or_duplicate_purchase(self):
        for name in ('local','buy','heavy-only'):
            s=ip.pop.System(name)
            area=ip.h.groups(s.plan.layout,s.wire)[-1]
            loads=ip.loads(s,area,'run',ip.NORMAL,s.wire)
            by_job={x.k:x for x in loads}
            self.assertEqual(len(by_job),3)
            for k,d in by_job.items():
                if d.bought:
                    self.assertEqual(d.phase_W,0.)
                    self.assertEqual(d.bank,0.)
                else:
                    self.assertGreater(d.bank,0.)
                    self.assertAlmostEqual(d.phase_W,1.5*d.i**2*(ip.dh.SENSE[k]+.001))
