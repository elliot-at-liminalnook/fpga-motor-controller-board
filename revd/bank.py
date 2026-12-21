"""Operate eight simulated D actuators on one limited 6 V source."""
from __future__ import annotations
import argparse
import ctypes as ct
from dataclasses import dataclass,replace,astuple
from functools import lru_cache
import numpy as np
from revc.force.affordable import lab
from . import study as T,coupled as C,kernel as K

FIELDS='volts after requested_W rail_A source_J dump_J residual_J input_W'.split()
M=C.M
SEED=624386255
NBANK=16


@dataclass(frozen=True)
class Rail:
    target:float=6.
    ohms:float=.045        # Effective slope, V/A, includes distribution
    max_A:float=5.5
    lag:float=80.e-6       # assumed control lag
    cap:float=.00094       # effective capacitance
    bias:float=1.6         # logic and sensing W per bank
    steps:int=4            # rail integration steps per 50 us frame
    stiff:int=0
    drain:float=0.         # extra dump conductance above 6.2 V


BASE=Rail()
CASES={'ideal':Rail(stiff=1),'nominal':BASE,'large':Rail(max_A=11.),
      'derate':Rail(max_A=3.5),'small':Rail(max_A=2.),
      'weak':Rail(max_A=1.),'lean':Rail(cap=.00022),
      'late':Rail(cap=.00022,lag=.0002),'recover':Rail(cap=.00022,lag=.0002,drain=10.),
      'delay':Rail(lag=.0002),'distributed':Rail(ohms=.11),'fine':Rail(steps=16)}


@lru_cache
def native():
    so=K.native('gate')
    i,a=ct.c_int,lab.A
    so.d_bank.argtypes=[i,a,i,a,i,i,i,a,i,a,a,i,i,a,ct.c_char_p,ct.c_uint]
    so.d_bank.restype=i
    so.d_rail.argtypes=[a,i,a,a]
    so.d_rail.restype=None
    return so


def impulse(rail,load):
    p=np.require(load,dtype=float,requirements=['C','A'])
    T.require(p.ndim==1 and np.isfinite(p).all(),'pulse shape')
    out=np.empty((len(p),2))
    native().d_rail(np.array(astuple(rail),float),len(p),p,out)
    return out


def run(ps,frames,rail):
    a=np.array(astuple(rail),float)
    inputs=np.stack(frames)
    n,count,width=inputs.shape
    T.require(len(ps)==n and 0<n<=16 and all(p.snap=='sim' for p in ps),'wrong motor group')
    f=np.stack([p.parameters() for p in ps])
    maps=np.ascontiguousarray(np.stack([p.device.tables for p in ps]),dtype=float)
    T.require(maps.shape[1]==3 and np.isfinite(a).all() and
        width==len(K.finger.INPUT) and np.isfinite(inputs).all(),'inconsistent records')
    fields=M.B.SCHEMA['sim']['readout']
    raw=np.empty((n,count,len(fields)))
    out=np.empty((count,len(FIELDS)))
    why=ct.create_string_buffer(256)
    rc=native().d_bank(f.shape[1],f,maps.shape[2],maps,n,count,width,inputs,len(fields),
             raw,a,len(a),len(FIELDS),out,why,len(why))
    T.require(rc>=0,why.value.decode())
    end=rc or count
    return [lab.records(fields,x[:end]) for x in raw],lab.records(FIELDS,out[:end]),rc


def evaluate(ps,frames,rail):
    y,v,rc=run(ps,frames,rail)
    volts=v.after
    weak=np.flatnonzero((volts<5.4)|(volts>6.6))
    ok=rc==0 and not len(weak)
    scores=[M.J.grade(5,z,p.device.gap) for z,p in zip(y,ps)] if not rc else []
    average=lambda q:float(max(np.convolve(q,np.ones(20)*.05,mode='valid'))) if len(q)>=20 else None
    watts=v.requested_W
    return dict(complete=int(rc==0),frames=len(v),healthy=int(ok),seconds=len(v)*.00005,
           first_ms=float(weak[0]*.05+.05) if len(weak) else None,
           low=float(min(volts)),high=float(max(volts)),peak_A=float(v.rail_A.max()),
           peak_W=float(max(watts)),valley_W=float(min(watts)),
           demand_ms_W=average(watts),source_ms_W=average(v.input_W),
           dump_mJ=float(v.dump_J[-1]*1000),residual_nJ=float(max(abs(v.residual_J))*1.e9),
           trips=sum(s['trip'] for s in scores),
           sensor_peak=max(float(max(t.max_amp)) for t in y),
           leg_peak=max(float(max(t.peak)) for t in y),
           passes=[s['success'] for s in scores],earned=int(ok)*sum(s['success'] for s in scores))


def job(k):
    ps=[]
    for j in range(8*k,8*(k+1)):
        p,r=C.unit(SEED,j)
        T.require(not r.trip and r.travel_mm<=8.,'calibration trip')
        ps.append(p.modify(world=dict(feed=.49)))
    inputs=[p.device.inputs(5,0) for p in ps]
    rows=[]
    for label,s in CASES.items():
        key=dict(bank=k,limit=label)
        try: rows.append(key|evaluate(ps,inputs,s))
        except (ValueError,RuntimeError,FloatingPointError) as e:rows.append(key|dict(exception=str(e)))
    return rows


def summary(rows):
    print('exceptions',sum('exception' in x for x in rows))
    print('valid volts, complete, wins, trips, min volts, max volts, max A, peak W, 1ms W, rail 1ms W, lowest W')
    for label in CASES:
        q=[r for r in rows if r['limit']==label and 'exception' not in r]
        if q:
            print(label,*[sum(r[k] for r in q) for k in ('healthy','complete','earned','trips')],
                  *[round(f(r[k] for r in q if r[k] is not None),3) for f,k in
                    ((min,'low'),(max,'high'),(max,'peak_A'),(max,'peak_W'),(max,'demand_ms_W'),
                     (max,'source_ms_W'),(min,'valley_W'))])
    old=[r for r in rows if r['limit']=='nominal']
    new=[r for r in rows if r['limit']=='fine']
    if not any('exception' in r for r in old+new):
        print('substep change',max(abs(x[k]-y[k]) for k in ('low','high') for x,y in zip(old,new)),
              sum(x['passes']!=y['passes'] for x,y in zip(old,new)))


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--build',action='store_true')
    p.add_argument('--summary',action='store_true')
    p.add_argument('--record',action='store_true')
    a=p.parse_args()
    if a.summary:rows=T.data('bank')
    else:
        K.build('gate')
        if a.build:raise SystemExit
        M.I.build()
        rows=T.collect(job,range(NBANK),workers=3,every=2)
        T.evidence('bank',rows,a.record)
    summary(rows)
