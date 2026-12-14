"""Calculate how much requested work fits simultaneous pack and service quotas.

This is a planning model. Never command a controller. A returned watt
provides no credit for ongoing motoring in the reported allocation.
"""
from dataclasses import dataclass
import math
import argparse
from .harness import (Setting,size,MOTOR,requirements,demand,assess,OUT,WIRE,PROFILES)
from .commercial import quadratic
from .held import HERE,EVIDENCE,need,canonical,digest
from .baseline import tab,rounded,save

POLICIES=['equal','weighted','adaptive']
STATES=['hold','run','two catch','all catch','all peak','mixed signs']


@dataclass(frozen=True)
class Work:
    bias:float
    slope:float
    curve:float
    floor:float
    request:float
    def watts(self,amps):
        return self.bias+self.slope*amps+self.curve*amps**2
    def limited(self,budget):
        """Cap a positive motoring branch. Independent brake admission is separate."""
        if self.request<0:
            return self.request
        need(self.slope>=0 and self.curve>0,'Monotonic motoring')
        extra=budget-self.bias
        need(extra>=0,'Even powered idle exceeds grant. Refuse scenario.')
        x=2*extra/(self.slope+math.sqrt(self.slope**2+4*self.curve*extra))
        return min(self.request,x)


def fixture(sized,s,state,bus):
    need(state in STATES,'Unknown job')
    slots=[]
    counts=0
    for key,e in zip(s.jobs,sized[2]):
        a=MOTOR[key]
        gear=s.gear if key=='H' else a.G
        target,speed=demand(key,'hold' if state=='hold' else 'run',s.gear)
        maximum,_=demand(key,'peak',s.gear)
        goal=target
        if state=='all peak' or key=='H' and (state=='all catch' or state=='two catch' and counts<2):
            goal=maximum
        if state=='mixed signs' and key=='H':
            if counts%2:
                goal=-target
                target=goal
            else:
                goal=maximum
        if key=='H':
            counts+=1
        model='c1' if key=='P' else 'x1'
        f={'H':s.hz,'P':30000,'a':15000}[key]
        curve,switching,bias=quadratic(model,bus,f)
        slots.append(Work(
            bias+(1.25 if key=='H' else 0.),
            speed*gear*a.K+math.copysign(switching,goal),
            curve+1.5*(a.R+e.R(s)),target,goal))
    return slots


def allocation(layout,s,bus,state,amps,policy,sized=None):
    if sized is None:
        sized=size(layout,s)
    tree,dc,phases=sized
    jobs=fixture(sized,s,state,bus)
    target=[w.request for w in jobs]
    floor=[w.floor for w in jobs]
    # The low voltage used for wiring sizing is a lower bound for these jobs.
    minimum=s.supply[0]*(1-s.drop_target)
    need(bus>=s.supply[0] and s.equal_drop and amps>0,'Positive allocation on screened wiring')
    def flow(xs,gross):
        power=[w.watts(i) for w,i in zip(jobs,xs)]
        if gross:
            # Closing a motor on another branch cannot depend on this return.
            power=[max(p,0.) for p in power]
        r=[2*e.R(s) for e in dc]
        return tree.solve(bus,r,[0.]*(len(r)-len(xs))+power)
    def required(xs):
        return flow(xs,True).amps[0]
    wanted=required(target)
    minimum_work=required(floor)
    output=None
    if policy=='adaptive':
        if wanted<=amps:
            output=target
        elif minimum_work<=amps:
            # Simultaneously restore the same fraction of each incremental demand.
            lo,hi=0.,1.
            def blend(r):
                return [a+r*(b-a) for a,b in zip(floor,target)]
            for _ in range(25):
                x=(lo+hi)/2
                if required(blend(x))<=amps:
                    lo=x
                else:
                    hi=x
            output=blend(lo)
    elif policy in ('equal','weighted'):
        weight=[1.]*len(jobs)
        if policy=='weighted':
            # Fixed allocation proportional to each axis at maximum effort and
            # motion. No knowledge of the current request enters its weights.
            ref=fixture(sized,s,'all peak',bus)
            weight=[w.watts(w.request) for w in ref]
        # Convert each assigned pack current into watts at the actual source
        # voltage less the same possible distribution loss on every branch.
        share=[w*amps/sum(weight) for w in weight]
        # Tighten by solving against the actual network for each affected
        # branch voltage. Simultaneous load is bounded by the assigned current.
        available=[bus]*len(jobs)
        for _ in range(32):
            output=[w.limited(k*v) for w,k,v in zip(jobs,share,available)]
            result=flow(output,True)
            ends=result.voltage[-len(jobs):]
            if max(abs(u-v) for u,v in zip(ends,available))<1.e-9:
                break
            available=ends
        need(all(i<=k+1.e-6 for i,k in zip(result.amps[-len(jobs):],share)),'Fixed branch share')
    else:
        raise ValueError('Unknown allocation rule')
    config=dict(topology=layout,axes=s.axes,cells=s.cells,gear=s.gear,source_V=bus,budget_A=amps,
                request=state,rule=policy,need_full_A=wanted,need_floor_A=minimum_work)
    if output is None:
        return rounded(dict(**config,status='floor unavailable',allocated_A='',signed_source_A='',
            delivered_floor_axes='',full_axes='',H_lowest_positive_A='',H_highest_positive_A='',
            lowest_required_fraction='',increment_pct='',unused_A='',return_W=''))
    gross=flow(output,True)
    signed=flow(output,False)
    need(min(gross.voltage)>=minimum-1.e-7 and gross.amps[0]<=amps+1.e-6,'Grant or voltage exceeded')
    got_base=sum(abs(i)>=abs(j)-1e-6 for i,j in zip(output,floor))
    got_all=sum(abs(i-j)<1e-6 for i,j in zip(output,target))
    ratio=min(abs(x/i) for x,i in zip(output,floor))
    benefit=[max(0.,(x-i)/(j-i)) for x,i,j in zip(output,floor,target) if j>i]
    hit=[x for x,k in zip(output,s.jobs) if k=='H' and x>0]
    state='full' if got_all==len(output) else ('partial' if got_base==len(output) else 'floor missed')
    return rounded(dict(**config,status=state,allocated_A=gross.amps[0],signed_source_A=signed.amps[0],
        delivered_floor_axes=got_base,full_axes=got_all,
        H_lowest_positive_A=min(hit) if hit else '',H_highest_positive_A=max(hit) if hit else '',
        lowest_required_fraction=ratio,increment_pct=100*sum(benefit)/len(benefit) if benefit else '',
        unused_A=max(0.,amps-gross.amps[0]),return_W=-sum(min(p,0.) for p in signed.loads)))


def verify(record=False):
    cases=[]
    for layout in ['central','regional_bus','local_bus','local_star']:
        for axes in (24,48):
            for gear in (8,12):
                for cells in (8,10):
                    s=Setting(axes=axes,gear=gear,cells=cells)
                    sized=size(layout,s)
                    for state in STATES:
                        for budget in [100.,150.,200.,300.]:
                            for policy in POLICIES:
                                r=allocation(layout,s,s.supply[0],state,budget*axes/24,policy,sized)
                                cases.append(r)
    save(EVIDENCE/'allocation.csv',tab(cases),record)
    save(EVIDENCE/'allocation.json',canonical(dict(count=len(cases),sources={p.name:digest(p) for p in
        [HERE/f for f in ('feed.py','harness.py','dispatch.py','actuator.py','commercial.py')]+
        [OUT,PROFILES,WIRE]},scope='Numerical allocation with no return credit. No implemented power supervisor.')),record)
    print(len(cases),'simultaneous-use screens')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
