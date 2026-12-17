"""Economic scenarios in USD. Charge all active components and the whole installation."""
from __future__ import annotations
from dataclasses import dataclass,replace,asdict
import argparse
import json
from math import ceil
from scipy.stats import binom
import numpy as np
from revc.force.affordable import installed as historical
from . import study as T
C=historical.cost
BREAKS={
    'motor':[(1,27.45),(5,25.25),(25,23.23),(100,21.38)],
    'regulator':[(1,69.95)],
    'preamp':[(1,3.84),(10,2.894),(25,2.6576),(100,2.3982),(250,2.27452)],
    'current':[(1,3.33),(10,2.499),(25,2.2908),(100,2.0621),(250,1.95312)],
    'imu':[(1,1.79),(5,1.582),(10,1.506),(25,1.4148),(50,1.3528),(100,1.2959)],
    'fit0483':[(1,11.90)],'mass_pair':[(1,8.99+6.99)]}
# Labor minutes per started finger. Captive hardware and finished
# terminations assumed in kit and factory cases. No paid print waiting.
STEPS=['clean and inspect','locate motor and angle pickup','capture spring and guide',
       'route return','mount and protect load cell','attach pad',
       'connect harness and latch','check free motion']
MINUTES={
    'quick':[1.,1.5,2.,1.5,2.,1.,1.,1.],
    'kit':[2.,3.,4.,3.,4.,2.,2.5,1.5],
    'single':[5.,6.,8.,6.,7.,4.,4.,3.],
    'novice':[7.,10.,12.,10.,10.,6.,7.,5.]}


@dataclass(frozen=True)
class Budget:
    lot:int=8
    active:int=24
    life:int=80
    pay:float=45.
    technique:str='kit'
    setup:float=1.
    fabrication:float=1.
    components:float=1.
    mechanical:float=1.
    cost_support:float=5.5
    spare:bool=True
    coverage:float=0. # optional stock target assuming independent starts
    shear:str='shared'
    route:str='cassette'
    station:str='physics'
    yield_other:float=.97
    purchased:bool=False # count a complete installation for one builder
    attended:float=.25
    compute:int=4
    nominal_motor:bool=True
    distributed_imu:bool=False
    wire:str='prepared'
    duty:str='base'
    local_supply:bool=False
    infrastructure:bool=True
    arm_minutes:float=75.


def workload(b,observations=None):
    T.require(b.lot>0 and b.active>0 and b.life>0 and b.pay>=0 and 0.<b.yield_other<=1. and
       0<=b.attended<=1. and b.shear in ('shared','local') and b.compute in (1,2,4,8),
       'bad commercial assumptions')
    data=json.loads((T.EVIDENCE/'coach.json').read_text())['populations']
    code=b.duty+'line' if b.duty=='base' else b.duty
    if b.route!='cassette':
        T.require(b.duty=='base','missing architecture stress')
        code=b.route
    q=data[code+'.'+b.station] if observations is None else observations
    station_ok=q['final']['good']/q['final']['starts']
    yield_eff=station_ok*b.yield_other
    T.require(yield_eff>0,'no accepted axes, cannot price per success')
    T.require(0<=b.coverage<1 and (b.spare or b.coverage==0),'stock target')
    starts=ceil(b.lot/yield_eff-1.e-9) if b.spare else b.lot
    if b.coverage:
        while binom.sf(b.lot-1,starts,yield_eff)<b.coverage:
            starts+=1
    T.require(not b.purchased or b.lot==b.active,'purchased installation')
    body=sum(MINUTES[b.technique])+dict(seat=0.,cassette=0.,remote=6.,rack=-1.)[b.route]
    body+=4. if b.shear=='local' else 0.
    body+=8. if b.wire=='loose' else 0.
    # Six orientations cost two minutes per group in addition to weights.
    # The separate station time includes one retry when requested.
    manual=(3.+(b.station!='prior')*.75+2./min(b.lot,4)+q['extra_min'])
    auto=q['avg_seconds']/60.+.065
    return dict(first=q['initial']['good']/q['initial']['starts'],screen=station_ok,
                other=b.yield_other,combined=yield_eff,starts=starts,
                success=float(yield_eff**b.lot),
                with_stock=float(binom.sf(b.lot-1,starts,yield_eff)),
                mechanism_min=body,handling_min=manual,automatic_min=auto,
                consumed=q['replacement'])


def quote(b=Budget(),observations=None):
    w=workload(b,observations)
    table=[]
    robot=b.active
    started=w['starts']
    qty=b.lot
    boards=ceil(robot/8)
    sites=8*boards
    cells=sites+(sites//2 if b.shear=='shared' else sites)
    extra=ceil(started*.5) if b.shear=='shared' else started
    def add(group,key,count,*,allowance=None,scope='local',kind='allowance'):
        if allowance is None:
            if key in BREAKS:
                price=[u for k,u in BREAKS[key] if k<=count][-1]
                kind='listed'
            else:
                part=C.prices()[key]
                T.require(part['pack']==1,'unmodeled packaging')
                price=C.unit_price(part,count,C.FULL)
                kind='allowance' if part['kind']=='allowance' else 'archived'
        else: price=allowance
        factor=1.
        if kind in ('listed','archived'):factor=b.components
        if group in ('printed','mechanism') and kind=='allowance':factor=b.mechanical
        if group in ('electronics','fabrication','power') and kind=='allowance':factor=b.fabrication
        den={'local':qty,'robot':robot,'station':b.life}[scope]
        table.append(dict(group=group,item=key,count=count,price=round(price,7),
              kind=kind,scope=scope,divide=den,usd=round(count*factor*price/den,7)))
    def allowance(group,key,price,count=started,scope='local',kind='allowance'):
        add(group,key,count,allowance=price,scope=scope,kind=kind)

    # Do not give a cheaper motor a usable high-resolution feedback path
    # for free. A $11.90 substitution keeps the separate magnet and reader.
    add('motion','motor' if b.nominal_motor else 'fit0483',started)
    for k in ('mt6701','magnet_diam','sensor_pcb'):add('motion',k,started)
    add('sensors','load_3132',started+extra)
    allowance('sensors','shear mount',3.,extra)
    for k in ('series_spring','flexure_pivot','tendon','pad','fasteners'):
        if k=='tendon' and b.route=='rack': continue
        add('mechanism',k,started)
    allowance('mechanism','captured return or gear guides',dict(
        cassette=1.75,seat=1.75,rack=1.50,remote=4.)[b.route])
    allowance('mechanism','second spring and shim',1.20)
    allowance('mechanism','hard seats and compression sleeves',1.10)
    allowance('mechanism','fail-safe support reserve',b.cost_support)
    allowance('printed','polymer 38 g including waste',.038*22.)
    allowance('printed','machine two hours',2.*.65)
    allowance('printed','casting consumables and mold wear',.75)
    add('motion','harness_combined',started)
    # 8-way loom for motor, digital angle, power and returns.
    # Separate bridge pairs, sharing excitation only if noise permits.
    allowance('motion','shielded bridge wiring',1.8,started+extra)
    if b.wire=='prepared':allowance('motion','keyed termination premium',1.50)

    def grouped(group,k,n,**kw):add(group,k,n,scope='robot',**kw)
    grouped('electronics','drv8833',sites//2)
    grouped('electronics','current',sites)
    grouped('electronics','preamp',cells)
    grouped('electronics','ads131m08',ceil(cells/8))
    grouped('electronics','imu',sites if b.distributed_imu else sites//2)
    grouped('electronics','stm32g431',ceil(sites/b.compute))
    grouped('electronics','mspm0',boards)
    grouped('electronics','board_passives',sites)
    allowance('electronics','sense shunt and current cutoff',1.55,sites,'robot')
    allowance('electronics','bridge passives and filters',.65,cells,'robot')
    allowance('electronics','clock, watchdog, independent veto',8.,boards,'robot')
    allowance('electronics','ports and bus transceivers',6.,boards,'robot')
    grouped('fabrication','board_fab',boards)
    grouped('fabrication','board_nre',1)
    allowance('fabrication','placement and test allowance',24.,boards,'robot')
    if b.local_supply:
        allowance('power','pair converter',27.95,ceil(robot/2),'robot')
    else:
        grouped('power','regulator',boards)
    allowance('power','local bus protection, fuses and energy containment',15.,boards,'robot')
    if b.infrastructure:
        # Provision a second 150 W supply after 24 axes. Peak travel
        # still requires coordinated grants.
        grouped('power','psu',ceil(robot/24))
        for k in ('cutoff','host'):grouped('power',k,1)
        allowance('power','central braking and disconnect margin',45.,1,'robot')
    allowance('power','feed connectors and cabling',1.2,sites,'robot')

    add('fixtures','mass_pair',1,scope='station')
    allowance('fixtures','registration cradle, lever, test coupon and flags',35.,1,'station')
    allowance('fixtures','optical pickup and lighting',
            30. if b.station in ('physics','learn','depth') else 12.,1,'station')
    allowance('correction','expected replacement cash',w['consumed'])
    hrs=lambda t:t*b.pay/60.
    allowance('labor','assembly',hrs(w['mechanism_min']),kind='time')
    allowance('labor','calibration and guided correction',
              hrs(w['handling_min']+w['automatic_min']*b.attended),kind='time')
    allowance('labor','shared checks and setup',hrs(20.),boards,'robot','time')
    allowance('labor','installation',hrs(b.arm_minutes),1,'robot','time')
    allowance('labor','station setup',hrs(4.*60.*b.setup),1,'station','time')
    if b.purchased:allowance('freight','three inbound parcels',30.,1,'robot')
    parts={}
    for r in table:parts[r['group']]=parts.get(r['group'],0.)+r['usd']
    installed=sum(parts.values())
    # Exposure per operating year when a given fraction requires replacement.
    # Keep this separate from the initial installation.
    service_parts=sum(parts[k] for k in ['motion','mechanism','printed','sensors'])*qty/started
    maintenance=.10*(service_parts+hrs(12.+w['handling_min']))+.20*(2.+hrs(6.))+hrs(2.)
    return dict(budget=asdict(b),outcomes=w,parts=parts,installed=round(installed,5),
      labor_free=round(installed-parts['labor'],5),initial_cash=round((installed-parts['labor'])*qty,4),
      allowances=round(sum(item['usd'] for item in table if item['kind']=='allowance'),4),
      annual=round(maintenance,5),minutes=w['mechanism_min']+w['handling_min']+w['automatic_min'],
      assembly_allowed_at150=round(w['mechanism_min']+(150-installed)*60*qty/(started*b.pay),3)
         if b.pay else None,items=table)

def scenarios():
    full=Budget()
    trial=dict(base=full)
    for k,params in (
            ('separate',dict(shear='local')),('two_cores',dict(compute=2)),
            ('one_imu_each',dict(distributed_imu=True)),('actuator_supply',dict(local_supply=True)),
            ('pivot',dict(route='seat')),('remote',dict(route='remote')),('rack',dict(route='rack')),
            ('learning',dict(station='learn')),('parts_short',dict(duty='substitute')),
            ('flawed_lot',dict(duty='shift')),('cheap_motor',dict(nominal_motor=False)),
            ('optimistic',dict(technique='quick')),('loose_wiring',dict(wire='loose')),
            ('prototype',dict(technique='single',lot=1,active=1,life=1,wire='loose',purchased=True)),
            ('assembly_risk',dict(technique='novice',wire='loose',attended=1.)),
            ('high_yield',dict(yield_other=1.)),('stock99',dict(coverage=.99)),
            ('pay30',dict(pay=30.)),('pay75',dict(pay=75.)),
            ('supply_shift',dict(components=1.20)),('assembly_quote',dict(fabrication=2.)),
            ('support',dict(cost_support=25.)),('fixture_only8',dict(life=8)),
            ('larger',dict(lot=80,active=48,life=800)),
            ('large',dict(lot=480,active=48,life=2400)),
            ('mature',dict(technique='quick',lot=480,active=48,life=2400,
                           mechanical=.70,fabrication=.70,yield_other=.99)),
            ('mature_alt',dict(technique='quick',lot=480,active=48,life=2400,
                           mechanical=.70,fabrication=.70,yield_other=.99,nominal_motor=False))):
        trial[k]=replace(full,**params)
    for n in (1,2,4,8,12,16,24,32,48):
        trial['diy'+str(n)]=Budget(lot=n,active=n,life=n,pay=0.,purchased=True,
                                    technique='novice',wire='loose')
        trial['robot'+str(n)]=replace(full,active=n)
    trial['single_try']=replace(trial['diy1'],spare=False)
    return trial


def calculate():
    offers={k:quote(b) for k,b in scenarios().items()}
    c=offers['base']
    # Sum many small records compactly. Keep a line-by-line baseline.
    def save(t):
        return {k:v for k,v in t.items() if k!='items'}
    return dict(jobs=STEPS,minutes=MINUTES,lines=c['items'],
                excluded={'heavy':'0/48000 with common bad jig scale. No finite quote.'},
                comparisons={k:save(t) for k,t in offers.items()},
                tiers={str(i):{k:round(offers[k]['installed']-i,3)
                       for k in ('base','larger','mature','mature_alt')}
                    for i in (25,50,75,100,150,250,500)})


if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--record',action='store_true')
    args=p.parse_args()
    results=calculate()
    T.check_or_save(T.EVIDENCE/'installed.json',T.pack(results),args.record)
    for k,z in results['comparisons'].items():
        print(f"{k:16s} {z['outcomes']['starts']:3d} {z['installed']:7.2f} "+
              f"{z['labor_free']:7.2f} {z['minutes']:6.2f} {z['annual']:6.2f}")
