"""Protect hard margins, reference independence and interrupted simulations."""
import math
from collections import Counter
from .test_hot import rows,match,np,unittest
from .test_feed import chosen,number
from ..lab import reserve as v,spillway as s,onset as m


class Isolation(unittest.TestCase):
    def test_protection_is_powered_separately(self):
        match('island','reserve')
        allrows=rows('island-options')
        self.assertEqual(len(allrows),69)
        self.assertEqual(number(allrows,completed=1),67)
        self.assertEqual(number(rows('island-comparison'),compare='matched'),18)
        for row in chosen(allrows,tag='open'):
            self.assertGreater(float(row['peak_A']),95.)
            self.assertEqual(row['clear'],'0')
        self.assertLess(v.lifetime(.5,90.,4.5,3.,10.),2)
        self.assertAlmostEqual(v.lifetime(.5,90.,4.5,3.,math.inf),8+1/3)
        for C,I,V,end,R in ((.5,90.,4.5,3.,.1),(5.,18.,11.,10.,10.)):
            time=v.lifetime(C,I,V,end,R)
            extra=I*.001*R
            self.assertAlmostEqual((V+extra)*math.exp(-time/(R*C))-extra,end)
        with self.assertRaises(ValueError):v.lifetime(0.,100.,4.,5.,10.)

    def test_threshold_has_two_limits(self):
        comparison=rows('reserve-windows')
        self.assertEqual(len(comparison),432)
        for level,setup,crossings in [(0.,'rail',4),(.002,'economy',1),
                                      (.002,'precision',0),(.01,'precision',1)]:
            row,=chosen(comparison,mode=25,logic_ns=200,loading=120000.,
                      interference_V=level,reference=setup)
            self.assertEqual(int(row['crossings']),crossings)
        self.assertEqual(len(list(v.windows())),len(comparison))
        for a in chosen(comparison,reference='precision',mode=25,logic_ns=1200,interference_V=.002):
            self.assertLess(float(a['before_100ns']),0)

    def test_energy_balance_and_two_current_paths(self):
        match('spillway','onset','shock')
        for row in rows('spillway-leads'):
            z={k:float(x)for k,x in row.items()if k!='label'}
            self.assertAlmostEqual(z['combined_mJ']+z['line_mJ'],
                                z['stored_mJ']+z['from_supply_mJ'],places=8)
            self.assertLess(z['half_us'],z['us'])
            self.assertLess(z['error'],1.e-6)
            self.assertGreaterEqual(z['fraction'],.499999)
            if row['label']=='pair':self.assertAlmostEqual(z['fraction'],.5)
        for current in (1.,11.95,12.,85.):
            r=s.tail(current,42.,2.e-6,.005,'spread',125.)
            self.assertGreater(r['fraction'],.5)
        self.assertEqual(number(rows('spillway-pairs'),compare='disagree'),2)
        hot=s.soa(np.array([1.,30.,100.,101.]),125.)
        np.testing.assert_allclose(hot,[130.,130.,19.,0.])

    def test_charged_bypass_is_not_sensed_in_cable(self):
        events=rows('onset-events')
        self.assertEqual(number(events,completed=0),5)
        for tag,peak in [('stock0',220.),('damped0',150.),('more0',106.)]:
            event,=chosen(events,tag=tag,case='local',solver='xyce')
            self.assertAlmostEqual(float(event['front_A']),peak,delta=.5)
            self.assertLess(float(event['front_lead_A']),31.)
            self.assertLess(float(event['front_ns']),32.)
            self.assertAlmostEqual(sum(float(event[k])for k in
                ('front_lead_A','front_cap_A','front_other_A')),float(event['front_A']))
            self.assertLess(abs(float(event['ideal_total_A'])-peak),10.)
        first,initial,_=next(m.cases())
        with self.assertRaises(ValueError):m.estimate(first,m.replace(initial,initial=36.))

    def test_retries_do_not_overwrite_refusals(self):
        methods=rows('shock-early')
        self.assertEqual(len(methods),8)
        valid=chosen(methods,completed=1)
        self.assertEqual(number(valid,alg='gear'),4)
        for row in valid:
            self.assertAlmostEqual(float(row['peak_A']),219.8,delta=.1)
        cases=rows('shock-cases')
        self.assertEqual(Counter(q['compare']for q in cases),{'1':52,'0':4,'':1})
        failures={(r['case'],r['tag'])for r in chosen(cases,compare=0)}
        self.assertEqual(failures,{('external','broken'),('local','late'),('local','broken'),
                                  ('local','shortedR')})
        for u in chosen(cases,compare=1):
            self.assertLessEqual(float(u['worst_fast_V']),100.)
            self.assertLess(float(u['maximum_slew']),100.)
            self.assertLessEqual(max(float(u[k]) for k in ('a_fraction','b_fraction')),1.)
        self.assertEqual(number(rows('shock-pairs'),compare='matched'),12)
