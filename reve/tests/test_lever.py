"""Check the torque trade, the four silent reversals and pickup with a lost supply."""
from .test_hot import rows, match, np, unittest
from .test_feed import chosen, number
from ..lab import leverage as b, confinement as d, earlier as e


class Reduction(unittest.TestCase):
    def test_two_sided_range_is_frozen_before_confirmation(self):
        match('leverage')
        trials=rows('leverage-cases')
        self.assertEqual(len(trials),512+256)
        self.assertTrue(set(b.SELECT).isdisjoint(b.CONFIRM))
        self.assertTrue(set(d.PROBES).isdisjoint(b.CONFIRM))
        for row in rows('leverage-select'):
            pick=b.divider(int(row['gear']),float(row['highest']))
            self.assertEqual(str(pick['pair']),row['pair'])
            self.assertLess(pick['nominal_A'],b.BASE)
        x,y=rows('leverage-fresh')
        self.assertEqual((x['gear'],x['passed'],y['tracked'],y['passed']),('12','128','107','0'))
        self.assertLess(float(x['first'])-float(x['highest']),.112)
        self.assertGreater(float(y['last']),72.)

    def test_inversion_without_fault_and_cost_of_refusal(self):
        match('confinement')
        cases=rows('confinement-cases')
        self.assertEqual(len(cases),832)
        backwards=chosen(cases,inverted=1)
        self.assertEqual(len(backwards),4)
        for r in backwards:
            self.assertEqual((r['clipped'],r['code'],r['gear']),('300','0','15'))
            self.assertTrue(all(r[k]=='1' for k in d.FILTERS))
            self.assertLess(float(r['q']),0.)
            self.assertLess(float(r['act_vq']),float(r['truth_emf_q']))
        high=chosen(cases,gear=15,at='24.0')
        self.assertEqual((len(high),number(high,raw_ok=1),number(high,floor=0)),(64,43,0))
        held=chosen(cases,design='holdout',gear=12,goal=str(.95*b.GOALS[0]))
        self.assertEqual((len(held),number(held,raw_ok=1),number(held,full=1)),(144,144,108))
        for r in held:
            self.assertEqual(int(r['floor']),int(float(r['floor_rad_s'])<float(r['shaft'])))

    def test_late_and_sustained_pickup_and_post_trip_voltage(self):
        match('earlier')
        trials=rows('earlier-faults')
        self.assertEqual(len(trials),6336)
        for ns,n in [(196,432),(246,440)]:
            for pair,late in ((240,n),(250,0)):
                normal=chosen(trials,pair=pair,ns=ns,case='expected')
                self.assertEqual(len(normal),576)
                self.assertEqual(sum(float(r['pulse_A'])>72. for r in normal),late)
                self.assertEqual(number(trials,pair=pair,ns=ns,case='common',over=1),
                                 576 if pair==240 else 0)
        self.assertLess(max(float(r['delta']) for r in trials),.001)
        limited=chosen(trials,ns=246,pair=250,case='common')
        self.assertEqual(number(limited,supported=1),576)
        self.assertEqual(sum(float(r['collapsed_passive_A'])>72. for r in limited),306)
        self.assertLess(max(abs(float(r['normal_passive_V'])-float(r['tight_passive_V']))
                            for r in limited),.011)
        self.assertEqual(max(float(r['normal_passive_last_A'])for r in limited),0.)
        for case,n in [('lag',120),('twice',6),('thin',205)]:
            self.assertEqual(number(trials,case=case,over=1),n)
        _,_,dt,c=e.level(250,246,'common')
        self.assertAlmostEqual(dt*1.e9,451.)
        self.assertAlmostEqual(c['last'],71.651,places=3)
        self.assertAlmostEqual(c['first'],42.074,places=3)
        self.assertAlmostEqual(c['slope'],((55+.0996*384)*2/3+.07*72)/5.445)
