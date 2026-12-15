"""Cross-check equal path lengths, bundled services and conductor changes."""
from dataclasses import replace
import math
import unittest
from revc import route_budget as r
from revc.held import Mismatch


class Routing(unittest.TestCase):
    def test_same_reach_from_hub(self):
        for p in r.cases():
            tree,dc,phase = p.topology()
            self.assertEqual(len(phase),p.axes)
            for j,(label,edge) in enumerate(zip(p.setting.jobs,phase,strict=True)):
                k = r.JOBS.index(r.h.LABEL[label])
                measured = edge.length
                q = len(dc)-p.axes+j
                while q!=0:
                    measured += dc[q].length
                    q = tree.parent[q]
                self.assertAlmostEqual(measured,.40+p.run+p.positions[k])

    def test_services(self):
        p = r.Path('central-mcu')
        self.assertAlmostEqual(p.services()['sensor loom'],8*(.95+1.19+1.35))
        self.assertAlmostEqual(p.services()['coil lead'],16*(.95+1.19))
        self.assertAlmostEqual(p.services()['motion pair'],24*.15)
        q = replace(p,name='region')
        self.assertAlmostEqual(q.services()['coil lead'],16*.44)
        self.assertAlmostEqual(q.services()['safety pair'],6*.85+24*.15)
        self.assertAlmostEqual(q.services()['industrial patch'],6*.85)
        q = replace(p,name='local')
        self.assertAlmostEqual(q.services()['motion pair'],8*(.15+.39+.55))
        self.assertAlmostEqual(q.services()['sensor loom'],24*.1)

    def test_wire_and_loss(self):
        p = r.Path('central-mcu')
        a = p.wires()
        b = p.wires((0,1,0))
        self.assertEqual([e.area for e in a.dc],[e.area for e in b.dc])
        self.assertAlmostEqual(b.grams-a.grams,3*8*1.19*(22-19))
        self.assertAlmostEqual(b.usd-a.usd,3*8*1.19*(.45-.42)/.3048)
        per_phase = 1.19*(26.7-20.)*1.e-3*(1.+60.*.00393)
        old,new = r.route(p),r.route(p,(0,1,0))
        self.assertAlmostEqual(old['motor_wire_W']-new['motor_wire_W'],1.5*100.*8*per_phase)
        self.assertGreater(old['granted_A'],142.5)
        self.assertLessEqual(new['granted_A'],142.5)

    def test_grant_steps(self):
        p = r.Path('central-mcu')
        w = p.wires()
        old,mid,small,total,_ = r.reservation(p,w)
        self.assertEqual(old,143.25)
        self.assertLessEqual(mid,142.5)
        self.assertLessEqual(small,mid)
        for unit,value in ((8,old),(16,mid),(64,small)):
            self.assertGreaterEqual(value,total)
            self.assertLess(value,total+25/unit)
            self.assertEqual(value*unit,int(value*unit))

    def test_dc_heat(self):
        p = r.Path()
        w = p.wires()
        for e,i in zip(w.dc,w.running,strict=True):
            q = r.h.CABLE[e.gauge]
            v = q['max_mohm_m']*.001*(1.+.00393*60.)*i*i
            self.assertLessEqual(v,8.*40.*math.pi*.001*q['OD_mm'])
        self.assertLessEqual(max(w.drop),26.1*.05)

    def test_different_physical_legs(self):
        p = r.Path()
        rows = [r.route(replace(p,name=name)) for name in ('region','local','region-star')]
        self.assertTrue(all(abs(y['output_W']-1791.36)<1.e-6 for y in rows))
        self.assertEqual(rows[0]['granted_A'],rows[2]['granted_A'])
        self.assertGreater(rows[2]['drive_g'],rows[0]['drive_g'])
        self.assertLess(rows[1]['motor_wire_W'],rows[0]['motor_wire_W'])

    def test_unsupported_geometry(self):
        for k,v in [('name','buy'),('positions',(.1,.1)),('contact',-1.),('axes',11),
                    ('run',float('nan')),('cells',8)]:
            with self.assertRaises(Mismatch):replace(r.Path(),**{k:v})
        with self.assertRaises(Mismatch):r.Path().wires((0,0,-1))
