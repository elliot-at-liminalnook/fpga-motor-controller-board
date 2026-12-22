"""Challenge a thermal request filter with separate waveform, cooler and sensor models."""
import argparse
import csv
import ctypes as ct
from itertools import product
from multiprocessing import get_context
from functools import lru_cache
import numpy as np
from scipy.signal import lfilter
import scipy
from . import bursts as b
from .bursts import z,c,check,p,EVIDENCE,receipt,build,OUT,T

SRC='reve/lab/thermometer.c'
HISTORY=EVIDENCE/'bursts-units.csv'
EXISTING=EVIDENCE/'bursts.json'
INPUTS=[*b.INPUTS,b.__file__,SRC,'reve/controller/cool.h',HISTORY,EXISTING,
             'docs/rev-e/THERMOMETER-TEST.md',__file__]
MODES=('always','timer','meter')
EVENTS=('ok','blocked','missing','quiet','cold','slow','contact','neighbor','unreported')
POINTS=240
STEP=.50
FAULT=40
AGE=.10
BIAS=-1.   # lower bound of proposed measurement allowance
FN=PREV=None


class State(ct.Structure):
    _fields_=[(k,ct.c_uint32)for k in ('epoch','ready','withdrawn')]


def connect():
    global FN
    FN=ct.CDLL(str(OUT/'bin/thermometer.so')).screen
    FN.argtypes=[ct.POINTER(State),ct.c_uint32,*[ct.c_uint]*5,ct.c_float,ct.POINTER(ct.c_float)]
    FN.restype=ct.c_uint


def library():
    _,meta=build('thermometer',[SRC],c=True,shared=True)
    connect()
    return meta


def query(s,seq,temp,gear,shared,valid=True,age_ms=100,qualified=True):
    top=ct.c_float(0.)
    decision=FN(ct.byref(s),seq,valid,age_ms,qualified,gear,int(shared),temp,ct.byref(top))
    return decision,float(top.value)


def integrate(u,dt,tau):
    return lfilter([-np.expm1(-dt/tau)],[1.,-np.exp(-dt/tau)],u,axis=0)


def initial(u,dt,tau):
    return integrate(u,dt,tau)[-1]/(-np.expm1(-len(u)*dt/tau))


def heating(history,spread=5.):
    # Independent initial condition for the six devices. The preceding
    # low block ends before the request. Retain the preceding high option.
    prev=(history.low,history.high)
    t=(1.+np.arange(len(history.high)))[:,None]*T
    curves={}
    for previous,u in enumerate(prev):
        starts=[initial(u[:,:6],T,r*cap)for r,cap in c.FOSTER['board']]
        for active,v in enumerate(prev):
            level=np.zeros_like(v[:,:6])
            for x,(r,cap) in zip(starts,c.FOSTER['board'],strict=True):
                level+=r*(integrate(v[:,:6],T,r*cap)+x*np.exp(-t/(r*cap)))
            curves[previous,active]={s:np.max(level+s*v[:,:6],axis=1) for s in (spread,8.)}
    return curves


def state_table(energy,bath,observation,extra=0.):
    r,cap,k=bath
    P=energy[:,k]+extra
    seconds=(1.+np.arange(len(P)))*T
    indexes=[len(P)-int(round(AGE/T))-1,-1]
    d=seconds[indexes]
    rate=r*cap
    # The source enters a uniform cooler and a first-order observation
    # of that cooler. Exact responses to constant inputs each carrier.
    body=integrate(P*r,T,rate)
    sensor=integrate(P*r,T,observation)
    coupling=rate/(rate-observation)
    gain=coupling*(np.exp(-d/rate)-np.exp(-d/observation))
    row=(rate*body[indexes]-observation*sensor[indexes])/(rate-observation)
    return dict(input=body,decay=np.exp(-seconds/rate),entry=np.exp(-d/observation),
              indirect=gain,reading=row,low=initial(P*r,T,rate))


def local(block,curve):
    # Plate heating in a block is known once its input class is fixed.
    # Enclose its dependence on the initial condition in 0.5 ms bins.
    k=30
    exact=np.max((curve+block['input']).reshape(-1,k),axis=1)
    decay=block['decay'][::k]
    error=decay-block['decay'][k-1::k]
    return exact,decay,error


def simulation(name,gear,profile,ambient,policy,event,include=False):
    shared=name=='shared'
    s=State()
    previous=0
    initial_temperature=profile('ok',0,0)[0]['low']
    plate=sense=late=initial_temperature
    first_alarm=first_failure=-1
    largest=largest_approved=-1.e3
    high=bad=over=unsafe=0
    next_tick=0
    forecast_delta=-1.e3
    steps=[]
    uncertainty=0.
    count=0
    motor_J=0.
    for i in range(POINTS):
        fault=event if i>=FAULT else 'ok'
        sensor=late+ambient+BIAS
        if i==FAULT:frozen=sensor
        if fault=='quiet':sensor=frozen
        if fault=='cold':sensor-=8.
        allow,pred=query(s,i+0xffffffe0,sensor,gear,shared,valid=fault!='missing')
        if allow==0:
            first_alarm=i
            break
        if policy=='meter':granted=allow==2
        elif policy=='timer':granted=i>=next_tick
        else:granted=True
        if granted:next_tick=i+117
        ix=int(granted)
        q,(base,decay,error),heat=profile(fault,previous,ix)
        above=float(np.max(base+decay*plate))+ambient
        uncertainty=max(uncertainty,float(max(error[0],error[-1])*plate))
        excess=above>c.TARGET
        if excess and first_failure<0:first_failure=i
        over+=int(excess)
        unsafe+=int(excess and granted)
        if granted:
            high+=1
            if allow==2:forecast_delta=max(forecast_delta,above-pred)
            largest_approved=max(largest_approved,above)
            bad+=int(allow!=2)
        largest=max(largest,above)
        if include:
            steps.append(dict(t_s=.5*i,observation=sensor,body=ambient+plate,permission=allow,
              request=ix,prediction=pred,estimate=above,over=int(excess)))
        # The capsule marker for a lost sample is independent of the
        # lagged temperature. No next value enters the current decision.
        late,sense=q['entry']*sense+q['indirect']*plate+q['reading']
        plate=plate*q['decay'][-1]+q['input'][-1]
        previous=ix
        motor_J+=heat
        count+=1
    return dict(available=count,boosts=high,above=over,false_high=unsafe,unbudgeted=bad,
          first_stop=first_alarm,first_hot=first_failure,upper_C=largest,
          maximum_grant_C=largest_approved if high else '',
          max_error_C=forecast_delta if forecast_delta>-999. else '',
          enclosure_K=uncertainty,plate_end_C=plate+ambient,winding_J=motor_J),steps


def configure(history,gear,name,curves):
    r,cap,k=b.BATHS[name]
    area=name=='shared'

    @lru_cache(None)
    def plate(tag,active):
        duty=history.high if active else history.low
        extra=(80. if tag=='unreported' else 0.)
        if area and tag=='neighbor':
            # Repeated extra work on the neighbor even on declined steps.
            # The load is capped by two high cards and their gateway.
            duty=duty.copy()
            duty[:,k]+=np.maximum(0.,history.high[:,6]-duty[:,6])
        effective=(1.e8 if tag in ('blocked','quiet','cold','slow') else r,cap,k)
        return state_table(duty,effective,3. if tag=='slow' else .2,extra)

    @lru_cache(None)
    def profile(event,old,new):
        pair=plate(event if event in ('blocked','quiet','cold','slow','neighbor','unreported')
                      else 'ok',new)
        series=local(pair,curves[old,new][8. if event=='contact' else 5.])
        heat=(history.high if new else history.low)[:,8].sum()*T
        return pair,series,heat

    return profile


def bounds(history,gear):
    values=history.high
    peak=float(values[:,:6].max())
    quiet=float(history.low[:,:6].max())
    bank=float(values[:,7].reshape(-1,30).mean(axis=1).max())
    card=float(values[:,6].reshape(-1,30).mean(axis=1).max())
    pmax,normal,local_w,bank_w=(6.4,1.8,34.,79.) if gear==8 else (3.1,1.,19.,49.)
    error=b.continuous_peak('board',pmax,T)
    return dict(peak=peak,steady=quiet,bank=bank,card=card,logic=int(peak<=pmax and
         quiet<=normal and card<=local_w and bank<=bank_w and error<.2),bound_K=error)


def validation(profile,name,prev):
    plate,power,_=profile('ok',1,1)
    initial=plate['low']
    y,decay,error=power
    top=np.max(y+decay*initial)+50.
    return dict(known=prev,thermal=top,delta=top-prev,width=error.max()*initial)


def test(job):
    i,gear,motion=job
    key=dict(device=i,gear=gear,motion=motion)
    h,data=z.history(i,gear,motion,.24)
    out=bounds(h,gear)
    curves=heating(h)
    cases=[];traces=[];verifications=[]
    for mount in b.BATHS:
        config=configure(h,gear,mount,curves)
        if i<9920:
            earlier=PREV[i,gear,motion,mount]
            verifications.append(dict(**key,mount=mount,**validation(config,mount,earlier)))
            continue
        for ambient,event,method in product((40.,50.),EVENTS,MODES):
            if event=='neighbor' and mount=='private':continue
            include=(i==9920 and ambient==40. and mount=='shared' and motion and
                  (event=='ok' or method=='meter') and event!='unreported')
            tag=dict(**key,mount=mount,scenario=event,ambient=ambient,law=method)
            stats,seq=simulation(mount,gear,config,ambient,method,event,include)
            cases.append(dict(**tag,**stats))
            traces.extend(dict(**tag,**v) for v in seq)
    return cases,traces,dict(**key,**out),verifications


def jobs():
    return product((9750,9751,9920,9921,9922,9923),(8,12),(0,1))


def histories():
    with HISTORY.open() as fp,b.LEVELS.open() as g:
        meta=list(csv.DictReader(g))
        records=[(meta[int(t['id'])],t) for t in csv.DictReader(fp)if t['surface']=='board+5' and
                  float(t['period'])==.5 and t['bin']=='1' and t['terms']=='32']
        return {(int(a['device']),int(a['gear']),int(a['motion']),v['mount']):float(v['peak_C_50'])
                for a,v in records if float(a['on'])==.24}


def run(record=False,workers=1):
    global PREV
    check(1<=workers<=4,'worker limit')
    compiler=library()
    PREV=histories()
    power=z.prepare()
    results=[];paths=[];checks=[];limits=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for i,(r,t,a,y)in enumerate(pool.imap(test,jobs()),1):
            results.extend(r);paths.extend(t);limits.append(a);checks.extend(y)
            print(i,len(results),a['logic'],flush=True)
    files=p.cc.write('thermometer',[('comparison',checks,False),('screen',limits,False),
                 ('cases',results,True),('series',paths,True)],record)
    receipt('thermometer',INPUTS,dict(compiler=compiler,power=power,scipy=scipy.__version__,
           histories=len(limits),scenarios=len(results),points=len(paths)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
