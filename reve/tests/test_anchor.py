import unittest

from reve.lab import anchor


class References(unittest.TestCase):
    def test_limits(self):
        self.assertIsNone(anchor.breakout(10.01))
        self.assertIsNone(anchor.dmm_current(10.01))
        self.assertIsNone(anchor.secondary(2.2,'P'))
        self.assertIsNone(anchor.flux(20,4))
        self.assertGreater(anchor.flux(0,1),anchor.allowance('H',0))
        self.assertLess(anchor.breakout(6),anchor.allowance('H',6))
        self.assertGreater(anchor.breakout(5),anchor.allowance('P',5))
        self.assertAlmostEqual(anchor.secondary(0,'P'),.00028)
        self.assertAlmostEqual(anchor.flux(0,1),.009675)

    def test_retail_tiers_and_identity(self):
        data=anchor.stock(False,False)
        self.assertEqual(data['ejl228']['overseasStockCount'],4)
        self.assertEqual(data['ejl320']['mpn'],'OPA320AIDBVR')
        self.assertEqual(data['ejl1134']['route'],'Economic and Standard')
