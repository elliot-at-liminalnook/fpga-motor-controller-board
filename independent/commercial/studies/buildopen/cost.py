"""Estimate what it costs to have each open board made at 30, 100 and 500 good boards, and compare with buying and with Revision E.
Label: estimate. Parts come from catalogue.csv (public stock and price breaks), fees from JLCPCB's public table, the rest from the
ranges in RANGES. Parts JLCPCB cannot supply are priced from DigiKey pages (second_source.csv) where one was read. No maker was
asked for a quote. The low and high figures show the spread of our own input ranges. They are NOT a confidence range: none of the
four real prices in anchor() falls inside them. Writes results.json, costs.csv and shortages.csv.
Usage (from independent/commercial): bin/light python3 -B -m studies.buildopen.cost"""
import csv,json,math,pathlib,random
HERE=pathlib.Path(__file__).resolve().parent; TOP=HERE.parents[1]
QTY=(30,100,500)
FX={'USD':1.,'EUR':1.0707,'GBP':1.0707/.83743}   # European Central Bank reference rates, 2026-12-21
# low, likely, high. good = share of finished boards that pass. minutes = flash, power up on a current limit, load and calibrate.
RANGES=dict(good=(.74,.93,.98),parts=(.85,1.,1.4),bare=(.6,1.,2.),fees=(.9,1.,1.5),landed=(1.05,1.1,1.4),minutes=(8.,20.,60.),labour=(30.,45.,90.))
ATTRITION=1.03            # estimate: extra parts lost in the machine
OZ2={'moteus-x1':'all','moteus-n1':'outer'}   # copper weight drawn in the board files; the rest draw 35 um
PLACEHOLDER=[(1.,.0396),(100.,.0204)]
HAND={'moteus-c1':20,'moteus-r5':20,'moteus-x1':20,'moteus-n1':20}   # hand joints; geom.json's count includes mounting pads. Estimate
AXES={'uOmodri':2,'ODrive-v3.4-48V':2}
def rows(n):
    with (HERE/n).open() as f: return list(csv.DictReader(f))
def tier(tiers,n): 
    best=tiers[0][1]
    for a,p in tiers:
        if n>=a: best=p
    return best
def book():
    c={}
    for r in rows('catalogue.csv'):
        t=[tuple(map(float,x.split(':'))) for x in r['tiers_USD'].split()]
        if t==PLACEHOLDER and not int(r['stock'] or 0): t=[]      # the same two numbers on six unrelated unstocked parts, a 35 USD processor included
        c[r['key']]=dict(tiers=t,stock=int(r['stock'] or 0),kind=r['kind'],mpn=r['mpn'],lcsc=r['lcsc'])
    return c
def listed():
    """Prices from outside the catalogue: part -> tiers, stock, label. A distributor page we read wins over an estimate."""
    o={r['part']:dict(tiers=[(1,float(r['usd5'])),(50,float(r['usd50'])),(500,float(r['usd500']))],stock=0,label=r['label'],source=r['source']) for r in rows('other_prices.csv')}
    for r in rows('second_source.csv'):
        o[r['part']]=dict(tiers=[(float(a),float(b)*FX[r['currency']]) for a,b in (x.split(':') for x in r['tiers'].split())],stock=int(r['stock']),label='page read',source=r['source'])
    return o
def lines(design,B=None,S=None,O=None):
    B=B or book(); O=O or listed(); S=S or {r['part']:r['use'] for r in rows('subs.csv')}
    out={}      # one entry per different part: a part on two lines is bought, loaded and counted once
    for r in rows('bom.csv'):
        if r['design']!=design: continue
        part=r['lcsc'] or r['mpn'] or r['value']; key=S.get(part) or part; b=B.get(key)
        if key in out: out[key]['qty']+=int(r['qty']); continue
        out[key]=dict(part=part,key=key,value=r['value'],qty=int(r['qty']),cat=b if b and b['tiers'] else None,other=O.get(part) or O.get(key),swapped=key!=part)
    return list(out.values())
def choose(l,need):
    """Unit price and whether it is weak. Cheapest source that holds the whole need; if none does, the cheapest listed price, marked weak."""
    opts=[(s['stock']<need,tier(s['tiers'],need)) for s in (l['cat'],l['other']) if s]
    if not opts: raise KeyError('no price: '+l['part'])
    weak,p=min(opts); return p,weak
def parts(ls,n,weak_factor=1.):
    """Parts cost for a lot of n starts. Returns USD, and the USD resting on weak prices (stock below the need, not shown, or an estimate)."""
    total=weak=0.
    for l in ls:
        need=l['qty']*n*ATTRITION; p,w=choose(l,need); c=p*need*(weak_factor if w else 1.); total+=c; weak+=c*w
    return total,weak
def bare(area,layers,n,oz2=None):
    """Fixed plus per-area. Fitted to one recorded JLCPCB quote: 4 layers, 5 x 270 cm2, gold finish, filled vias = 127.13 USD."""
    mult={2:.5,4:1.,6:1.6,8:2.4}[layers]
    return mult*(60.+(127.13-60.)/1350*area*n)+{None:0,'outer':.0312,'all':.0936}[oz2]*area*n
def rate(n,t):
    for stop,p in t:
        if n<=stop: return p
def standard(kinds,g,n):
    s=g['sides']; x=g['leadless']*n; j=g['smd_pads']*n; m=g['through_pads']*n
    return dict(setup=25.56*s,stencil=8.21*s,fixture=8.21*rate(n,((29,2),(99,3),(199,5),(349,10),(499,15),(1e9,20))),loading=1.53*kinds,
        xray=x*rate(x,((10,1.64),(50,.82),(200,.49),(500,.33),(1000,.25),(3000,.16),(1e9,.082))),
        joints=j*rate(j,((50000,.0016),(100000,.0013),(1e9,.0012))),
        hand=(m*rate(m,((10000,.0164),(30000,.015),(1e9,.012)))+3.58) if m else 0.,packing=.5*n)
def economic(ls,g,n):
    ext=sum(1 for l in ls if l['cat'] and l['cat']['kind']!='base'); x=g['leadless']*n; m=g['through_pads']*n
    return 8.18+1.53+3.07*ext+.0016*g['smd_pads']*n+(m*.0164+3.58 if m else 0)+x*rate(x,((10,1.64),(50,.82),(1e9,.49)))
def unit(design,good,k,L,G,weak_factor=1.):
    """Cost per good board when `good` boards must pass. k holds one value for every name in RANGES."""
    n=math.ceil(good/k['good']); g=G[design]; p,weak=parts(L[design],n,weak_factor)
    b=bare(g['area_cm2'],g['layers'],n,OZ2.get(design)); f=sum(standard(len(L[design]),g,n).values())
    a=dict(starts=n,parts=p*k['parts'],bare=b*k['bare'],fees=f*k['fees'],test=n*k['minutes']/60*k['labour'])
    a['total']=(a['parts']+a['bare']+a['fees'])*k['landed']+a['test']; a['weak_share']=weak/p
    return a['total']/good,a
LIKELY={k:v[1] for k,v in RANGES.items()}
def draws(design,good,L,G,count=1000,seed=7,weak_factor=1.,**fixed):
    r=random.Random(seed); v=sorted(unit(design,good,{k:r.triangular(a,c,b) for k,(a,b,c) in RANGES.items()}|fixed,L,G,weak_factor)[0] for _ in range(count))
    return v[count//20],v[count//2],v[-count//20]
BOUGHT={'moteus-c1':{30:65,100:61,500:61},'moteus-r5':{30:79,100:69,500:69},'moteus-r4.11':{30:86,100:78,500:78},'moteus-x1':{30:165,100:155,500:155},'moteus-n1':{30:139,100:129,500:129},
 'VESC6-open':{30:74,100:74,500:74},'MiniCheetah-V4':{30:60,100:60,500:60}}
# VESC6-open: Flipsky Mini FSESC6.7 PRO 70A sale price, regular 87, search index 2026-12-22. MiniCheetah: one builder's 2021 report of ready-made boards.
REVE={'P':{30:98.6,100:94.8,500:91.3},'H':{30:141.5,100:137.5,500:132.5}}   # architecture/audit.json custom_lean at 32, 80 and 400 cards
# on_plan: every range at its likely value. median, low and high: 1,000 draws. The ranges lean upwards, so the median sits above on_plan.
# free_labour: on_plan with flashing and testing at no charge, for an owner doing it alone.
# One-off: hours at 100 USD and cash for first boards, instruments and a test jig. Estimates.
ONEOFF={'copy unchanged':dict(hours=(60,130,300),cash=(1200,2500,7000)),'copy with a stop connector':dict(hours=(120,250,600),cash=(2500,5000,15000)),
 'changed x1 (mincustom C + hub + clamp, less A + clamp)':dict(hours=(500,980,2300),cash=(9000,25000,70000))}
def payback(saving,oneoff,rate=100.):
    h,c=oneoff['hours'][1],oneoff['cash'][1]; cost=h*rate+c
    return None if saving<=0 else math.ceil(cost/saving)
CPU='STM32G474CEU6'
def shop(d,n):
    """Shop price each when buying n: the listed tier, held flat above 100."""
    b=BOUGHT[d]; return b[30] if n<100 else b[100]
def repay_lot(cost,d,oneoff,top=5000):
    """Smallest single lot whose total saving covers the one-off cost, with the unit cost taken at that same lot size. None above `top`."""
    f=lambda n:n*(shop(d,n)-cost(n))-oneoff
    if f(top)<0: return None
    lo,hi=5,top
    while hi-lo>1:
        m=(lo+hi)//2; lo,hi=(lo,m) if f(m)>=0 else (m,hi)
    return hi
def main():
    B=book(); G=json.loads((HERE/'geom.json').read_text()); designs=[]
    for r in rows('bom.csv'):
        if r['design'] not in designs: designs.append(r['design'])
    G['SimpleFOC-DriveShield']=dict(area_cm2=29.7,layers=4,smd_pads=170,through_pads=40,leadless=7,sides=1)   # 56 x 53 mm per its README; pads estimated
    G['ODrive-v3.4-48V']=dict(area_cm2=70.,layers=4,smd_pads=700,through_pads=60,leadless=1,sides=2)          # 140 x 50 mm drawing; pads estimated
    for d,h in HAND.items(): G[d]['through_pads']=h
    L={d:lines(d,B) for d in designs}; res={}; table=[]; short=[]
    for d in designs:
        e=dict(lines=len(L[d]),parts_per_board=sum(l['qty'] for l in L[d]),
            exact_listed=sum(1 for l in L[d] if l['cat'] and not l['swapped']),swapped_generic=sum(l['swapped'] for l in L[d]),
            not_listed=[l['part'] for l in L[d] if not l['cat']],axes=AXES.get(d,1),at={})
        for q in QTY:
            u,a=unit(d,q,LIKELY,L,G); lo,mid,hi=draws(d,q,L,G)
            miss=[(l['part'],l['cat']['stock'] if l['cat'] else 0,l['other']['stock'] if l['other'] and l['other']['label']=='page read' else '',math.ceil(l['qty']*a['starts']*ATTRITION)) for l in L[d] if not l['cat'] or l['cat']['stock']<l['qty']*a['starts']*ATTRITION]
            e['at'][q]=dict(on_plan=round(u,1),median=round(mid,1),free_labour=round(u-a['test']/q,1),low=round(lo,1),high=round(hi,1),per_axis=round(u/e['axes'],1),lines_short=len(miss),weak_share=round(a['weak_share'],3),
                short_both=sum(1 for l in L[d] if max(s['stock'] for s in (l['cat'],l['other']) if s)<l['qty']*a['starts']*ATTRITION),median_if_weak_prices_halve=round(draws(d,q,L,G,weak_factor=.5)[1],1),
                parts=round(a['parts']/q,1),bare=round(a['bare']/q,1),fees=round(a['fees']/q,1),test=round(a['test']/q,1),starts=a['starts'],bought=BOUGHT.get(d,{}).get(q))
            table.append([d,q,*(e['at'][q][k] for k in ('on_plan','median','low','high','free_labour','per_axis','parts','bare','fees','test','starts','lines_short','bought'))])
            short+=[[d,q,*m] for m in miss]
        res[d]=e; print(d,{q:(e['at'][q]['on_plan'],e['at'][q]['median'],e['at'][q]['free_labour'],e['at'][q]['low'],e['at'][q]['high'],e['at'][q]['lines_short'],e['at'][q]['bought']) for q in QTY},len(e['not_listed']))
    DEAR={d:[dict(l,other=None) if l['key']==CPU else l for l in L[d]] for d in BOUGHT if d.startswith('moteus')}   # DigiKey had none: what if JLCPCB's price is the real one?
    for d in DEAR:
        for q in QTY: res[d]['at'][q]['median_dear_processor']=round(draws(d,q,DEAR,G)[1],1)
    pay={}; cash=ONEOFF['copy unchanged']['cash'][1]; full=ONEOFF['copy unchanged']['hours'][1]*100+cash
    for d in ('moteus-c1','moteus-r5','moteus-r4.11','moteus-n1','moteus-x1'):
        plan=lambda n,**k:unit(d,n,LIKELY|k,L,G)[0]; mid=lambda n,**k:draws(d,n,L,G,count=300,**k)[1]
        pay[d]=dict(paid_on_plan=repay_lot(plan,d,full),paid_median=repay_lot(mid,d,full),
            paid_median_if_weak_prices_halve=repay_lot(lambda n:mid(n,weak_factor=.5),d,full),paid_median_dear_processor=repay_lot(lambda n:draws(d,n,DEAR,G,count=300)[1],d,full),
            unpaid_on_plan=repay_lot(lambda n:plan(n,labour=0.),d,cash),unpaid_median=repay_lot(lambda n:mid(n,labour=0.),d,cash))
    same_rules={d:round(unit(d,100,LIKELY|dict(good=.95,landed=1.),L,G)[0],1) for d in pay}      # architecture/audit.py: 95% yield, no shipping or duty
    anchors=anchor(L,G)
    out=dict(label='estimate',date='2026-12-21',ranges=RANGES,designs=res,lot_that_repays_copy_unchanged=pay,on_plan_at_revision_e_yield_and_no_shipping=same_rules,oneoff_USD={k:[round(v['hours'][i]*100+v['cash'][i]) for i in (0,1,2)] for k,v in ONEOFF.items()},revision_e_lean=REVE,anchors=anchors)
    (HERE/'results.json').write_text(json.dumps(out,indent=1)+'\n')
    for name,head,data in (('costs.csv','design good_boards on_plan_USD median_USD p5 p95 on_plan_without_labour on_plan_per_axis parts bare fees test starts lines_short bought_USD',table),('shortages.csv','design good_boards part jlcpcb_stock digikey_stock needed',short)):
        with (HERE/name).open('w',newline='') as f: w=csv.writer(f,lineterminator='\n'); w.writerow(head.split()); w.writerows(data)
    print(json.dumps(pay,indent=0)); print(json.dumps(anchors,indent=0))
def anchor(L,G):
    """Our model against prices people reported paying. Boards, parts and assembly only: no yield loss, test or landing cost."""
    def raw(d,n,eco):
        g=G[d]; f=economic(L[d],g,n) if eco else sum(standard(len(L[d]),g,n).values())
        return (parts(L[d],n)[0]+bare(g['area_cm2'],g['layers'],n)*(.35 if eco else 1)+f)/n   # .35: plain finish, no filled vias on the hobby boards
    def spread(d,n,eco,count=1000):
        """5th and 95th percentile of the same model over our parts, board and fee ranges: does it hold the real price?"""
        g=G[d]; r=random.Random(7); t=lambda x:r.triangular(RANGES[x][0],RANGES[x][2],RANGES[x][1]); p=parts(L[d],n)[0]; b=bare(g['area_cm2'],g['layers'],n)*(.35 if eco else 1)
        f=economic(L[d],g,n) if eco else sum(standard(len(L[d]),g,n).values()); v=sorted((p*t('parts')+b*t('bare')+f*t('fees'))/n for _ in range(count)); return [round(v[count//20],1),round(v[-count//20],1)]
    out={'Cheap FOCer 2, 5 boards':dict(reported=24.,model=round(raw('CheapFOCer2',5,True),1),source='README, about 120 USD for 5 with components, 2020'),
     'VESC6 open hardware, 5 boards':dict(reported=43.,model=round(raw('VESC6-open',5,True),1),source='README, about 160 GBP for 5, at 1.35 USD'),
     'Mini Cheetah driver, 10 boards':dict(reported=100.,model=round(raw('MiniCheetah-V4',10,False),1),source='designer, 3phase_integrated issue 6'),
     'Mini Cheetah driver, larger lots (taken as 100)':dict(reported=65.,model=round(raw('MiniCheetah-V4',100,False),1),source='designer, 3phase_integrated issue 6')}
    for a,q in zip(out.values(),(('CheapFOCer2',5,True),('VESC6-open',5,True),('MiniCheetah-V4',10,False),('MiniCheetah-V4',100,False))): a['input_spread']=spread(*q); a['inside']=a['input_spread'][0]<=a['reported']<=a['input_spread'][1]
    return out
if __name__=='__main__': main()
