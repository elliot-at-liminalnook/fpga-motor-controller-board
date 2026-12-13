"""Counterexample-driven fault model. This code has no physical outputs."""
from dataclasses import dataclass
from itertools import product
from math import exp,isfinite
from cases import check,P,H
from energy import allocate
from control import valid_time,valid_sample

@dataclass
class Permission:
    proved:bool=False
    locked:bool=True
    ready:bool=False
    enabled:bool=False
    previous_manual:bool=True
    previous_arm:bool=True
    def step(self,stop=False,rail=True,trip=False,heartbeat=True,manual=False,arm=False,disarmed=True):
        if any(type(v) is not bool for v in (stop,rail,trip,heartbeat,manual,arm,disarmed)):
            self.locked=self.previous_manual=self.previous_arm=True
            self.proved=self.ready=self.enabled=False
            return False
        clear_edge=manual and not self.previous_manual
        arm_edge=arm and not self.previous_arm
        self.previous_manual,self.previous_arm=manual,arm
        if not rail or trip or not heartbeat or stop:
            self.previous_manual=True
            self.proved=stop and rail and not trip and heartbeat
            self.locked=True
            self.ready=self.enabled=False
        elif self.locked:
            if self.proved and clear_edge and disarmed and not arm:
                self.locked=False
                self.ready=True
                self.proved=False
        elif self.ready and arm_edge and not manual:
            self.enabled=True
            self.ready=False
        return self.enabled

def stress(p,fault_L=None,delay=2.4e-6):
    # Worst alignment positive supply voltage, stationary; ideal supply, room R.
    v=50.4 if p==H else 25.2
    limit=p['span']
    initial=p['peak']
    l=fault_L or p['L']
    r=.01 if fault_L else p['R']
    # Detector threshold 90% of instrument range. This is a sensitivity variable.
    threshold=.9*limit
    peak=threshold+(v/r-threshold)*(1-exp(-delay*r/l))
    bound=threshold+(v-r*threshold)*delay/l
    check(threshold<=peak<=bound+1e-9,'di/dt')
    return dict(initial_A=initial,trip_A=threshold,L_H=l,delay_s=delay,peak_A=peak,
                range_exceeded=peak>=limit,unmeasured_decay=True)

def precharge(vpack,vlink,pack_current,welded=False,overtemp=False,complete=False,
              fuse=True,isolated=True):
    # Decision model. Physical contact feedback is required. Off is a request.
    if (any(type(x) is not bool for x in (welded,overtemp,complete,fuse,isolated))
        or any(type(x) not in (float,int) for x in (vpack,vlink,pack_current))
        or welded or overtemp or not fuse or not isolated or not 24<=vpack<=50.4
        or not 0<=vlink<=vpack or not 0<=pack_current<=2):
        return 'lock'
    if abs(vlink-vpack)>.5:return 'lock' if complete else 'precharge'
    return 'qualified' if complete else 'confirm'

def grant(draw,charge,timestamp,now,request):
    # No valid vector means there is no branch identity to authorize.
    if type(request) not in (list,tuple):return []
    if (not valid_time(now) or not valid_time(timestamp) or not 0<=now-timestamp<5000
        or not all(valid_sample(v) for v in (draw,charge,*request))
        or draw<0 or charge<0):
        return [0.]*len(request)
    take=allocate([max(0,x) for x in request],draw)
    give=allocate([max(0,-x) for x in request],charge)
    return [a-b for a,b in zip(take,give)]

def run():
    cases=0
    for flag,fault in [('stop',True),('trip',True),('rail',False),('heartbeat',False)]:
        for manual,arm in product((False,True),repeat=2):
            s=Permission()
            check(not s.step(manual=True,arm=True),'startup')
            s.step(stop=True)
            s.step()
            s.step(manual=True)
            check(s.step(arm=True),'fresh arm')
            check(not s.step(**{flag:fault},manual=manual,arm=arm),'veto')
            check(not s.step() and not s.step(arm=True),'automatic restart')
            cases+=1
    for field in ('stop','rail','trip','heartbeat','manual','arm','disarmed'):
        malformed=Permission(locked=False,enabled=True)
        check(not malformed.step(**{field:None}) and malformed.locked,'invalid safety input')
    early=Permission()
    early.step(stop=True)
    early.step(manual=True)
    check(not early.step(arm=True),"clear coincident with release")
    held=Permission()
    held.step(stop=True,manual=True)
    held.step(manual=True)
    check(not held.step(arm=True),'held reset during fault')
    for key,value in [('welded',True),('overtemp',True),('fuse',False),('isolated',False)]:
        check(precharge(48,48,0,**{key:value})=='lock','power path')
    check(precharge(50.4,40,0,complete=True)=='lock' and precharge(48,48,0,complete=True)=='qualified','brownout')
    check(precharge(48,2,1)=='precharge','charge')
    for args in ((36,48,0),(48,48,-.1),(48,48,None),(48,48,float('nan'))):
        check(precharge(*args)=='lock','reverse or invalid precharge')
    check(precharge(48,48,0,complete='false')=='lock','unproven completion')
    for n in [1,12,24]:
        for charge in [0,15]:
            for now in [0,4999,5000]:
                r=grant(60,charge,0,now,[1,-5,20,-15]*n)
                check(sum(max(x,0) for x in r)<=60+1e-9 and sum(max(-x,0) for x in r)<=charge+1e-9,'budget')
                if now==5000:check(not any(r),'expiry')
    for bad in (float('nan'),float('inf'),-float('inf'),-1):
        check(grant(bad,1,0,0,[100,-2])==[0,0],'invalid draw')
        check(grant(1,bad,0,0,[100,-2])==[0,0],'invalid regen')
        if not isfinite(bad):
            check(grant(100,100,0,0,[bad,2])==[0,0],'invalid branch')
    for bad in (True,False,None,"0",1<<1024):
        for index in range(6):
            v=[60,15,0,0,1,-2]
            v[index]=bad
            check(grant(*v[:4],v[4:])==[0,0],'malformed grant input')
    for stamp,now in ((-1,0),(0,0.),(1,0),(1<<64,1<<64)):
        check(grant(60,15,stamp,now,[1,-2])==[0,0],'invalid grant clock')
    check(grant(60,15,0,0,None)==[],'missing branch vector')
    check(grant(60,15,0,4999,(1,100,-20))==[1,59,-15],'signed redistribution')
    # 50.4 V recovering to a 40 V link across 30 mOhm under a welded path.
    surge=(50.4-40)/.03
    check(surge>300,'welded recovery')
    # signed power example. 1 ms, 48 V, 2 A and -0.5 A at the branch terminals.
    joules=sum(48*i*.001 for i in [2,-.5])
    check(abs(joules-.072)<1e-12,'sign')
    return dict(fault_sequences=cases,synthetic_weld_A=surge,measured_power=False,
                stress=[stress(p,l,t) for p in [P,H] for l in [None,2e-6] for t in [.4e-6,2.4e-6]])
if __name__=='__main__':print(run())
