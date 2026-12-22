"""Check commanded speed and passive generation after motion exceeds available voltage."""
from dataclasses import replace
import ctypes as ct
from itertools import product
from multiprocessing import get_context
import argparse
import csv
import gzip
import numpy as np
from . import floating as fl,passive as post,heat_sweep as h
from .heat_sweep import p,f,m,check,T,DT
from .records import digest,OUT,ROOT,receipt,EVIDENCE
from .compile import build
from ..controller import rotor_room as plan

INPUTS=[*fl.INPUTS,fl.__file__,*post.CORE,__file__,plan.__file__,
     'docs/rev-e/OVERRUN-TEST.md','reve/controller/speed_window.h','reve/lab/rotation_stop.c',
     EVIDENCE/'floating.json',EVIDENCE/'floating-duties.csv.gz']
ENC=DRIVE=CHECKER=DISCONNECT=REPEAT=None


def changed(text,*replacements):
    for a,b in replacements:
        check(text.count(a)==1,('instrumentation',a))
        text=text.replace(a,b)
    return text


def library():
    src,original=p.sc.d.generate(high=True,early=True)
    folder=OUT/'overrun'
    folder.mkdir(exist_ok=True)
    for key,sha in original.items():
        path=src.parent/key
        check(digest(path)==sha,'unmodified carrier')
        (folder/key).write_text(path.read_text()+('\n#include "push_axis.hpp"\n' if key==src.name else ''))
    # Load the exact sensor packet without synthesizing angle from the
    # known motion. Reuse an unused *output* word of the simulator.
    (folder/'rotary.hpp').write_text(changed((ROOT/'reve/lab/rotary.hpp').read_text(),
        ('int enabled=0;', 'int enabled=0;mutable unsigned shaft=0;'),
        ('value|=e_odd16','shaft=value;value|=e_odd16')))
    (folder/'push_axis.hpp').write_text(changed((ROOT/'reve/lab/push_axis.hpp').read_text(),
        ('w[0]=z.current.x;', 'w[0]=double(experiment.shaft);')))
    # Continue the original external speed ramp instead of choosing
    # constant speed or an inertia with no external driving torque.
    force=folder/'forced.cpp'
    force.write_text(changed((ROOT/post.CPP).read_text(),
        ('"switched.hpp"','"../../lab/switched.hpp"'),
        ('double *score) {','double *score,const double *history) {'),
        ('double d=dt*omega*s.p;',
         'double fraction=std::min(1.,(history[0]+(k-.5)*dt)/history[1]);\n'
         '        omega=history[2]*.5*(1.-std::cos(fraction*3.14159265358979323846));\n'
         '        double d=dt*omega*s.p;'),
        ('bool end=peak==0.', 'bool end=fraction>=1. && peak==0.'),
        ('stride,values);','stride,values,p+24);')))
    target=folder/src.name
    lib,hardware=build('overrun',[target,force],shared=True)
    c,observer=build('rotation_stop',['reve/lab/rotation_stop.c'],c=True,shared=True)
    enc,flags=p.sc.wire.library()
    return dict(compiler=hardware,observer=observer,angle=flags,original=original,
              generated={k.name:digest(k) for k in (force,folder/'rotary.hpp',
                            folder/'push_axis.hpp',target)})


def connect():
    global ENC,DRIVE,CHECKER,DISCONNECT,REPEAT
    ENC=p.sc.wire.connect()
    so=OUT/'bin/overrun.so'
    DRIVE=p.connect(so)
    CHECKER=ct.CDLL(str(OUT/'bin/rotation_stop.so')).need_stop
    CHECKER.argtypes=[ct.c_int,p.I32,ct.c_uint,ct.c_int,ct.c_int,ct.c_uint]
    CHECKER.restype=ct.c_int
    DISCONNECT=post.connect(so)
    with gzip.open(EVIDENCE/'floating-duties.csv.gz','rt') as src:
        REPEAT={int(t['id']):t for t in csv.DictReader(src) if t['method']=='center' and
                t['leg']=='0' and t['test']=='stress' and t['title']=='saturation'}


def trial(lot,index,profile):
    z=h.explicit(profile)
    x=p.configuration(ENC,lot,index,z)
    schedule,inputs=p.command(z)
    inputs[:,3]*=8./z.gear
    reason,w=p.evaluate(DRIVE,x,z,inputs)
    w['word']=np.ascontiguousarray(w.pop('last_q'),dtype='i4')
    return x,z,schedule,inputs,reason,w


def check_word(words,cap,missing=-1,frozen=-1,require=1):
    check(words.dtype==np.int32 and words.flags.c_contiguous,'shaft observations')
    return CHECKER(len(words),words.ctypes.data_as(p.I32),cap,missing,frozen,require)


def params(x,z,inputs,w,n):
    magnetic=x.d.plant.machine
    winding=p.c.learn.winding(z.motor)
    edge=p.sc.t.power(z.stage,x.lot,x.index)
    position,omega,acc=inputs[n-1,:3]
    angle=magnetic.axis(x.b.initial+position+DT*(omega+.5*acc*DT))
    row=dict(R=winding.R*z.factor_R+z.contact,Lq=winding.Lq*z.factor_L,Lu=winding.Ld*z.factor_L,
        K=magnetic.K*z.factor_K,pole=magnetic.pairs*magnetic.order,angle=angle,
        omega=omega+DT*acc,bus=inputs[n-1,4],diode=edge.diode,q=w['tail_q'][n-1],u=w['tail_u'][n-1])
    for order,amp,phase in magnetic.wave:
        row['h'+str(order)]=amp
        row['p'+str(order)]=phase
    alpha=np.array([row['angle']-j*2.*np.pi/3. for j in range(3)])
    recovered=row['q']*np.cos(alpha)-row['u']*np.sin(alpha)
    check(np.max(abs(recovered-[w[k][n-1] for k in ('ia','ib','ic')]))<1.e-8,
          'phase continuity')
    # Move switch on-resistance out when conduction moves to a separate
    # diode/channel drop model. Hold winding, lead and shunt heat paths.
    row['R']-=h.HOT[z.stage]
    return row


def outside(x,z,inputs,w,n,cap_uF=470.,step_ns=250.,extend=.004,constant=False):
    d=params(x,z,inputs,w,n)
    elapsed=DT*n
    end=max(0.,z.fast-elapsed)+extend
    if constant:end=extend
    step=max(1,round(end*1.e9/step_ns))
    pack=post.Circuit(Cdc=cap_uF*1.e-6)
    a=post.args(d,pack)
    q=np.r_[a,([z.fast,z.fast,d['omega']]if constant else [elapsed,z.fast,z.gear*z.velocity])]
    score=np.zeros(len(post.STATS))
    v=DISCONNECT(q,end/step,step,score,np.zeros((1,len(post.TRACE))),0)
    result=dict(zip(post.STATS,score,strict=True))
    check(v==0 and np.isfinite(score).all() and result['residual_J']<=2.e-8*
       (1.+result['cap_J']+result['path_J']),'imposed mechanical energy')
    check(abs(result['initial_J']-w['magnetic'][n-1])<1.e-9,'initial field')
    return dict(first_speed=d['omega'],first_bus=d['bus'],dt_ns=step_ns,duration_ms=end*1000.,
       cap_uF=cap_uF,**result)


def boundaries(x,z):
    fit=x.d.m
    w=p.c.learn.winding(z.motor)
    nominal=w.R+z.contact
    effort=60.*8./z.gear
    reference=plan.Rating(z.bus,effort,nominal,w.Lq,0.,0.)
    # Configuration assumptions, all same for trials and held out devices.
    band=replace(reference,floor=z.bus-.25,R=1.30*w.R+f.WIRING+h.HOT[z.stage],
                 L=w.Lq*1.15,reserve=.5,extra=.05)
    tight=replace(reference,R=band.R,L=band.L)
    return {k:plan.cap(fit,b,kind) for k,b,kind in [('sine',reference,'sine'),
        ('sum',band,'sum'),('plain',reference,'mapped'),('mapped',band,'mapped'),
        ('light',replace(band,peak=0.),'mapped'),('bound',tight,'mapped'),
        ('zero',replace(reference,peak=0.),'mapped')]}


def demo():
    print(library()['compiler'],flush=True)
    connect()
    with p.j.extended():
        for item in fl.jobs():
            i,lot,k,label,spec=item
            if i not in (1003,1004,1005,1041):continue
            x,z,parts,inputs,reason,w=trial(lot,k,spec)
            limits=boundaries(x,z)
            print(i,reason,max(w['peak']),limits,flush=True)
            cut=check_word(w['word'],plan.travel_counts(limits['mapped']))
            if cut!=-1:print(cut,outside(x,z,inputs,w,cut+1),flush=True)


if __name__=='__main__':demo()
