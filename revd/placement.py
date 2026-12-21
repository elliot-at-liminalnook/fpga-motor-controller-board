"""A second table model and an eased withdrawal. Only replace scratch includes."""
from __future__ import annotations
from contextlib import contextmanager
from dataclasses import dataclass,astuple,replace
from functools import lru_cache
from pathlib import Path
import argparse
import ctypes as ct
import subprocess
import tempfile
import numpy as np
from . import kernel as K,panel as H,study as T

P=H.P
finger=K.finger
BENCH=(K.SIM/'../../../../bench').resolve()
HEADER=T.HERE/'placement.hpp'
SEED=83071161


@dataclass(frozen=True)
class Plan:
    friction:float=0.
    ramp:float=0.
    soft:float=0.
    settle:float=0.
    clearance:float=.00016


def manifest():
    return T.pack(dict(src=K.digest(HEADER),driver=K.digest(Path(__file__)),
                   old=K.digest(BENCH/'object.hpp'),C=K.B.manifest('sim')))


def substitute(src,a,b):
    T.require(src.count(a)==1,f'unexpected source {a}')
    return src.replace(a,b)


def adapt(here):
    for f in ('control.hpp','pair.hpp','main.cpp','motion.inc'):
        s=(K.SIM/f).read_text()
        if f=='motion.inc':
            s=substitute(s,'(-point-.00016)','(-point-landing::policy.clearance)')
        if f=='pair.hpp':
            s=substitute(s,'../../../../bench/object.hpp','table.hpp')
            s=substitute(s,'Supervisor sup;', 'Supervisor sup; landing::Window opening;')
            s=substitute(s,'u.surface=v[6]+s.center;', '''opening.command(i,sup.open,dt,u.target,u.withdraw);
        u.surface=v[6]+s.center;''')
            s=substitute(s,'s.balance_J,sup.request,','s.balance_J,u.target,')
        if f=='main.cpp':s='#include "placement.hpp"\n'+s
        (here/f).write_text(s)
    obj=(BENCH/'object.hpp').read_text()
    obj=substitute(obj,'if(o.translation) {','''if(o.translation && landing::policy.friction>0. && q.floor>0.) {
            auto delta=landing::ground(dt,m,o.viscous,u,q.horizontal_a-q.horizontal_b+z.side,
                                        landing::policy.friction*q.floor);
            require(delta.loss>=-1.e-12,"support created energy");
            q.side_loss_J+=delta.loss;
            q.side_work_J+=delta.x*z.side;
            x+=delta.x;
            u=delta.u;
            q.motion_J=.5*m*(sq(u)-sq(o.lateral));
            q.cross_J=exchanged+q.side_work_J-q.side_loss_J-q.motion_J+q.rotation_J;
        } else if(o.translation) {''')
    (here/'table.hpp').write_text(obj)


def build():
    info=manifest()
    so=K.location('placement',info)
    dest=so.parent
    dest.mkdir(exist_ok=True,parents=True)
    stamp=dest/'sha256'
    if not so.is_file() or not stamp.is_file() or K.digest(so)!=stamp.read_text():
        with tempfile.TemporaryDirectory(dir=dest) as tmp:
            here=Path(tmp)
            (here/'m4').mkdir()
            for filename in ('step.c','execute.hpp'):
                (here/'m4'/filename).write_bytes((finger.M4/filename).read_bytes())
            finger.carry(here)
            (here/'m4/step.c').rename(here/'carried.inc')
            adapt(here)
            subprocess.run(['nice','-n','12',*finger.OPTIONS,'-I',tmp,'-I',str(K.SIM),
                  '-I',str(T.HERE),'-I',str(BENCH),'main.cpp','-o',so.name],cwd=tmp,
                  timeout=240,check=True)
            T.require(info==manifest(),'input drift')
            (here/so.name).replace(so)
            stamp.write_text(K.digest(so))
        (dest/'inputs.json').write_text(info)
    return so


@lru_cache
def native():
    so=K.location('placement',manifest())
    T.require(so.is_file() and K.digest(so)==(so.parent/'sha256').read_text(),'build placement')
    x=ct.CDLL(str(so))
    x.d_policy.argtypes=[P.lab.A]
    x.d_policy.restype=ct.c_int
    x.d_ground.argtypes=[ct.c_int,P.lab.A,P.lab.A]
    x.d_ground.restype=None
    return x


@contextmanager
def route(plan):
    vals=np.array(astuple(plan),float)
    T.require(np.all(np.isfinite(vals)) and 0.<=plan.friction<=2. and
              0.<=plan.ramp<=.25 and 0.<=plan.soft<=1. and 0.<=plan.settle<=.1 and
              0.<plan.clearance<=.001,'release policy')
    lib=native()
    lib.d_policy(vals)
    old=P.B.native
    P.B.native=lambda name:lib if name=='sim' else old(name)
    try:yield
    finally:P.B.native=old


ARMS={'old':Plan(),'extra':Plan(clearance=.0006),
      'fall':Plan(ramp=.090,soft=.25),'tozero':Plan(ramp=.120),
      'gentle':Plan(ramp=.17,soft=.05,settle=.03),
      'brief':Plan(ramp=.045,soft=.05),'pause':Plan(ramp=.085,soft=.12,settle=.035)}


def outcome(ps,i,seed,plan):
    with route(plan):
        q=[P.grip(ps,i,seed,delay=delay,rate=240.) for delay in [0.,.16]]
    a,b=[P.place(y) for y in q]
    def touch(y,t):
        idx=round(20000*(t['landing']+.5))
        if idx>len(y):return 0.,0.
        return (float(max(y.peak[idx-1000:idx])),
                float(max(abs(y.center[idx-1000:idx]-y.center[idx-1000]))))
    contact=[touch(y,r) for y,r in zip(q,[a,b])]
    return H.serialize(dict(placed=a['success']*b['success'],early=max(a['early'],b['early']),
            residual=max(h[0] for h in contact),motion_mm=1000.*max(h[1] for h in contact),
            peak=max(a['peak_N'],b['peak_N']),trip=max(a['trip'],b['trip']),
            stroke=max(a['travel_mm'],b['travel_mm']),clear=a['clear']*b['clear'],
            gap_mm=min(min(float(t.gapL[-1]),float(t.gapR[-1])) for t in q)*1.e3,
            retreat_mm=1.e3*max(max(-y.xL.min(),-y.xR.min()) for y in q)))


def job(args):
    seed,i,label,plans,frictions=args
    ps=[H.L.hardware(seed,j,H.recipe(label))[0] for j in (2*i,2*i+1)]
    q=[]
    for c in frictions:
        for name in plans:
            z=dict(design=label,pair=i,seed=seed,friction=c,plan=name)
            if None in ps:
                q.append(z|dict(refused=1))
                continue
            try: z.update(outcome(ps,i,seed,replace(ARMS[name],friction=c)))
            except (ValueError,RuntimeError,FloatingPointError) as e:z.update(exception=str(e))
            q.append(z)
    return q


def cases():
    for i in range(120):
        yield SEED,i,'default',tuple(ARMS),(0.,.02,.30)
        for label in ('pivot','chosen'):
            yield SEED,i,label,('old','gentle','pause'),(0.,.30)


def summary(rows):
    print('errors',sum('exception' in x for x in rows))
    print('N, completed, early, did not clear, trip, over 8mm, p95 mm retreat')
    for k in dict.fromkeys((x['design'],x['friction'],x['plan']) for x in rows):
        a=[x for x in rows if (x['design'],x['friction'],x['plan'])==k]
        b=[x for x in a if 'placed' in x]
        print(*k,len(a),sum(x['placed'] for x in b),sum(x['early'] for x in b),
          sum(not x['clear'] for x in b),sum(x['trip'] for x in b),sum(x['stroke']>8. for x in b),
          round(float(np.percentile([x['retreat_mm'] for x in b],95)),4) if b else None)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--build',action='store_true')
    cli.add_argument('--record',action='store_true')
    cli.add_argument('--summary',action='store_true')
    arg=cli.parse_args()
    if arg.summary:rows=T.data('placement')
    else:
        build()
        if arg.build:raise SystemExit
        rows=T.collect(job,list(cases()),every=10)
        T.evidence('placement',rows,arg.record)
    summary(rows)
