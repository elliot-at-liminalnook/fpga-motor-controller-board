"""Lock moving-load coupling to the archived pulse law and a different field calculation."""
import argparse
import ctypes as ct
import numpy as np
from . import rotary as d
from .rotary import b,c,sc,T
from .records import check,receipt,EVIDENCE

INPUTS=[*d.WHEEL,__file__,'docs/rev-e/BALANCE-CASES.md']
INDICES=range(7900,7904)
N=660


def compare(lib):
    fn=ct.CDLL(str(lib)).drive_compare
    fn.argtypes=[ct.POINTER(d.Buffers),ct.c_int,b.F64,ct.c_int,b.F64,ct.c_int,b.F64]
    fn.restype=ct.c_int
    return fn


def demand(v,base='stationary'):
    t=T*np.arange(v.n)
    amps=v.amp*np.where(t<.01,.02,np.where(t<.020,.6,-.4))
    constant=v.voltage+0.*t
    if base=='stationary':
        z=t*0.
        return np.column_stack((z,z,z,amps,constant,constant))
    # Deliberately change sign after smooth acceleration from rest.
    a=v.angle*.75
    w=2.*np.pi*44.
    return np.column_stack((a*(1.-np.cos(w*t))/w,a*np.sin(w*t),
                           a*w*np.cos(w*t),amps,constant,constant))


def draw(fn,x,stage,inputs):
    data=d.package(x,stage,x.b.n)
    out=np.full((x.b.n,len(c.TRACE)),np.nan)
    ref=np.full((x.b.n,6),np.nan)
    rc=fn(ct.byref(data),x.b.n,inputs,6,out,len(c.TRACE),ref)
    check(not rc and np.isfinite(out).all() and np.isfinite(ref).all(),
          ('dynamic mirror',x.b.motor,rc))
    return dict(zip(c.TRACE,out.T,strict=True)),ref


def match(fn,impl,x,stage):
    slow=sc.s.rc.code_to_set('rapid1')
    fast=sc.s.fit.methods()[sc.PLAN.mode]
    duty=demand(x.b)
    cmd=np.column_stack((duty[:,3:],np.ones(x.b.n)))
    finish,w,_=sc.s.run(impl,x,sc.t.power(stage,x.lot,x.index),
                    sc.t.capture(x.lot,x.index),fast,slow,cmd=cmd,samples=sc.PLAN.n)
    check(not finish['fault'],'original pulse path denied nominal')
    block,_=draw(fn,x,stage,duty)
    applied=[k for k in w if k.startswith('slot')]
    different=sum(np.count_nonzero(block[k]!=w[k]) for k in applied)
    maxerr=lambda col:float(np.max(np.abs(block[col]-w[col])))
    signed=demand(x.b,'turn')
    move,ref=draw(fn,x,stage,signed)
    y=x.b.initial+signed[:,0]
    phys=x.d.plant.machine
    theta=phys.axis(y)
    data=phys.coefficient(y)*x.b.power
    a=x.d.plant.sensor
    expected=a.raw(a.angle(y))
    raw=np.column_stack((signed[:,1],np.cos(theta),np.sin(theta),
                  data[:,0]-data.mean(axis=1),(data[:,1]-data[:,2])/np.sqrt(3.)))
    check(np.max(np.abs(ref[:,5]-expected))==0.,'encoder map')
    mag=float(np.max(np.abs(ref[:,:5]-raw)))
    row=dict(index=x.index,motor=x.b.motor,stage=stage,phases=phys.order,encoder=a.sign,
             rows=x.b.n,carrier_codes=9*x.b.n,errors=int(different),torque_Nm=maxerr('torque'),
             angle_rad=maxerr('reported_position'),read_A=maxerr('read_q'),true_A=maxerr('q'),
             field_difference=mag,balance_J=float(np.max(np.abs(move['balance']))))
    print(row,flush=True)
    check(different==0 and maxerr('torque')<1.e-8 and maxerr('reported_position')==0. and
          maxerr('read_q')==0. and mag<2.e-12 and row['balance_J']<1.e-9,'drive mismatch')
    return row


def run(record=False):
    plant,meta=d.library()
    read=compare(plant)
    encoder,wire=sc.wire.library()
    stored,original=sc.d.library(high=True,early=True)
    impl=sc.d.connect(stored)(sc.PLAN)
    rows=[]
    for i in INDICES:
        for key,stage in [('BW','I'),('M83','S'),('GBM','G'),('D50','S')]:
            v=c.Spec(motor=key,n=N,case='rest')
            x=c.prepare(sc.wire.connect(encoder),'development',i,v)
            rows.append(match(read,impl,x,stage))
    files=b.cc.write('rotary',[('match',rows,False)],record)
    receipt('rotary',INPUTS,dict(bridge=meta,encoder=wire,baseline=original),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
