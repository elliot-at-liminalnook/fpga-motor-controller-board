"""Wheel pair with a separate delayed quadrature check on the hub."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass,replace
import argparse
import ctypes as ct
import numpy as np
from . import movement as root
from .movement import v,b,d,h,sc,EVIDENCE,check,receipt
from .records import ROOT,digest,OUT

SOURCE='reve/lab/rim.cpp'
INPUTS=[*root.INPUTS,root.__file__,__file__,SOURCE,'reve/controller/rim.h',
       'docs/rev-e/RIM-TEST.md',EVIDENCE/'wheel_check_confirmation.json',
       EVIDENCE/'indexing-sources.json']
LIMIT=0x04000000
TICK=.00005
SCALE=60.*np.pi*2/384.


def library():
    src,flags=h.generate(name='independent_counter')
    name='separate'
    folder=src.parent
    def edit(original,edits,output):
        text=original.read_text()
        for a,y in edits:
            check(text.count(a)==1,('expected input',a))
            text=text.replace(a,y)
        output.write_text(text)
        flags[output.name]=digest(output)
    edit(folder/'rotary.hpp',[
         ('if(s.history.error){fault=', '''if(rim_test::fixture.denied()){
                fault=0x04000000u+rim_test::fixture.detector.error;return report;
            }
            if(s.history.error){fault='''),
         ('contactless::probe->keep(servo,reference,report,*pulse);','''
            contactless::probe->keep(servo,reference,report,*pulse);
            auto& tap=*contactless::probe;
            rim_test::fixture.put(servo,tap.prior_count,tap.tune.encoder_sign,
                              tap.trace[servo*contactless::length]);''')],
         folder/'separate_axis.hpp')
    main=folder/(name+'.cpp')
    edit(src,[('#include "track.h"','#include "track.h"\n#include "../../lab/rim.cpp"'),
             ('#include "rotary.hpp"','#include "separate_axis.hpp"'),
             ('auto measured=test.next(position,','''if(rim_test::fixture.static_A){
            next_speed=0.;accel=0.;position=0.;
            request=test.servo>=200?rim_test::fixture.static_A:0.;
        }
        auto measured=test.next(position,'''),
             ('fixture.tune=*learned;','fixture.in.onset=rim_test::fixture.onset;fixture.tune=*learned;')],
             main)
    lib,meta=h.build(name,[main],shared=True)
    encoder,wire=sc.wire.library()
    return (connect(lib),sc.wire.connect(encoder)),dict(program=meta,wire=wire,sources=flags)


def connect(lib=None):
    path=lib or OUT/'bin/separate.so'
    task=h.connect(path)
    f=ct.CDLL(str(path)).assign_ring
    f.argtypes=[b.F64,b.F64]
    f.restype=None
    return task,f


@dataclass(frozen=True)
class Risk:
    title:str
    hold:str='clean'
    onset:int=h.EVENT
    load:float=20.
    warm:float=1.
    issue:int=0
    bound:float=.20
    parked:float=0.
    source:str='I'


def tests(i):
    # Counter and Hall both consume old words while their clocks advance.
    yield Risk('motion')
    yield Risk('locked',parked=2.7)
    yield Risk('heated',parked=2.7,warm=1.28)
    yield Risk('common','both')
    yield Risk('cold','both',warm=.82)
    yield Risk('hot','both',warm=1.24)
    yield Risk('timing','both',onset=2400)
    yield Risk('startup','both',onset=700)
    yield Risk('late','both',onset=13500)
    yield Risk('impact','both',load=40.)
    yield Risk('bridge','both',source='S')
    yield Risk('one','count')
    yield Risk('hall','hall')
    yield Risk('second',issue=1)
    yield Risk('lost','both',issue=1)
    yield Risk('beyond',bound=.62)
    yield Risk('reversed',issue=2,onset=0)
    yield Risk('both_changed',issue=3)
    yield Risk('missing',issue=4)
    yield Risk('late_data',issue=5)
    if i<8548:yield Risk('hot_motion',warm=1.24)


def layout(lot,i,bound):
    u=b.cohort.rng(lot,i,'assembly',53400)
    origin=u.uniform(0.,384.)
    age=u.uniform(0.,1.)
    cells=np.arange(384)
    angle=2.*np.pi*cells/384.
    offset=.32*np.sin(angle+u.uniform(-np.pi,np.pi))
    ab=u.uniform(-.24,.24)
    # One disc with fixed patterns. B reads alternating edges on a
    # displaced track. Challenge a systematic beam-spacing error.
    shape=u.uniform(-.30,.30,384)
    pattern=np.where(cells%2,-1.,1.)*ab
    if bound>.2:pattern=np.where(cells%2,-1.,1.)*.86
    delta=bound*(offset+shape+pattern)
    check(np.max(abs(delta))<=bound*1.6,'wheel installation')
    edges=np.arange(384)+delta/SCALE
    # Both channels read a sorted set of physical edge locations.
    # Deliberately fail opposed adjacent transitions outside tolerance.
    if bound>.20:
        delta=np.where(cells%2,-1.,1.)*.457+.06*offset
        edges=np.arange(384)+delta/SCALE
    check(np.min(np.diff(np.r_[edges,edges[0]+384]))>0.,'ring order')
    check(np.max(abs(delta))<=bound,'installed bounds')
    return origin,age,delta


def mode(fn,x,case,control,noise,test,index,lot,armed):
    (runner,start)=fn
    phase,lag,offset=layout(lot,index,test.bound)
    physical=np.r_[phase,lag,test.onset,test.parked,test.issue,int(armed),offset/SCALE]
    output=np.full((b.COUNT*10,7),np.nan)
    start(physical,output)
    plant=(replace(x[0],b=replace(x[0].b,Rgain=x[0].b.Rgain*test.warm)),*x[1:])
    q,t,z=h.run(runner,plant,replace(case,push=test.load),control,noise,'refine',test.hold,test.source)
    n=int(t['n'])
    check(n>=200 and np.all(np.isfinite(output[:n])) and np.isnan(output[n:]).all(),
          ('readout extent',index,test,n))
    return q,t,z,output[:n]


def independent(out):
    words,counts,positive,negative,reason,steps,valid=out.T
    # Reconstruct unwrapped cumulative counts from states rather than
    # running the two one-sided detectors.
    phase=np.take([0,1,3,2],words.astype(int))
    a=(np.diff(counts,prepend=counts[0])+1600)%3200-1600
    c=(np.diff(phase,prepend=phase[0])+2)%4-2
    z=np.cumsum(3*a-25*c)
    low=np.minimum.accumulate(z);high=np.maximum.accumulate(z)
    expected=np.select([valid!=1,steps!=np.arange(len(steps)),abs(a)>2,abs(c)>1,high-low>44],
                        [1,2,4,8,16],0)
    bad=np.flatnonzero(expected)
    k=int(bad[0]) if len(bad) else len(z)
    code=int(expected[k]) if k<len(z) else 0
    check(np.array_equal(positive[:k],(z-low)[:k]) and np.array_equal(negative[:k],(high-z)[:k]),
           'prior excursions')
    check(not np.any(reason[:k]) and np.all(reason[k:]==code),'incorrect ring decision')
    return k+1 if code else -1,code


def score(index,lot,tools,law,cases=None):
    fn,decoder=tools
    case=b.sample(lot,index)
    noise=b.noise(lot,index)
    _,x=h.prepare(decoder,lot,index,case)
    data=[];sample=[]
    for a in tests(index) if cases is None else cases:
        def run(active):return mode(fn,x,case,law,noise,a,index,lot,active)
        q,t,z,y=run(False)
        n=int(t['n'])
        stop,code=independent(y)
        if code and stop<n:
            m,u,w,part=run(True)
            check(int(u['n'])==stop and int(u['fault'])==LIMIT+code,('cut',a,stop,u))
            check(np.array_equal(y[:stop],part) and all(np.array_equal(z[k][:stop],w[k])
                 for k in h.TRACE),'raw replay')
        else:m,u,w=q,t,z
        angle=abs(h.hr.sectors.difference(z['reported_rad'],z['true_rad']))/h.RAD
        live=int(u['n'])
        active=(np.arange(n)>=a.onset)
        hazard=(angle>90.)&active
        crossed=int(np.argmax(hazard)) if np.any(hazard) else -1
        reverse=(abs(z['torque_Nm'])>.10)&(abs(z['command_A'])>1.)&(z['command_A']*z['torque_Nm']<0.)
        lost=hazard&reverse
        alarm=live<n
        speed=max(abs(np.diff(w['mechanical_rad'])))/TICK
        change=abs(w['mechanical_rad'][a.onset:]-w['mechanical_rad'][a.onset-1]) if live>a.onset else []
        phase,lag,offset=layout(lot,index,a.bound)
        data.append(dict(index=index,**vars(a),radius_mm=60.,max_error_mm=max(abs(offset)),lag_us=lag*50.,
            position=phase,ticks=n,first=stop,live=live,proposal=code,
            effect=int(u['fault']),primary=int(t['fault']),warning=int(alarm),
            early=int(alarm and (live<=a.onset or (a.hold=='clean' and not a.issue))),
            latency_ms=.05*(live-a.onset) if alarm and live>a.onset else '',
            angle_tick=crossed,peak_deg=max(angle),remaining_deg=max(angle[:live]),max_rad_s=speed,
            excursion=max(change,default=0.)/h.RAD,opposite=int(sum(lost)),
            left=int(sum(lost[:live])),outcome=b.score(case,m,{})['outcome'] if not a.parked else 'fixed',
            progress=float(np.ptp(z['mechanical_rad']))/h.RAD))
        if index in (8540,8541,8520) and a.title in ('common','timing','locked','lost','hot_motion','beyond'):
            for k in sorted(set(range(0,n,50))|set(range(max(0,live-64),min(n,live+10)))):
                sample.append(dict(index=index,episode=a.title,tick=k,word=int(y[k,0]),motor=int(y[k,1]),
                     high=int(y[k,2]),low=int(y[k,3]),active=int(k<live),deg=angle[k],
                     rad=z['mechanical_rad'][k],Nm=z['torque_Nm'][k],command=z['command_A'][k]))
    print(index,len(data),sum(r['warning'] for r in data),flush=True)
    return data,sample


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tools,info=library()
    law=v.laws()['tuned']
    jobs=[(i,None) for i in range(8540,8556)]
    for i in range(8510,8526):
        options=[z for z in tests(i) if z.title in ('locked','heated','hot_motion')]
        jobs.append((i,options))
    with ThreadPoolExecutor(workers) as pool:
        raw=list(pool.map(lambda a:score(a[0],'confirmation',tools,law,a[1]),jobs))
    data,samples=[sum(r,[]) for r in zip(*raw,strict=True)]
    for r in data:r['prior']=int(r['index']<8540)
    table=[]
    for k,batch in b.cc.group(data,['prior','title']):
        live=[x for x in batch if x['warning'] and x['latency_ms']!='']
        def count(field):return sum(r[field] for r in batch)
        table.append(dict(**k,n=len(batch),alarm=count('warning'),early=count('early'),
                danger=sum(r['angle_tick']>=0 for r in batch),reverse=count('opposite'),
                left=count('left'),over_speed=sum(r['max_rad_s']>18. for r in batch),
                peak_deg=max(r['remaining_deg'] for r in batch),
                duration_ms=max((r['latency_ms'] for r in live),default=''),
                travel=max(r['excursion'] for r in batch)))
    files=b.cc.write('rim',[('trials',data,True),('summary',table,False),('signals',samples,True)],record)
    receipt('rim',INPUTS,dict(build=info,runs=len(data),comparisons=len(table)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true')
    parser.add_argument('--workers',type=int,default=1)
    run(**vars(parser.parse_args()))
