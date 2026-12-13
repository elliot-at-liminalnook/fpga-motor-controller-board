"""Offline precharge feasibility. No switch commands or device ratings."""
from math import exp,log,isclose
from itertools import product
from energy import precharge
from protection import precharge as decision
from cases import check
import csv,sys

class Qualification:
    """One bounded offline qualification attempt. A trip destroys prior proof."""
    def __init__(self,timeout_us):
        if type(timeout_us) is not int or timeout_us<=0:raise ValueError('timeout')
        self.timeout=timeout_us
        self.start=self.last=None
        self.previous=True
        self.matched=False
        self.state='lock'

    def step(self,now,manual,pack,link,current,**conditions):
        fresh=manual is True and self.previous is False
        self.previous=manual
        valid=type(now) is int and 0<=now<1<<64 and (self.last is None or now>self.last)
        if valid:self.last=now
        outcome=decision(pack,link,current,**conditions)
        if (not valid or type(manual) is not bool or outcome=='lock'
            or (self.start is not None and self.state!='qualified' and now-self.start>=self.timeout)
            or (outcome=='qualified' and not self.matched)
            or (self.matched and outcome=='precharge')
            or (self.state=='qualified' and outcome!='qualified')):
            self.state='lock'
            self.matched=False
            self.start=None
            self.previous=True
        elif self.start is not None or fresh:
            if self.start is None:self.start=now
            self.matched=outcome in ('confirm','qualified')
            self.state=outcome
        return self.state

def regression():
    for fault in ('brownout','reverse','time','proof','weld','fuse','missing'):
        q=Qualification(100)
        check(q.step(0,True,48,0,0)=='lock','held start')
        q.step(1,False,48,0,0)
        check(q.step(2,True,48,0,0)=='precharge','fresh attempt')
        check(q.step(45,False,48,47.9,1)=='confirm','match')
        check(q.step(46,False,48,47.9,0,complete=True)=='qualified','contact proof')
        args=dict(now=47,manual=False,pack=48,link=47.9,current=0,complete=True)
        args.update({'brownout':dict(link=30),'reverse':dict(pack=40),'time':dict(now=44),
                     'proof':dict(complete=False),'weld':dict(welded=True),
                     'fuse':dict(fuse=False),'missing':dict(current=None)}[fault])
        check(q.step(**args)=='lock','revoke '+fault)
        check(q.step(48,True,48,48,0,complete=True)=='lock','stale proof')
    q=Qualification(100)
    q.step(0,False,48,0,0)
    q.step(1,True,48,0,0)
    check(q.step(101,False,48,48,0)=='lock','late match')
    check(q.step(102,True,48,48,0)=='lock','held after timeout')
    q.step(103,False,48,48,0)
    check(q.step(104,True,48,48,0)=='confirm','restart after fault')

def passive(n,load,r,pack=50.4):
    cap=.00173*n
    t=precharge(n,load,r=r,v=pack)
    start=pack/r
    matched=pack-.5
    initial=decision(pack,0,start)
    if t is None:return start,None,None,initial,'unreachable'
    # I(t) = bias + exponential term. Integral of I^2 R compared with source work.
    bias=n*load
    a=start-bias
    tau=r*cap
    z=exp(-t/tau)
    heat=r*(bias*bias*t+2*bias*a*tau*(1-z)+a*a*tau/2*(1-z*z))
    source=pack*(cap*matched+bias*t)
    aux=bias*(pack-bias*r)*(t-tau*(1-z))
    check(isclose(source,aux+heat+cap*matched**2/2,rel_tol=1e-10),'passive energy')
    check(isclose((pack-bias*r)*(1-z),matched,abs_tol=1e-10),'match')
    return start,t,heat,initial,decision(pack,matched,.5/r,complete=True)

def limited(n,load,limit=1.9,pack=50.4):
    # Linear ideal pass regulator with no dropout, not a switching converter.
    cap=.00173*n
    slope=(limit-n*load)/cap
    initial=decision(pack,0,limit)
    if slope<=0:return limit,None,None,initial,'unreachable'
    t=(pack-.5)/slope
    mean=.5*(pack-.5)
    heat=limit*(pack-mean)*t
    check(isclose(pack*limit*t,heat+cap*2*mean**2+n*load*mean*t,rel_tol=1e-10),'active energy')
    return limit,t,heat,initial,decision(pack,pack-.5,limit,complete=True)

def sweep():
    regression()
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('nodes load_A_each candidate peak_A seconds resistor_or_pass_J initial_state match_state feasible_model'.split())
    for n,load in product((1,12,24),(0,.0005,.075)):
        for r in (4.7,25.65,27,28.35,None):
            start,t,heat,initial,end=limited(n,load) if r is None else passive(n,load,r)
            ok=initial=='precharge' and end=='qualified'
            if r==4.7:check(not ok,'existing current conflict')
            if r==27 and load==.075:check(t is None,'startup loads')
            if r is not None and r>=25.65 and not load:check(ok,'delayed auxiliaries')
            w.writerow([n,load,r if r is not None else 'linear',start,t,heat,initial,end,ok])
if __name__=='__main__':sweep()
