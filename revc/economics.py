"""Compare recurring robot costs by function and find the value of an external interface.

All figures are scenarios. A price does not prove that any design supplies the function.
"""
import argparse
import csv
import math
from dataclasses import asdict,replace
from functools import lru_cache
from itertools import product

from . import workshop as w, gate_result, population as pop, harness
from .held import HERE, EVIDENCE, digest, need, canonical, data_hash
from .baseline import rounded, tab, save

SETTING=w.STANDARD
INSTALL={r['item']:r for r in csv.DictReader((w.REF/'install-budgets.csv').read_text().splitlines())}
VOLUMES=(1,10,100)


@lru_cache(maxsize=1)
def conductors():
    data=gate_result.read('distribution-reference')
    ref={(r['name'],r['axes'],r['cells'],r['gear']):r for r in data}
    need(len(data)==len(ref)==96 and all(r['support']=='motor' and r['bank']=='ZS' and
         r['family']==w.supply.REFERENCE.switch.part for r in data),'Distribution selection')
    return ref


@lru_cache(maxsize=None)
def cabling(s):
    if s.brakes=='motor' and s.bank=='ZS' and s.length==1.35 and s.condition=='change':
        row=conductors()[s.name,s.axes,s.cells,s.gear]
        return row['wire_USD'],row['wire_g']
    wire=w.supply.ip.sized(s,w.supply.REFERENCE)
    return wire.usd,wire.grams


@lru_cache(maxsize=None)
def services(s):
    n=s.axes
    cards=n//3
    supports=2*cards
    branches=n//4
    hubs=n//s.plan.group
    name=s.plan.network
    _,dc,phases=harness.groups(s.plan.layout,s.wire)
    motor=phases[0].length
    lower=dc[-1].length
    upper=dc[1].length if s.plan.shared else 0.
    # Allow 15 cm from the motor card to a regional hub. Local controllers
    # add the last part of the DC branch. One daisy chain spans regions.
    local=lower if s.plan.layout.startswith('local') else .15
    trunk=.85 if s.plan.layout!='central' else .15
    patched=trunk+(hubs-1)*.45 if name=='line' else hubs*trunk
    billed=[]
    def add(area,key,units):
        need(units>=0.,'Negative allowance')
        a=INSTALL[key]
        billed.append(dict(area=area,item=key,qty=units,USD=units*float(a['USD']),
                           grams=units*float(a['grams'])))
    for key,qty in [('DC pair',2*n),('motor pair',2*n),('main ends',1),
                    ('regional ends',branches if s.plan.shared else 0),('signal ends',n),
                    ('sensor loom',motor*n),('coil lead',motor*supports),
                    ('safety pair',lower*n+upper*branches),('motion pair',local*n),
                    ('industrial patch',patched),('data ends',hubs)]:
        add('harness',key,qty)
    add('links','logic carrier',hubs)
    if name=='line':add('links','line port',1)
    else:
        add('links','switch fixed',1)
        add('links','switch port',hubs+1)
    add('infrastructure','authority port',branches)
    add('infrastructure','supply supervision',1)
    add('infrastructure','main control',n//24)
    add('infrastructure','sink',n//24)
    add('infrastructure','release converter',supports)
    add('mount','attachment',n+hubs+sum(a in w.DRIVE_MARKET for a in s.plan.engines)*cards)
    for k,e in zip(pop.JOBS,s.plan.engines):
        if e not in w.DRIVE_MARKET:add('mount','plate '+k,cards)
        add('instrument','load '+k,cards)
        add('other','base '+k,cards)
        if k!='P':
            item=s.brakes+' brake '+k
            need(s.brake(k)['mass_g']==float(INSTALL[item]['grams']),'Support size')
            add('support',item,cards)
    add('instrument','position',n)
    add('other','battery',n//24)
    add('other','host',1)
    dollars,grams=cabling(s)
    billed.append(dict(area='harness',item='power conductors',qty=1,USD=dollars,grams=grams))
    need(len({r['item'] for r in billed})==len(billed),'Repeated service')
    return billed


def install(s,robots=1,p=SETTING):
    boards,parts,products=w.manufacture(s,robots,p)
    base=services(s)
    n=s.axes
    bought=[k+'-'+e for k,e in zip(pop.JOBS,s.plan.engines) if e in w.DRIVE_MARKET]
    prefix=dict(name=s.name,robots=robots,axes=n,cells=s.cells,gear=s.gear,support=s.brakes,bank=s.bank)
    out=prefix.copy()
    def include(group,usd,g):
        out[group+'_USD']=usd
        out[group+'_g']=g
    for group in ('harness','links','infrastructure','mount','instrument','support','other'):
        rows=[r for r in base if r['area']==group]
        include(group,sum(x['USD'] for x in rows),sum(x['grams'] for x in rows))
    for group in ('gateway','adapter','custom'):
        rows=[r for r in boards if group==('gateway' if r['board'].startswith('gateway-')
              else 'adapter' if r['board'] in bought else 'custom')]
        include(group,sum(x['lot_total_USD'] for x in rows)/robots,
                sum(x['installed_g']*x['installed'] for x in rows))
    include('finished',sum(x['lot_USD'] for x in products)/robots,
            sum(x['each_g']*x['per_robot'] for x in products))
    # Installation minutes are distinct from each board's assumed functional test.
    minutes=45.+n*(12.+8.)+4.*(n//3)*2+6.*n/s.plan.group
    minutes+=len(bought)*n/3*4.
    out['labor_minutes']=minutes*p.service_scale
    include('labor',out['labor_minutes']*p.labor_hour/60.,0.)
    for key in ('material','unlisted','laminate','test','assembly'):
        out['lot_'+key+'_per_robot_USD']=sum(x['lot_'+key+'_USD'] for x in boards)/robots
    for unit in ('USD','g'):
        def total(keys):
            return sum(out[k+'_'+unit] for k in keys.split())
        out['drives_'+unit]=total('gateway adapter custom finished')
        out['installed_'+unit]=total('drives links harness infrastructure mount labor')
        out['supported_'+unit]=total('installed instrument support')
        out['illustration_'+unit]=total('supported other')
    out['per_motor_USD']=out['installed_USD']/n
    out['variants']=len(products)+len(boards)
    out['spares']=out['variants']*p.spare_kits
    need(abs(sum(out['lot_'+k+'_per_robot_USD'] for k in ('material','unlisted','laminate','test','assembly'))
             +out['finished_USD']-out['drives_USD'])<1e-6,'Manufacturing subtotal')
    need(abs(sum(x['USD'] for x in base)+out['drives_USD']+out['labor_USD']-out['illustration_USD'])<1.e-6,
         'Installation subtotal')
    return out

def scenarios():
    yield 'reference',{},{}
    for k,options in [('good',(.8,1.)),('completion',(.95,)),('area_scale',(.75,1.5)),('side_count',(2,)),
                      ('board_per_cm2',(.04,.25,.775)),('part_scale',(.75,1.25)),
                      ('purchase_scale',(.75,1.25)),('arm_price_scale',(.5,2.)),
                      ('omitted_scale',(.5,2.)),('labor_hour',(0.,90.)),('service_scale',(.5,2.)),
                      ('spare_kits',(1,)),('vendor_safety',(True,)),('buy_storage',(False,))]:
        for option in options:yield f'{k}={option}',{k:option},{}
    yield 'credited protection and storage',dict(vendor_safety=True,buy_storage=False),{}
    yield 'area on two sides',dict(side_count=2,area_scale=.75),{}
    yield 'large cans',{},{'bank':'FS'}
    yield 'direct support',{},{'brakes':'direct'}
    yield 'one storage failure',{},{'condition':'missing'}


def comparison(s,r,p=SETTING,scenario='reference'):
    local=install(s,r,p)
    remote=install(replace(s,name='buy'),r,p)
    delta=remote['installed_USD']-local['installed_USD']
    unburdened=remote['installed_USD']-remote['adapter_USD']
    need(abs(remote['supported_USD']-local['supported_USD']-delta)<1.e-6,'Mismatched jobs')
    return dict(scenario=scenario,custom=s.name,axes=s.axes,gear=s.gear,cells=s.cells,robots=r,
        custom_installed_USD=local['installed_USD'],commercial_installed_USD=remote['installed_USD'],
        custom_supported_USD=local['supported_USD'],commercial_supported_USD=remote['supported_USD'],
        commercial_less_adapter_USD=unburdened,estimated_adapter_each_USD=remote['adapter_USD']/s.axes,
        equal_adapter_each_USD=(local['installed_USD']-unburdened)/s.axes,
        saving_USD=delta,batch_saving_USD=delta*r,
        commercial_extra_g=remote['installed_g']-local['installed_g'],
        commercial_all_g=remote['supported_g'],custom_all_g=local['supported_g'])


def capital(limit=300):
    profiles=[('reference',SETTING,None),('credited',replace(SETTING,vendor_safety=True,
                     buy_storage=False),None),('purchase discount',replace(SETTING,purchase_scale=.75),None),
              ('50 USD adapter',SETTING,50.),('85 USD adapter',SETTING,85.)]
    for axes in (24,48):
        s=pop.System('region',axes)
        for label,p,adapter in profiles:
            data=[]
            for count in range(1,limit+1):
                d=comparison(s,count,p)
                per=d['saving_USD'] if adapter is None else (adapter-d['equal_adapter_each_USD'])*axes
                data.append(per*count)
            # Lot setup and price breaks can cause temporary crossings.
            for project in (50000,100000,300000):
                first=next((i+1 for i,x in enumerate(data) if x>=project),'')
                later=max((i+2 for i,x in enumerate(data) if x<project),default=1)
                yield dict(axes=axes,case=label,max_robots=limit,extra_engineering_USD=project,
                      first_order=first,all_larger_orders=later if later<=limit else '',
                      profit_at_1_USD=data[0]-project,profit_at_10_USD=data[9]-project,
                      profit_at_100_USD=data[99]-project,profit_at_max_USD=data[-1]-project)


def sided(s,count):
    # No extra feeders, assembly failure, packing charge step or handling cost
    # is assumed here. Calculate the minimum area change to cover fixed fees.
    one=install(s,count)
    both=install(s,count,replace(SETTING,side_count=2))
    boards,_,_=w.manufacture(s,count)
    delta=both['drives_USD']-one['drives_USD']
    area=sum(x['area_cm2']*x['starts'] for x in boards)/count
    cost_slope=area*(SETTING.board_per_cm2+.00003)
    need(all(x['area_cm2']<650. for x in boards) and
         abs(sum(x['order_count'] for x in boards)*33.77/count-delta)<1.e-7,'Setup only')
    return dict(name=s.name,axes=s.axes,robots=count,one_side_USD=one['drives_USD'],
         two_sides_USD=both['drives_USD'],added_USD=delta,
         area_cm2=area,break_even_shrink_pct=100.*delta/cost_slope,
         delta_at_quarter_shrink_USD=delta-.25*cost_slope)


def yield_study(s,r):
    base=install(s,r)
    other=replace(SETTING,completion=.95)
    buffered=install(s,r,other)
    data=dict(name=s.name,axes=s.axes,robots=r,installation_extra_USD=buffered['installed_USD']-base['installed_USD'])
    for tag,p in [('nominal',SETTING),('buffered',other)]:
        stack,_,_=w.manufacture(s,r,p)
        passes=[w.complete(x['installed']*r,x['starts'],p.good) for x in stack]
        data[tag+'_complete_pct']=100.*math.prod(passes)
        data[tag+'_bound_pct']=100.*max(0.,1.-math.fsum(1.-v for v in passes))
        data[tag+'_boards']=sum(x['starts'] for x in stack)
    need(data['buffered_bound_pct']>=95.-1.e-7,'Manufacturing allowance')
    return data


def verify(record=False):
    groups={k:[] for k in ('robots','boards','parts','finished','services','sensitivity',
                          'side','yield','development')}
    for s in w.supply.ip.system_grid():
        for robots in VOLUMES:
            row=install(s,robots)
            groups['robots'].append(row)
            if s.gear!=8 or s.cells!=8:continue
            boards,parts,products=w.manufacture(s,robots)
            key=dict(name=s.name,axes=s.axes,robots=robots)
            groups['side'].append(sided(s,robots))
            groups['yield'].append(yield_study(s,robots))
            for table,entries in [('boards',boards),('parts',parts),('finished',products)]:
                for entry in entries:groups[table].append(key|entry)
            if robots==1:
                for item in services(s):
                    groups['services'].append(dict(name=s.name,axes=s.axes)|item)
    for scenario,p,mods in scenarios():
        for name,count in product(('region','local','pair'),VOLUMES):
            groups['sensitivity'].append(comparison(pop.System(name,**mods),count,replace(SETTING,**p),scenario))
    groups['development']=list(capital())
    need(len(groups['robots'])==288 and len(groups['boards'])==288 and len(groups['side'])==72
            and len(groups['development'])==30,'Economics grid')
    doc=dict(inputs={f:digest(HERE/f) for f in ('economics.py','workshop.py','pricing.py',
         'population.py','commercial.py','harness.py','installed_power.py','evidence/reservoir.csv',
         'distribution.py','evidence/distribution-reference.csv','reference/assembly-counts.csv',
         'reference/cost-blocks.csv','reference/install-budgets.csv','reference/brakes.csv',
         'reference/assembly-prices.csv','reference/catalog.csv','reference/interface-prices.csv')},
         assumptions=asdict(SETTING),tables={})
    for name,rows in groups.items():
        body=tab([rounded(x) for x in rows])
        doc['tables'][name]=data_hash(body.encode())
        save(EVIDENCE/f'economics-{name}.csv',body,record)
    save(EVIDENCE/'economics.json',canonical(doc),record)
    print('Economics', {k:len(v) for k,v in groups.items()})


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
