"""Cost identity, equal wiring and non-fungible supply reservations."""
from dataclasses import replace
import unittest

from revc import installed_choice as c
from revc.held import Mismatch
from revc.test.test_flex_arm import read


class Decision(unittest.TestCase):
    def test_reconcile(self):
        self.assertEqual(set(c.CANDIDATES),set(c.b.LAYOUT))
        control={row['name']:row for row in read('robot-bill-cases')
                 if (row['axes'],row['series'],row['gear'],row['orders'])==(24,9,12,1)}
        for record in read('installed-choice-designs'):
            if record['units']!=1:continue
            name=record['layout']
            old=control[name]
            self.assertAlmostEqual(record['drive_USD'],old['drive_USD']+record['rewire_USD'],delta=.002)
            self.assertAlmostEqual(record['drive_kg']*1000.,old['drive_g']+record['rewire_g'],delta=.002)
            self.assertAlmostEqual(record['partial_kg']*1000.,old['subtotal_g']+record['rewire_g'],delta=.002)
            self.assertAlmostEqual(record['priced_USD'],old['priced_USD']+record['rewire_USD'],delta=.002)
            self.assertAlmostEqual(record['output_W'],1791.36)
            self.assertGreaterEqual(record['reserved_A'],record['assist_A'])
            self.assertAlmostEqual(record['joint_efficiency_pct'],179136./record['steady_W'],delta=.00001)
            self.assertLessEqual(record['extreme_drop_V'],1.305)
            self.assertEqual(record['reserved_A']<=142.5,record['minimum_supply_V']==26.1)

    def test_wiring(self):
        for name in c.CANDIDATES:
            a=c.plan(name)
            x=a.services()
            for role,d in zip(('H','arm','P'),(1.10,1.34,1.50)):
                self.assertAlmostEqual(sum(a.lengths(role)),d)
            if name in ('pair','central'):
                self.assertAlmostEqual(x['industrial patch'],10.2 if name=='pair' else 1.8)
            if name=='line':self.assertAlmostEqual(x['industrial patch'],3.1)
            self.assertAlmostEqual(x['coil lead'],16.*sum(a.lengths(j)[2] for j in ('H','arm')))
        for bad in (dict(run=1.1),dict(axes=48),dict(cells=10),dict(design='buy')):
            with self.assertRaises(Mismatch):replace(c.plan('region'),**bad)

    def test_no_capacity_transfer(self):
        cases=read('installed-choice-balances')
        rows=read('installed-choice-designs')
        c.check(rows,cases)
        for k in range(3):
            self.assertEqual(cases[k]['total_A'],cases[k*3]['total_A'])
        with self.assertRaises(Mismatch):c.check(rows[1:],cases)
        with self.assertRaises(Mismatch):c.check([{**rows[0],'drive_USD':0.},*rows[1:]],cases)
        with self.assertRaises(Mismatch):c.check(rows,[*cases[:2],{**cases[2],'each_below_142_5':1},*cases[3:]])
        for pair in ((1,1,1),(-1,2),(.5,1)):
            with self.assertRaises(Mismatch):c.split(pair)

    def test_cost_boundaries(self):
        records=read('installed-choice-programs')
        self.assertEqual(len(records),1800)
        for r in records:
            gross=(r['buy_USD']-r['custom_USD'])*r['robots']
            self.assertAlmostEqual(gross-100000.,r['program_net_USD'],delta=.2)
            n=r['robots']*r['axes']
            self.assertAlmostEqual(r['program_tie_USD']-r['recurring_tie_USD'],100000./n,delta=.0002)
            self.assertAlmostEqual(n*(r['market_adapter_USD']-r['program_tie_USD']),r['program_net_USD'],delta=.2)
        for n in (0,101):
            with self.assertRaises(Mismatch):c.development('region','buy',n)
        with self.assertRaises(Mismatch):c.development('region','region',1)
