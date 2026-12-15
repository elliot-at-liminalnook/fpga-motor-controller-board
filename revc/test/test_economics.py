import unittest
from dataclasses import replace
from collections import Counter

from revc import economics as e, workshop as w
from revc.held import Mismatch
from revc.population import System


class Ledger(unittest.TestCase):
    def test_tariff_boundaries(self):
        # Independent nine-board P lot, geometry and count from the input estimates.
        area=12+14+10+9+5+12+13+2*1.44+2*.60
        charge=w.assembly(dict(solder_joints=1188,manual_joints=23,
                hidden_count=8,feeder_types=97,area_cm2=area),9,1)
        manual=23*9*.0164+3.58
        fixture=2*8.21
        total=25.56+8.21+fixture+97*1.53+72*.49+9*1188*.0016+manual+9*(.5+.00003*area)
        self.assertAlmostEqual(sum(charge.values()),total)
        self.assertAlmostEqual(w.manufacture(System(),1)[0][0]['lot_assembly_USD'],total)
        self.assertEqual(w.lots(501),[251,250])
        self.assertEqual(w.lots(1000),[500,500])
        with self.assertRaises(Mismatch):w.assembly({},501,1)
        with self.assertRaises(Mismatch):w.Process(good=0)
        with self.assertRaises(Mismatch):w.Process(completion=1)
        with self.assertRaises(Mismatch):w.manufacture(System(),0)
        for n in (1,10,100):
            row=e.sided(System(),n)
            self.assertAlmostEqual(row['added_USD']*n,33.77*(4 if n<100 else 8))

    def test_counterfactuals_and_product_pricing(self):
        s=System('buy')
        self.assertEqual(w.finished(s),Counter({'moteus-c1':8,'moteus-x1':16,'x1-12V-fan':8}))
        a=e.install(s)
        self.assertEqual(a['finished_USD'],69*8+165*16+32*8)
        self.assertEqual(a['custom_USD'],0)
        self.assertEqual(a['harness_g'],sum(r['grams'] for r in e.services(s) if r['area']=='harness'))
        kit=e.install(s,1,replace(e.SETTING,spare_kits=1))
        self.assertEqual(kit['finished_USD'],69*9+165*17+32*9)
        self.assertEqual(kit['spares'],7)
        self.assertEqual(kit['installed_g'],a['installed_g'])
        self.assertGreater(kit['installed_USD'],a['installed_USD'])
        lower=e.install(s,1,replace(e.SETTING,vendor_safety=True,buy_storage=False))
        self.assertLess(lower['adapter_USD'],a['adapter_USD'])
        self.assertEqual(lower['gateway_USD'],a['gateway_USD'])
        no_buy=e.install(System())
        self.assertEqual(no_buy['adapter_USD'],0)
        self.assertEqual(no_buy['finished_USD'],0)
        self.assertEqual(no_buy['support_g'],8*(260+520))
        self.assertEqual(no_buy['labor_minutes'],45+24*20+16*4+6*6)
        self.assertEqual(no_buy['support_USD']+no_buy['instrument_USD'],5600)
        self.assertEqual(e.install(System('region',brakes='direct'))['support_g'],8*(670+2660))

    def test_pooled_parts_not_shared_equivalence(self):
        boards,parts,products=w.manufacture(System(),1)
        self.assertFalse(products)
        self.assertEqual([b['starts'] for b in boards],[9,9,9,7])
        self.assertAlmostEqual(boards[0]['area_cm2'],79.08)
        self.assertEqual({x['volume'] for x in parts if x['role']=='branch switch'},{14*9})
        filters=[r for r in parts if r['part'] in w.HALL.values()]
        self.assertEqual(len(filters),2)
        self.assertEqual(len({f['part'] for f in filters}),2)
        self.assertEqual({f['price_key'] for f in filters},{w.HALL['H']})
        self.assertEqual({f['volume'] for f in filters},{27})
        self.assertEqual(sum(f['proxy'] for f in filters),1)
        for b in boards:
            self.assertAlmostEqual(b['lot_material_USD'],sum(f['lot_USD'] for f in parts if
                                    f['board']==b['board']))
        with self.assertRaises(Mismatch):w.Board('invalid',1,(),(w.Use('adhoc','missing'),))

    def test_cost_crossing(self):
        for s in (System(),System('region',48)):
            for n in (1,10,100):
                r=e.comparison(s,n)
                floor=r['commercial_less_adapter_USD']
                price=r['equal_adapter_each_USD']
                self.assertAlmostEqual(floor+price*s.axes,r['custom_installed_USD'])
                self.assertAlmostEqual((r['estimated_adapter_each_USD']-price)*s.axes*n,r['batch_saving_USD'])
        # Discounts to a finished drive can change the decision if the interface
        # can also be simplified. The two savings have different evidence.
        lower=replace(e.SETTING,vendor_safety=True,buy_storage=False,purchase_scale=.75)
        self.assertLess(e.comparison(System(),1,lower)['saving_USD'],0)

    def test_expected_count_is_not_a_delivery_guarantee(self):
        exact=.95**9+9*.05*.95**8
        self.assertAlmostEqual(w.complete(8,9,.95),exact)
        self.assertAlmostEqual(w.complete(1,2,.75),.9375)
        self.assertEqual(w.complete(8,9,1.),1.)
        self.assertEqual(w.budget(8,replace(e.SETTING,completion=.95),4),10)
        case=e.yield_study(System(),1)
        self.assertAlmostEqual(case['nominal_complete_pct'],100*exact**3*(.95**7+7*.05*.95**6))
        self.assertGreater(case['buffered_bound_pct'],95.)
        self.assertLessEqual(case['buffered_bound_pct'],case['buffered_complete_pct'])
        with self.assertRaises(Mismatch):w.complete(5,4,.95)
