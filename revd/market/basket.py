"""US planning baskets. Never an order. Keep demand, attrition, price basis and unknowns visible."""
from math import ceil
from functools import lru_cache
import json
from .catalog import JLC,catalog,check_stock,assembly_ok
from .optimize import cuts
from .. import study as T, installed

PARTS=catalog()
SIZES=(1,2,8,24,48,96)
DRIVES={'catalog':'g50','robust':'g100','middle':'g75','alternate':'g50','kit':'kit',
        'match50':'g50','match75':'g75','single':'g100','ideal':'g100'}
SCENARIOS=('base','original','motor_out','encoder_out','amp_2x','min100','no_US','no_bus',
           'small_supply','double','weak','steel_out','stock99','no_shunt')
BANK={'drv8833':4,'preamp':12,'current':8,'ads131m08':2,'alt_mcu':2,'mspm0':1,
      'bus':1,'buck':1,'sense':8,'trip':16,'pull':32,'cap':64}
# Logic and clock networks, connectors, shunts, monitor logic and test remain allowances.
PINS=dict(sense=2,sense4=2,drv8833=17,preamp=8,current=8,ads131m08=32,alt_mcu=48,stm32g431=49,
          mspm0=48,bus=8,bus2=8,buck=6,trip=5,pull=2,cap=2,imu=12,mt6701=8)


@lru_cache
def study():
    return json.loads((T.EVIDENCE/'market_search.json').read_text())


def needed(key,n):
    p=JLC[key]
    # Attrition approximation only. Do not apply pre-order rules to stocked parts.
    return max(p['leastPatchNumber'],n+max(p['lossNumber'],ceil(n*p['largeUsageLossRatio'])))


def fees(side,qty,joints,feeders,route):
    T.require(side in (1,2) and route in ('Economic','Standard') and qty>=2,'board order')
    if route=='Economic':
        T.require(side==1 and qty<=50,'economic service')
        return 8.18+1.53+feeders*3.07+joints*.0016
    # Assumed fixture charge and 100 cm² panel for packing.
    fixtures=2 if qty<30 else 3 if qty<100 else 5 if qty<200 else 10
    T.require(qty<350,'fixture pricing')
    return (25.56+8.21)*side+1.53*feeders+8.21*fixtures+.503+max(.48*qty,
        .0016*min(joints,50000)+.0013*min(50000,max(0,joints-50000))+
        .0012*max(0,joints-100000))


def quote(n,design='robust',shock='base'):
    T.require(n in SIZES and design in DRIVES and shock in SCENARIOS,'unknown basket')
    s=study()
    nominal='robust' if design=='single' else design
    station=s['station'][nominal]
    if shock=='weak':
        T.require(design=='robust','strength challenge for short robust cassette only')
        station=s['station']['strength_320']
    commercial=n==96
    robots=ceil(n/24)
    job=installed.Budget(lot=n,active=n,life=n,pay=45 if commercial else 0,
                         coverage=.99 if shock=='stock99' else 0.,technique='kit' if commercial else 'novice',wire='prepared' if commercial else 'loose')
    w=installed.workload(job,station)
    a=w['starts']
    banks=ceil(n/8)
    cells=a+ceil(a/2)
    lines=[]
    blocks=[]
    estimates={'pla':25.,'screw':.35}
    def line(group,key,demand,*,buy=None,rate=None,kind='allowance',route=None):
        p=PARTS.get(key)
        minimum=100 if key=='mt6701' and shock=='min100' else 1
        pack=p['pack'] if p else 1
        q=max(minimum,ceil((buy if buy is not None else demand)/pack))
        seller=p['seller'] if p else 'Unassigned'
        state='unpriced source'
        if p:
            if p['tiers']:
                rate=next(d for t,d in reversed(p['tiers']) if q>=t)
                kind='catalog'
            else:rate=estimates[key]
            if key=='preamp' and shock=='amp_2x':rate*=2
            state=check_stock(p,q)
            if route and not assembly_ok(p,q,route):state='route blocked'
            if shock=='motor_out' and key in ('g100','kit'):state='100:1 unavailable'
            if shock=='encoder_out' and key=='mt6701':state='discontinued scenario'
            if shock=='steel_out' and key=='s5':state='gauge unavailable'
            if shock=='no_US' and seller in ('KD Depot','Berkley','Reynolds','K&J Magnetics'):
                state='regional exclusion'
            if state not in ('listed','unknown'):blocks.append(key+' · '+state)
        T.require(rate is not None and rate>0 and q*pack>=demand>0,'price or unit gap')
        lines.append(dict(group=group,key=key,need=demand,buy=q,spare=q*pack-demand,rate=rate,
            cash=round(q*rate,5),used=round(rate*demand/pack,5),kind=kind,source=seller,state=state))
    def reserve(group,key,q,rate):
        line(group,key,q,rate=rate)
    def board(tag,count,bom,route,blank,extra):
        # Small accelerometer modules use an assumed 4-up standard panel.
        left=max(count,2)
        while left:
            units=min(50,left) if route=='Economic' else left
            left-=units
            units=max(2,units)
            for key,per in bom.items():
                line(tag,key,per*units,buy=needed(key,per*units),route=route)
            ext=sum(JLC[k]['componentLibraryType']!='base' for k in bom)
            total=units*(extra+sum(PINS[k]*v for k,v in bom.items()))
            side=2 if shock=='double' and tag=='bank' else 1
            line(tag,route+' setup, feeders and placement',1,
                 rate=fees(side,units,total,ext if route=='Economic' else len(bom),route),kind='tariff model')
            reserve(tag,'bare boards, remaining parts and test',units,blank)
    sent=DRIVES[design]
    line('drive',sent,a)
    if design=='kit':
        line('drive','lead',a)
        reserve('drive','loom termination',a,1.5)
    else:
        line('drive','mag',a)
        board('pickup',a,{'mt6701':1,'cap':1},'Economic',1.35,6)
        reserve('drive','motor and digital harness',a,4.00)
    line('sensor','beam',cells)
    reserve('sensor','bridge leads',cells,1.80)
    reserve('sensor','sideways mount',ceil(a/2),3.)
    line('mechanism','screw',4*cells)
    line('mechanism','cord',400*a)
    line('mechanism','pad',5*a)
    line('mechanism','pla',38*a)
    if design=='ideal':
        reserve('mechanism','custom spring pair and guide',a,5.)
        blocks.append('custom strip specification')
    else:
        spec=s['selection']['choices']['catalog' if design=='catalog' else 'robust']['pick']['spec']
        if design=='single':spec=spec[:2]+[['s8',.070]]
        for key,num in cuts(spec,a).items():line('mechanism',key,num)
    reserve('mechanism','sleeves, shim, return and clamp parts',a,4.05)
    reserve('mechanism','mold, print power and wear',a,2.05)
    reserve('protection','unproven holding support',a,5.5)
    reserve('rework','remediation',a,w['consumed'])
    bom=BANK.copy()
    if shock=='original':bom['stm32g431']=bom.pop('alt_mcu')
    if shock=='no_shunt':bom['sense4']=bom.pop('sense')
    if shock=='no_bus':bom['bus2']=bom.pop('bus')
    board('bank',banks,bom,'Standard' if shock=='double' or banks>50 else 'Economic',64.,490)
    board('motion',banks,{'imu':4,'cap':8},'Standard',9.,40)
    reserve('motion','sensor wiring',banks*4,1.5)
    line('power','small' if shock=='small_supply' else 'large',banks)
    line('power','psu',robots)
    reserve('power','cord and DC adapter',robots,14.)
    reserve('protection','fusing, containment, feeds',banks,24.6)
    reserve('protection','central stop, disconnect and braking',robots,105.)
    reserve('system','host allocation',robots,80.)
    reserve('station','masses, jig, lever, light and optics',1,80.98)
    reserve('station','shears, abrasive and bit',1,26.)
    sellers=sorted({l['source'] for l in lines if l['source']!='Unassigned'})
    for vendor in sellers:
        reserve('shipping',vendor+' parcel',1,25 if vendor=='JLCPCB' else 9)
    # Inventory applies across all board orders and repeated part numbers.
    for key in sorted(JLC):
        count=sum(l['buy'] for l in lines if l['key']==key)
        if count and count>PARTS[key]['stock'] and not any(b.startswith(key+' ·') for b in blocks):
            blocks.append(key+' · pooled stock short')
    cash=sum(l['cash'] for l in lines)
    model=sum(l['cash'] for l in lines if l['kind']=='allowance')
    material=sum(l['used'] for l in lines if l['group'] not in ('shipping','station'))
    mins=a*(w['mechanism_min']+w['handling_min']+w['automatic_min']*job.attended+8)+20*banks+75*robots+240
    if shock=='weak':blocks.append('undetected material failures')
    return dict(axes=n,design=design,scenario=shock,starts=a,systems=robots,banks=banks,
          fill=w['with_stock'],cash=round(cash,2),unit=round(cash/n,2),allocated=round(material/n,2),
          labor=round(mins*job.pay/60,2),installed=round((cash+mins*job.pay/60)/n,2),
          estimate=round(model,2),hours=round(mins/60,2),vendors=sellers,blocks=blocks,
          complete=False,lines=lines)
