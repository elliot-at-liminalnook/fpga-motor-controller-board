"""Reconcile recurring estimates with inherited allocations and independent arithmetic."""
import unittest

from .. import shop as s
from ...held import Mismatch


class Installed(unittest.TestCase):
    def test_finger_never_charges_the_drive_twice(self):
        s.verify()
        hand=s.bill("lift")
        self.assertAlmostEqual(hand["inherited_USD"],194.25473+45.)
        self.assertEqual(hand["replaced_USD"],70.+60.)
        self.assertAlmostEqual(hand["allocated_USD"],hand["local_USD"]+239.25473)
        robot=s.whole("lift")
        self.assertAlmostEqual(robot["subtotal_USD"],19452.402+8*(hand["local_USD"]-130.))
        self.assertAlmostEqual(robot["subtotal_kg"],57.936775+.008*(hand["local_g"]-170.))
        self.assertAlmostEqual(robot["proxy_with_brakes_USD"]-robot["subtotal_USD"],4160.)

    def test_pack_and_reference(self):
        gauge=s.one("lines",code="grid")
        one=s.price(gauge,s.Rates(lot=1))
        eight=s.price(gauge,s.Rates(lot=8))
        self.assertEqual((one["qty"],eight["qty"]),(1,7))
        self.assertAlmostEqual(one["consumed_USD"],7498.*.8/150.)
        self.assertAlmostEqual(eight["cash_USD"],7498.*7/150.)
        self.assertAlmostEqual(eight["unused_USD"],7498.*.6/150.)
        self.assertEqual(s.price(s.one("lines",code="dual_wire"),s.Rates())["qty"],1)
        self.assertEqual(s.bill("lift",s.Rates(yield_fraction=.8))["starts"],10)
        for r in (s.Rates(lot=0),s.Rates(hour=-10.),s.Rates(yen_per_USD=0),s.Rates(yield_fraction=0)):
            with self.assertRaises(Mismatch):s.price(gauge,r)

    def test_cost_of_change(self):
        for name in s.SETS:
            cost=s.bill(name)
            self.assertAlmostEqual(cost["kit_USD"],cost["priced_USD"]+cost["assumed_USD"])
            self.assertAlmostEqual(cost["consumed_USD"]+cost["shelf_USD"],cost["kit_USD"])
            self.assertAlmostEqual(cost["allocated_USD"],s.bill(name,s.Rates(hour=0.))["allocated_USD"]+
                                   cost["minutes"]*.75)
        self.assertAlmostEqual(s.bill("fast")["local_USD"]-s.bill("normal")["local_USD"],
                               27.30+3.331+3.+25.+21.+52*.75)
        self.assertAlmostEqual(s.bill("precision")["local_USD"]-s.bill("lift")["local_USD"],
                               5*15.78-9.56+16+10*.75)
        self.assertAlmostEqual(s.whole("lift",probe="probe",number=1)["extra_USD"]-
            s.whole("lift")["extra_USD"],s.bill("probe",s.Rates(lot=1))["local_USD"])
        with self.assertRaises(Mismatch):s.whole("lift",probe="normal",number=1)

    def test_cost_does_not_buy_credit(self):
        for u in (.5,.55):
            for method in ("long","staged"):
                x=[s.one("grip",mu=u,method=method,sensor=label)["carried"]
                           for label in ("precision warm","mixed warm")]
                self.assertEqual(x[0],x[1])
        t=list(s.performance())
        self.assertEqual(len(t),28)
        self.assertEqual([r["passed"] for r in t if r["setting"]=="trimmed"],[23,20,16])
        self.assertTrue(all(0<=r["passed"]<=r["n"] for r in t))
