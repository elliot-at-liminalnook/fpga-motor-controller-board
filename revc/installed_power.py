"""Solve a whole robot load with a different regulated drive on every branch."""
import argparse
import math
from dataclasses import dataclass, asdict, replace
from collections import Counter
from functools import lru_cache
from itertools import product

import numpy as np

from . import actuator as ac, commercial as shop, drive_heat as dh, stage
from . import harness as h, population as pop, reservoir
from .held import HERE, EVIDENCE, digest, need, canonical, data_hash
from .baseline import rounded, save, tab

# Scenario allowances in addition to fitted switch or purchased-drive losses.
# Includes conversion losses in these numbers. Brake coils counted separately.
@dataclass(frozen=True)
class Overhead:
    safety_and_sensors_W:float=1.5
    processor_W:float=1.25
    programmable_W:float=2.5
    purchased_interface_W:float=0.
    gateway_W:float=2.4
    line_extra_W:float=1.
    switch_core_W:float=3.
    port_W:float=.45
    central_W:float=6.
    pack_mohm:float=.15
    isolator_mohm:float=2.
    coil_efficiency:float=.90
    extra_cooling_W:float=0.
    # For a bought drive, no additional capacitor heat until an external
    # path is known. Sensitivity case charges the full pulse a second time.
    external:bool=False

    def branch_ohms(self,k):
        return self.isolator_mohm*.001

    def __post_init__(self):
        need(min(asdict(self).values())>=0. and 0.<self.coil_efficiency<=1.,'Overhead')


NORMAL=Overhead()
ALTERNATE={'base':NORMAL,
    'active cooling':replace(NORMAL,extra_cooling_W=1.25),
    'high auxiliary':replace(NORMAL,processor_W=3.,programmable_W=5.),
    'extra adapter':replace(NORMAL,purchased_interface_W=1.,external=True),
    'lossy switches':replace(NORMAL,isolator_mohm=5.,pack_mohm=.35),
    'ideal distribution parts':replace(NORMAL,isolator_mohm=0.,pack_mohm=0.),
    'less efficient coils':replace(NORMAL,coil_efficiency=.75)}
EVENTS=('idle','hold','run','help','peak','brake','exchange')


@lru_cache(maxsize=1)
def surface():
    return dh.Surfaces(dh.read())


@lru_cache(maxsize=25000)
def power_anchor(job,gear,current,speed,lead,v):
    """Tabulate the heavy simulation and the light/arm device estimate independently."""
    if job=='H':
        return dh.bridge(surface(),v,current,gear,speed,lead=lead)['bridge_W']
    return stage.losses(stage.CHOICES['integrated'],v,60000,current)['bridge_W']


def bracket(v):
    need(22.<=v<=46.,'Extrapolated installed losses')
    # Include all original rail knots in addition to quarter-volt spacing.
    low,high=math.floor(v*4.)*.25,math.ceil(v*4.)*.25
    for k in dh.pe.VOLTS:
        if k<=v:low=max(k,low)
        if k>=v:high=min(k,high)
    if low==high:return [(low,1.)]
    return [(low,(high-v)/(high-low)),(high,(v-low)/(high-low))]


def interpolated(job,gear,i,speed,lead,v):
    return sum(f*power_anchor(job,gear,i,speed,lead,u) for u,f in bracket(v))


def pulses(i,v,vd,vq,frozen):
    """First-order ripple at this angle ensemble, excluding winding ripple.

    With fixed currents the second moment scales as 1/V under centered PWM.
    The squared mean scales as 1/V^2. Holding uses the worst of 360 angles.
    """
    width=2.*math.hypot(vd,vq)
    if i==0. or width==0.:return 0.
    if frozen:
        need(abs(vd)<1.e-10,'Hold angle calculation')
        return math.sqrt(max(0.,hold_second(i,vq)/v-(1.5*i*vq/v)**2))
    pf=2.*vq/width
    m=width/v
    return i*math.sqrt(max(0.,m*(math.sqrt(3.)/(4.*math.pi)+
                                pf**2*(math.sqrt(3.)/math.pi-9.*m/16.))))


@lru_cache(maxsize=128)
def hold_second(i,vq):
    _,theta=dh.balanced(i,360)
    shape=np.cos(theta)
    currents=i*shape
    widths=vq*shape
    order=np.argsort(widths,axis=1)
    a,_,b=np.take_along_axis(currents,order,axis=1).T
    diff=np.diff(np.take_along_axis(widths,order,axis=1),axis=1)
    return float(np.max(diff[:,0]*a*a+diff[:,1]*b*b))


@dataclass(frozen=True)
class Branch:
    k:str
    model:str
    gear:int
    hz:int
    i:float
    speed:float
    wire:float
    terminal:float
    path:float
    bank:float
    controls:float
    phase_W:float
    gate_aux_W:float
    cooling:float
    support:float

    @property
    def bought(self):
        return self.model in shop.M

    def point(self,v):
        lead=self.wire+self.terminal
        if self.bought:
            drive=shop.loss_w(self.model,v,self.hz,self.i)
        else:
            drive=interpolated(self.k,self.gear,self.i,self.speed,lead,v)
        # The phase path is used for headroom. Resistance of the purchased drive
        # and the modeled on-state transistors already enters the loss estimates.
        ripple=self.ripple(v)
        bank=ripple**2*self.bank
        shaft,copper,wire,conn,minimum=self.motion
        external=shaft+copper+wire+conn
        overhead=self.controls+self.cooling+self.support+self.gate_aux_W
        branch=external+drive+self.phase_W+bank+overhead
        limit=shop.power_limit(self.model,v,self.hz)-abs(external) if self.bought else None
        return (branch,drive,bank,ripple,v-minimum,limit)

    @property
    @lru_cache(maxsize=3000)
    def motor(self):
        return ac.Axis(self.k,reduction=self.gear/shop.PROF[self.k]['gear'],
            series=self.path+self.wire+self.terminal,util=1.-2.4e-6*self.hz if self.bought else .84)

    @property
    @lru_cache(maxsize=3000)
    def motion(self):
        power=self.motor.power(self.i,self.speed)
        return (power['shaft'],power['winding'],1.5*self.i**2*self.wire,
                1.5*self.i**2*self.terminal,self.motor.vbus(self.i,self.speed))

    @property
    @lru_cache(maxsize=3000)
    def voltage(self):
        return self.motor.voltage(self.i,self.speed)

    def ripple(self,v):
        return pulses(self.i,v,*self.voltage,self.speed==0.)


def module(system,k,edge,amps,speed,a,setting):
    model=system.plan.engine(k)
    purchased=model in shop.M
    fan=0.
    if purchased:
        fan=shop.M[model]['cooling'][system.cooler(k)][2]
        path={'P':.020,'arm':.005,'H':.003}[k]
        sense=0.
        control=a.purchased_interface_W
    else:
        fan=a.extra_cooling_W if k=='H' else 0.
        sense=dh.TRACE+dh.SENSE[k]
        path=dh.R_ON[k]+sense
        control=a.processor_W if model=='m4' else a.programmable_W
    controls=a.safety_and_sensors_W+control
    gateway=(a.gateway_W+(a.line_extra_W if system.plan.network=='line' else 0.))/system.plan.group
    # Normal-energy comparison uses the installed count and nominal resistance
    # even for a bank sized to a harsher loss-of-support condition.
    can=reservoir.CANS[system.bank]
    bank=can.mohms*.001/system.store(k)['installed'] if (not purchased or a.external) else 0.
    brake=system.brake(k)
    coil=brake['open_W']/a.coil_efficiency if brake else 0.
    # Reverse speed rather than current. Output power reverses and a complete
    # revolution gives the same phase ensemble for our symmetric inverter.
    velocity=speed if amps>=0 else -speed
    return Branch(k,model,system.reduction(k),system.rate(k),abs(amps),velocity,
        edge.length*h.resist(setting,edge.gauge),edge.contacts*setting.contact,path,bank,
        controls,1.5*amps**2*sense,gateway,fan,coil)


def loads(system,phases,event,a,setting,assistance=None):
    """First two H axes request extra effort while all others stay at working load."""
    need(event in EVENTS and (assistance is None or (event=='help' and 30.<=assistance<=60.)),
         'Unknown event')
    count=Counter()
    cases=[]
    for key,edge in zip(setting.jobs,phases,strict=True):
        i,w=h.demand(key,'run' if event=='help' else event,system.gear,
            event=='exchange' and count[key]%2==1)
        if event=='help' and key=='H' and count[key]<2:
            i=(assistance if assistance is not None else 60.)*8./system.gear
        count[key]+=1
        cases.append(module(system,h.LABEL[key],edge,i,w,a,setting))
    need(len(set(count.values()))==1 and len(count)==3,'Job counts')
    return cases


def shared_power(system,a):
    # Shared switch and authority. Gateway heat is apportioned to branch loads.
    switch=0. if system.plan.network=='line' else (
        a.switch_core_W+a.port_W*(system.axes//system.plan.group+1))
    return switch+a.central_W


def series(setting,n,a):
    need(n>0,'Head and branch boundary')
    return [a.pack_mohm*.001]+[0.]*(n-1)+[a.branch_ohms(h.LABEL[k]) for k in setting.jobs]


def solve(system,tree,dc,phases,setting,event,v,a=NORMAL,assistance=None):
    devices=loads(system,phases,event,a,setting,assistance)
    root=shared_power(system,a)
    n=len(dc)-system.axes
    fixed=[root]+[0.]*(n-1)
    protected=series(setting,n,a)
    r=[2.*e.R(setting)+q for e,q in zip(dc,protected,strict=True)]
    def evaluate(voltages):
        local={}
        result=[]
        for unit,u in zip(devices,voltages[n:],strict=True):
            key=(unit,u)
            if key not in local:local[key]=unit.point(u)
            result.append(local[key])
        return result
    def draw(voltages):
        return fixed+[row[0] for row in evaluate(voltages)]
    flow=tree.solve(v,r,draw)
    complete=evaluate(flow.voltage)
    def total(k):return sum(getattr(d,k) for d in devices)
    shaft,copper,ac,connections,_=map(sum,zip(*(p.motion for p in devices)))
    watts,drives,banks,_,headroom,power=zip(*complete)
    limit=[x for x in power if x is not None]
    contact=sum(2*e.contacts*setting.contact*i**2 for e,i in zip(dc,flow.amps))
    wire=sum(2*e.length*h.resist(setting,e.gauge)*i**2 for e,i in zip(dc,flow.amps))
    fuses=sum(z*i**2 for z,i in zip(protected,flow.amps))
    # Preserve sign at every current measurement. A shared sensor can miss
    # simultaneous motoring and return. Do not net the branch permissions.
    branch=flow.amps[n:]
    gross=sum(max(0.,i) for i in branch)
    absorbed=-sum(min(0.,i) for i in branch)
    need(abs(gross-absorbed+root/flow.voltage[0]-flow.amps[0])<1.e-7,'Port balance')
    phases=total('phase_W')
    cols=dict(shaft_W=shaft,winding_W=copper,motor_wire_W=ac,motor_contact_W=connections,
        drive_W=sum(drives),sensing_copper_W=phases,can_W=sum(banks),cooling_W=total('cooling'),
        axis_aux_W=total('controls'),gateway_W=total('gate_aux_W'),coil_W=total('support'),
        shared_W=root,feed_W=wire,feed_contact_W=contact,protection_W=fuses)
    need(abs(sum(cols.values())-flow.source_w)<max(1.e-6,abs(flow.source_w)*1.e-9),'Complete balance')
    eta=sum(d.motion[0]*d.motor.eta for d in devices)
    # Efficiency is only meaningful for net positive joint work with no braking.
    efficiency=100.*eta/flow.source_w if shaft>0. and event not in ('brake','exchange') else ''
    phase_drop=min(headroom)
    peak_load=max(abs(i)*setting.ripple/math.sqrt(h.guide(setting,e.gauge)/h.resist(setting,e.gauge))
                  for i,e in zip(flow.amps,dc))
    result=dict(name=system.name,axes=system.axes,cells=system.cells,gear=system.gear,
         support=system.brakes,bank=system.bank,source_V=v,event=event,source_W=flow.source_w,
         source_A=flow.amps[0],branch_draw_A=gross,branch_return_A=absorbed,**cols,
         installed_without_motor_W=flow.source_w-shaft-copper,
         joint_output_W=eta if efficiency!='' else '',joint_eff_pct=efficiency,
         highest_V=max(flow.voltage[n:]),lowest_V=min(flow.voltage[n:]),headroom_V=phase_drop,
         purchase_margin_W=min(limit) if limit else '',max_drop_pct=100.*(1.-min(flow.voltage[n:])/v),
         guide_fraction=peak_load,iterations=flow.iterations)
    return result,flow,devices,complete


@lru_cache(maxsize=1500)
def ceiling(unit,low,high):
    """Bound regulated DC demand on the motoring interval.

    Remove ripple heat. All other watts are affine in voltage on each
    interpolation interval. Watts/volts therefore peaks at one endpoint.
    Add a separate Ipeak^2 R ripple bound. No load credit from regeneration.
    """
    need(unit.speed>=0 and 22.<=low<high<=46.,'Motoring endpoints')
    if unit.bought:
        knots=[v for _,v,*_ in shop.M[unit.model]['loss_points']]
    else:
        knots=[*dh.pe.VOLTS,*(.25*k for k in range(88,185))]
    def reduced(v):
        watts,_,bank,*_=unit.point(v)
        return (watts-bank)/v
    peak=max(reduced(v) for v in {low,high,*(x for x in knots if low<x<high)})
    # Balanced sinusoidal currents sum to zero. At a given switch state
    # positive-bus current is zero or one of the signed phase currents.
    return peak+unit.i**2*unit.bank/low


def feeders(system,setting,tree,phases,a,simultaneous):
    """Current bounds for steady operation and simultaneous boost.

    Up to k jobs can request their maxima in any subtree. Count that
    subtree's k largest increases. This preserves every individual option.
    """
    n=tree.n-system.axes
    lower=setting.supply[0]*(1.-setting.drop_target)
    upper=setting.supply[-1]
    need(0<=simultaneous<=system.axes and isinstance(simultaneous,int),'Boost count')
    normal=[0.]*tree.n
    normal[0]=shared_power(system,a)/lower
    extras=[[] for _ in normal]
    run,hold,zero,peak=(loads(system,phases,e,a,setting) for e in ('run','hold','idle','peak'))
    for idx in range(system.axes):
        normal[n+idx]=max(ceiling(m[idx],lower,upper) for m in (run,hold,zero))
        extras[n+idx]=[max(0.,ceiling(peak[idx],lower,upper)-normal[n+idx])]
    for i,p in tree.up:
        normal[p]+=normal[i]
        extras[p].extend(extras[i])
    high=[w+sum(sorted(x,reverse=True)[:simultaneous]) for w,x in zip(normal,extras,strict=True)]
    return normal,high


def minimum(tree,setting,edges,fixed,continuous,boost):
    """Smallest DC wire mass under explicit per-edge heating and voltage bounds.

    Enumerate gauge choices from source outward. A proposed conductor sets
    the available voltage loss at all of its children. Subtrees can then be
    minimized independently. Charges the two conductors and terminals once.
    """
    count=len(edges)
    need(tree.source==(0,) and count==tree.n==len(fixed)==len(continuous)==len(boost)
          and min(fixed)>=0. and all(y>=x>=0. for x,y in zip(continuous,boost)),
          'One radial feed with nonnegative loads')
    order=[[] for _ in edges]
    for i,k in tree.up:order[k].append(i)
    low=[h.choose(setting,setting.ripple*amps) for amps in continuous]
    levels=[[(g,replace(e,gauge=g)) for g in range(start,len(h.CABLE))]
            for start,e in zip(low,edges)]
    def cheapest(i,budget):
        best,total=None,math.inf
        for g,e in levels[i]:
            drop=(2.*e.R(setting)+fixed[i])*boost[i]
            if drop>budget:continue
            if e.grams>=total:break
            chosen=[(i,g)]
            mass=e.grams
            for k in order[i]:
                weight,path=cheapest(k,budget-drop)
                mass+=weight
                if mass>=total:break
                chosen+=path
            if mass<total:
                total,best=mass,chosen
            if not order[i]:break
        return total,best
    weight,plan=cheapest(0,setting.drop_target*setting.supply[0])
    if not plan:
        raise h.WireLimit('No listed gauge satisfies the complete installation')
    fitted=[replace(edges[i],gauge=g) for i,g in sorted(plan)]
    need(len(fitted)==count and abs(sum(e.grams for e in fitted)-weight)<1.e-6,'Selected gauge plan')
    drop=[]
    for i,(edge,parent) in enumerate(zip(fitted,tree.parent)):
        drop.append((0. if parent<0 else drop[parent])+(2.*edge.R(setting)+fixed[i])*boost[i])
        need(continuous[i]**2*setting.ripple**2*h.resist(setting,edge.gauge)
             <=h.guide(setting,edge.gauge)+1.e-10,'Wire heat')
    need(max(drop)<=setting.drop_target*setting.supply[0]+1.e-9,'Cable drop')
    return fitted,drop


@dataclass(frozen=True)
class Wiring:
    tree:object
    dc:list
    phases:list
    setting:object
    running:list
    bound:list
    drop:list
    def paths(self):return self.tree,self.dc,self.phases,self.setting
    @property
    def grams(self):return sum(e.grams for e in self.dc+self.phases)
    @property
    def usd(self):return sum(e.usd for e in self.dc+self.phases)


@lru_cache(maxsize=600)
def sized(system,a=NORMAL,burst='all',ripple=1.):
    setting=replace(system.wire,ripple=ripple)
    tree,dc,phases=h.groups(system.plan.layout,setting)
    steady,peak=feeders(system,setting,tree,phases,a,{'all':system.axes,'two':2}[burst])
    fixed=series(setting,len(dc)-system.axes,a)
    fitted,drop=minimum(tree,setting,dc,fixed,steady,peak)
    return Wiring(tree,fitted,phases,setting,steady,peak,drop)


def case(system,burst='all',a=NORMAL,ripple=1.):
    wire=sized(system,a,burst,ripple)
    v=wire.setting.supply[0]
    result=dict(name=system.name,axes=system.axes,cells=system.cells,gear=system.gear,
        layout=system.plan.layout,bank=system.bank,support=system.brakes,length_m=system.length,
        burst=burst,ripple=ripple,wire_g=wire.grams,wire_USD=wire.usd,main_area_mm2=wire.dc[0].area,
        continuous_bound_A=wire.running[0],boost_bound_A=wire.bound[0],
        drop_bound_pct=100.*max(wire.drop)/v)
    for e in ('run','help' if burst=='two' else 'peak'):
        row,flow,*_=solve(system,*wire.paths(),e,v,a)
        bound=wire.running if e=='run' else wire.bound
        need(row['max_drop_pct']<=result['drop_bound_pct']+1.e-7 and
             all(amps<=limit+1.e-7 for amps,limit in zip(flow.amps,bound)),'Bounded case')
        result[e+'_A']=row['source_A']
        result[e+'_drop_pct']=row['max_drop_pct']
    return result


def split_rows(result,system,devices,flow,complete):
    # Preserve min and max for repeat positions and individual sums.
    for k in pop.JOBS:
        subset=[(d,pt,u,i) for d,pt,u,i in zip(devices,complete,flow.voltage[-system.axes:],
                            flow.amps[-system.axes:]) if d.k==k]
        one=subset[0][0]
        n=len(subset)
        yield rounded(dict(name=system.name,cells=system.cells,gear=system.gear,
            event=result['event'],source_V=result['source_V'],job=k,model=one.model,rate=one.hz,n=n,
            local_min_V=min(x[2] for x in subset),local_max_V=max(x[2] for x in subset),
            demand_A=sum(x[3] for x in subset),highest_A=max(x[3] for x in subset),
            mean_controller_W=sum(pt[1]+pt[2]+d.phase_W+d.controls+d.cooling for d,pt,u,i in subset)/n,
            mean_load_W=sum(x[1][0] for x in subset)/n,highest_bank_A=max(x[1][3] for x in subset),
            mean_wire_W=sum(d.motion[2]+d.motion[3] for d,pt,u,i in subset)/n,
            mean_drive_W=sum(x[1][1] for x in subset)/n,
            mean_coil_W=one.support,headroom_V=min(x[1][4] for x in subset)))


def floors(system,a=NORMAL):
    wire=sized(system,a)
    low=wire.setting.supply[0]*(1.-wire.setting.drop_target)
    high=wire.setting.supply[-1]
    def requirement(assist):
        jobs=loads(system,wire.phases,'help',a,wire.setting,assist)
        amounts=[shared_power(system,a)/low]+[ceiling(d,low,high) for d in jobs]
        return sum(math.ceil(8.*x) for x in amounts)/8.
    return [requirement(float(i)) for i in range(30,61)]


def dispatch(system):
    # Baseline continuous at speed plus two heavy axes. Supply budget and
    # signed reservations constrain current separately from copper sizing.
    required=floors(system)
    need(all(b>=a for a,b in zip(required,required[1:])),'Nonmonotonic allowance')
    wire=sized(system)
    for supply in ((150.,) if system.axes==24 else (150.,300.)):
        for reserve in (0.,.05,.1,.15):
            available=math.floor(8.*supply*(1.-reserve))/8.
            matches=[(i,w) for i,w in enumerate(required,30) if w<=available]
            info=dict(name=system.name,cells=system.cells,axes=system.axes,gear=system.gear,
                budget_A=supply,reserved_fraction=reserve,available_A=available,normal_A=required[0],
                all_extra_A=required[-1])
            if matches:
                effort,needed=matches[-1]
                result,*_=solve(system,*wire.paths(),'help',wire.setting.supply[0],assistance=effort)
                need(result['source_A']<=needed+1.e-7,'Reservation missed low supply')
                actual=effort*8./system.gear
                torque=actual*ac.PROF['H']['kt']*system.gear*ac.PROF['H']['eff']
                observed=result['source_A']
            else:
                effort,actual,torque,needed,observed=('' for _ in range(5))
            yield rounded(dict(**info,baseline=int(bool(matches)),effort_scale_A=effort,
                actual_phase_A=actual,ideal_joint_Nm=torque,assigned_A=needed,model_low_A=observed))


DUTIES={
    'active idle':{'idle':1.},'holding':{'hold':1.},'continuous':{'run':1.},
    'stand':{'idle':.20,'hold':.55,'run':.20,'brake':.05},
    'move':{'idle':.05,'hold':.10,'run':.60,'brake':.20,'exchange':.05}}


def schedule(rows):
    need(set(rows)==set(EVENTS),'Duty inputs')
    for mode,shares in DUTIES.items():
        need(abs(sum(shares.values())-1.)<1.e-10,'Duty')
        def add(k,fn=lambda x:x):return sum(fn(rows[x][k])*p for x,p in shares.items())
        draw=add('source_W',lambda x:max(x,0.))
        returnable=add('source_W',lambda x:max(-x,0.))
        yield dict(use=mode,net_W=add('source_W'),draw_W=draw,returned_W=returnable,
            estimated_W=draw-.8*returnable,electronics_and_wires_W=add('installed_without_motor_W'),
            coil_W=add('coil_W'),winding_W=add('winding_W'))


def guards():
    # Check actual off-knot arithmetic across current, duty and lead resistance.
    for (k,g),v,mode,layout in product((('P',10),('arm',8),('H',8),('H',12)),
                      (22.04,23.07,26.625,28.715,33.575,36.14,41.94,43.82),
                      ('hold','run','peak','brake'),('local_bus','central')):
        key=next(x for x,y in h.LABEL.items() if y==k)
        current,w=h.demand(key,mode,g)
        i=abs(current)
        if current<0:w=-w
        s=h.Setting(gear=g if k=='H' else 8)
        _,_,leads=h.groups(layout,s)
        lead=next(p for j,p in zip(s.jobs,leads) if j==key).R(s)
        interp=interpolated(k,g,i,w,lead,v)
        direct=power_anchor(k,g,i,w,lead,v)
        yield rounded(dict(job=k,gear=g,voltage=v,mode=mode,layout=layout,
                    fitted_W=interp,direct_W=direct,abs_W=abs(interp-direct)))


def system_grid():
    for n,axes,cells,gear in product(pop.PLANS,(24,48),(8,10),(8,12)):
        yield pop.System(n,axes,cells,gear)


def variations():
    for name in ('buy','heavy-only','local','region','pair','central'):
        for gear in (8,12):
            s=pop.System(name,gear=gear)
            for desc,over in ALTERNATE.items():
                yield desc,s,over,1.
            for length in (.45,2.7):
                yield f'length {length:g}',replace(s,length=length),NORMAL,1.
            yield 'direct support',replace(s,brakes='direct'),NORMAL,1.
            yield 'higher ripple',s,NORMAL,1.25
            yield 'leaded storage',replace(s,bank='FS'),NORMAL,1.
            for axes in (24,48):
                if axes==48:
                    yield 'higher ripple',replace(s,axes=48),NORMAL,1.25
                    yield 'direct support',replace(s,axes=48,brakes='direct'),NORMAL,1.


def assess():
    flow,local,sizes,alloc,usage,other,gaps=[],[],[],[],[],[],[]
    for s in system_grid():
        for burst in ('all','two'):
            raw=case(s,burst)
            for k in ('peak_A','peak_drop_pct','help_A','help_drop_pct'):
                raw.setdefault(k,'')
            sizes.append(rounded(raw))
        wire=sized(s)
        alloc.extend(dispatch(s))
        for v in wire.setting.supply:
            events={}
            for mode in EVENTS:
                result,run,dev,parts=solve(s,*wire.paths(),mode,v)
                events[mode]=result
                flow.append(rounded(result))
                if mode not in ('peak','help'):
                    need(result['guide_fraction']<=1.+1.e-7,'Check steady feeder temperature')
                if mode not in ('exchange','brake'):
                    bounds=wire.running if mode not in ('peak','help') else wire.bound
                    need(all(amps<=lim+1.e-7 for amps,lim in zip(run.amps,bounds)),'Feed limit')
                if s.axes==24 and mode in ('run','hold','idle','peak'):
                    local.extend(split_rows(result,s,dev,run,parts))
            for avg in schedule(events):
                usage.append(rounded(dict(name=s.name,axes=s.axes,cells=s.cells,gear=s.gear,
                                          supply_V=v,**avg)))
    for desc,s,a,ac_scale in variations():
        keys=dict(name=s.name,gear=s.gear,axes=s.axes,changed=desc)
        try:
            wire=sized(s,a,ripple=ac_scale)
        except h.WireLimit as problem:
            gaps.append(dict(**keys,reason=str(problem)))
            continue
        low=wire.setting.supply[0]
        events={e:solve(s,*wire.paths(),e,low,a)[0] for e in EVENTS}
        use={r['use']:r for r in schedule(events)}
        other.append(rounded(dict(**keys,wire_g=wire.grams,wire_USD=wire.usd,
            current_A=events['run']['source_A'],run_W=events['run']['source_W'],
            hold_W=events['hold']['source_W'],peak_A=events['peak']['source_A'],
            move_W=use['move']['estimated_W'],stand_W=use['stand']['estimated_W'],
            voltage_margin_V=events['peak']['headroom_V'])))
    return flow,local,sizes,alloc,usage,other,gaps


def verify(record=False):
    cross=list(guards())
    need(len(cross)==256 and max(x['abs_W'] for x in cross)<.001,'Loss interpolation')
    flow,local,sizes,alloc,usage,other,gaps=assess()
    need(len(flow)==2016 and len(local)==1728 and len(sizes)==192 and len(alloc)==576
          and len(usage)==1440 and len(other)+len(gaps)==168,'Installed coverage')
    sources=('population.py','installed_power.py','harness.py','feed.py','reservoir.py',
             'actuator.py','drive_heat.py','stage.py','commercial.py','../revb/profiles.json',
             'reference/brakes.csv','reference/conductors.csv','reference/capacitors.csv',
             'reference/stage-switches.csv','reference/mjbots/points.json','evidence/pack-edges.json',
             'evidence/reservoir.csv','evidence/buyer-rates.json')
    meta=dict(files={f:digest(HERE/f) for f in sources},power={k:asdict(x) for k,x in ALTERNATE.items()},
              numpy=np.__version__,duty=DUTIES,tables={})
    for key,data in [('events',flow),('loads',local),('sizing',sizes),('allowance',alloc),
                     ('duty',usage),('variations',other),('unsupported',gaps),('interpolation',cross)]:
        body=tab(data) if data else 'name,gear,axes,changed,reason\n'
        meta['tables'][key]=data_hash(body.encode())
        save(EVIDENCE/f'installed-{key}.csv',body,record)
    save(EVIDENCE/'installed-power.json',canonical(meta),record)
    print(len(flow),'installed operating points,',len(alloc),'allowances,',len(gaps),'unsupported sizing cases')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
