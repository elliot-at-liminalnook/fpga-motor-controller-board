"""Reconcile branch mass, movement, voltage and cost on the same routes."""
import unittest
from dataclasses import replace

from revc import routed_arm as m
from revc.test.test_flex_arm import read
from revc.held import Mismatch


class InstalledArm(unittest.TestCase):
    def test_inventory(self):
        cases=list(m.cases())
        self.assertEqual(len({t.label for t in cases}),42)
        self.assertEqual(sum(4*t.frames for t in cases),885600)
        for name in m.LAYOUTS:
            a=m.Arm(name,fingers=4)
            self.assertEqual(a.location(.4),.4 if name=='local' else 0.)
            for dist in (True,False):
                x=replace(a,distal_slack=dist)
                total=m.lb.body(x)[0]
                expected=sum(m.route(name,k)[0].total*n*.001 for k,n in [('P',4),('arm',1)])+.7
                self.assertAlmostEqual(total,expected)
                if dist:self.assertGreaterEqual(m.lb.model(x)['HH'],m.lb.model(a)['HH'])
            for motor in ('H','arm'):
                path,measured,*_=m.route(name,motor)
                drive=m.Run('raw',layout=name).motor(motor)
                copper=drive.wire+m.arm.dc.ref.ranges.PROF[motor]['shunt']
                extras=m.arm.drive_heat.TRACE+m.arm.drive_heat.SENSE[motor]
                self.assertAlmostEqual(copper-extras,measured)
                self.assertGreater(path.length,0.)
        with self.assertRaises(Mismatch):m.Arm('local',reach=1.)

    def test_pressure(self):
        table=read('routed-arm-contacts')
        for name in m.ALL:
            group=[q for q in table if q['layout']==name]
            original=next(x for x in group if x['contact_factor']==1.)
            self.assertEqual(original['fitted'],1.)
            self.assertEqual(original['extra_g'],0.)
            for row in group:
                self.assertAlmostEqual(row['extreme_V']-26.1*.05,.001*row['excess_mV'],places=6)
                self.assertEqual(row['conditional'],int(row['cap_V']<=26.1*.05 and row['wire_fraction']<=1.))
        failed=next(x for x in table if x['layout']=='region-star' and x['contact_factor']==1.1)
        self.assertEqual((failed['fitted'],failed['conditional']),(0,1))
        self.assertGreater(failed['extra_g'],0.)

    def test_prices(self):
        items=read('routed-arm-inventory')
        prior=read('full-output-hardware')
        for item in items:
            self.assertAlmostEqual(.001*(item['branch_g']+item['shared_g']),item['subtotal_kg'],places=5)
            self.assertAlmostEqual(item['moving_kg'],next(x['moving_kg'] for x in items
                        if x['layout']==('local' if item['layout']=='local' else 'region')))
            for row in prior:
                if row['series']==9 and row['axes']==24 and row['layout']==item['layout']:
                    self.assertAlmostEqual(item['extreme_drop_V'],row['drop_V'],places=6)

    def test_integrity(self):
        rows=read('routed-arm-results')
        data=read('routed-arm-inventory')
        stress=read('routed-arm-contacts')
        m.check(data,stress,rows)
        changed=[dict(x,HH=0.) if x['case']=='region_normal' else x for x in rows]
        with self.assertRaises(Mismatch):m.check(data,stress,changed)
        with self.assertRaises(Mismatch):m.check(data,stress[1:],rows)
        with self.assertRaises(Mismatch):m.check(data,stress,rows[1:])
        for x in rows:
            self.assertLess(x['balance_J'],2.e-4)
            if x['cut']>=0:self.assertEqual(x['H_stop'],x['cut'])
