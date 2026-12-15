"""Ensure pulse timing comparisons use the same load with no extrapolation."""
from dataclasses import replace
import csv
import math
import unittest
from revc import hot_path as m
from revc.held import Mismatch


class HotPath(unittest.TestCase):
    def table(self,label):
        def cast(x):
            try:return float(x)
            except ValueError:return x
        with (m.EVIDENCE/f'hot-path-{label}.csv').open() as f:
            return [{k:cast(v) for k,v in r.items()} for r in csv.DictReader(f)]

    def test_motion_alignment(self):
        r=next(m.search()).test
        for ticks in range(-12,5):
            q=m.shifted(r,ticks,'x','step')
            self.assertEqual(q.case.shift%4,0)
            self.assertAlmostEqual(q.case.shift-2068+(float(q.line().split()[20])-14.)*.168,ticks)
            self.assertEqual(q.supply,r.supply)
            self.assertEqual(q.case.request,r.case.request)
        with self.assertRaises(Mismatch):m.shifted(r,99,'x','s')

    def test_rail_and_signed_bounds(self):
        surface=m.heat.Surfaces(m.heat.read())
        for v in (22.,26.1,37.8,46.):
            s=m.mesh(surface,v,'linear').splitlines()
            self.assertEqual(int(s[0]),len(s)-1)
            self.assertEqual([float(row.split()[0]) for row in s[1:]],list(m.heat.pe.AMPS))
            self.assertGreater(float(s[1].split()[2]),float(s[1].split()[1]))
        for v in (21.,47.):
            with self.assertRaises((Mismatch,ValueError)):m.mesh(surface,v,'smooth')
        with self.assertRaises(Mismatch):surface.at(37.,60.01)

    def test_separate_search(self):
        r=[x for x in self.table('trials') if x['group']=='scan']
        best,scan=m.choose(r)
        self.assertEqual(len(scan),17)
        self.assertTrue(-12<=best<=4)
        with self.assertRaises(Mismatch):m.choose(r[:-1])
        with self.assertRaises(Mismatch):m.choose([*r,dict(r[0],group='hot')])

    def test_voltage_audit(self):
        rows=self.table('trials')
        paired=m.compare(rows)
        self.assertEqual(len(paired),154)
        every=[v for v in rows if v['method']!='simple']
        self.assertEqual(len(every),302)
        for r in every:
            if r['complete']==r['frames']:
                self.assertGreater(r['bridge_W'],0.)
                self.assertTrue(math.isfinite(r['current_integral_ratio']))
                self.assertGreater(r['adc_holds'],0)
        p=next(x for x in rows if x['method']=='simple')
        p['adc_spare']-=1
        with self.assertRaises(Mismatch):m.compare(rows)

    def test_seed_and_load(self):
        rows=self.table('trials')
        p=next(x for x in rows if x['group']=='hot')
        p['seed']+=1
        with self.assertRaises(Mismatch):m.compare(rows)
        p['seed']-=1
        p['supply_V']+=.5
        with self.assertRaises(Mismatch):m.compare(rows)
