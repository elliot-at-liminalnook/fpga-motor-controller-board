"""Check energy on both sides of a trip and preserve examples of infeasible settings."""
from collections import Counter
from .test_hot import rows,match,np,unittest
from ..lab import feed_bank as b,freewheel as fw
import math


def chosen(seq,**where):
    return [u for u in seq if all(u[k]==str(v)for k,v in where.items())]


def number(seq,**where):
    return sum(all(u[k]==str(v)for k,v in where.items())for u in seq)


class Branch(unittest.TestCase):
    def test_stiff_source_and_feeder_balance(self):
        match('feed','feed_bank')
        allrows=rows('feed-test')
        self.assertEqual(len(allrows),492)
        seq=chosen(allrows,refine=1)
        self.assertEqual(number(seq,ok=1),480)
        self.assertEqual(number(seq,matched=1),48)
        self.assertEqual(number(seq,within=1),442)
        self.assertEqual(number(seq,within=1,trip45=1,line='short'),3)
        self.assertEqual(number(seq,within=1,uv40=1,line='remote'),1)
        for r in allrows:
            v={k:float(w)for k,w in r.items() if k not in ['motor','line']}
            self.assertAlmostEqual(v['input'],sum(v[k]for k in
                ('control','wire','resist','coil','stored','active')),places=9)
            self.assertAlmostEqual(v['coil'],.5*b.l.LINES[r['line']][0]*1.e-6*v['amp']**2)
            self.assertLess(v['peak'],64.)
            if r['refine']=='4':
                key={n:r[n]for n in ('device','motor','gear','speed','line','count')}
                one,=chosen(seq,**key)
                for k,lim in [('minimum',.003),('maximum',.004),('draw',.04),
                              ('reverse',.011),('peak',.019),('busiest',.015)]:
                    self.assertLess(abs(v[k]-float(one[k])),lim)

    def test_full_crest_and_repeat_are_separate(self):
        cycle=rows('feed_bank-cycles')
        self.assertEqual(len(cycle),192)
        results=rows('feed_bank-tests')
        self.assertEqual(len(results),768)
        for r in results:
            u=cycle[int(r['id'])]
            rate=.5/float(r['period'])
            val=math.sqrt((1.-rate)*float(u['steady_ripple2'])+rate*float(u['cycle_ripple2']))
            self.assertAlmostEqual(val,float(r['bank_A']))
            self.assertEqual(int(r['uneven']),int(1.25*val<=float(u['screen'])))
        counts=rows('feed_bank-counts')
        expected={('ZS',8):[8,7,6,5],('ZL',8):[6,5,4,4],
                  ('ZS',12):[6,5,5,4],('ZL',12):[4,4,3,3]}
        for (code,n),target in expected.items():
            a=chosen(counts,gear=n,series=code,uneven=8)
            self.assertEqual([min(int(u['count'])for u in chosen(a,period=t))
                              for t in b.PERIODS],target)
        group=chosen(cycle,gear=8,series='ZL',count=4,motion=1)
        self.assertEqual(len(group),4)
        self.assertTrue(all(float(r['boost_ripple2'])>25.**2 for r in group))
        self.assertAlmostEqual(b.bank('ZL',4)['screen'],18.)

    def test_signed_interruption_against_quadrature(self):
        # Gauss-Legendre in current, including zero slope and a small step.
        X,W=np.polynomial.legendre.leggauss(40)
        for part,R in ((fw.Limit(),.02),(fw.Limit.suppressor(125.,False),.003),
                       (fw.Limit(slope=0,rise=0),0.)):
            for volts in (0.,8.,42.):
                for amps in (-100.,-1.e-8,0.,.0001,50.,100.):
                    t=fw.tail(amps,volts,R,1.8e-6,part)
                    y=.5*amps*(1.+X)
                    clamp=part.positive+part.slope*y if amps>0. else -part.negative+part.rise*y
                    dt=.5*amps*W*1.8e-6/(clamp+R*y-volts)
                    for key,values in [('duration',dt),('Q',y*dt),('I2t',y*y*dt),
                         ('sink',clamp*y*dt),('source',volts*y*dt),('wire',R*y*y*dt)]:
                        v=sum(values)
                        self.assertAlmostEqual(t[key],v,delta=1.e-9*abs(v)+1.e-32)
                    self.assertGreaterEqual(t['sink'],0.)
        for bad in [(20.,59.,.01,1.),(0.,1.,0.,0.),(np.nan,8.,1.,1.),(1.,-8.,0.,1.)]:
            with self.assertRaises(ValueError):fw.tail(*bad)

    def test_nearby_fault_cannot_be_dismissed_by_good_phase_current(self):
        match('cable')
        events=rows('cable-shots')
        items=chosen(events,mesh=1)
        self.assertEqual((len(events),len(items)),(1208,1152))
        normal=chosen(items,scene='front',gate='nominal')
        self.assertEqual(Counter(r['code']for r in normal),{'8005':16,'8001':80})
        self.assertEqual(number(normal,test100=1),32)
        self.assertEqual(number(normal,line='short',removed=0),16)
        near=chosen(normal,line='near')
        self.assertTrue(all(float(r['cut_A'])< -500. and float(r['phase_A'])<64. for r in near))
        self.assertEqual(number(items,gate='miss',removed=0),96)
        self.assertEqual(number(items,gate='blind',code=16,removed=0),48)
        for r in chosen(items,removed=1):
            self.assertLess(abs(float(r['balance'])),1.e-10)
            if r['scene']=='break':
                self.assertFalse(r['dissipated_J'])
                self.assertEqual(float(r['end_A']),0.)
            else:
                self.assertAlmostEqual(float(r['coil']),float(r['cable_J']))
                self.assertAlmostEqual(float(r['cable_J']),sum(float(r[k])for k in (
                    'wire_J','dissipated_J','to_source_J')),places=10)
