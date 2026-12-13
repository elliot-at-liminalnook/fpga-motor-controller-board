"""Offline two-axis thermal allocation. No change to any operating current limit."""
from math import exp, isclose, log
from itertools import product
from dataclasses import dataclass
import csv,sys
from cases import H,kt,check
from energy import thermal
from control import valid_sample

@dataclass(frozen=True)
class Model:
    cooling:float
    r_factor:float
    plate_s:float
    local_s:float
    ambient:float=45.
    switching_W_A:float=.05
    # Portion of the per-axis switching allowance at the hottest device.
    # The original reference put all switching loss on the common plate.
    local_switch_W_A:float=0.

    def __post_init__(self):
        if not (all(valid_sample(x) for x in (self.cooling,self.r_factor,self.ambient,self.local_s,
                                                self.plate_s,self.switching_W_A,self.local_switch_W_A))
                and 0<=self.local_switch_W_A<=self.switching_W_A
                and self.cooling>0 and self.r_factor>0 and 0<self.local_s<self.plate_s):
            raise ValueError('unsupported thermal network')

    def target(self,current):
        # Same steady estimates as energy.py at the highest-loss rotor alignment.
        fet=H['fet']*self.r_factor
        total=2+sum(1.5*i*i*(fet+H['shunt'])+self.switching_W_A*i for i in current)
        return (self.ambient+self.cooling*total,*(3*fet*i*i+3*self.local_switch_W_A*i for i in current))

    def forecast(self,state,current,dt):
        target=self.target(current)
        nxt=tuple(b+(a-b)*exp(-dt/t) for a,b,t in zip(state,target,
                  (self.plate_s,self.local_s,self.local_s),strict=True))
        # Separate maxima also bound a hot local path cooling on a warming plate.
        upper=max(state[0],nxt[0])+max(*state[1:],*nxt[1:])
        return nxt,upper

    def hold_peak(self,state,minimum,dt=None,nxt=None):
        # Maximize T_plate + T_local over indefinite constant holding current.
        # In these trials the plate pole is slower. Only a cooling plate with
        # a still-warming junction can have an interior maximum.
        end=minimum if dt is None else nxt
        peak=max(state[0]+max(state[1:]),end[0]+max(end[1:]))
        plate=state[0]-minimum[0]
        if plate<=0:return peak
        for local,target in zip(state[1:],minimum[1:]):
            ratio=(target-local)*self.plate_s/(plate*self.local_s)
            if ratio>1:
                t=log(ratio)/(1/self.local_s-1/self.plate_s)
                if dt is not None and t>=dt:continue
                peak=max(peak,minimum[0]+target+plate*exp(-t/self.plate_s)
                         +(local-target)*exp(-t/self.local_s))
        return peak

def schedule(model,state,request,floor,dt,reserve=True):
    # Always decline invalid or unsupported inputs. This is an allocation study only.
    if (not isinstance(model,Model) or type(reserve) is not bool or not valid_sample(dt)
        or not 0<dt<=.01 or any(type(x) not in (tuple,list) for x in (request,floor,state))
        or len(request)!=2 or len(floor)!=2 or len(state)!=3
        or not all(map(valid_sample,(*state,*request,*floor)))
        or min(state[1:])<0 or state[0]<model.ambient
        or not all(0<=a<=b<=H['peak'] for a,b in zip(floor,request))):
        return None
    minimum=model.target(floor)
    def allowed(x):
        nxt,bound=model.forecast(state,x,dt)
        if not reserve:return bound<=110
        if bound>110 and model.hold_peak(state,model.target(x),dt,nxt)>110:return False
        return model.hold_peak(nxt,minimum)<=110
    if not allowed(floor):return None
    if allowed(request):return tuple(request)
    # Preserve the declared holding floor and proportionally share remaining requests.
    def trial(s):return tuple(a+s*(b-a) for a,b in zip(floor,request))
    lo,hi=0.,1.
    for _ in range(18):
        mid=(lo+hi)/2
        if allowed(trial(mid)):lo=mid
        else:hi=mid
    return trial(lo)

def profile(model,start,pattern,policy,dt):
    adaptive=policy!="open_loop"
    state=(start,0.,0.)
    peak=start
    full=amp_s=wire=0.
    below=0.
    min_A=60.
    first=None
    hold=9/kt(H)
    for j in range(round(10/dt)):
        t=j*dt
        active=j%round(1/dt)<round(.24/dt)
        primary=60 if active else 30
        other={'shared':primary,'holding':hold,'idle':0}[pattern]
        request=(primary,other)
        floor=(hold,hold if other else 0.)
        choice=schedule(model,state,request,floor,dt,policy=="reserve") if adaptive else request
        if choice is None:return dict(status='support_required',peak_C=peak,first_s=first,exit_s=t)
        before=state
        state,bound=model.forecast(state,choice,dt)
        hot=model.hold_peak(before,model.target(choice),dt,state)
        if policy=='reserve':
            bound=hot
            check(model.hold_peak(state,model.target(floor))<=110,'holding budget')
        peak=max(peak,hot)
        if adaptive:check(bound<=110 and all(a<=b<=c for a,b,c in zip(floor,choice,request)),'allocation')
        if first is None and (choice[0]<primary or hot>110):first=t
        full+=dt if choice[0]==60 else 0
        below+=dt if choice[0]<30 else 0
        amp_s+=dt*choice[0]
        min_A=min(min_A,choice[0])
        wire+=dt*1.5*H['R']*sum(i*i for i in choice)
    return dict(status='over' if peak>110 else 'modeled',peak_C=peak,first_s=first,
                full_s=full,mean_A=amp_s/10,min_A=min_A,below30_s=below,winding_J=wire)

def run():
    check(isclose(thermal(H,0,0,2,45,30),sum(Model(2,1,2,.1).target((30,30))[:2])),'steady check')
    m=Model(5,1,2,.1)
    check(schedule(m,(111,0,0),(60,60),(15,15),.005) is None,'cannot preserve floor')
    check(schedule(m,(float('nan'),0,0),(30,30),(0,0),.005) is None,'measurement loss')
    floor=(15.625,15.625)
    state=(105,0.,0.)
    analytic=m.hold_peak(state,m.target(floor))
    sampled=max(sum(m.forecast(state,floor,j*.001)[0][:2]) for j in range(5000))
    check(analytic>105 and 0<=analytic-sampled<.0001,'interior maximum')
    keys='cooling resistance_factor plate_s local_s start_C peer policy status peak_C first_s exit_s full_s mean_A min_A below30_s winding_J step_diff_C step_diff_A'.split()
    w=csv.DictWriter(sys.stdout,fieldnames=keys,lineterminator='\n')
    w.writeheader()
    for c,r,(tp,tj),start,peer,policy in product((1,2,5),(1,1.4),((2,.1),(8,.5)),(45,105),
                                                 ('shared','holding','idle'),('open_loop','reactive','reserve')):
        m=Model(c,r,tp,tj)
        coarse=profile(m,start,peer,policy,.005)
        fine=profile(m,start,peer,policy,.0025)
        check(coarse['status']==fine['status'],'refinement changes result')
        row=dict(zip(keys[:7],(c,r,tp,tj,start,peer,policy),strict=True))
        row.update(fine)
        row['step_diff_C']=abs(fine['peak_C']-coarse['peak_C'])
        if 'mean_A' in fine:row['step_diff_A']=abs(fine['mean_A']-coarse['mean_A'])
        check(row['step_diff_C']<.01 and row.get('step_diff_A',0)<.05,'refinement spread')
        w.writerow(row)
if __name__=='__main__':run()
