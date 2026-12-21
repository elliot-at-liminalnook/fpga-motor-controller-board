"""Replay every counted pulse through an independent stator flux solver."""
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from itertools import product
import argparse
import ctypes as ct

import numpy as np

from . import couple as c,coast_compare as cc,wire,learn,moving as s
from .compile import build
from .records import check,receipt,OUT

CPP='reve/lab/phase_replay.cpp'
INPUTS=[*c.INPUTS,__file__,CPP]
COLS=['q','u','torque','net_W','dissipated_W','shaft_W','peak']
LOT='development'
FAMILY=('rest','positive','negative','reverse','collision','vibrate')


def library():
    return build('phase_replay',[CPP],shared=True)


def connect(lib=None):
    f=ct.CDLL(str(lib or OUT/'bin/phase_replay.so')).replay
    x=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
    f.restype=ct.c_int
    f.argtypes=[x,ct.c_int,x,ct.c_int,x,x]
    return f


def compare(fn,x,cfg,trace,ns=100.):
    b=x.b
    m=x.d.plant.machine
    check(b.dead_ns==0 and b.case in FAMILY,'unsupported replay')
    key=FAMILY.index(b.case)
    if key>1:key-=1
    v=-b.angle if b.case=='negative' else b.angle
    w=learn.winding(b.motor)
    speed=11. if key==2 else 417.
    values=[b.initial,v,speed*2*np.pi,m.K*b.power,m.pairs*m.order,
          m.zero,m.pitch,w.Lq*b.Lgain,(w.Lq if b.iso else w.Ld)*b.Lgain,
          w.R*b.Rgain+b.contact_R,b.warm*s.T,ns*1.e-9,b.phase,b.skew_ns*1.e-9,
          key,cfg.slots,*[a for term in m.wave for a in term]]
    arg=np.array(values,float)
    pulse=np.column_stack([trace[f'slot{k}_{j}'] for k in range(cfg.slots) for j in 'abc'])
    report=np.empty((b.n,len(COLS)))
    check(1<=ns<=500 and len(arg)==16+3*len(m.wave) and pulse.shape==(b.n,cfg.slots*3)
          and trace['accepted'].all() and trace['bus'].shape==(b.n,),'pulse shape')
    check(fn(arg,len(m.wave),pulse,b.n,np.ascontiguousarray(trace['bus']),report)==0,'replay')
    ref=np.column_stack([trace[k] for k in COLS])
    err=np.abs(report-ref)
    d=dict(zip(COLS,np.max(err,axis=0),strict=True))
    d['relative_torque_ppm']=d['torque']/(m.K*abs(b.amp))*1.e6
    d['peak_A']=max(report[:,-1])
    d['peak_phase_diff_A']=max(report[:,-1])-max(trace['peak'])
    d['residual_J']=max(abs(trace['balance']))
    return d


def batch(arg):
    fn,lib,ind,k,task=arg
    n=220
    ref=1 if task=='collision' else 0
    seed=2610+FAMILY.index(task)
    b=c.Spec(motor=k,case=task,reader='light',n=n,warm=1000 if ref else 200,
             command=(-1. if seed%2 else 1.)*c.DUTY[k][3],
             field='distorted' if seed%3==1 else 'plain',skew_ns=8. if seed%2 else 0.)
    x=c.prepare(fn,LOT,seed,b)
    data=[]
    for j in (1,4):
        cfg=c.Policy(field=15,slots=(1,2,3,5)[seed%4],refine=j)
        y,t=c.simulate(lib,x,cfg)
        check(y['fault']==0,'fault in numerical test')
        for ns in ((100.,25.) if task=='collision' else (100.,)):
            stats=compare(ind,x,cfg,t,ns)
            data.append(dict(motor=k,task=task,field=b.field,seed=seed,
                order=x.d.m.phase_sign,carriers=cfg.slots,refine=j,reference_ns=ns,**stats))
    return data


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    so,flags=c.library()
    verify,other=library()
    angle,source=wire.library()
    lib=c.connect(so)
    ind=connect(verify)
    fn=wire.connect(angle)
    rows=[]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        for group in pool.map(batch,product([fn],[lib],[ind],c.DUTY,FAMILY)):
            rows+=group
            print(group[0]['motor'],group[0]['task'],len(rows),flush=True)
    check(len(rows)==len(c.DUTY)*(len(FAMILY)+1)*2,'replay set')
    for refinement in (1,4):
        maxima={k:max(abs(r[k]) for r in rows if r['refine']==refinement)
                   for k in ('q','u','peak','relative_torque_ppm','residual_J')}
        print(refinement,maxima)
    files=cc.write('replay',[('accuracy',rows,False)],record)
    receipt('replay',INPUTS,dict(lot=LOT,compiler=flags,independent=other,source=source,
            ticks=220,quantity=len(rows)),record,files)


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    ap.add_argument('--workers',type=int,default=1)
    run(**vars(ap.parse_args()))
