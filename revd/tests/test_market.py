"""Boundary tests for public offers, independent mechanics and blocked procurement."""
import csv,json,unittest
from math import ceil
from revd.market import basket as B, catalog as C, optimize as O, refresh, trials, length, gears, resilience
from revd import audit, study as T, leaf


class Catalog(unittest.TestCase):
    def test_exact_offers(self):
        with (C.ROOT/'chips.csv').open() as f:
            chips=list(csv.DictReader(f))
        self.assertEqual(len(chips),len(C.JLC))
        for r in chips:
            offer=C.JLC[r['key']]
            for k in r:self.assertEqual(offer[k],r[k])
            self.assertEqual(len(offer['sha256']),64)
        self.assertFalse(C.assembly_ok(B.PARTS['stm32g431'],1,'Standard'))
        self.assertTrue(C.assembly_ok(B.PARTS['alt_mcu'],1,'Standard'))
        self.assertFalse(C.assembly_ok(B.PARTS['imu'],1,'Economic'))
        self.assertFalse(C.assembly_ok(B.PARTS['header'],1,'Standard'))
        self.assertFalse(C.assembly_ok(B.PARTS['shunt'],1,'Economic'))
        self.assertEqual(C.check_stock(B.PARTS['alt_mcu'],1,'2027-01-10'),'stale')
        self.assertEqual(C.check_stock(B.PARTS['g100'],1),'unknown')

    def test_conflicting_page(self):
        r={'code':'C12','mpn':'A-R','maker':'X'}
        o=dict(componentCode='C12',componentModelEn='A-R',componentBrandEn='X',
               overseasStockCount=0,initialPrice=1.)
        def page(*objs):
            text=''.join(map(json.dumps,objs))
            text=text.replace(': ',':')
            return ('self.__next_f.push([1,'+json.dumps(text)+'])').encode()
        with self.assertRaises(ValueError):refresh.parse(page(dict(o,componentModelEn='A')),r)
        with self.assertRaises(ValueError):refresh.parse(page(o,dict(o,overseasStockCount=90)),r)
        p=refresh.parse(page(o,dict(o,componentCode='C15',overseasStockCount=5)),r)
        self.assertEqual(p['overseasStockCount'],0)
        self.assertEqual(p['tiers'],[])
        self.assertIn('unverified',p)

    def test_minimum_and_cash(self):
        self.assertGreaterEqual(B.needed('pull',1),20)
        self.assertLess(B.needed('cap',8),C.JLC['cap']['preMinPurchaseNum'])
        with self.assertRaises(ValueError):B.fees(2,2,500,4,'Economic')
        for n in B.SIZES:
            q=B.quote(n)
            self.assertFalse(q['complete'])
            self.assertEqual(q['cash'],round(sum(l['cash'] for l in q['lines']),2))
            self.assertGreater(q['estimate'],0)
            self.assertGreater(q['starts'],n)
            self.assertGreaterEqual(B.quote(n,shock='stock99')['fill'],.99)
            for line in q['lines']:
                pack=B.PARTS.get(line['key'],{}).get('pack',1)
                self.assertEqual(line['spare'],pack*line['buy']-line['need'])
        def amount(k):
            return sum(l['buy'] for l in B.quote(8,shock=k)['lines'] if l['key']=='mt6701')
        self.assertLess(amount('base'),100)
        self.assertEqual(amount('min100'),100)
        self.assertTrue(B.quote(8,shock='original')['blocks'])
        self.assertTrue(B.quote(8,shock='no_US')['blocks'])

    def test_supply(self):
        self.assertIsNone(resilience.search(8,'encoder_out')['provisional'])
        self.assertEqual(resilience.search(8,'encoder_out',False)['provisional'],'kit')
        self.assertEqual(resilience.search(8,'motor_out')['provisional'],'match75')
        self.assertEqual(resilience.search(8,'steel_out')['provisional'],'single')
        self.assertIsNone(resilience.search(8,'base')['qualified'])


class Mechanics(unittest.TestCase):
    def test_seed_bound(self):
        self.assertEqual(len({O.TRAIN,O.TEST,gears.SEED,length.SEED,length.STATION}),5)
        for s in (O.TEST,length.SEED,gears.SEED):self.assertTrue(0<s<2**30)
        with self.assertRaises(ValueError):trials.H.M.J.sample(1980359239,0)

    def test_geometry(self):
        for key in ('single','short','reclamp'):
            p=length.proposal(key).layout
            for t,L,k in [(p.blade,p.length,p.spring),(p.stiff,p.stiff_length,p.end_rate),
                          (p.thickness,p.guide_length,p.guide_rate)]:
                beams=leaf.Leaf(L,.0127,t,2,200e9)
                self.assertAlmostEqual(k,beams.rate)
            self.assertEqual(p.cpr,16384)
        self.assertEqual(trials.plans()['kit'].layout.cpr,12)
        for n in (50,75):
            v=gears.pick(n)
            self.assertLess(v['match'],.01)
            self.assertGreaterEqual(v['weak_N'],6.55)
            self.assertGreaterEqual(v['radius_mm']-1.5-.1524,1.5)

    def test_blind_spot(self):
        d=json.loads((T.EVIDENCE/'market_length.json').read_text())['stress']
        a,b=d['short']['320'],d['single']['320']
        self.assertGreater(a['stress_clear'],3000)
        self.assertEqual(a['unsafe'],0)
        self.assertGreater(a['any_danger_clear'],0)
        self.assertEqual(b['stress_clear'],0)
        self.assertGreater(d['single']['250']['stress_clear'],0)

    def test_independent_recount(self):
        for prefix,arms in [('pairs',trials.ARMS),('length',length.NAMES),('gears',gears.ARMS)]:
            rows=T.data('market_'+prefix)
            key='tasks' if prefix=='pairs' else prefix
            saved=json.loads((T.EVIDENCE/('market_'+key+'.json')).read_text())
            for i,k in enumerate(arms):
                q=rows[i*120:(i+1)*120]
                audit.complete(q,120)
                self.assertTrue(all(r['design']==k for r in q))
                family=saved[k]['families'] if key=='tasks' else saved['tasks'][k]
                for j in audit.JOBS:
                    wins=audit.flags(q,j)
                    self.assertEqual(int(wins.sum()),family[str(j)]['done'])
                    self.assertEqual(int((wins*audit.flags(rows[:120],j)).sum()),family[str(j)]['matched'])
                for r in q:
                    if r['jobs']['7']['success']:self.assertTrue(r['jobs']['7']['detected'])
                    for a in r['axes']:
                        if 'refusal' in a['station']:
                            self.assertFalse(any(x['success'] for x in a['jobs'].values()))
                            self.assertFalse(any(x['success'] for x in r['jobs'].values()))
