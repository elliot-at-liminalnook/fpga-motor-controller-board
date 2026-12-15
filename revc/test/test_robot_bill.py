from dataclasses import replace
import unittest

from revc import robot_bill as b
from revc.held import Mismatch


class RobotComparison(unittest.TestCase):
    def test_sum_system(self):
        s = b.Robot()
        d = b.price(s)
        self.assertEqual(d['cells'], 45)
        self.assertEqual(d['brakes'], 32)
        self.assertEqual(d['cans'], 8*(3+8+8))
        self.assertEqual(d['brake_g'], 8*(260+430+670+810))
        self.assertEqual(d['cell_g'], 45*70)
        self.assertAlmostEqual(d['motors_host_USD'], 300+8*(70+220+380))
        self.assertAlmostEqual(d['sensors_USD'], 45*24+8*(60+95+150))
        self.assertAlmostEqual(d['priced_USD'], d['drive_USD']+3520+5660+45*7.99)
        self.assertAlmostEqual(d['subtotal_g'], d['drive_g']+2272+23650+17360+45*70)
        self.assertAlmostEqual(d['with_proxy_USD']-d['priced_USD'],32*130.)

    def test_no_primary_coil_or_pack_double_charge(self):
        for name in ('buy','region'):
            s = b.Robot(name)
            d = b.price(s)
            electronics = b.w.manufacture(s, 1)
            x = sum(t['lot_total_USD'] for t in electronics[0])+sum(t['lot_USD'] for t in electronics[2])
            parts = b.e.services(replace(s, paired=False, extra_W=0.))
            services = sum(t['USD'] for t in parts if t['area'] in
                      ('links','mount','infrastructure','harness') and t['item']!='power conductors')
            self.assertAlmostEqual(d['primary_USD'],x+services+b.wiring(s).usd+
                                  (721 if name=='buy' else 625)*45./60.)
            self.assertAlmostEqual(d['secondary_services_USD'],16*(13+11+5+4*45./60.+
                                  2*(.10 if name=='buy' else .35)))
            self.assertAlmostEqual(d['secondary_board_g'],16*(4+5+3+(12+10+6)*.34))

    def test_energy_path(self):
        r = b.Robot()
        passive = replace(r,extra_W=0.)
        self.assertAlmostEqual(r.brake('H')['open_W'],9.3+8.+.9*1.5)
        self.assertAlmostEqual(r.brake('arm')['pull_W'],42.6+53.4+.9*1.5)
        self.assertGreater(b.metrics(r)['run_W']-b.metrics(passive)['run_W'],24.)
        self.assertGreater(b.metrics(replace(r,extra_W=6.))['booked_A'],142.5)
        self.assertLess(b.metrics(r)['booked_A'],142.5)
        self.assertLess(b.metrics(b.Robot('central-mcu'))['free_A'],0.)
        self.assertGreater(b.metrics(b.Robot('central-mcu'))['assist_V'],26.1)

    def test_input_limits_are_not_transient_ratings(self):
        full = b.Robot('buy', cells=10, gear=12)
        tight = replace(full,condition='tight')
        self.assertEqual(b.identity(full)['outside_input_range'],1)
        self.assertEqual(b.identity(tight)['outside_input_range'],0)
        self.assertEqual(b.identity(tight)['published_V'],51.)
        self.assertIsNone(b.identity(b.Robot())['outside_input_range'])
        self.assertEqual(b.compare(b.Robot(cells=10),1)['compare_buyer_outside'],1)
        self.assertEqual(b.price(tight)['cans'],8*(4+14+15))
        self.assertGreater(b.price(tight)['drive_USD'],b.price(full)['drive_USD'])

    def test_primary_references_are_repeated(self):
        self.assertEqual(len(list(b.check_old())),8)

    def test_equality_at_adapter_price(self):
        custom, bought = b.Robot(), b.Robot('buy')
        for n in (1, 10, 100):
            x = b.compare(custom,n)
            i,j = b.price(custom,n), b.price(bought,n)
            self.assertAlmostEqual(x['tie_adapter_each']*24+j['drive_USD']-j['adapter_USD'],
                                   i['drive_USD'])
            self.assertAlmostEqual(i['priced_USD']+x['robot_saving_USD'],j['priced_USD'])
            self.assertAlmostEqual(i['subtotal_g']+x['buy_extra_g'],j['subtotal_g'])
        self.assertLess(b.compare(custom,56)['batch_saving_USD'],100000.)
        self.assertGreater(b.compare(custom,57)['batch_saving_USD'],100000.)

    def test_exclusions(self):
        for params in ({'condition':'external'}, {'name':'invalid'},
                       {'missing':2}, {'cells':8}, {'extra_W':float('nan')}):
            with self.assertRaises(Mismatch):
                b.Robot(**params)
        with self.assertRaises(Mismatch):
            b.price(b.Robot(paired=False))
