"""Enumerate robot services lost after an interruption and compare split sources.

Loss of command, loss of torque and loss of physical support are different.
This study grants zero independent mechanical support credit.
"""
import argparse
from dataclasses import dataclass,replace
from itertools import combinations,product
import math

from . import population as pop, harness, economics as eco, rail_choice as rc
from .held import HERE,EVIDENCE,digest,data_hash,canonical,need
from .baseline import rounded,tab,save


@dataclass(frozen=True)
class Failure:
    source:str
    ordinal:int
    scope:str
    effect:str
    mask:int

    def __post_init__(self):
        need(self.effect in ('torque','commands') and self.scope in ('axis','regional','supply','system')
             and self.mask>0 and self.ordinal>=0,'Invalid interruption')


def slots(ids):
    bits=0
    for k in ids:
        need(type(k) is int and k>=0 and not bits>>k&1,'Repeated or invalid joint')
        bits|=1<<k
    return bits


def pairs(n,arrangement):
    """Only H and arm axes are paired. Each pair represents two needed loads."""
    roles=harness.Setting(axes=n).jobs
    need(n in (24,48) and arrangement in ('neighbors','opposite'),'Installation')
    result=[]
    for k in ('a','H'):
        ids=[i for i,m in enumerate(roles) if m==k]
        if arrangement=='neighbors':rows=zip(ids[::2],ids[1::2])
        else:rows=zip(ids[:len(ids)//2],ids[len(ids)//2:])
        result.extend(slots((x,y)) for x,y in rows)
    need(sum(result)==slots(i for i,t in enumerate(roles) if t!='P') and
         len(result)==n//3 and all(v.bit_count()==2 for v in result),'Support assignment')
    return result


def failures(name,n,sections):
    """One lost service at a time, assuming faults are locally contained."""
    plan=pop.PLANS[name]
    need(n in (24,48) and sections in (1,2),'Feed partitions')
    reach=n//sections
    yield Failure('common stop',0,'system','torque',slots(range(n)))
    yield Failure('planner',0,'system','commands',slots(range(n)))
    for i in range(n):
        yield Failure('motor branch',i,'axis','torque',1<<i)
    for j in range(0,n,reach):
        coverage=slots(range(j,j+reach))
        yield Failure('supply path',j//reach,'supply','torque',coverage)
        yield Failure('power supervisor',j//reach,'supply','torque',coverage)
        yield Failure('host link',j//reach,'supply','commands',coverage)
        if plan.network!='line':yield Failure('switch',j//reach,'supply','commands',coverage)
    for i in range(0,n,4):
        authority=slots(range(i,i+4))
        if plan.shared:yield Failure('four-axis supply',i//4,'regional','torque',authority)
        yield Failure('permission port',i//4,'regional','torque',authority)
    for i in range(0,n,plan.group):
        cluster=slots(range(i,i+plan.group))
        yield Failure('gateway',i//plan.group,'regional','commands',cluster)
        if plan.network=='line':
            last=(i//reach+1)*reach
            yield Failure('line break',i//plan.group,'regional','commands',slots(range(i,last)))
        else:
            yield Failure('data cable',i//plan.group,'regional','commands',cluster)
        if plan.network=='pair':
            yield Failure('pair logic',i//2,'regional','torque',cluster)
        elif plan.network=='can':
            for a in range(i,i+4,2):yield Failure('CAN segment',a//2,'regional','commands',slots((a,a+1)))
        else:
            yield Failure('local serial',i//4,'regional','commands',cluster)


def count(mask,partners):
    return sum(mask&p==p for p in partners)


def exposure(name,n,sections,arrangement):
    required=pairs(n,arrangement)
    supported=sum(required)
    grid=list(failures(name,n,sections))
    need(len({(x.source,x.ordinal) for x in grid})==len(grid) and
         all(not x.mask>>n for x in grid),'Component mapping')
    key=dict(name=name,axes=n,sections=sections,assignment=arrangement)
    detail=[]
    for src in sorted({f.source for f in grid}):
        members=[f for f in grid if f.source==src]
        example=max(members,key=lambda f:(count(f.mask,required),f.mask.bit_count(),(f.mask&supported).bit_count()))
        detail.append(dict(**key,source=src,scope=example.scope,effect=example.effect,
           parts=len(members),max_axes=max(t.mask.bit_count() for t in members),
           max_loaded=max((t.mask&supported).bit_count() for t in members),
           max_pairs=count(example.mask,required),examples_with_both=sum(
               count(t.mask,required)>0 for t in members),example_id=example.ordinal,
           example_mask=hex(example.mask)))
    results=[]
    for service in ('torque','commands'):
        # For a coordinated command an unpowered joint is unavailable too.
        relevant=[x for x in grid if x.scope!='system' and (service=='commands' or x.effect=='torque')]
        local=[x for x in relevant if x.scope!='supply']
        # A distinct set of lost joints is one outcome irrespective of how
        # many individual parts can cause that same interruption.
        masks=set(x.mask for x in relevant)
        two={a|b for a,b in combinations(masks,2)}
        results.append(dict(**key,needed=service,components=len(relevant),unique_masks=len(masks),
             regional_max_axes=max(f.mask.bit_count() for f in local),
             regional_max_pairs=max(count(f.mask,required) for f in local),
             supply_or_local_max_axes=max(m.bit_count() for m in masks),
             supply_or_local_max_pairs=max(count(m,required) for m in masks),
             single_masks_both=sum(count(m,required)>0 for m in masks),
             double_masks=len(two),double_masks_both=sum(count(m,required)>0 for m in two),
             worst_double=max(count(m,required) for m in two)))
    return detail,results

@dataclass(frozen=True)
class Section:
    system:rc.Loadout
    parts:int

    def __post_init__(self):
        need(self.parts in (1,2) and self.axes in (12,24,48),'Independent installation')

    @property
    def axes(self):return self.system.axes//self.parts
    @property
    def wire(self):return replace(self.system.wire,axes=self.axes)
    @property
    def plan(self):return self.system.plan
    @property
    def gear(self):return self.system.gear
    @property
    def bank(self):return self.system.bank
    @property
    def brakes(self):return self.system.brakes
    @property
    def name(self):return self.system.name
    @property
    def cells(self):return self.system.cells
    def brake(self,k):return self.system.brake(k)
    def rate(self,k):return self.system.rate(k)
    def cooler(self,k):return self.system.cooler(k)
    def reduction(self,k):return self.system.reduction(k)
    def store(self,k):return self.system.store(k)


def permission(s,w,count,effort):
    need(count in (0,1,2) and 30.<=effort<=60.,'Assistance trial')
    low,_,high=w.setting.supply
    reduced=low*(1.-w.setting.drop_target)
    a=rc.dist.REFERENCE
    run=rc.ip.loads(s,w.phases,'run',a,w.setting)
    surge=rc.ip.loads(s,w.phases,'help',a,w.setting,effort)
    need(all(d.k=='H' for d in run[:2]),'Local pair placement')
    chosen=surge[:count]+run[count:]
    def eighth(i):return int(math.ceil(8.*i))
    return (eighth(rc.ip.shared_power(s,a)/reduced)+sum(
             eighth(rc.ip.ceiling(j,reduced,high)) for j in chosen))/8.


def power(s):
    original=rc.ip.sized(s,rc.dist.REFERENCE)
    low=s.profile.low
    n=s.axes
    region=n//4
    supply=n/24*150.
    for parts in (1,2):
        unit=Section(s,parts)
        w=rc.ip.sized(unit,rc.dist.REFERENCE)
        baseline=permission(unit,w,0,30.)
        capacity=math.floor(supply/parts*.95*8)/8.
        net=rc.ip.solve(unit,*w.paths(),'run',low,rc.dist.REFERENCE)[0]
        need(baseline>=net['source_A'],'Undercounted current')
        for ask in ((2,) if parts==1 else (1,2)):
            allowed=[(i,permission(unit,w,ask,float(i))) for i in range(30,61)]
            possible=[i for i,c in allowed if c<=capacity]
            need(all(x[1]<=y[1] for x,y in zip(allowed,allowed[1:])),'Permission ordering')
            if parts==1:
                need(allowed[-1][1]==rc.booked(s,original,60.,low) and
                     w.grams==original.grams,'Full supply mismatch')
            # Duplicate independent controls only. Compare with per-24 sink
            # and supply-control allowances. No price for changed cell groups.
            add={'main ends':parts-1,'supply supervision':parts-1,
                 'switch fixed':parts-1,'switch port':parts-1,
                 'main control':max(parts,n//24)-n//24,'sink':max(parts,n//24)-n//24}
            def cost(k):
                return sum(float(eco.INSTALL[item][k])*number for item,number in add.items())
            if ask==1:
                scene='one per section'
            elif parts==2:scene='both in one section'
            else:scene='pooled'
            yield rounded(dict(name=s.name,axes=n,window=s.profile.label,gear=s.gear,
                 sections=parts,groups_per_section=region//parts,urgent=scene,
                 available_per_section_A=capacity,steady_per_section_A=baseline,
                 urgent_per_section_A=allowed[-1][1],
                 untouched_spare_A=capacity-baseline if parts==2 and ask==2 else '',
                 available_phase_A=max(possible)*8./s.gear if possible else '',
                 steady_total_W=parts*net['source_W'],power_wire_g=w.grams*parts,
                 added_cable_g=w.grams*parts-original.grams,added_hardware_g=cost('grams'),
                 added_hardware_USD=cost('USD'),added_cable_USD=w.usd*parts-original.usd,
                 total_delta_g=w.grams*parts-original.grams+cost('grams'),
                 total_delta_USD=w.usd*parts-original.usd+cost('USD')))


def verify(record=False):
    detail=[]
    overall=[]
    for args in product(pop.PLANS,(24,48),(1,2),('neighbors','opposite')):
        d,r=exposure(*args)
        detail.extend(d)
        overall.extend(r)
    need(len(overall)==192 and all(x['single_masks_both']==0 for x in overall
        if x['sections']==2 and x['assignment']=='opposite'),'Paired exposure')
    trials=[]
    for name,n,v,g in product(('buy','region'),(24,48),('8','9','10'),(8,12)):
        s=rc.Loadout(name,n,rc.LIMITS[v],g)
        trials.extend(power(s))
    need(len(trials)==72,'Independent supply comparisons')
    doc=dict(sources={k:digest(HERE/k) for k in ('containment.py','rail_choice.py',
             'harness.py','population.py','installed_power.py','distribution.py','economics.py',
             'evidence/rail-choice.json','reference/install-budgets.csv')},tables={})
    for name,rows in [('losses',detail),('groups',overall),('power',trials)]:
        body=tab(rows)
        doc['tables'][name]=data_hash(body.encode())
        save(EVIDENCE/f'containment-{name}.csv',body,record)
    save(EVIDENCE/'containment.json',canonical(doc),record)
    print(len(detail),'component classes,',len(overall),'coverage cases and',len(trials),'power comparisons')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
