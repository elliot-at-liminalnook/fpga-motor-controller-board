"""Price bidirectional supply isolation, repeat the cable search and charge brake release."""
import argparse
import math
from dataclasses import dataclass,replace
from itertools import product

from . import installed_power as ip, population as pop, pricing as pr, stage
from .held import HERE, EVIDENCE, digest, need, canonical, data_hash
from .baseline import rounded, tab, save

ADDITIONS=pr.prices(HERE/'reference/assembly-prices.csv')
need(not set(ADDITIONS)&set(pr.BOOK),'Duplicated price keys')
BOOK=pr.BOOK|ADDITIONS
# Explicit per-branch trial assumptions. Fee, wire thickness and cassette
# numbers all depend on the branch. No validated interrupt rating follows.
SHUNT={'P':3.,'arm':1.,'H':.5}
FUSE={'P':3.,'arm':2.,'H':1.}


@dataclass(frozen=True)
class Isolation(ip.Overhead):
    power:int=4
    middle:int=2
    light:int=1
    large:bool=False
    high_R:bool=False

    def __post_init__(self):
        super().__post_init__()
        need(all(type(n) is int and 1<=n<=16 for n in (self.power,self.middle,self.light)),
             'Parallel devices')

    @property
    def switch(self):return stage.CHOICES['large' if self.large else 'small']

    def width(self,k):
        return {'P':self.light,'arm':self.middle,'H':self.power}[k]

    def contacts(self,k):
        return 2*self.width(k)

    def branch_ohms(self,k):
        return .001*(SHUNT[k]+FUSE[k])+2.*self.switch.hot(self.high_R)/self.width(k)


REFERENCE=Isolation()


def material(system,cutoff,robots=1):
    n=sum(cutoff.contacts(k) for k in pop.JOBS)*(system.axes//3)*robots
    qty,price=pr.tier(cutoff.switch.part,n,BOOK)
    return n//robots,qty,n*price/robots


def wired(s,a):
    wire=ip.sized(s,a)
    low,_,full=wire.setting.supply
    data=dict(name=s.name,axes=s.axes,cells=s.cells,gear=s.gear,support=s.brakes,
        family=a.switch.part,parallel_H=a.power,parallel_arm=a.middle,parallel_P=a.light,
        high_R=int(a.high_R),bank=s.bank)
    for k in pop.JOBS:
        data[k+'_path_mohm']=a.branch_ohms(k)*1.e3
    n,tier,usd=material(s,a)
    data.update(FET_count=n,tier=tier,transistors_USD=usd,wire_USD=wire.usd,
                combined_USD=usd+wire.usd,wire_g=wire.grams,
                main_mm2=wire.dc[0].area,bound_pct=100.*max(wire.drop)/low)
    for kind in ('run','peak','brake'):
        x,flow,units,_=ip.solve(s,*wire.paths(),kind,low,a)
        if kind!='brake':
            need(x['max_drop_pct']<=data['bound_pct']+1.e-7,'Target')
        r=flow.amps[-s.axes:]
        dc=sum(a.branch_ohms(u.k)*j*j for j,u in zip(r,units))
        switch=sum(2.*a.switch.hot(a.high_R)/a.width(u.k)*j*j for j,u in zip(r,units))
        device=max(a.switch.hot(a.high_R)*(j/a.width(u.k))**2 for j,u in zip(r,units))
        need(abs(dc+flow.amps[0]**2*a.pack_mohm*.001-x['protection_W'])<1.e-7,'Protection losses')
        data.update({kind+'_'+k:v for k,v in dict(
            source_A=x['source_A'],source_W=x['source_W'],dc_drop_pct=x['max_drop_pct'],
            branch_W=dc,switch_W=switch,worst_device_W=device,highest_branch_A=max(map(abs,r)),
            headroom_V=x['headroom_V']).items()})
    return rounded(data)


def release(s,a,count):
    """Stationary load already transferred. All brake coils remain open
    or are drawing the pull-in allowance, with no dynamic converter credit.
    """
    w=ip.sized(s,a)
    low=w.setting.supply[0]
    n=len(w.dc)-s.axes
    hold=ip.loads(s,w.phases,'hold',a,w.setting)
    supported=[j for j,d in enumerate(hold) if s.brake(d.k)]
    need(0<=count<=len(supported),'No such release group')
    # Most additional watts first. This is a simultaneous load bound,
    # not an exhaustive search for the largest voltage drop on every cable.
    def transient(i):
        t=s.brake(hold[i].k)
        return t['pull_W']-t['open_W']
    indices=set(sorted(supported,key=transient,reverse=True)[:count])
    during=[replace(d,support=s.brake(d.k)['pull_W']/a.coil_efficiency)
            if k in indices else d for k,d in enumerate(hold)]
    def load(v):
        return [ip.shared_power(s,a)]+[0.]*(n-1)+[m.point(u)[0] for m,u in zip(during,v[n:],strict=True)]
    paths=[2*e.R(w.setting)+r for e,r in zip(w.dc,ip.series(w.setting,n,a))]
    actual=w.tree.solve(low,paths,load)
    coil=sum(d.support for d in during)
    return rounded(dict(name=s.name,axes=s.axes,cells=s.cells,gear=s.gear,support=s.brakes,
         count=count,highest_H=sum(hold[j].k=='H' for j in indices),
         supply_V=low,stationary_min_V=min(actual.voltage[-s.axes:]),
         active_coils_W=coil,peak_additional_W=coil-sum(x.support for x in hold),
         total_W=actual.source_w,supply_A=actual.amps[0],min_for_24V=(
             min(actual.voltage[n+j] for j in indices)-24. if indices else '')))


def combinations():
    for power,middle,large,maximum in product((1,2,3,4,6,8),(1,2),(False,True),(False,True)):
        # Smallest drive always has one switch per side.
        yield Isolation(power=power,middle=middle,large=large,high_R=maximum)


def verify(record=False):
    alternatives,failed=[],[]
    for name,gear,cells in product(('buy','region'),(8,12),(8,10)):
        s=pop.System(name,cells=cells,gear=gear)
        for a in combinations():
            try:
                alternatives.append(wired(s,a))
            except ip.h.WireLimit as issue:
                failed.append(dict(name=name,gear=gear,cells=cells,part=a.switch.part,p=a.power,
                                   b=a.middle,high=int(a.high_R),reason=str(issue)))
    chosen=[wired(s,REFERENCE) for s in ip.system_grid()]
    starts=[]
    for axes,cells,gear,brakes in product((24,48),(8,10),(8,12),pop.SUPPORT):
        s=pop.System('region',axes,cells,gear,brakes)
        for group in sorted({0,1,2,4,8,axes//3,axes*2//3}):
            starts.append(release(s,REFERENCE,group))
    need(len(alternatives)+len(failed)==384 and len(chosen)==96 and len(starts)==104,'Coverage')
    doc=dict(inputs={f:digest(HERE/f) for f in ('population.py','distribution.py','installed_power.py',
            'evidence/installed-power.json','pricing.py','reference/assembly-prices.csv',
            'reference/stage-switches.csv','reference/brakes.csv','stage.py')},
            shunt_mohm=SHUNT,fuse_mohm=FUSE,tables={})
    for name,data in [('switches',alternatives),('reference',chosen),('pull',starts),('excluded',failed)]:
        body=tab(data) if data else 'name,gear,cells,part,p,b,high,reason\n'
        doc['tables'][name]=data_hash(body.encode())
        save(EVIDENCE/f'distribution-{name}.csv',body,record)
    save(EVIDENCE/'distribution.json',canonical(doc),record)
    print(len(chosen),'installed cases,',len(alternatives),'switch cases,',
          len(failed),'unsupported cable choices,',len(starts),'release loads')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    verify(parser.parse_args().record)
