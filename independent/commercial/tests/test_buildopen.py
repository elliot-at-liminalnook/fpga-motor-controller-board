"""Checks for studies/buildopen: hand calculations, planted errors and the numbers its report quotes. No network.
    bin/light python3 -B -m unittest tests.test_buildopen      (from independent/commercial)"""
import csv,json,re,sys,unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from studies.buildopen import cost as c
H=ROOT/'studies/buildopen'; R=ROOT/'data/raw/buildopen/repos'; RES=json.loads((H/'results.json').read_text())
REPORT=ROOT.parents[1]/'docs/independent-commercial/topics/BUILDOPEN.md'
G=json.loads((H/'geom.json').read_text()); rows=c.rows
def ohms(s):
    m=re.match(r'(\d+)[kK](\d+)$',s)          # 2k2 means 2.2 k
    if m: return float(f'{m[1]}.{m[2]}')*1000
    m=re.match(r'([\d.]+)\s*([kK]?)',s); return float(m[1])*(1000 if m[2] else 1)
def wrong_numbers(lines,cat):
    """Positions whose written resistance differs from the catalogue part they name."""
    out=[]
    for l in lines:
        k=cat.get(l['lcsc']); m=k and re.search(r'([\d.]+)(k?)Ω',k['what'])
        if m and re.match(r'[\d.]+\s*[kK]',l['value']) and abs(ohms(l['value'])/(float(m[1])*(1000 if m[2] else 1))-1)>.02: out.append(l['refs'])
    return out
class Cost(unittest.TestCase):
    def test_assembly_fee_by_hand(self):
        """108 moteus-c1. Setup 2x25.56, stencil 2x8.21, 5 fixtures x8.21, 40 kinds x1.53, 864 X-rays x.25, 42228 joints x.0016, 2160 hand joints x.0164 + 3.58, 108x.5."""
        g=dict(G['moteus-c1'],through_pads=20); self.assertEqual((g['smd_pads'],g['leadless'],g['sides']),(391,8,2))
        hand=51.12+16.42+41.05+61.2+216+67.56+39+54
        self.assertAlmostEqual(sum(c.standard(40,g,108).values()),hand,delta=.5)
    def test_bare_board_returns_the_recorded_quote(self):
        self.assertAlmostEqual(c.bare(270,4,5),127.13,delta=.01); self.assertAlmostEqual(c.bare(270,4,5,'outer')-c.bare(270,4,5),42.1,delta=.1)
    def test_unit_cost_by_hand(self):
        """moteus-c1, 100 good boards on plan, summed without cost.lines, cost.choose or cost.parts."""
        n=108; B=c.book(); O=c.listed(); S={r['part']:r['use'] for r in rows('subs.csv')}; total=0; q={}
        for r in rows('bom.csv'):
            if r['design']=='moteus-c1': p=S.get(r['mpn'],r['mpn']); q[p]=q.get(p,0)+int(r['qty'])
        for p,k in q.items():
            need=k*n*1.03; have=[]; short=[]
            for s in (B.get(p),O.get(p)):
                if s and s['tiers']: (have if s['stock']>=need else short).append([x for a,x in s['tiers'] if a<=need][-1])
            total+=min(have or short)*need
        self.assertEqual(len(q),RES['designs']['moteus-c1']['lines'])
        g=dict(G['moteus-c1'],through_pads=20); bare=60+(127.13-60)/1350*14.4*n
        hand=((total+bare+sum(c.standard(len(q),g,n).values()))*1.1+n*20/60*45)/100
        self.assertAlmostEqual(RES['designs']['moteus-c1']['at']['100']['on_plan'],hand,delta=.1)
    def test_a_price_without_stock_never_beats_one_with_stock(self):
        """Failure found in review: 30 regulators in stock at 8.40 USD set the price of 112, and 48 cheap transistors the price of 668."""
        s=lambda stock,p:dict(stock=stock,tiers=[(1,p)])
        for cat,other,want in ((s(30,8.4),s(5439,2.33),(2.33,False)),(s(48,2.67),s(11737,3.21),(3.21,False)),(s(30,8.4),None,(8.4,True)),(s(0,3.),s(42,2.),(2.,True)),(s(500,1.),s(500,2.),(1.,False))):
            self.assertEqual(c.choose(dict(part='x',cat=cat,other=other),112),want)
        L={l['key']:l for l in c.lines('moteus-x1')}
        self.assertAlmostEqual(c.choose(L['MAX17760ATC+'],112)[0],1.8258*1.0707/.83743,places=4); self.assertAlmostEqual(c.choose(L['FDMT80080DC'],668)[0],2.51226*1.0707/.83743,places=4)
    def test_a_part_on_two_lines_counts_once(self):
        """Failure found in review: x1 was said to be short of 19 part types; two of them were listed twice."""
        self.assertEqual([RES['designs'][d]['at']['100']['lines_short'] for d in ('moteus-c1','moteus-r5','moteus-r4.11','moteus-n1','moteus-x1')],[12,14,13,16,17])
        x=[r for r in rows('shortages.csv') if r['design']=='moteus-x1' and r['good_boards']=='100']; self.assertEqual(len({r['part'] for r in x}),len(x))
        qty=sum(int(r['qty']) for r in rows('bom.csv') if r['design']=='moteus-x1'); self.assertEqual(sum(l['qty'] for l in c.lines('moteus-x1')),qty)
    def test_against_prices_people_paid(self):
        """The model is good to about 2.6 times either way. Our input spread holds none of the four real prices, so it must not be called a confidence range."""
        for k,a in RES['anchors'].items(): self.assertTrue(1/2.6<a['model']/a['reported']<2.6,(k,a)); self.assertFalse(a['inside'],k)
        t=REPORT.read_text(); self.assertNotIn('nine trials in ten',t); self.assertIn('not a confidence range',t)
    def test_placeholder_price_is_never_used(self):
        raw=[r for r in rows('catalogue.csv') if r['tiers_USD']=='1:0.0396 100:0.0204' and int(r['stock'])==0]
        self.assertIn('TMS320F28388D',[r['key'] for r in raw]); B=c.book()
        for r in raw: self.assertEqual(B[r['key']]['tiers'],[],r['key'])
    def test_saved_results_are_current(self):
        with (H/'costs.csv').open() as f: saved=list(csv.DictReader(f))
        B=c.book(); g=dict(G); g['moteus-x1']=dict(G['moteus-x1'],through_pads=20); L={'moteus-x1':c.lines('moteus-x1',B)}
        want=c.unit('moteus-x1',100,c.LIKELY,L,g)[0]
        self.assertAlmostEqual(float([r for r in saved if r['design']=='moteus-x1' and r['good_boards']=='100'][0]['on_plan_USD']),want,delta=.06)
    def test_repay_lot(self):
        """Failure found in review: a run of 1,900 boards was costed at the 100-board price. Known answer: 155 - 55 = 100 saved, 15,500 repaid by 155."""
        self.assertEqual(c.repay_lot(lambda n:55.,'moteus-x1',15500),155); self.assertIsNone(c.repay_lot(lambda n:200.,'moteus-x1',15500))
        g=dict(G); g['moteus-x1']=dict(G['moteus-x1'],through_pads=20); L={'moteus-x1':c.lines('moteus-x1')}
        n=RES['lot_that_repays_copy_unchanged']['moteus-x1']['paid_on_plan']; f=lambda m:m*(155-c.unit('moteus-x1',m,c.LIKELY,L,g)[0])
        self.assertGreaterEqual(f(n),15500); self.assertLess(f(n-1),15500)
class Files(unittest.TestCase):
    def test_receipts(self):
        d=json.loads((H/'receipts.json').read_text()); it=d if isinstance(d,list) else d.get('repos',list(d.values()))
        self.assertEqual(len(it),14); self.assertTrue(all(r['commit_ok'] for r in it))
    def test_simplefoc_wrong_part_number(self):
        """Known answer: two 47 k positions name a 4.7 k part. A corrected list must pass and a planted error must be caught."""
        cat={r['key']:r for r in rows('catalogue.csv')}; L=[r for r in rows('bom.csv') if r['design']=='SimpleFOC-DriveShield']
        self.assertEqual(wrong_numbers(L,cat),['R_DV1,R10'])
        fixed=[dict(r,value='4.7k') if r['refs']=='R_DV1,R10' else r for r in L]; self.assertEqual(wrong_numbers(fixed,cat),[])
        for d in ('CheapFOCer2','VESC6-open'): self.assertEqual(wrong_numbers([r for r in rows('bom.csv') if r['design']==d],cat),[],d)
        r=next(dict(r) for r in rows('bom.csv') if r['design']=='CheapFOCer2' and r['value']=='4.7k'); r['value']='47k'; self.assertEqual(len(wrong_numbers([r],cat)),1)
    def test_supply_divider_effect(self):
        self.assertAlmostEqual(24*4.7/(47+4.7),2.18,delta=.01); self.assertAlmostEqual(24*4.7/(4.7+4.7),12.,delta=.01)
    @unittest.skipUnless(R.exists(),'repositories not fetched')
    def test_simplefoc_in_the_published_file(self):
        t=next((R/'SimpleFOC-DriveShield/BOM').glob('*.csv')).read_text('utf-16')
        self.assertTrue(any('47k' in l and 'R_DV1,R10' in l and 'C23162' in l for l in t.splitlines()))
    def test_moteus_r5_hole_is_below_the_makers_thick_board_limit(self):
        self.assertLess(G['moteus-r5']['min_via_drill_mm'],.15); self.assertGreaterEqual(G['moteus-c1']['min_via_drill_mm'],.2)
class Export(unittest.TestCase):
    def test_files_export_and_every_electrical_error_is_at_a_current_sense_tie(self):
        d=json.loads((H/'export.json').read_text())
        for n in ('moteus_c1','moteus_r5','moteus_x1'):
            self.assertEqual(d[n]['unconnected'],0); self.assertGreater(d[n]['placement_rows'],100)
            self.assertEqual(d[n]['electrical_errors'],d[n]['electrical_errors_at_current_sense_ties'],n)
class Report(unittest.TestCase):
    def test_tables_match_results(self):
        t=REPORT.read_text(); D=RES['designs']; P=RES['lot_that_repays_copy_unchanged']; w=lambda x:'none' if x is None else f'{x:,}'
        for name in ('c1','r5','r4.11','n1','x1'):
            d='moteus-'+name; a=D[d]['at']
            self.assertIn(f"| {name} | "+' | '.join(f"{a[q]['median']:.0f}" for q in ('30','100','500'))+f" | {a['100']['on_plan']:.0f} | {a['100']['median_dear_processor']:.0f} | {a['100']['bought']} | {a['100']['weak_share']:.0%} |",t)
            p=P[d]; self.assertIn(f"| {name} | "+' | '.join(w(p[k]) for k in ('paid_on_plan','paid_median','paid_median_dear_processor','unpaid_on_plan','unpaid_median'))+' |',t)
        for name,d in (('VESC6 open hardware','VESC6-open'),('Cheap FOCer 2','CheapFOCer2'),('Mini Cheetah driver V4','MiniCheetah-V4'),('ODrive v3.4 (two motors)','ODrive-v3.4-48V'),('uOmodri (two motors)','uOmodri')):
            a=D[d]['at']; self.assertIn(f"| {name} | "+' | '.join(f"{a[q]['median']:.0f}" for q in ('30','100','500'))+f" | {a['100']['on_plan']:.0f} | {a['100']['lines_short']} of {D[d]['lines']} |",t)
        for k,a in RES['anchors'].items(): self.assertIn(f"| ${a['reported']:.0f} | ${a['model']:.0f} | ${a['input_spread'][0]:.0f}–{a['input_spread'][1]:.0f} |",t,k)
    def test_field_counts(self):
        f=[r for r in rows('field.csv') if r['good'] and r['bad']]; self.assertEqual((sum(int(r['bad']) for r in f),sum(int(r['good'])+int(r['bad']) for r in f)),(9,27))
if __name__=='__main__': unittest.main()
