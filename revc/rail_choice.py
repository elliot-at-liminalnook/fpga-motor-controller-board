"""Can a middle voltage reduce installation penalties without sacrificing useful motion?"""
import argparse
import math
from dataclasses import dataclass,replace
from functools import lru_cache
from itertools import product

import numpy as np
from . import actuator, commercial, gate_result, junction
from . import installed_power as ip, population as pop, distribution as dist, harness
from . import island, reservoir as cap, bus_pulses as bp, workshop
from .held import HERE,EVIDENCE,need,canonical,digest,data_hash
from .baseline import save,rounded,tab


@dataclass(frozen=True)
class Window:
    label:str
    series:int
    low:float
    full:float
    trip:float
    budget:float

    def __post_init__(self):
        need(self.series in (8,9,10) and self.low*.95>=22 and
             self.low<self.full<self.trip<self.budget and self.full<=self.series*4.2+1.e-9,'Rail limits')

    @property
    def supply(self):
        return self.low,3.7*self.series,self.full


RAILS=(Window('8',8,23.2,33.6,38.,46.),
       Window('8-floor',8,27.2,33.6,38.,46.),
       Window('9',9,26.1,37.8,42.5,50.),
       Window('9-low-budget',9,26.1,37.8,42.5,46.),
       Window('10-charge',10,29.,38.,43.,50.),
       Window('10',10,29.,42.,47.,55.),
       Window('10-low-budget',10,29.,42.,47.,50.))
LIMITS={v.label:v for v in RAILS}


@dataclass(frozen=True)
class Span(harness.Setting):
    profile:Window=RAILS[0]

    def __post_init__(self):
        super().__post_init__()
        need(self.cells==self.profile.series and self.fixed_hz>0,'Supply profile and rate mismatch')

    @property
    def supply(self):return self.profile.supply


@lru_cache(maxsize=1)
def supply_rows():
    return gate_result.read('supply-pulses')


@lru_cache(maxsize=None)
def current(k,g,minimum,maximum,mesh=720):
    # Use the earlier simulated logic/plant samples only where the supply agrees.
    values=[]
    rails=sorted({round(minimum*.95,5),maximum,*[x for x in range(22,43) if minimum*.95<x<maximum]})
    for load in ('continuous','peak'):
        seen=[]
        for v in rails:
            for movement in (-1,0,1):
                case=bp.job(k,g,v,load,movement)
                seen.append(bp.measure(case,mesh)['capacitor_A'])
        extra=[x['rms28_A'] for x in supply_rows() if x['motor']==k and x['gear']==g and
               minimum*.95-1.e-7<=x['rail']<=maximum+1.e-7 and x['amps']==case.current and x['stop']==-1.]
        values.append(max(seen+extra))
    return tuple(values)


@lru_cache(maxsize=None)
def bank(k,g,window,condition='change',ratio=1.,offset=0.):
    cond=cap.SCENES[condition]
    part=cap.CANS['ZS']
    run,boost=current(k,g,window.low,window.full)
    # The existing job defines the motor and magnetic energy. Override
    # every voltage term explicitly before evaluating this window.
    model=island.Island(k,g,8,latency_us=cond.latency,ratio=ratio)
    trip=window.trip+offset
    need(window.full<trip and window.budget<=part.volts,'Threshold ordering')
    found=None
    for n in range(1,65):
        capacitance=n*part.uF*part.factor*cond.remaining
        esr=part.mohms*cond.resistance/n
        rating=n*part.current/(cond.unequal if n>1 else 1.)
        high=island.envelope(trip,model.emf,capacitance*1.e-6,model.i,model.J,model.dt,esr*.001)
        if high<=window.budget and rating>=run:
            found=n+cond.lost
            break
    return dict(window=window.label,job=k,gear=g,part=part.part,condition=condition,
        speed_ratio=ratio,extra_trip_V=offset,late_V=trip,emf_V=model.emf,hot_rail_V=window.budget,
        continuous_A=run,peak_A=boost,installed=found if found else '',
        energy_J=model.J,sufficient_uF=capacitance if found else '',rating_A=rating if found else '',
        peak_duty=cap.fraction(run,boost,rating) if found else '',
        estimated_V=high if found else '',headroom_V=window.budget-high if found else '',
        status='screen' if found else 'speed' if model.emf>=trip else 'over 64 or voltage')


@dataclass(frozen=True)
class Loadout:
    name:str
    axes:int
    profile:Window
    gear:int
    length:float=1.35
    bank:str='ZS'

    def __post_init__(self):
        need(self.name in ('region','buy') and self.axes in (24,48) and self.gear in (8,12)
             and self.bank=='ZS' and self.length==1.35,'Comparison jobs')

    @property
    def plan(self):return pop.PLANS[self.name]

    @property
    def cells(self):return self.profile.series

    @property
    def wire(self):
        return Span(axes=self.axes,gear=self.gear,cells=self.cells,length=self.length,
                    fixed_hz=self.rate('H'),profile=self.profile)

    def reduction(self,k):return self.gear if k=='H' else actuator.PROF[k]['gear']

    def store(self,k):
        d=bank(k,self.reduction(k),self.profile)
        need(d['installed']!='','No capacitor count')
        return d

    def cooler(self,k):return 'fan_12v' if self.name=='buy' and k=='H' else 'none'

    def rate(self,k):
        if self.name=='region':return 60000
        return 17000 if self.profile.full>40. and k=='H' and self.gear==8 else 15000

    @property
    def brakes(self):return 'motor'

    def brake(self,k):
        return pop.support.BRAKES[pop.SUPPORT[self.brakes][k]] if k!='P' else None

def booked(s,w,effort,low):
    """Reserve upward-rounded branch current at the reduced terminal floor."""
    need(s.profile.low-1.e-9<=low<s.profile.full and 30.<=effort<=60.,'Permission inputs')
    minimum=low*(1.-w.setting.drop_target)
    loads=ip.loads(s,w.phases,'help',dist.REFERENCE,w.setting,effort)
    allowance=[ip.shared_power(s,dist.REFERENCE)/minimum]
    allowance.extend(ip.ceiling(u,minimum,s.profile.full) for u in loads)
    return sum(math.ceil(8.*a) for a in allowance)/8.


def first_floor(s,w,available):
    # Find the first acceptable 0.01 V source floor. At a higher voltage
    # the allowed interval is a subset so each demand ceiling cannot grow.
    low=round(s.profile.low*100)
    high=round(s.profile.full*100)-1
    if booked(s,w,60.,high*.01)>available:return ''
    while low<high:
        m=(low+high)//2
        if booked(s,w,60.,m*.01)>available:low=m+1
        else:high=m
    floor=low*.01
    need(booked(s,w,60.,floor)<=available and (floor<=s.profile.low+1.e-8 or
         booked(s,w,60.,floor-.01)>available),'Minimum release voltage for high effort')
    return floor


def case(s):
    a=dist.REFERENCE
    w=ip.sized(s,a)
    low=s.profile.low
    steady=ip.solve(s,*w.paths(),'run',low,a)[0]
    pulse=ip.solve(s,*w.paths(),'help',low,a)[0]
    peak=ip.solve(s,*w.paths(),'peak',low,a)[0]
    reverse=ip.solve(s,*w.paths(),'brake',s.profile.full,a)[0]
    release=dist.release(s,a,s.axes*2//3)
    reserve=[booked(s,w,i,low) for i in range(30,61)]
    need(all(x<=y for x,y in zip(reserve,reserve[1:])) and
         steady['source_A']<=reserve[0] and pulse['source_A']<=reserve[-1],'Booked current missed actual')
    qty=s.axes//3
    storage=sum(s.store(k)['installed'] for k in pop.JOBS)*qty
    material,_,products=workshop.manufacture(s,1)
    boards=sum(b['lot_total_USD'] for b in material)+sum(d['lot_USD'] for d in products)
    for supply in ((150.,) if s.axes==24 else (150.,300.)):
        usable=math.floor(supply*.95*8)/8.
        allowed=[i for i,x in enumerate(reserve,30) if x<=usable]
        i=max(allowed) if allowed else ''
        actual_phase=i*8./s.gear if allowed else ''
        floor=first_floor(s,w,usable)
        if allowed:
            selected=ip.solve(s,*w.paths(),'help',low,a,i)[0]
            need(selected['source_A']<=reserve[i-30] and selected['headroom_V']>=0.,
                 'Selected state outside electrical envelope')
        yield rounded(dict(window=s.profile.label,implementation=s.name,axes=s.axes,reduction=s.gear,
          low_V=low,full_V=s.profile.full,low_cell_V=low/s.cells,high_cell_V=s.profile.full/s.cells,
          trip_V=s.profile.trip,local_budget_V=s.profile.budget,
          offer_A=supply,available_A=usable,booked_run_A=reserve[0],booked_help_A=reserve[-1],
          assigned_scale_A=i,actual_phase_A=actual_phase,run_A=steady['source_A'],run_W=steady['source_W'],
          full_help_A=pulse['source_A'],all_boost_A=peak['source_A'],all_headroom_V=peak['headroom_V'],
          release_A=release['supply_A'],release_room_V=release['min_for_24V'],
          first_full_V=floor,first_full_per_cell_V=floor/s.cells if floor else '',
          return_A=reverse['source_A'],return_lift_V=reverse['highest_V']-s.profile.full,
          wire_g=w.grams,wire_USD=w.usd,bulk_count=storage,boards_USD=boards,
          wire_and_drives_USD=boards+w.usd,max_path_drop_pct=100*max(w.drop)/low))


def heat(window,gear,hz,ta=40.,fine=False):
    s=Loadout('buy',24,window,gear)
    # Fixed supply during the stationary step, like the earlier buyer screen.
    _,_,phases=harness.groups(s.plan.layout,s.wire)
    ref=ip.loads(s,phases,'peak',dist.REFERENCE,s.wire)[0]
    keep=ip.loads(s,phases,'hold',dist.REFERENCE,s.wire)[0]
    need(ref.k=='H' and keep.k=='H','Heavy channel')
    m=ref.model
    v=window.full
    path=junction.PATH_R['H']+ref.wire+ref.terminal
    board,joints,_=junction.common(m,v,hz,s.cooler('H'),ta,
        np.arange(360)*math.tau/360.,True,keep.i,path)
    jmax=float(joints.max())
    pm=replace(ref,hz=hz)
    motion=pm.motion
    transfer=commercial.power_limit(m,v,hz)-sum(motion[:4])
    headroom=.95*window.low-motion[4]
    ceiling=float(junction.thermal_limit(m,board,jmax))
    hold=(board<=commercial.M[m]['maxTemp'] and jmax<=commercial.M[m]['maxJunctionTemp'] and
          ceiling>=keep.i)
    result=junction.timed(m,v,hz,s.cooler('H'),True,keep.i,ref.i,ta,coupled=True,
         euler=not fine,path=path,angles=720 if fine else 360,dt=.00025 if fine else .001,keep=True)
    last,wave=result if isinstance(result,tuple) else (result,[])
    peak_t=max((x['high_C'] for x in wave),default='')
    top=max((x['sensor_C'] for x in wave),default='')
    passed=bool(hold and transfer>=0. and headroom>=0. and last['state']=='full request'
         and top<=commercial.M[m]['maxTemp'] and peak_t<=commercial.M[m]['maxJunctionTemp'])
    return dict(window=window.label,reduction=gear,hz=hz,ambient_C=ta,min_V=window.low,full_V=v,
          phase_path_mohm=path*1000.,motion_margin_W=transfer,headroom_V=headroom,
          hold=int(hold),hold_board_C=board,hold_hot_C=jmax,
          trim_ms=last['ceiling_first_ms'],end_A=last['delivered_A'],status=last['state'],
          high_C=peak_t,required_A=ref.i,three_screens=int(passed))

def verify(record=False):
    drives=[]
    for name,n,profile,gear in product(('region','buy'),(24,48),RAILS,(8,12)):
        drives.extend(case(Loadout(name,n,profile,gear)))
    stores=[]
    for (k,g),v in product(bp.PROFILES,RAILS):
        for stress,ratio,extra in [('initial',1.,0.),('change',1.,0.),('change',1.,1.),
                 ('missing',1.,0.),('late',1.,0.),('change',2.,0.),('change',4.,0.)]:
            stores.append(rounded(bank(k,g,v,stress,ratio,extra)))
    mesh=[]
    for (k,g),v in product(bp.PROFILES,(LIMITS['9'],LIMITS['10-charge'])):
        a=current(k,g,v.low,v.full)
        b=current(k,g,v.low,v.full,1440)
        d=max(abs(x-y) for x,y in zip(a,b))
        need(d<.001,'Pulse current mesh')
        mesh.append(rounded(dict(window=v.label,motor=k,gear=g,steady_A=a[0],high_A=a[1],
             fine_steady_A=b[0],fine_high_A=b[1],delta_A=d)))
    pulses=[]
    control=gate_result.read('buyer-pulse')
    for v,g,hz,ambient in product((LIMITS[n] for n in ('8','9','10-charge','10')),(8,12),
                                  (15000,17000),(40.,50.)):
        coarse=heat(v,g,hz,ambient)
        fine=heat(v,g,hz,ambient,True)
        def diff(key):
            p=coarse[key]
            q=fine[key]
            need((p=='')==(q==''),'Changed resolution classification')
            return abs(p-q) if p!='' else ''
        need(coarse['three_screens']==fine['three_screens'] and coarse['status']==fine['status']
             and (diff('end_A') or 0.)<.06 and (diff('trim_ms') or 0.)<=1.,'Thermal time step')
        if v.label in ('8','10') and ambient==40.:
            earlier=next(x for x in control if x['job']=='H' and x['placement']=='local_bus'
                      and x['gear']==g and x['cells']==v.series and x['rate_Hz']==hz)
            for k,f in [('motion_margin_W','power_margin_W'),('headroom_V','min_rail_margin_V'),
                        ('end_A','delivered_A'),('hold_hot_C','hold_junction_C'),
                        ('trim_ms','ceiling_first_ms'),('three_screens','both_plus_boost')]:
                need(earlier[f]==coarse[k] or (earlier[f]!='' and coarse[k]!='' and
                     abs(earlier[f]-coarse[k])<=.0001),'Earlier commercial test '+k)
        pulses.append(rounded(dict(**coarse,refined_A=fine['end_A'],refined_trim_ms=fine['trim_ms'],
              delivery_delta_A=diff('end_A'),trim_delta_ms=diff('trim_ms'),high_delta_C=diff('high_C'))))
    need((len(drives),len(stores),len(pulses),len(mesh))==(84,196,32,8),'Rail coverage')
    doc=dict(inputs={k:digest(HERE/k) for k in ('rail_choice.py','commercial.py','distribution.py',
            'population.py','harness.py','reservoir.py','island.py','junction.py','installed_power.py',
            'workshop.py','bus_pulses.py','evidence/supply-pulses.csv','evidence/buyer-pulse.csv',
            'evidence/distribution.json','evidence/economics.json','reference/capacitors.csv')},tables={})
    for name,rows in [('supply',drives),('storage',stores),('commercial',pulses),('mesh',mesh)]:
        body=tab(rows)
        doc['tables'][name]=data_hash(body.encode())
        save(EVIDENCE/f'rail-choice-{name}.csv',body,record)
    save(EVIDENCE/'rail-choice.json',canonical(doc),record)
    print(len(drives),'supply cases,',len(stores),'storage cases,',len(pulses),
          'commercial pulses and',len(mesh),'mesh pairs reproduced')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--record',action='store_true')
    verify(p.parse_args().record)
