"""Compare build, buy, processor and logic placements with one cable and cost boundary."""
import argparse
import csv
from dataclasses import dataclass,replace
from functools import lru_cache
import math

from . import full_output as power
from .baseline import rounded,tab,save
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need

r,b,ip=power.r,power.b,power.ip
PATH={'regional_bus':'region','local_bus':'local','regional_star':'region-star',
      'local_star':'local','central':'central-mcu'}
ORDERS=(1,10,100)
ORDINARY=('region','region-star','local','central-mcu')
CANDIDATES=(*ORDINARY,'local-star','line','pair','central','buy','buy-near','buy-n1','heavy-only','buy-small')


@dataclass(frozen=True)
class Plan(r.Path):
    """Place the gateway, local and shared wiring to suit this particular network."""
    design:str='region'

    def __post_init__(self):
        super().__post_init__()
        need(self.axes==24 and self.cells==9 and self.design in CANDIDATES and self.run==.70
             and PATH[b.LAYOUT[self.design].layout]==self.name,'Unequal robot or route')

    @property
    def system(self):
        return b.Robot(self.design)

    @property
    def common(self):
        return self.system.plan.shared

    def lengths(self,k):
        t,d,p=super().lengths(k) if self.design!='local-star' else (
            0.,.15+self.patch+self.positions[r.JOBS.index(k)],.10)
        need(abs(t+d+p-(.4+self.run+self.positions[r.JOBS.index(k)]))<1.e-12,'Distance mismatch')
        return t,d,p

    def services(self):
        parts=super().services()
        n=self.axes//self.system.plan.group
        parts['industrial patch']=(self.patch+.45*(n-1) if self.system.plan.network=='line'
                                   else self.patch*n)
        return parts


def plan(name):
    return Plan(PATH[b.LAYOUT[name].layout],design=name)


def original(p):
    s=p.system
    old=replace(s,paired=False,extra_W=0.)
    fixed={v['item']:v['qty'] for v in b.e.services(old) if v['item'] in r.SERVICE}
    wire=b.wiring(s)
    fixed['coil lead']+=wire.phases[0].length*16.
    control=replace(p,positions=r.REFERENCE).services()
    need(set(fixed)==set(control) and all(abs(control[k]-fixed[k])<1.e-9 for k in control),
         'Service length mismatch '+p.design)
    return fixed


@lru_cache(maxsize=None)
def physical(p):
    s=p.system
    prior=b.wiring(s)
    w=power.fit(p,24)
    # Cross-check every separate length directly against the returned wiring.
    ends=p.services()
    lift=sum(edge.length for edge,key in zip(w.phases,w.setting.jobs,strict=True)
             if r.h.LABEL[key]!='P')
    need(abs(sum(e.length for e in w.phases)-ends['sensor loom'])<1.e-9 and
         abs(2.*lift-ends['coil lead'])<1.e-9 and
         abs(sum(e.length for e in w.dc[1:])-ends['safety pair'])<1.e-9,'Service path totals')
    before,after=map(r.allowance,(original(p),ends))
    diff=w.usd-prior.usd+after[0]-before[0]
    grams=w.grams-prior.grams+after[1]-before[1]
    booked=power.ratings(p,w,'run',20.,40.,2)
    low=s.profile.low
    remaining=low*(1.-w.setting.drop_target)
    need(abs(booked['grant_A']-b.rail.booked(s,w,60.,low))<1.e-8,'Supply grant')
    assisted=ip.solve(s,*w.paths(),'help',low,b.PROTECT)[0]
    steady=ip.solve(s,*w.paths(),'run',low,b.PROTECT)[0]
    demand=ip.loads(s,w.phases,'help',b.PROTECT,w.setting)
    volts=[]
    for module in demand:
        motor=module.motor
        if module.bought:
            motor=replace(motor,util=b.buyer_motion.usable(module.model,module.hz))
        volts.append(motor.vbus(module.i,module.speed))
    need(assisted['source_A']<=booked['grant_A']+1.e-8 and
         max(w.drop)<=low*w.setting.drop_target+1.e-8 and
         abs(steady['joint_output_W']-1791.36)<1.e-6,'Power boundary')
    return dict(rewire_USD=diff,rewire_g=grams,wire_g=w.grams,service_g=after[1],
         steady_W=steady['source_W'],output_W=steady['joint_output_W'],
         joint_efficiency_pct=100.*steady['joint_output_W']/steady['source_W'],
         low_V=low,assist_V=remaining-max(volts),extreme_drop_V=max(w.drop),
         assist_A=assisted['source_A'],reserved_A=booked['grant_A'],budget_A=booked['limit_A'],
         spare_A=booked['spare_A'],minimum_supply_V=b.rail.first_floor(s,w,142.5))


@lru_cache(maxsize=1200)
def price(name,quantity=1):
    p=plan(name)
    row=b.price(p.system,quantity)
    phys=physical(p)
    a=row['drive_USD']+phys['rewire_USD']
    m=row['drive_g']+phys['rewire_g']
    missing=row['priced_USD']-row['drive_USD']
    return dict(layout=name,units=quantity,engines='/'.join(p.system.plan.engines),
         network=p.system.plan.network,drive_USD=a,drive_kg=m*.001,
         priced_USD=a+missing,partial_kg=(row['subtotal_g']+phys['rewire_g'])*.001,
         adapter_USD=row['adapter_USD'],excluding_adapters_USD=a-row['adapter_USD'],**phys)


def development(name,buyer,n,groups=1,development=100000.):
    need(name in ('region','region-star','pair') and buyer in ('buy','buy-near','buy-n1')
         and groups in (1,2) and 1<=n<=100,'Price comparison')
    custom,market=[price(k,n*groups) for k in (name,buyer)]
    saved=groups*(market['drive_USD']-custom['drive_USD'])
    threshold=(custom['drive_USD']-market['excluding_adapters_USD'])/24.
    need(abs(saved-(market['adapter_USD']/24.-threshold)*groups*24)<1.e-7,'Adapter accounting')
    return rounded(dict(custom=name,alternative=buyer,robots=n,axes=24*groups,
           custom_USD=groups*custom['drive_USD'],buy_USD=groups*market['drive_USD'],
           market_adapter_USD=market['adapter_USD']/24.,recurring_tie_USD=threshold,
           saving_USD=saved,nonrecurring_USD=development,
           program_tie_USD=threshold+development/(24*groups*n),program_net_USD=n*saved-development))


def split(tasks):
    """Screen two separately fed 24-axis regions without pooling unused current."""
    need(len(tasks)==2 and all(type(v) is int and 0<=v<=2 for v in tasks),'Partition size')
    p=plan('region')
    w=power.fit(p,p.axes)
    sources=[]
    for count in tasks:
        q=power.ratings(p,w,'run',20.,60.,count)
        real=power.solve(p,w,'run',20.,60.,count)
        need(real['actual_A']<=q['grant_A']+1.e-7,'Uncovered split source')
        sources.append((q['grant_A'],real['actual_A']))
    left,right=sources
    return rounded(dict(demand_left=tasks[0],demand_right=tasks[1],left_A=left[0],right_A=right[0],
        total_A=left[0]+right[0],calculated_left_A=left[1],calculated_right_A=right[1],
        total_below_285=int(left[0]+right[0]<=285.),each_below_142_5=int(max(left[0],right[0])<=142.5)))


def check(rows,balances):
    need(len(rows)==len(CANDIDATES)*len(ORDERS) and
       [(r['units'],r['layout']) for r in rows]==[(n,k) for n in ORDERS for k in CANDIDATES],
       'Candidate table')
    with (EVIDENCE/'routed-arm-inventory.csv').open() as fi:
        expected=list(csv.DictReader(fi))
    need(len(expected)==4 and {v['layout'] for v in expected}==set(ORDINARY),'Reference layouts')
    for record in expected:
        current=next(i for i in rows if i['layout']==record['layout'] and i['units']==1)
        for now,prior in (('drive_USD','drive_USD'),('drive_kg','drive_kg'),('partial_kg','subtotal_kg'),
                          ('steady_W','move_W'),('reserved_A','reserve_A')):
            need(abs(current[now]-float(record[prior]))<.0002,'Routed reference '+now)
    need(len(balances)==9,'Split comparison')
    x,y=balances[2],balances[4]
    need(x['total_A']==y['total_A'] and x['total_below_285']==1 and x['each_below_142_5']==0 and
         y['each_below_142_5']==1,'Missing unbalanced split')


def verify(record=False):
    rows=[rounded(price(k,n)) for n in ORDERS for k in CANDIDATES]
    balances=[split((j,k)) for j in range(3) for k in range(3)]
    check(rows,balances)
    choices=[development(name,buyer,n,g) for name in ('region','region-star','pair')
             for buyer in ('buy','buy-near','buy-n1') for g in (1,2) for n in range(1,101)]
    note=dict(files={},inputs={k:digest(HERE/k) for k in ('installed_choice.py','full_output.py',
        'robot_bill.py','route_budget.py','economics.py','installed_power.py','evidence/robot-bill.json',
        'evidence/routed-arm-inventory.csv','evidence/full-output.json')})
    for key,table in (('designs',rows),('balances',balances),('programs',choices)):
        plain=tab(table)
        note['files'][key]=dict(rows=len(table),sha256=data_hash(plain.encode()))
        save(EVIDENCE/('installed-choice-'+key+'.csv'),plain,record)
    save(EVIDENCE/'installed-choice.json',canonical(note),record)
    print(len(rows),'installed comparisons,',len(balances),'power allocations,',len(choices),'programs')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(**vars(p.parse_args()))
