"""Bad family, body, ordering suffix and reel substitutions."""
import json
import unittest
from order_families import OUT,ohm,farad,maker_entry


class Order(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.docs=json.loads((OUT/'live'/'chip-sources.json').read_text())

    def test_manual(self):
        self.assertEqual(ohm('3R3'),3.3)
        self.assertEqual(ohm('10K2'),10200)
        self.assertEqual(ohm('1M21'),1210000)
        self.assertAlmostEqual(farad('226')*1.e6,22.)
        self.assertAlmostEqual(farad('131')*1.e12,130.)
        with self.assertRaises(ValueError):
            ohm('1M21L')

    def test_unknown_suffix(self):
        for part,bad in [('RC0603FR-0710RL','RC0603FR-1310RL'),
                         ('CC1210KKX7R8BB226','CC1210KRX7R8BB226'),
                         ('C1210J155K1RACAUTO','C1210J155K1RACTU')]:
            with self.assertRaises(ValueError):
                maker_entry(dict(self.docs[part],code=bad))

    def test_substitution(self):
        old=self.docs['CC1210KKX7R8BB226']
        for q in [dict(nominal=2.2e-6),dict(tolerance='5%'),dict(DC_limit_V=100),
                  dict(dims_mm={**old['dims_mm'],'T':[1.8,2.2]}),
                  dict(dims_mm={**old['dims_mm'],'B':[.05,.25]})]:
            self.assertEqual(maker_entry(dict(old,**q))['result'],'discrepancy')
        self.assertEqual(maker_entry(old)['outline'],'GC')
        self.assertEqual(maker_entry(self.docs['CC1210KKX7R0BB225'])['outline'],'G3')

    def test_inventory(self):
        for part,record in self.docs.items():
            self.assertEqual(part,record['code'])
            self.assertFalse(maker_entry(record)['errors'],part)
        self.assertIn('130 pF',maker_entry(self.docs['CC0603JRNPO9BN131'])['next'])


if __name__=='__main__':
    unittest.main()
