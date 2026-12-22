"""Insert the Hall and relative-count source before the existing speed estimator."""
from dataclasses import replace
import ctypes as ct
import numpy as np
from . import rotary as d,hall_check as hc
from .rotary import b,c,sc,check,build,digest
from .records import ROOT,EVIDENCE
from .hall_check import RAD,hr,hs,a

FIRM='reve/lab/hall_axis.hpp'
INPUTS=[*hc.INPUTS,*d.WHEEL,d.__file__,hc.__file__,FIRM,__file__,EVIDENCE/'hall_changes.json']
TRACE=('mechanical_rad hall_angle word count shaft_u16 align_rad changes issue order reported_rad '
       'true_rad torque_Nm command_A peak_A current_A reported_rad_s emf_rad_tick read_A').split()
FAULTS=('clean','hall','count','both','drift')
EVENT=12600

MEASURE="""
        if(contactless::probe) {
            EAngleArrival sample{};
            sample.serial=0xfffffedcu+id;
            sample.received=0xfffff000u+id*50u;
            sample.capture=sample.received-8u;
            double position=x;
            if(id>=settle){
                double f=rotor.delay+5.e-6/tick;
                position=(1.-f)*angle[servo&15u]+f*angle[(servo-1u)&15u];
            }
            int order=rotor.pairs<0.?-1:1;
            double field=(rotor.pairs*position+rotor.phase)*order;
            contactless::probe->receive(sample,id,x,field,rotor.initial,order);
            return sample;
        }
"""

HOOK="""
        if(contactless::probe){
            auto &s=*contactless::probe;
            if(s.history.error){fault=0x01000000u+s.history.error;return report;}
            pulse->plan.p.cycle.tracker.phi=s.decoded.align;
        }
"""

RECORD="""
        if(contactless::probe && !fault){
            double age_eval=(1./3+pulse->plan.p.cycle.back)*tick;
            double timed=local-age_eval*(speed-acceleration*.5*age_eval);
            double reference=(rotor.pairs*timed+rotor.phase)*(rotor.pairs<0.?-1.:1.);
            contactless::probe->keep(servo,reference,report,*pulse);
        }
"""

EXT=r"""
extern "C" int wheel_counters(const double* body,int cols,const double* gains,int width,
                    int n,const double* noise,double* result,int stride,
                    const rotary::Buffers* rotor,double* totals,
                    const EHProfile* learned,const double* physical,int size,
                    double* trace,unsigned columns) {
    if(!learned||!physical||columns!=contactless::length ||
            size*sizeof(double)!=sizeof(contactless::Plant) || n<1 || n>24000 || !trace)return -8;
    contactless::Test fixture{};
    std::memcpy(&fixture.in,physical,sizeof(fixture.in));
    fixture.tune=*learned;fixture.trace=trace;fixture.capacity=10u*unsigned(n);
    contactless::probe=&fixture;
    int rc=drive_balance(body,cols,gains,width,n,noise,result,stride,rotor,totals);
    contactless::probe=nullptr;
    return rc;
}
"""


def generate(name='wheel_counters',extension=''):
    src,files=sc.d.generate(high=True,early=True)
    folder=src.parent
    def override(path,text,edits):
        for u,v in edits:
            check(text.count(u)==1,('expect one',path,u))
            text=text.replace(u,v)
        fn=folder/path
        fn.write_text(text)
        files[path]=digest(fn)
    def overlay(basename,changes):
        where=ROOT/'reve'/basename
        override(where.name,where.read_text(),changes)
    # Only the local, synchronous data port changes. No emulated serial
    # protocol and no parity credit on the 16-bit counter observations.
    overlay('controller/angle.h',[('switch(kind) {','''switch(kind) {
    case 6u:
        out->turn=(uint16_t)be;out->bits=12;
        break;''')])
    overlay('controller/track.h',[('g->kind<=5','g->kind<=6'),
         ('"vector.h"','"../../controller/vector.h"')])
    overlay('lab/upright.hpp',[('"pendulum.hpp"','"../../lab/pendulum.hpp"'),
        ('current.counts=enc-initial;',
         '''if(!contactless::probe || !contactless::probe->stuck(k*10))
                current.counts=enc-initial;''')])
    overlay('lab/rotary.hpp',[
        ('b.tracker->kind==EA_AS5047',
         '(b.tracker->kind==(contactless::probe?6u:unsigned(EA_AS5047)))'),
        ('unsigned value=unsigned(rotor.position',MEASURE+'        unsigned value=unsigned(rotor.position'),
        ('double command[4]=',HOOK+'        double command[4]='),
        ('++servo;++transfer;',RECORD+'        ++servo;++transfer;')])
    shell=(ROOT/'reve/lab/wheel_axis.hpp').read_text().replace('#pragma once','')
    prelude='#include "track.h"\n'
    extra='\n#include "../../lab/hall_axis.hpp"\n'
    path=name+'.cpp'
    override(path,prelude+src.read_text()+extra+shell+EXT+extension,[])
    return folder/path,files


def library():
    src,files=generate()
    path,meta=build('wheel_counters',[src],shared=True)
    return path,dict(compiler=meta,sources=files)


def connect(path):
    fn=ct.CDLL(str(path)).wheel_counters
    fn.argtypes=b.ARGS+[ct.POINTER(d.Buffers),b.F64,ct.POINTER(hc.Settings),b.F64,ct.c_int,b.F64,ct.c_uint]
    fn.restype=ct.c_int
    return fn


def prepare(decoder,lot,i,case):
    x=d.setup(decoder,lot,i,case)
    r=hr.fixture(lot,i)
    check(x.d.plant.machine==r.drive.machine and r.initial==x.b.initial and
          r.bias==case.encoder_bias and case.counts==3200,'incomparable wheel')
    fit=hs.predict(r,lot,i)
    prior=hc.approach(r,fit,lot,i)
    fresh=c.s.Fit(r.drive,fit.trained,True,'')
    alternate=c.prepare(decoder,lot,i,x.b,fit=fresh)
    return x,(alternate,r,fit,prior)


def buffers(x,n,stage):
    # Replace the absolute-reader calibration entirely. The downstream
    # observer receives signed-normalized counts and an independent angle.
    data=d.package(x,stage,n)
    tracker,arrays=data.owners
    tracker.kind=6
    tracker.map=(ct.c_int16*256)(*([0]*256))
    tracker.sensor_sign=1
    tracker.phi=0.
    tracker.delay=.02
    arrays[4][-4]=1./3+9.e-6/d.T
    arrays[5][:]=0.
    check(.0<arrays[4][-4]+5.e-6/d.T<1.,'bounds on sample age')
    return data


def run(fn,fixture,case,ctrl,noise,method,condition,stage='I'):
    x,r,fit,prior=fixture
    cfg=hc.settings(fit,method,prior if method=='prior' else 0.)
    m=replace(case,subdiv=10,K=x.d.plant.machine.K*x.b.power)
    plant=np.array([r.drive.sensor.sign,r.bias,*r.code,*r.edge,*r.band,EVENT,
                  FAULTS.index(condition),.15 if condition=='drift' else 0.],dtype='f8')
    totals=np.zeros(len(d.PROBE))
    tick=b.COUNT*10
    trace=np.full((tick,len(TRACE)),np.nan)
    data=buffers(x,tick,stage)
    outputs=(ct.byref(data),totals,ct.byref(cfg),plant,len(plant),trace,len(TRACE))
    check(abs(case.supply-x.b.voltage)<1.e-9 and len(noise)==b.COUNT,'waveform')
    q=b.execute(fn,m,ctrl,noise,outputs)
    check(np.isfinite(totals).all() and totals[0]<=tick,'wheel samples')
    use=int(totals[0])
    check(np.isfinite(trace[:use]).all() and
          np.all(np.isnan(trace[use:,9:])),'unsettled samples')
    return q,dict(zip(d.PROBE,totals,strict=True)),dict(zip(TRACE,trace[:use].T,strict=True))


def exercise():
    sensor,_=sc.wire.library()
    lib,_=library()
    wheel=connect(lib)
    base=b.sample('development',8101)
    old,y=prepare(sc.wire.connect(sensor),'development',8101,base)
    noise=b.noise('development',8101)
    for method,fault in [('keep','clean'),('refine','clean'),('prior','clean'),
                         ('refine','count'),('refine','both')]:
        q,t,h=run(wheel,y,base,b.Control(),noise,method,fault)
        err=abs(hr.sectors.difference(h['reported_rad'],h['true_rad']))/RAD
        print(method,fault,len(q['x']),t['n'],t['fault'],np.max(err,initial=0.),
              b.score(base,q,{})['outcome'],flush=True)


if __name__=='__main__':exercise()
