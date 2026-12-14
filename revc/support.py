"""Screen an independent spring brake at the motor or output. No powered credit."""
from dataclasses import dataclass,replace,asdict
import csv
import argparse
from math import degrees,radians,sqrt,tau,inf,isfinite
from .held import HERE,ROOT,EVIDENCE,need,canonical,digest
from .actuator import PROF,PROFILES
from .baseline import tab,save,rounded

TABLE=HERE/'reference/brakes.csv'
SOURCES={'mayr-8980':'dc3f68be8f11b4ef16c389e8177fdf43be803cbf97cd049cd709865df4cfb3f4',
         'mayr-8981':'2659aa7161921795633809f8bcea0b64e9058699fb420001f98ba9c06af3c078',
         'mayr-static':'dada4ef99dd46b9672f90def89c8f64b3ced1a5a64c844a2c3e3fdf60e9f701f'}
BRAKES={int(r['size']):{k:float(x) for k,x in r.items()} for r in csv.DictReader(TABLE.read_text().splitlines())}


@dataclass(frozen=True)
class Stop:
    angle:float
    time:float
    brake_J:float
    speed:float


def arrest(J,load,speed,brake,delay,ramp):
    """Closed form, constant worst-direction load and linear brake buildup.

    No credit for electrical torque. Coulomb friction can stick after arrest.
    Positive initial speed is in the same direction as the net load.
    """
    need(J>0. and min(load,speed,brake,delay,ramp)>=0.,'Nonnegative stop parameters')
    if brake<=load:
        return Stop(inf,inf,inf,inf)
    if load==0. and speed==0.:
        return Stop(0.,0.,0.,0.)
    a=load/J
    b=brake/J
    contact=speed+a*delay
    angle=speed*delay+.5*a*delay**2
    peak=contact+.5*a*a*ramp/b
    # During application: w(t)=w_contact+a*t-b*t^2/(2*ramp).
    use=min(ramp,(a*ramp+sqrt((a*ramp)**2+2.*b*contact*ramp))/b)
    end=contact
    if use>0.:
        angle+=use*(contact+.5*a*use-b*use*use/(6.*ramp))
        end=max(0.,contact+use*(a-.5*b*use/ramp))
    # Once closed the net retarding torque is brake minus load.
    angle+=.5*end*end/(b-a)
    return Stop(angle,delay+use+end/(b-a),.5*J*speed**2+load*angle,peak)


def speed_bound(J,load,brake,delay,ramp,travel):
    # Upper speed for this trial alone, including the response delay.
    if arrest(J,load,0.,brake,delay,ramp).angle>travel:
        return None
    lo=0.
    hi=sqrt(2.*travel*(brake-load)/J)
    for _ in range(45):
        mid=(lo+hi)/2.
        if arrest(J,load,mid,brake,delay,ramp).angle>travel:
            hi=mid
        else:
            lo=mid
    return lo


@dataclass(frozen=True)
class Case:
    size:int=80
    gear:int=8
    job:str='H'
    gravity:float=17.28
    balance:float=0.
    initial:float=0.
    variant:str='dc'
    delay_ms:float=0.
    time_scale:float=1.
    hot:float=.9
    rotor_share:float=.1
    output_fraction:float=1.
    disconnected:bool=False
    output:bool=False
    preload:bool=False

    @property
    def f(self):
        return BRAKES[self.size]

    @property
    def ratio(self):
        return 1. if self.output else self.gear

    @property
    def load(self):
        return abs(self.gravity-self.balance)

    def __post_init__(self):
        need(0.<self.rotor_share<1. and 0.<self.output_fraction<=1.
             and self.gear>0 and self.variant in ('dc','slow') and self.size in BRAKES
             and min(self.initial,self.gravity,self.balance,self.delay_ms)>=0.
             and min(self.time_scale,self.hot)>0. and not (self.initial and self.preload),
             'Invalid brake trial')

    @property
    def Jo(self):
        return (PROF[self.job]['inertia']*(1.-self.rotor_share)*self.output_fraction
                +(self.f['J_micro']*1e-6 if self.output else 0.))

    @property
    def Jr(self):
        p=PROF[self.job]
        return (p['inertia']*self.rotor_share*(self.gear/p['gear'])**2
                +(0. if self.output else self.f['J_micro']*1e-6*self.ratio**2))

    @property
    def inertia(self):
        return self.Jo+(0. if self.disconnected else self.Jr)

    def capacities(self):
        # Rigid gear, lossless transmission. No credit for gear drag.
        start=t90=0.
        if not self.preload:
            start=(self.f[self.variant+'10_ms']*self.time_scale+self.delay_ms)*.001
            t90=(self.f[self.variant+'90_ms']*self.time_scale+self.delay_ms)*.001
        ramp=(t90-start)/.8
        delay=start-ramp*.1
        rated=self.f['nominal_Nm']*self.ratio
        if self.disconnected and not self.output:
            rated=0.
        rpm_upper=(self.initial+(delay+ramp)*self.load/self.inertia)*self.ratio*60/tau
        derate=1. if rpm_upper<self.f['first_rpm'] else (.85 if rpm_upper<self.f['second_rpm'] else .70)
        dynamic=0. if rpm_upper>self.f['max_rpm'] else rated*self.hot*derate
        return rated*self.hot,dynamic,delay,ramp,rpm_upper

    def result(self):
        static,dynamic,delay,ramp,rpm_upper=self.capacities()
        x=arrest(self.inertia,self.load,self.initial,dynamic,delay,ramp)
        finite=isfinite(x.angle)
        if not finite:
            outcome='hold capacity absent' if static<=self.load else 'dynamic screen unavailable'
        elif x.brake_J>self.f['work_J']:
            outcome='above work screen'
        elif x.angle>radians(1.):
            outcome='beyond trial degree'
        else:
            outcome='inside trial only'
        # Evaluate the one degree comparison at a consistent speed tier.
        w=None if self.preload else speed_bound(self.inertia,self.load,dynamic,delay,ramp,radians(1.))
        if w is not None and (rpm_upper>=self.f['first_rpm'] or (w+(delay+ramp)*self.load/self.inertia)*self.ratio*60/tau>=self.f['first_rpm']):
            w=None
        return rounded(dict(**asdict(self),series='Classic' if self.size>=120 else 'Cobot',residual_Nm=self.load,outward=self.balance>self.gravity,
            inertia_kgm2=self.inertia,ceiling_rpm_until_full=rpm_upper,torque_start_ms=delay*1e3,
            full_ms=(delay+ramp)*1e3,static_Nm=static,dynamic_Nm=dynamic,
            static_trial_headroom_Nm=static-1.25*1.30*self.load,
            static_test_low_Nm=1.30*self.load,static_test_high_Nm=static/1.25,
            static_test_angle_excl_play_deg=5./self.ratio,
            ideal_stop_deg=degrees(.5*self.inertia*self.initial**2/(dynamic-self.load)) if dynamic>self.load else '',
            stop_deg=degrees(x.angle) if finite else '',stop_ms=x.time*1e3 if finite else '',
            friction_J=x.brake_J if finite else '',single_event_limit_J=self.f['work_J'],
            bound_1deg_rad_s=w if w is not None else '',holding_margin_Nm=static-self.load,
            comparison=outcome,mass_g=self.f['mass_g'],release_W=self.f['pull_W'],
            overexcite_J=self.f['pull_W']*self.f['pull_ms']*.001,open_W=self.f['open_W']))


def cases():
    for job,gear,load in [('H',8,17.28),('H',12,17.28),('arm',8,3.2)]:
        for size in BRAKES:
            c=Case(job=job,size=size,gear=gear,gravity=load)
            if size>=120:
                for broken in (False,True):
                    a=replace(c,output=True,disconnected=broken)
                    yield 'output already supporting',replace(a,preload=True)
                    yield 'output from rest',a
                    yield 'output in motion',replace(a,initial=float(PROF[job]['speed']))
                    yield 'output late',replace(a,delay_ms=3.,time_scale=1.2)
                continue
            yield 'already supporting',replace(c,preload=True)
            yield 'broken shaft',replace(c,disconnected=True)
            yield 'output mounting',replace(c,disconnected=True,output=True)
            for speed in (0.,1.,float(PROF[job]['speed'])):
                a=replace(c,initial=speed)
                yield 'open',a
                yield 'slower switching',replace(a,variant='slow')
                yield 'hotter',replace(a,hot=.7)
                yield 'upper reaction',replace(a,hot=1.75)
                yield 'balanced',replace(a,balance=load*.5)
                yield 'reversed',replace(a,gravity=0.,balance=load*.5)
                yield 'payload removed',replace(a,gravity=0.,balance=load*.5,output_fraction=.5)
                for delay in (0.,3.,5.):
                    late=replace(a,delay_ms=delay,time_scale=1.2)
                    yield 'late',late
                    yield 'late weak spring',replace(late,balance=.45*load)
                    yield 'late strong unloaded',replace(late,balance=.55*load,gravity=0.,output_fraction=.5)


def travel(c):
    _,dynamic,delay,ramp,_=c.capacities()
    return degrees(arrest(c.inertia,c.load,c.initial,dynamic,delay,ramp).angle)


def optimal(c,empty,low=0.,tolerance=.10):
    """Minimize maximum drop across loading endpoints and spring tolerance."""
    need(c.gravity>low>=0. and 0<=tolerance<1.,'Balance endpoints')
    def worst(setting):
        return (travel(replace(c,balance=(1.-tolerance)*setting)),
                travel(replace(c,balance=(1.+tolerance)*setting,gravity=low,output_fraction=empty)))
    lo,hi=low/(1+tolerance),c.gravity/(1-tolerance)
    for _ in range(50):
        mid=(lo+hi)*.5
        down,up=worst(mid)
        if down>up:
            lo=mid
        else:
            hi=mid
    down,up=worst(mid)
    return mid,down,up


def balances():
    for base in (Case(),Case(70,12),Case(80,12),Case(100,12),Case(60,8,'arm',3.2)):
        for empty in (1.,.75,.5,.25):
            for tol in (0.,.1):
                for ms,scale in [(0.,1.),(3.,1.2),(5.,1.2)]:
                    c=replace(base,delay_ms=ms,time_scale=scale)
                    setting,down,up=optimal(c,empty,tolerance=tol)
                    need(isfinite(down) and abs(up-down)<1e-7,'No feasible spring search')
                    yield rounded(dict(job=c.job,size=c.size,gear=c.gear,delay_ms=ms,time_scale=scale,
                        max_Nm=c.gravity,unloaded_J_fraction=empty,spring_error=tol,
                        best_spring_Nm=setting,max_deg=max(down,up),down_deg=down,up_deg=up,
                        half_up_deg=travel(replace(c,balance=(1.+tol)*c.gravity*.5,gravity=0.,output_fraction=empty)),
                        bare_deg=travel(c),kg=c.f['mass_g']*.001,open_W=c.f['open_W']))


def catch_bound(J,load,speed,travel_deg,delay_ms,play_deg):
    """Lower bound on resisting torque for the first one-way excursion.

    Full load independent catch at the output, constant gravity. Lost motion
    starts after the contact delay in this comparative test.
    """
    need(J>0 and travel_deg>0 and min(load,speed,delay_ms,play_deg)>=0.,'Scope')
    limit=radians(travel_deg)
    dt=delay_ms*.001
    coast=speed*dt+.5*load*dt**2/J+radians(play_deg)
    energy=.5*J*speed**2+load*limit
    usable=limit-coast
    # Equality means no margin. A linear elastic stop has twice the torque
    # at peak deflection and can give the energy back when it releases.
    return (degrees(coast),energy,energy/usable if usable>0 else inf)


def catches():
    for job,gear in [('H',8),('H',12),('arm',8)]:
        c=Case(job=job,gear=gear,gravity=17.28 if job=='H' else 3.2)
        for state,J in [('connected',c.inertia),('disconnected',c.Jo)]:
            for speed in (0.,1.,float(PROF[job]['speed'])):
                for travel_deg in (1.,5.,15.,45.,90.):
                    for ms in (0.,1.,3.,10.,20.):
                        for gap in (0.,.1,.33):
                            coast,energy,b=catch_bound(J,c.gravity,speed,travel_deg,ms,gap)
                            yield rounded(dict(job=job,gear=gear,state=state,inertia_kgm2=J,gravity_Nm=c.gravity,
                                rad_s=speed,travel_deg=travel_deg,response_ms=ms,lost_motion_deg=gap,
                                before_reaction_deg=coast,energy_to_limit_J=energy,
                                minimum_constant_Nm=b if isfinite(b) else '',
                                minimum_spring_peak_Nm=2*b if isfinite(b) else '',
                                comparison='lower bound only' if isfinite(b) else 'no travel left'))


def verify(record=False,local=False):
    if local:
        for document,sha in SOURCES.items():
            need(sha==digest(ROOT/'docs/datasheets/revc'/(document+'.pdf')),document+' source drift')
    rows=[dict(trial=name,**c.result()) for name,c in cases()]
    search=list(balances())
    save(EVIDENCE/'support.csv',tab(rows),record)
    save(EVIDENCE/'balance.csv',tab(search),record)
    catch=list(catches())
    save(EVIDENCE/'catch.csv',tab(catch),record)
    note=dict(scope='Ideal rigid gear, fixed load, reference braking only. Open holding requirement.',
              source_sha256=SOURCES,inputs={p.name:digest(p) for p in [HERE/'support.py',PROFILES,TABLE]})
    save(EVIDENCE/'support.json',canonical(note),record)
    print(len(rows),'braking cases and',len(search),'balance searches,',len(catch),'output reaction bounds')


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--local',action='store_true')
    opt=ap.parse_args()
    verify(opt.record,opt.local)
