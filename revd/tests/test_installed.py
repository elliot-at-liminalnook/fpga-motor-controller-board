"""Check inventory, time and infrastructure on a delivered axis."""
from math import comb
import unittest
from revd.installed import Budget,quote,replace


class Price(unittest.TestCase):
    def test_sum(self):
        q=quote()
        one={r['item']:r for r in q['items']}
        self.assertEqual(9,one['motor']['count'])
        self.assertEqual(14,one['load_3132']['count'])
        self.assertEqual(14,one['shielded bridge wiring']['count'])
        self.assertEqual(36,one['preamp']['count'])
        self.assertEqual(5,one['ads131m08']['count'])
        self.assertEqual(24,one['current']['count'])
        self.assertEqual(6,one['stm32g431']['count'])
        self.assertAlmostEqual(9/8*25.25,one['motor']['usd'])
        self.assertAlmostEqual(2*3/2*69.95/24,one['regulator']['usd'])
        self.assertAlmostEqual(q['installed'],sum(i['price']*i['count']/i['divide']
                                                  for i in one.values()),places=5)
        self.assertAlmostEqual(9/8*22*.75,one['assembly']['usd'])

    def test_spares(self):
        w=quote()['outcomes']
        y=47769/48000*.97
        self.assertAlmostEqual(y**9+9*(1-y)*y**8,w['with_stock'])
        self.assertLess(w['with_stock'],.99)
        more=quote(Budget(coverage=.99))['outcomes']
        self.assertEqual(10,more['starts'])
        self.assertAlmostEqual(more['with_stock'],sum(comb(10,i)*y**i*(1-y)**(10-i)
                                                     for i in range(8,11)))

    def test_supply(self):
        for n,k in [(1,1),(8,1),(9,2),(24,3),(48,6)]:
            parts={item['item']:item for item in quote(Budget(active=n))['items']}
            self.assertEqual(k,parts['regulator']['count'])
            self.assertEqual(1+(n==48),parts['psu']['count'])
            self.assertEqual(n,parts['cutoff']['divide'])

    def test_boundary(self):
        self.assertAlmostEqual(quote(Budget(pay=0.))['installed'],quote()['labor_free'])
        self.assertGreater(quote(Budget(shear='local'))['installed'],quote()['installed'])
        self.assertGreater(quote(Budget(duty='substitute'))['installed'],quote()['installed'])
        self.assertEqual(quote()['minutes'],quote(Budget(pay=0.))['minutes'])
        for b in (Budget(coverage=1.),Budget(purchased=True),Budget(duty='heavy'),
                  Budget(active=0),Budget(yield_other=0.)):
            with self.assertRaises(ValueError):quote(b)
