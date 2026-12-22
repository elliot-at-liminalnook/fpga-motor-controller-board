"""Replay the borderline wheel using the impulse of each individual carrier."""
from dataclasses import replace
import argparse
from concurrent.futures import ThreadPoolExecutor
import ctypes as ct
from . import wheel_bridge as w
from .wheel_bridge import b,d,sc,cc,check,receipt,EVIDENCE
from .records import ROOT,digest

TEST='docs/rev-e/WHEEL-LIMIT-TEST.md'
INPUTS=[*w.INPUTS,w.__file__,__file__,TEST,EVIDENCE/'wheel_feedback.json']
MOMENT="""
            double sum=0.;
            for(int nslot=0;nslot<parts;nslot++) {
                double hseg=h/parts;
                double cog=p.friction_amp*std::sin(90.*state.shaft(b)+p.friction_phase);
                double applied=parts==1?motor:by_slot[3*nslot/parts];
                sum+=applied/parts;
                double torque=(2.-p.loss)*applied-2.*cog;
                moment+=torque/(sub*parts);
                auto next=step(b,state,torque,push,hseg,integrated);
                acceleration=system(b,next,torque,push).derivative;
                mech+=hseg*torque*.5*(state.relative(b)+next.relative(b));
                state=next;
            }
            mismatch=std::max(mismatch,std::abs(sum-motor));
"""
BIND="""
static thread_local double by_slot[3]{},mismatch=0.;
static thread_local int parts=1,push_lag=0;
extern "C" void set_resolution(int n,int lag) {
    parts=n;push_lag=lag;mismatch=0.;
}
extern "C" double impulse_error(){return mismatch;}
"""


def library():
    src,meta=sc.d.generate(high=True,early=True)
    dest=src.parent
    def edit(name,lst):
        initial=(ROOT/'reve/lab'/name).read_text()
        for k,v in lst:
            check(initial.count(k)==1,('adapter',name,k))
            initial=initial.replace(k,v)
        return initial
    rotary=edit('rotary.hpp',[('#pragma once',''),('++servo;++transfer;','''
        for(int m=0;m<3;++m)by_slot[m]=aux.torque[m];
        ++servo;++transfer;''')])
    upright=edit('upright.hpp',[('#pragma once',''),
         ('"pendulum.hpp"','"../../lab/pendulum.hpp"'),
         ('k>=1200 && k<1300','k>=1200+push_lag && k<1300+push_lag'),
         ('Record y{};', 'Record y{};by_slot[0]=by_slot[1]=by_slot[2]=0.;')])
    a=upright.index('            // Torque ripple')
    z=upright.index('            state=next;',a)+len('            state=next;')
    upright=upright[:a]+MOMENT+upright[z:]
    last=edit('wheel_axis.hpp',[('#pragma once',''),('#include "rotary.hpp"',''),
                                     ('#include "upright.hpp"','')])
    test=dest/'resolution_wheel.cpp'
    test.write_text('\n'.join([src.read_text(),BIND,rotary,upright,last]))
    lib,info=d.build('resolution_wheel',[test],shared=True)
    return lib,dict(**info,assembled=digest(test),inputs=meta)


def cases(m):
    for n in (1,3,6):yield 'original',n,0,m
    for sign in (-1,1):
        scale=1.+.01*sign
        yield 'load'+str(sign),3,0,replace(m,push=m.push*scale)
        yield 'center'+str(sign),3,0,replace(m,body=replace(m.body,h=m.body.h*scale))
        yield 'mount'+str(sign),3,0,replace(m,lever=.06+.02*sign)
        yield 'onset'+str(sign),3,sign,m


def run(workers=1,record=False):
    check(1<=workers<=4,'worker count')
    decoder,wire=sc.wire.library()
    fine,meta=library()
    original=ct.CDLL(str(fine))
    fn=d.wheel(fine)
    preset=original.set_resolution
    preset.argtypes=[ct.c_int,ct.c_int]
    preset.restype=None
    error=original.impulse_error
    error.argtypes=[];error.restype=ct.c_double
    i=8001
    lot='confirmation'
    m=b.sample(lot,i)
    x=d.setup(sc.wire.connect(decoder),lot,i,m)
    m=replace(m,push=40.,K=x.d.plant.machine.K,subdiv=10)
    noise=b.noise(lot,i)
    ctrls=[u for u in w.choose.finalists() if u.estimator in ('gyro','offset')]
    trials=[(profile,n,lag,p,ctrl,stage) for profile,n,lag,p in cases(m)
            for ctrl in ctrls for stage in ('S','I')]
    def test(t):
        label,n,lag,p,ctrl,stage=t
        preset(n,lag)
        q,extra=d.run(fn,x,p,ctrl,noise,stage)
        gap=error()
        check(gap<1.e-12,'mechanical torque mismatch')
        tag=dict(index=i,scenario=label,estimator=ctrl.estimator,model=stage,accel=1)
        row=w.evaluate(p,q,tag,extra,x.d)
        print(label,n,ctrl.estimator,stage,row['outcome'],row['peak_deg'],flush=True)
        return dict(**row,slots=n,onset_ms=lag*.5,height=p.body.h,mount=p.lever,impulse_Nm=gap)
    with ThreadPoolExecutor(workers) as pool:
        data=list(pool.map(test,trials))
    files=cc.write('wheel_limit',[('study',data,False)],record)
    receipt('wheel_limit',INPUTS,dict(encoder=wire,compiled=meta,calls=len(data)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
