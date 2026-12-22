"""Reject an affordable gate stage whenever another physical check fails."""
from collections import Counter
from .test_hot import rows,match,unittest
from .test_feed import chosen,number
from ..lab import (price_drivers as market,driver_check as a,
                  recharge as r,small_edge as s,damp as d)


class GatePaths(unittest.TestCase):
    def test_price_change_is_separate_from_performance(self):
        match('price_drivers')
        shop=market.sh
        first=dict(shop.OFFERS)
        with market.alternative():
            self.assertEqual(len(shop.OFFERS),125)
            for name,expected,driver in [('small',268.62,'LMG1205YFXR'),('interlock',283.27,'UCC27282DRCR')]:
                comparison,_,parts,_=market.b.build(name,24)
                self.assertAlmostEqual(comparison['assembled_drive'],expected,places=2)
                self.assertEqual((comparison['gate'],comparison['unknown_lines']),('hold',1))
                gate,=chosen(parts,mpn=driver)
                self.assertEqual((gate['order'],gate['status']),(73,'listed'))
                self.assertFalse(chosen(parts,item='pump'))
                self.assertEqual(number(parts,item='small'),0)
                self.assertEqual(number(parts,item='hall'),1)
            self.assertEqual(shop.OFFERS['e1210t'].stock,0)
            self.assertEqual(shop.OFFERS['ejlc2862667'].stock,0)
        self.assertEqual(shop.OFFERS,first)
        self.assertEqual(shop.key('small')[1],'CSS4J-4026K-5L00F')

    def test_trip_budget(self):
        match('driver_check')
        for stage,x in a.DRIVERS.items():
            v=a.veto(stage)
            self.assertEqual(v['admissible'],int(stage!='three'))
            self.assertAlmostEqual(v['last']+v['spare_ns']*.001*v['slope'],72.)
            self.assertAlmostEqual(v['last']+.1*v['slope'],a.veto(stage,100.)['last'])
        data=rows('driver_check-groups')
        self.assertEqual(len(data),128)
        self.assertEqual(number(data,name='short',passed=1),96)
        self.assertEqual(number(data,name='low',passed=1),1)
        self.assertEqual(number(data,name='short',passed=1,veto=0),16)
        self.assertEqual(number(data,batch='new',name='low',passed=1),0)
        engines={r['id']:a.DRIVERS[r['driver']]for r in data}
        for v in rows('driver_check-members'):
            ref=engines[v['id']]
            self.assertLessEqual(abs(float(v['delay_ns'])/ref.delay-1),.101)
            self.assertLessEqual(abs(float(v['gap_ns'])/ref.gap-1),.121)

    def test_gate_supply(self):
        match('recharge')
        self.assertEqual(len(rows('recharge-fixed')),24)
        for t in rows('recharge-fixed'):self.assertLess(float(t['delta']),2.e-6)
        for driver,top in [('small',.1),('interlock',.08)]:
            z=r.circuit(driver,True,1000.)
            self.assertAlmostEqual(z.path.vi(top),1.+top*z.use.path_ohm)
        total=rows('recharge-tests')
        self.assertEqual(len(total),4440)
        for v in ['small','slow']:
            entries=chosen(total,driver=v,cap=2200.0,voltage=5.15)
            self.assertEqual(len(entries),60)
            good=[x for x in entries if abs(float(x['speed']))<=24]
            self.assertEqual(number(good,low=0,high=0,extreme=0),36)
            self.assertLess(min(float(x['lowest']) for x in entries),3.71)
            self.assertGreater(min(float(x['lowest']) for x in good),4.13)
            self.assertGreater(max(float(x['peak_mA']) for x in entries),185.)

    def test_alternative_gate_models(self):
        match('small_edge','damp')
        self.assertEqual(number(rows('small_edge-comparison'),result='close'),90)
        for q,amps,dt in zip(s.curves('dc'),(1.2,5.),(7.,3.5)):
            self.assertAlmostEqual(q.current(5.),amps)
            self.assertLess(q.duration(),dt)
        self.assertAlmostEqual(s.curves('load')[1].duration(),3.5)
        runs=rows('small_edge-cases')
        self.assertEqual((len(runs),number(runs,issues='output')),(171,18))
        self.assertGreater(min(float(x['pin_min_V'])for x in chosen(runs,label='work')),-.3)
        self.assertLess(min(float(x['pin_min_V'])for x in chosen(runs,label='wide')),-.38)
        scores=rows('damp-choice')
        self.assertEqual((len(scores),number(scores,ok=1)),(8,0))
        self.assertEqual(float(scores[0]['ohms']),5.6)
        self.assertEqual(number(rows('damp-pairs'),complete=1,violations=''),42)
        fresh=rows('damp-fresh')
        self.assertEqual(number(fresh,label='normal',issues='output'),10)
        self.assertEqual(number(fresh,label='cold',issues='switch'),6)
        self.assertEqual(len(list(d.study())),96)
