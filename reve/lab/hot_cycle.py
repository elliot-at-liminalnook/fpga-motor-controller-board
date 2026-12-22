"""A repeating hold and boost with current at each actual switching edge."""
import argparse
import csv
from dataclasses import dataclass
from itertools import product
from multiprocessing import get_context
import numpy as np
from revc import contact_heat as prior
from . import heat_sweep as h
from .heat_sweep import p,f,m,DT,T,check,EVIDENCE
from .records import ROOT,receipt

SOURCE=ROOT/'revc/evidence/contact-heat-losses.csv'
INPUTS=[*h.INPUTS,h.__file__,__file__,'docs/rev-e/BURSTS-TEST.md',
        SOURCE,prior.__file__,EVIDENCE/'hot.json',EVIDENCE/'hot-parts.csv.gz']
# 54 or 81 electrical turns in half a second with either drive.
MOTION=108.*2.*np.pi/(8.*7.)
DEVICES=[9750,9751,9752,9753,9900,9901,9902,9903]
NAMES=('U_high','V_high','W_high','U_low','V_low','W_low')
COLS=(*NAMES,'card','bank','motor','trace','bridge')
TOOLS=CURVE=None
UNIT=30000


@dataclass
class Cycle:
    high:np.ndarray   # starts at request, includes its initial recovery
    low:np.ndarray    # steady half-second of current at prior effort
    n:int             # number of high samples
    dt:float=T

    @property
    def on(self):return self.dt*self.n

    def verify(self):
        check(0<self.n<=len(self.high) and self.high.shape[1:]==self.low.shape[1:]
              and np.isclose(len(self.low)*self.dt,.5) and len(self.high)%len(self.low)==0
              and self.n%10==0 and np.isfinite(self.high).all() and np.isfinite(self.low).all()
              and self.high.min()>=-1.e-10 and self.low.min()>=-1.e-10,'invalid thermal cycle')
        return self

    def group(self,k):
        def average(x):return np.mean(x.reshape(-1,k,x.shape[1]),axis=1)
        check(len(self.low)%k==0 and self.n%k==0,'non-integer aggregation')
        return Cycle(average(self.high),average(self.low),self.n//k,k*self.dt)

    def mean(self,period):
        gap=period-len(self.high)*self.dt
        check(gap>=-1.e-9,'period shorter than pulse')
        return (self.high.sum(axis=0)*self.dt+gap*self.low.mean(axis=0))/period


def auxiliaries(gear,moving):
    with SOURCE.open() as fp:
        g=[u for u in csv.DictReader(fp) if float(u['local_V'])==42.
          and int(u['gear'])==gear and u['regime']==('moving' if moving else 'hold')]
    check(len(g)==2 and [float(r['amplitude_A'])*gear for r in g]==[240.,480.],'support case')
    y=[float(t['card_W'])-float(t['bridge_W'])-float(t['phase_sensors_trace_W'])for t in g]
    other=float(g[0]['other_cards_gateway_W'])
    check(min(y)>0. and other==float(g[1]['other_cards_gateway_W']),'auxiliary load')
    return (*y,other)


def history(i,gear,moving,on):
    z=h.explicit(p.Load(stage='G',velocity=MOTION if moving else 0.,gear=gear,factor_L=.55,
           plateau=on,hold=.54,down=.03,end=round((2.5 if on>1. else .5)-on-.03,6)))
    x=p.configuration(TOOLS[-1],'confirmation',i,z)
    check(x.d.accepted and x.d.m.pairs==7 and x.d.plant.machine.K==.08,'profile')
    schedule,inputs=p.command(z)
    start,end=schedule['push']
    inputs[end:,3]=30.
    inputs[:,3]*=8./gear
    w,q,audit=m.measure(TOOLS,x,z,inputs)
    b,e=3*start,3*end
    delta=e-b
    check(delta==int(round(on/T)) and b>=UNIT and max(w['peak'])<72.,'outside loss model')
    # Evaluate the nonlinear edge table in small slices to bound peak RAM.
    def power(ix):
        r={k:v[ix]for k,v in q.items()}
        bridge=CURVE.calc(r)
        switch=np.column_stack((bridge.high,bridge.low))
        square=r['mid_A2'].sum(axis=1)/T
        total=(bridge.high+bridge.low+bridge.drive).sum(axis=1)
        trace=square*(f.SENSE+f.TRACE)
        motor=square*h.rated(z)
        return np.column_stack((switch,total+trace,motor,trace,total))
    raw=np.vstack([power(slice(k,k+12000)) for k in range(0,len(q['rising']),12000)])
    a0,a1,other=auxiliaries(gear,moving)
    heat=raw[:,6]+a0
    heat[b:e]+=a1-a0
    # Two equal aligned heavy cards. Neighbor and gateway loads come
    # from the prior installed model. Phase wires and motors are external.
    allheat=np.column_stack((raw[:,:6],heat,2.*heat+other,raw[:,7:]))
    check(np.max(abs(raw[:,7].reshape(-1,3).mean(axis=1)-w['rms_sum']*h.rated(z)))<.001,
          'independent motor dissipation')
    traces=Cycle(allheat[b:],allheat[b-UNIT:b],delta).verify()
    extra=dict(amp=max(w['peak']),start_rad=x.b.initial,high_speed=z.velocity,low_aux=a0,
         high_aux=a1,neighbor=other,hi_torque=np.mean(w['torque'][start:end])*gear*.9,
         lo_torque=np.mean(w['torque'][start-10000:start])*gear*.9,**audit)
    return traces,extra


def jobs():
    for i,gear,movement in product(DEVICES,(8,12),(0,1)):
        yield i,gear,movement,.24
        if i in (9750,9900):yield i,gear,movement,.20
        if i==9750:yield i,gear,movement,2.


def compact(idx,x,width=30):
    z=x.group(width)
    peak=x.high[:,:6].reshape(-1,width,6).max(axis=1)
    base=x.low[:,:6].reshape(-1,width,6).max(axis=1)
    for form,block,top in [('steady',z.low,base),('effort',z.high,peak)]:
        for j,point in enumerate(block):
            yield dict(id=idx,section=form,tick=j,**dict(zip(COLS,point,strict=True)),
                       **dict(zip(['max_'+k for k in NAMES],top[j],strict=True)))


def generate(index):
    idx,(i,gear,movement,on)=index
    trace,data=history(i,gear,movement,on)
    record=dict(id=idx,device=i,gear=gear,motion=movement,on=on,**data)
    for prefix,u in (('boost',trace.high[:trace.n]),('low',trace.low)):
        record.update({prefix+'_'+key:val for key,val in zip(COLS,u.mean(axis=0),strict=True)})
        record[prefix+'_chip']=np.max(u[:,:6].mean(axis=0))
        record[prefix+'_peak']=np.max(u[:,:6])
    return record,list(compact(idx,trace))


def prepare():
    global TOOLS,CURVE
    TOOLS,compile=m.library()
    CURVE=f.Map()
    return compile


def run(record=False,workers=1):
    check(1<=workers<=4,'worker limit')
    out=[];traces=[]
    compile=prepare()
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for n,(row,seq)in enumerate(pool.imap(generate,enumerate(jobs())),1):
            out.append(row);traces.extend(seq)
            print(n,row['boost_motor'],row['boost_chip'],flush=True)
    files=p.cc.write('hot_cycle',[('levels',out,False),('history',traces,True)],record)
    receipt('hot_cycle',INPUTS,dict(compile=compile,count=len(out),traces=len(traces),
        observation_s=T,window_s=30*T,values='W'),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
