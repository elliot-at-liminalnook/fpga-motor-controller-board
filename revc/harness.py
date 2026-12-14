"""Compare where the same electronics sit. Wires here are numerical examples."""
import argparse
from collections import Counter
from dataclasses import dataclass, replace
import csv
import math
from functools import lru_cache
from .actuator import Axis,PACKS,PROF,U
from .commercial import loss_w,power_limit,M,OUT,PROFILES
from .held import HERE,EVIDENCE,need,digest,canonical
from .baseline import save,rounded,tab
from .feed import Tree

WIRE=HERE/'reference/conductors.csv'
CABLE=tuple({k:float(x) for k,x in r.items()} for r in csv.DictReader(WIRE.read_text().splitlines()))
# A representative *power* route and no signal or brake wiring in this test.
LAYOUT=('central','regional_star','regional_bus','local_star','local_bus')
EVENTS=('idle','hold','run','peak','brake','exchange')
SPLIT={'thirds':('HHaP','HaaP','HaPP'),'half':('HHPP',),'heavy':('HHHH',)}
LABEL={'H':'H','a':'arm','P':'P'}
MOTOR={x:Axis(y) for x,y in LABEL.items()}
GAUGE={w['area_mm2']:w for w in CABLE}


@dataclass(frozen=True)
class Setting:
    axes:int=24
    gear:int=8
    cells:int=8
    group:str='thirds'
    # Length of the path from DC hub to motor, including a local stub.
    length:float=1.35
    trunk:float=.25
    h:float=8.
    ambient:float=40.
    wire:float=80.
    contact:float=1.
    oversize:int=0
    ripple:float=1.
    drop_target:float=.05
    equal_drop:bool=True
    fixed_hz:int=0
    def __post_init__(self):
        need(self.axes%4==0 and self.axes>0 and self.axes//4%len(SPLIT[self.group])==0,
             'Whole set of regional jobs')
        need(self.gear>=1 and self.length>0 and self.trunk>=0 and self.h>0 and
             self.wire>self.ambient and self.contact>=0 and self.ripple>=1 and
             self.oversize>=0 and 0<self.drop_target<1,'Wiring assumptions')

    @property
    def jobs(self):
        return ''.join(SPLIT[self.group])*(self.axes//4//len(SPLIT[self.group]))

    @property
    def supply(self):
        return PACKS[self.cells]

    @property
    def hz(self):
        # Constant switching rate at all pack states, chosen for peak transfer.
        return self.fixed_hz or {6:15000,8:15000,10:20000,12:24000}[self.cells]


@dataclass(frozen=True)
class Edge:
    name:str
    length:float
    wires:int
    contacts:float  # combined ohms on a single conductor (both ends)
    gauge:int
    @property
    def area(self):
        return CABLE[self.gauge]['area_mm2']

    def R(self,s):
        return self.length*resist(s,self.gauge)+self.contacts*s.contact

    @property
    def grams(self):
        return self.length*self.wires*CABLE[self.gauge]['g_m']

    @property
    def usd(self):
        return self.length*self.wires*CABLE[self.gauge]['proxy_usd_foot']/.3048


@lru_cache(maxsize=1024)
def resist(s,g):
    return CABLE[g]['max_mohm_m']*.001*(1.+.00393*(s.wire-20.))


@lru_cache(maxsize=1024)
def guide(s,g):
    # Trial effective heat transfer per insulation area includes the insulation drop.
    return s.h*(s.wire-s.ambient)*math.pi*CABLE[g]['OD_mm']*.001


def choose(s,i):
    """Smallest area clearing only the illustrative per-length steady heat test."""
    for g in range(len(CABLE)):
        if i*i*resist(s,g)<=guide(s,g):
            return min(g+s.oversize,len(CABLE)-1)
    raise WireLimit('No screened wire size at '+str(i)+' A')


def groups(layout,s):
    """Conditions at each motor differ only by cable route and group membership."""
    need(layout in LAYOUT,'Unknown topology')
    region=layout.endswith('_bus')
    portion={'central':.15,'regional_star':1.,'regional_bus':1.,
             'local_star':1.25,'local_bus':1.25}[layout]/1.35
    trunk_portion=.85/1.35 if region else 0.
    dc=[Edge('trunk',s.trunk,2,.0001,0)]
    parents=[-1]
    if region:
        for k in range(s.axes//4):
            dc.append(Edge('region'+str(k),s.length*trunk_portion,2,.0005,0))
            parents.append(0)
    phases=[]
    for k,key in enumerate(s.jobs):
        dc.append(Edge('branch'+str(k),s.length*(portion-trunk_portion),2,.001,0))
        parents.append(1+k//4 if region else 0)
        axis=MOTOR[key]
        i=axis.base['continuous']*(8./s.gear if key=='H' else 1.)
        # At one stationary orientation one phase carries the entire amplitude.
        phases.append(Edge('motor'+str(k),s.length*(1.-portion),3,.001,choose(s,i)))
    return Tree(parents),dc,phases


def demand(key,event,gear,regenerative=False):
    p=MOTOR[key].base
    amps=p['continuous']
    if event=='idle':
        return 0.,0.
    if event=='peak':
        amps=p['peak']
    if event=='brake' or regenerative:
        amps=-amps
    return (amps*(8./gear if key=='H' else 1.),0. if event=='hold' else p['speed'])


@lru_cache(maxsize=25000)
def motor_case(key,event,s,gauge,length,contacts,reference,regenerative):
    """Convert steady shaft power to DC load, including cable and fan."""
    a=MOTOR[key]
    if key=='H':
        a=replace(a,reduction=s.gear/8.)
    i,w=demand(key,event,s.gear,regenerative)
    r=length*resist(s,gauge)
    contact=contacts*s.contact
    p=a.power(i,w)
    motor=p['shaft']+p['winding']
    line=1.5*i**2*r
    connectors=1.5*i**2*contact
    model='c1' if key=='P' else 'x1'
    f={'H':s.hz,'a':15000,'P':30000}[key]
    fan=1.25 if key=='H' else 0.
    drive=loss_w(model,reference,f,abs(i))+fan
    transfer=motor+line+connectors
    supply=transfer+drive
    # Add a switch and sensor drop for voltage availability ONLY. Their
    # heat is already in the purchased drive comparison. No double counting.
    path={'P':.020,'H':.003,'a':.003}[key]
    needed=replace(a,series=r+contact+path).vbus(i,w)
    return (supply,line,connectors,drive,motor,needed,power_limit(model,reference,f)-abs(transfer))


def requirements(s,phases,event,volts):
    # Hold the drive loss fit at *source* voltage during the cable solve.
    # This isolates the size of the harness effect. The fit is not a dynamic load.
    idx=Counter()
    points=[]
    for key,e in zip(s.jobs,phases):
        reverse=event=='exchange' and idx[key]%2==1
        idx[key]+=1
        points.append(motor_case(key,event,s,e.gauge,e.length,e.contacts,volts,reverse))
    return points


def evaluate(tree,dc,phases,s,event,volts):
    points=requirements(s,phases,event,volts)
    flow=tree.solve(volts,[2*e.R(s) for e in dc],
                     [0.]*(len(dc)-s.axes)+[r[0] for r in points])
    return points,flow


class WireLimit(ValueError):
    """No listed size for an imposed wire-only comparison."""


def least_mass(tree,dc,phases,s):
    """Minimize DC wire mass with an explicit path loss bound.

    Bound each edge's current by sum of downstream commanded powers
    divided by the required minimum voltage. The map from node voltages
    to updated voltages then takes the allowed positive interval into
    itself. This bound is conservative. Check the numerical result too.
    """
    from functools import lru_cache
    low=s.supply[0]
    def upper(event):
        terms=requirements(s,phases,event,low)
        load=[0.]*(len(dc)-s.axes)+[r[0]/(low*(1.-s.drop_target)) for r in terms]
        need(min(load)>=0.,'Motoring only for the feed bound')
        for i,parent in tree.up:
            load[parent]+=load[i]
        return load
    high=upper('peak')
    run=upper('run')
    lows=[max(e.gauge,choose(s,s.ripple*amps)) for e,amps in zip(dc,run)]
    kids=[[] for e in dc]
    for i,parent in tree.up:
        kids[parent].append(i)
    # Collapse identical subtrees into one calculation, keeping physical
    # branch count and the contacts in every cost.
    sign=[]
    catalog={}
    for i in reversed(range(len(dc))):
        e=dc[i]
        key=(e.length,e.contacts,lows[i],high[i],tuple(reversed([catalog[j] for j in kids[i]])))
        if key not in sign:
            sign.append(key)
        catalog[i]=sign.index(key)

    @lru_cache(maxsize=None)
    def best(idx,headroom):
        length,contact,start,amps,children=sign[idx]
        ans=math.inf,None
        for g in range(start,len(CABLE)):
            left=headroom-amps*2.*(contact*s.contact+resist(s,g)*length)
            if left<0:
                continue
            mass=2.*length*CABLE[g]['g_m']
            sub=[]
            for k in children:
                score,levels=best(k,left)
                mass+=score
                if mass>=ans[0]:
                    break
                sub.extend(levels)
            if mass<ans[0]:
                ans=mass,[g]+sub
            if not children:
                break
        return ans

    _,selection=best(catalog[0],low*s.drop_target)
    if selection is None:
        raise WireLimit('Fixed paths and available gauges cannot certify requested drop')
    def order(i):
        yield i
        for k in reversed(kids[i]):
            yield from order(k)
    result=dc.copy()
    for index,g in zip(order(0),selection,strict=True):
        result[index]=replace(dc[index],gauge=g)
    return result


def size(layout,s):
    tree,dc,phases=groups(layout,s)
    low=s.supply[0]
    if s.equal_drop:
        # Keep the actual heat-sized design if it already meets the target.
        # Additional bounds are needed only on routes that fail the drop test.
        _,warm,_=size(layout,replace(s,equal_drop=False))
        high=evaluate(tree,warm,phases,s,'peak',low)[1]
        if min(high.voltage)>=low*(1.-s.drop_target):
            return tree,warm,phases
        return tree,least_mass(tree,dc,phases,s),phases
    p=requirements(s,phases,'run',low)
    # Initial currents omit cable drop on the DC side. Then increase the
    # cross section to account for it and for the assumed terminal ripple.
    initial=tree.solve(low,[0.]*len(dc),[0.]*(len(dc)-s.axes)+[r[0] for r in p])
    dc=[replace(x,gauge=choose(s,abs(i)*s.ripple)) for x,i in zip(dc,initial.amps)]
    # This set only increases area and terminates even at a grade discontinuity.
    for _ in range(len(CABLE)*3):
        _,f=evaluate(tree,dc,phases,s,'run',low)
        new=[replace(e,gauge=max(e.gauge,choose(s,abs(i)*s.ripple))) for e,i in zip(dc,f.amps)]
        if new==dc:
            return tree,dc,phases
        dc=new
    raise ValueError('Cable sizing iteration')


def assess(layout,s,sized,event,v):
    tree,dc,phases=sized
    points,flow=evaluate(tree,dc,phases,s,event,v)
    dcc=sum(2*i*i*e.contacts*s.contact for i,e in zip(flow.amps,dc))
    dcl=sum(flow.watts)-dcc
    ac=sum(p[1] for p in points)
    acl=sum(p[2] for p in points)
    heat=sum(p[3] for p in points)
    motor=sum(p[4] for p in points)
    ends=flow.voltage[-s.axes:]
    drop=max(abs(u-v) for u in ends)/v
    margin=min(u-p[5] for u,p in zip(ends,points))
    excess=min(p[6] for p in points)
    need(abs(flow.source_w-(dcl+dcc+ac+acl+heat+motor))<1.e-6,'Installed loss check')
    return rounded(dict(topology=layout,axes=s.axes,mix=s.group,length_m=s.length,gear=s.gear,
        source_V=v,event=event,source_W=flow.source_w,source_A=flow.amps[0],
        low_drive_V=min(ends),high_drive_V=max(ends),worst_deviation_pct=100*drop,
        wire_dc_W=dcl,terminal_dc_W=dcc,wire_phase_W=ac,terminal_phase_W=acl,
        harness_W=dcl+dcc+ac+acl,controller_W=heat,motor_W=motor,
        phase_voltage_margin_DC_V=margin,min_transfer_margin_W=excess,
        screen='outside' if min(margin,excess,s.drop_target-drop)<0 else 'steady electrical only',
        peak_branch_A=max(abs(i) for i in flow.amps[-s.axes:]),iterations=flow.iterations))


def label(values):
    return '/'.join(f'{v:g}' for v in sorted(set(values)))


def report(layout,s):
    sized=size(layout,s)
    tree,dc,phases=sized
    low,mid,high=s.supply
    small={k:assess(layout,s,sized,k,low) for k in ('run','peak','hold')}
    run=small['run']
    peak=small['peak']
    # c1 loss fit ends at 48 V. Do not extrapolate its high-pack point.
    brake=assess(layout,s,sized,'brake',high) if high<=48 or 'P' not in s.jobs else None
    w=dc+phases
    return rounded(dict(topology=layout,axes=s.axes,mix=s.group,gear=s.gear,cells=s.cells,
        length_m=s.length,H_hz=s.hz,constrain_peak=s.equal_drop,h_W_m2K=s.h,terminal_factor=s.contact,ripple_factor=s.ripple,oversize=s.oversize,
        trunk_mm2=dc[0].area,shared_mm2=label(x.area for x in dc[1:-s.axes]),
        branch_H_mm2=label(e.area for e,k in zip(dc[-s.axes:],s.jobs) if k=='H'),
        phases_H_mm2=label(e.area for e,k in zip(phases,s.jobs) if k=='H'),
        mass_dc_g=sum(e.grams for e in dc),mass_phase_g=sum(e.grams for e in phases),
        mass_power_g=sum(e.grams for e in w),power_wire_USD=sum(e.usd for e in w),
        dc_length_after_hub_m=s.length-phases[0].length,
        phase_length_m=phases[0].length,
        low_run_V=low,run_harness_W=run['harness_W'],hold_harness_W=small['hold']['harness_W'],
        run_source_A=run['source_A'],run_source_W=run['source_W'],run_drop_pct=run['worst_deviation_pct'],
        run_verdict=run['screen'],peak_harness_W=peak['harness_W'],peak_source_A=peak['source_A'],
        peak_drop_pct=peak['worst_deviation_pct'],peak_voltage_margin_V=peak['phase_voltage_margin_DC_V'],
        peak_verdict=peak['screen'],regen_bus_V=brake['high_drive_V'] if brake else '',
        returned_A=-brake['source_A'] if brake else '',returned_W=-brake['source_W'] if brake else '',
        upper_pack='steady only' if brake else 'unsupported c1 above 48 V',
        individual_axis_feeds=s.axes,shared_four_axis_feeds=len(dc)-s.axes-1))

def sweep():
    base=Setting()
    for n in (24,48):
        for cells in PACKS:
            for gear in (8,12):
                s=replace(base,axes=n,cells=cells,gear=gear)
                yield 'voltage',s
                yield 'same frequency',replace(s,fixed_hz=24000)
                if cells==8:
                    for h in (4.,16.):
                        yield 'air',replace(s,h=h)
                    for scale in (.5,2.):
                        yield 'contacts',replace(s,contact=scale)
                    for length in (.45,.9,1.8,2.7):
                        yield 'reach',replace(s,length=length)
                    for group in ('half','heavy'):
                        yield 'job mix',replace(s,group=group)
                    yield 'heat alone',replace(s,equal_drop=False)
                    yield 'ripple screen',replace(s,ripple=1.25)
                    yield 'tighten drop',replace(s,drop_target=.03)
                    yield 'larger conductors',replace(s,oversize=1)


def tree_info():
    for layout in LAYOUT:
        s=Setting()
        tree,dc,phases=size(layout,s)
        test,run=evaluate(tree,dc,phases,s,'run',s.supply[0])
        _,peak=evaluate(tree,dc,phases,s,'peak',s.supply[0])
        for i,e in enumerate(dc+phases):
            supply=i<len(dc)
            if supply:
                p=tree.parent[i]
                name='pack' if p==-1 else dc[p].name
                current=run.amps[i]
                high=peak.amps[i]
                rms=current
            else:
                name=dc[i-s.axes].name
                key=s.jobs[i-len(dc)]
                current=demand(key,'run',s.gear)[0]
                high=demand(key,'peak',s.gear)[0]
                rms=current/math.sqrt(2)
            yield rounded(dict(layout=layout,name=e.name,origin=name,conductors=e.wires,
                 length_m=e.length,area_mm2=e.area,grams=e.grams,cost_usd=e.usd,
                 resistance_ohm_per_leg=e.R(s),terminal_ohm_per_leg=e.contacts*s.contact,
                 sizing_A_per_leg=current,run_A_rms=rms,peak_A_per_leg=high,
                 modeled_Wm=current**2*resist(s,e.gauge),budget_Wm=guide(s,e.gauge),
                 run_wire_W=e.wires*e.length*resist(s,e.gauge)*rms**2,
                 run_contacts_W=e.wires*e.contacts*s.contact*rms**2))


def verify(record=False):
    cases=[]
    missed=[]
    for label_,s in sweep():
        for layout in LAYOUT:
            try:
                r=report(layout,s)
                cases.append(dict(study=label_,drop_fraction=s.drop_target,**r))
                if s.equal_drop:
                    need(r['peak_drop_pct']<=100*s.drop_target+1.e-6,'Bound violated')
            except WireLimit as err:
                missed.append(dict(study=label_,layout=layout,axes=s.axes,gear=s.gear,
                                    cells=s.cells,mix=s.group,length_m=s.length,h=s.h,reason=str(err)))
    base=Setting()
    events=[]
    for layout in LAYOUT:
        sized=size(layout,base)
        events.extend(assess(layout,base,sized,event,v) for v in base.supply for event in EVENTS)
    wires=list(tree_info())
    for layout in LAYOUT:
        subtotal=sum(w['run_wire_W']+w['run_contacts_W'] for w in wires if w['layout']==layout)
        r=next(r for r in events if r['topology']==layout and r['event']=='run' and
               r['source_V']==base.supply[0])
        need(abs(r['harness_W']-subtotal)<1e-4,'Per-edge loss reconciliation')
    for name,rows in [('wire',wires),('routes',cases),('wiring-events',events),
                      ('wire-unsupported',missed)]:
        save(EVIDENCE/(name+'.csv'),tab(rows),record)
    info=dict(covered=len(cases),unsupported=len(missed),events=len(events),
              scope='Radial DC only, no power or ampacity approval',baseline=base.__dict__,
              sources={p.name:digest(p) for p in [HERE/f for f in
                        ('harness.py','feed.py','commercial.py','actuator.py')]+[PROFILES,WIRE,OUT]})
    save(EVIDENCE/'wire.json',canonical(info),record)
    print(len(cases),'wiring estimates,',len(missed),'outside conductor list and',len(events),'load flows')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    verify(ap.parse_args().record)
