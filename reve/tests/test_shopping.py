"""No shadow substitutions, duplicate warehouse commitments or free infrastructure."""
from collections import Counter
from .test_hot import rows,unittest,match
from .test_feed import chosen
from ..lab import installed as i
from ..lab import shopping as q


class Purchasing(unittest.TestCase):
    def test_identity_and_stock_are_separate(self):
        match('offers','merchants')
        pool=q.OFFERS
        self.assertEqual(len(pool),118)
        self.assertEqual(sum(o.channel=='assembly'for o in pool.values()),61)
        self.assertEqual(pool['ejlc41365331'].name,pool['ejlc57928'].name)
        self.assertNotEqual(pool['ejlc41365331'].maker,pool['ejlc57928'].maker)
        self.assertNotIn('ejlc41365331',[t.key for t in q.candidates('wire')])
        self.assertEqual(q.line('wire',1)['offer'],'ejlc57928')
        self.assertEqual(q.line('logic',1)['offer'],'edk9563352')
        self.assertEqual(q.line('logic',1,q.ROUTES['local'])['status'],'short')
        self.assertEqual(q.line('gate',11)['status'],'listed')
        self.assertEqual(q.line('gate',12)['status'],'short')
        self.assertEqual(q.line('block',2)['status'],'unknown')
        self.assertEqual(q.line('entry',2)['status'],'listed')
        self.assertEqual(q.line('entry',2,q.ROUTES['large'])['status'],'short')
        self.assertEqual(q.line('entry',2,q.ROUTES['no_ktt'])['status'],'excluded')
        self.assertEqual(q.line('optic',8)['order'],8)
        self.assertEqual(q.line('fet',12)['order'],13)
        with self.assertRaises(ValueError):q.line('fet',0)
        with self.assertRaises(ValueError):pool['ejlc7588156'].unit(1)

    def test_inventory_cannot_be_reused(self):
        inventory={}
        first=q.line('gate',9,remaining=inventory)
        second=q.line('gate',2,remaining=inventory)
        self.assertEqual((first['offer'],first['order']),('ejlc2677136',10))
        self.assertEqual((second['status'],second['on_hand']),('short',2))
        self.assertEqual(q.warehouse(q.OFFERS['e1210']),q.warehouse(q.OFFERS['ejlc2677136']))
        item,card,parts,other=i.build('full',100)
        h=chosen(parts,item='h7')
        self.assertEqual(len(h),2)
        self.assertEqual(len({r['offer']for r in h}),2)

    def test_machine_rates(self):
        def example(n,h):return q.tariff(n,130,h,1000*n,6*n,40)
        self.assertAlmostEqual(example(2,10)['setup'],25.56)
        self.assertAlmostEqual(example(50,11)['inspection'],.82*11)
        self.assertAlmostEqual(example(29,0)['fixture'],16.42)
        self.assertAlmostEqual(example(30,0)['fixture'],24.63)
        self.assertAlmostEqual(example(100,0)['fixture'],41.04)
        self.assertAlmostEqual(example(48,0)['smt'],76.8)
        self.assertAlmostEqual(example(100,0)['smt'],130.)
        self.assertAlmostEqual(example(101,0)['smt'],121.2)
        self.assertAlmostEqual(q.tariff(10,50,0,75,0,20)['smt'],4.8)
        with self.assertRaises(ValueError):q.tariff(0,20,0,180,5,6)

    def test_independent_counts(self):
        match('installed')
        cases=rows('installed-costs')
        self.assertEqual(len(cases),len(q.CHANGES)*len(i.VARIANTS)*len(i.QTY))
        self.assertTrue(all(v['gate']=='hold'for v in cases))
        for size in i.QTY:
            data,boards,parts,totals=i.build('full',size)
            n=max(2,size)
            line=chosen(parts,module='drive')
            self.assertEqual(len(line),len({(a['maker'],a['mpn'])for a in line}))
            items={a['mpn']:a['fitted']for a in line}
            self.assertEqual(items['EPC2361'],6*n)
            self.assertEqual(items['LMG1210RVRR'],3*n)
            self.assertEqual(items['EEH-ZU1J151P'],4*n)
            self.assertEqual(items['TMCS1133A1AQDVGR'],4*n)
            self.assertEqual(items['TLV3202AIDR'],3*n)
            self.assertEqual(items['CSD19536KTTT'],2*n)
            self.assertEqual(items['CRCW25122R00JNEGHP'],4*n)
            self.assertEqual(items['CGA8R2C0G2A104J320KA'],2*n)
            self.assertEqual(boards[0]['bare'],max(5,size))
            self.assertEqual(boards[1]['requested'],(size+3)//4)
            self.assertAlmostEqual(sum(r['billed']for r in line),boards[0]['parts'])
            self.assertAlmostEqual(sum(r['cost']for r in totals)+sum(x['total']for x in boards),
                                   data['system_total'])
            self.assertAlmostEqual(sum(data[k] for k in ('assembled_drive','sensing','attachment',
               'connection','support','integration','common','mechanism','tools')),data['system'])
            self.assertAlmostEqual(sum(data[k]for k in ('installed','tools','host','mechanism')),data['system'])
            self.assertGreater(data['nonlibrary'],1)
            self.assertGreater(data['unknown_lines'],0)

    def test_capabilities_travel_with_the_price(self):
        basic,_,__,___=i.build('full',24)
        two,_,parts,_=i.build('shared',24)
        n=Counter({r['item']:r['fitted'] for r in parts if r['module']=='drive'})
        self.assertEqual((n['h7'],n['wide'],n['hall'],n['bank']),(24,12,96,96))
        self.assertGreater(two['repair_unit'],basic['repair_unit'])
        self.assertEqual(i.bought('x1',48)[:2],(165.,32.))
        self.assertEqual(i.bought('n1',48)[:2],(139.,29.))
        self.assertAlmostEqual(basic['assembled_drive'],293.3448867,places=5)
        self.assertTrue('gate' in basic['short'])
        self.assertTrue('block' in basic['unknown'])
        with self.assertRaises(ValueError):i.build('unknown',3)
