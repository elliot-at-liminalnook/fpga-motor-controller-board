"""Capture the actual winding on voltage collapse and continue it into two different loads."""
from dataclasses import replace
from itertools import product
from multiprocessing import get_context
import argparse
import ctypes as ct
import csv
import gzip
import numpy as np
from . import voltage_window as e
from .voltage_window import p,s,a,h,EVIDENCE,check,DT
from . import passive
from .records import OUT,ROOT,digest,receipt
from .compile import build

INPUTS=[*e.INPUTS,e.__file__,__file__,'reve/lab/latch.hpp',EVIDENCE/'envelope.json',
        EVIDENCE/'envelope-units.csv.gz','docs/rev-e/SAG-TEST.md']
SLOT=DT/3.
MARKS=np.array([.015,.06,.12,.30,.60,1.])
LATENCIES=(0,1,2,3,4,5,6,12,18,24,36)
TAP=DRIVER=STOP=ENC=PREV=None


def library():
    src,base=p.sc.d.generate(high=True,early=True)
    folder=OUT/'dip'
    folder.mkdir(exist_ok=True)
    # Assign a narrow capture window to an isolated copy of the probe.
    tap=a.changed((ROOT/'reve/lab/latch.hpp').read_text(),
       ('namespace interrupt {','namespace interrupt {\n'
        'static thread_local int ran=0; static thread_local int begin_period=0;\n'
        'extern "C" void sag_start(int first){ran=0;begin_period=first;}'),
       ('if(!data)return;', 'if(!data || ran<=begin_period || ran>begin_period+6)return;'),
       ('evidence::port.done-1','ran-1-begin_period'))
    (folder/'probe.hpp').write_text(tap)
    for file,sha in base.items():
        path=src.parent/file
        check(digest(path)==sha,'probe source')
        text=path.read_text()
        if file=='terminal.hpp':
            text=a.changed(text,('namespace terminal {','#include "probe.hpp"\nnamespace terminal {'),
                  ('int edge=0,idx=0;', 'int edge=0,idx=0,record_at=0;++interrupt::ran;'),
                  ('winding.step(width,mid,volts,stats);',
                    'interrupt::tap.take(winding,stats,volts,now,width,ref,base,record_at,'
                    'leg[0].path || leg[1].path || leg[2].path);\n'
                    '                winding.step(width,mid,volts,stats);'))
        if file==src.name:text+='\n#include "../../lab/push_axis.hpp"\n'
        (folder/file).write_text(text)
    _,compiled=build('sag',[folder/src.name],shared=True)
    _,encoder=p.sc.wire.library()
    _,ps=passive.library()
    return dict(compiled=compiled,encoder=encoder,passive=ps,original=base,
         source={k:digest(folder/k)for k in [*base,'probe.hpp']})


def connect():
    global TAP,DRIVER,STOP,ENC,PREV
    so=OUT/'bin/sag.so'
    TAP=ct.CDLL(str(so))
    TAP.sample_cut.restype=None
    TAP.sample_cut.argtypes=[ct.c_void_p,ct.c_int,ct.c_void_p]
    TAP.sag_start.restype=None
    TAP.sag_start.argtypes=[ct.c_int]
    DRIVER=p.connect(so)
    STOP=passive.connect()
    ENC=p.sc.wire.connect()
    with gzip.open(EVIDENCE/'envelope-units.csv.gz','rt') as source:
        PREV={int(d['id']):d for d in csv.DictReader(source) if d['mode']=='dip'}


def shot(x,z,inputs,at):
    capture=np.full((6,len(MARKS),17),np.nan)
    TAP.sag_start(at*3)
    TAP.sample_cut(capture.ctypes.data,len(MARKS),MARKS.ctypes.data)
    try:code,w=p.evaluate(DRIVER,x,z,inputs)
    finally:TAP.sample_cut(None,0,None)
    return w,capture,code


def release(x,z,inputs,w,at,tap,j):
    row=a.params(x,z,inputs,w,at)
    row['bus']=inputs[at,4]
    time=0.
    peak=np.max(w['peak'][:at])
    active=0
    if j:
        carrier,k=divmod(j-1,len(MARKS))
        instant=tap[carrier,k]
        if not np.isfinite(instant).all():return
        q,u,cosine,sine,_,_,velocity,_,_,duration,_,energy,_,_,_,_,flag=instant
        check(abs(duration-MARKS[k]*SLOT)<1.e-11,'handoff time')
        time=carrier*SLOT+duration
        prior=np.max(tap[:carrier,-1,7],initial=0.)
        peak=max(peak,prior,instant[7])
        active=int(flag)
        row.update(q=q,u=u,angle=np.arctan2(sine,cosine),omega=velocity,
                   bus=inputs[at+carrier//3,4])
        check(abs(.75*(row['Lq']*q*q+row['Lu']*u*u)-energy)<1.e-9,'winding continuity')
        if j%18==0:
            ix=at+j//18-1
            check(max(abs(q-w['tail_q'][ix]),abs(u-w['tail_u'][ix]),
               abs(peak-max(w['peak'][:ix+1])))<1.e-8,'completed cutoff')
    return row,dict(stop=j,elapsed_us=time*1.e6,drive_A=peak,switching=active,q=row['q'],u=row['u'],
                    initial_V=row['bus'])


def jobs():
    for orig,(i,name,z) in enumerate(e.jobs()):
        if name!='dip':continue
        yield orig,i,z,0,0
        for us in (100,250,1000,5000):yield orig,i,z,us,0
    for i in range(9850,9856):
        for ratio,speed,fall in product((8,12),(18.,22.,24.,28.,32.),(0,250,1000)):
            # Time of arrival changes independently of the rotor sample.
            offset=int(p.cohort.rng('confirmation',i,'fault',ratio*100+round(speed)).integers(0,41))
            yield -1,i,p.Load(motor='M83',stage='G',gear=ratio,span=100.,plateau=.05,clean=False,
                 velocity=speed*(1. if i%2 else -1.),factor_L=.55,factor_R=1.15,sag=16.8),fall,offset


def event(arg):
    index,(orig,i,profile,fall,offset)=arg
    z=h.explicit(profile)
    x=p.configuration(ENC,'confirmation',i,z)
    check(x.d.accepted,'calibration missing')
    limits=a.boundaries(x,z)
    allowed=int(abs(z.gear*z.velocity)<=limits['mapped'])
    parts,inputs=p.command(z)
    inputs[:,3]*=8./z.gear
    first,end=parts['push']
    at=first+offset
    if fall or offset:
        inputs[first:at,4]=z.bus
        # First sample is the end of the first 50 us fall interval.
        if fall:
            count=round(fall/50)
            inputs[at:at+count,4]=z.bus-z.sag*(np.arange(count)+1)/count
        inputs[:,5]=np.roll(inputs[:,4],1)
    w,tap,code=shot(x,z,inputs,at)
    n=len(w['q'])
    event_time=s.first(w['peak']>72.)
    if orig!=-1 and not fall:
        old=PREV[orig]
        check(int(old['n'])==n and int(old['reason'])==code and
              float(old['peak_A'])==max(w['peak'])and int(old['mapped_ok'])==allowed,'dip replay')
    t=dict(id=index,device=i,original=orig,motor=z.motor,ratio=z.gear,speed=z.velocity,admit=allowed,
          us=fall,delay=offset,code=code,samples=n,begin=at,peak=max(w['peak']),
          event=event_time,early=int((event_time!=-1 and event_time<at)or n<=at),
          trigger=s.first(inputs[:n,5]<z.bus-.25))
    if not allowed or t['early']:return t,[]
    rows=[]
    delays=LATENCIES if fall==0 else (0,18,36)
    for j in delays:
        state=release(x,z,inputs,w,at,tap,j)
        if state is None:continue
        row,point=state
        for c in (.00047,10.):
            # 10 F is a numerical approximation to an absorbing source.
            # It is not an intended component value.
            for ns in ([100.,25.] if i in (9820,9850) and j in (0,2,36) and not fall else [100.]):
                interval=.002
                values,_=passive.study(STOP,row,ns*1.e-9,interval,passive.Circuit(Cdc=c))
                peak=max(point['drive_A'],values['phase_A'])
                rows.append(dict(**t,**point,mode='sink' if c>1. else 'isolated',
                        step_ns=ns,horizon_ms=1.e3*interval,total_peak=peak,over=int(peak>72.),**values))
    return t,rows


def run(record=False,workers=1):
    check(1<=workers<=4,'worker count')
    compiled=library()
    connect()
    jobspec=list(enumerate(jobs()))
    duties=[];tails=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for k,(d,t) in enumerate(pool.imap(event,jobspec),1):
            duties.append(d);tails.extend(t)
            if k%25==0:print(k,len(jobspec),len(tails),flush=True)
    files=p.cc.write('sag',[('episodes',duties,True),('states',tails,True)],record)
    receipt('sag',INPUTS,dict(compiler=compiled,count=len(duties),tests=len(tails)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
