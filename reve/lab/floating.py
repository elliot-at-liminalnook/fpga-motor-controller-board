"""Propagate the high-side supply along actual 60 kHz current and duty histories."""
import argparse
import ctypes as ct
from dataclasses import replace
from itertools import product
from multiprocessing import get_context

import numpy as np
from revc import refresh as r
from . import heat_sweep as h,compile as build
from .heat_sweep import p,f,m,check,T,DT

C='reve/lab/floating.c'
INPUTS=[*h.INPUTS,h.__file__,C,__file__,r.__file__,r.DATA,build.__file__,
        m.EVIDENCE/'hot.json',m.EVIDENCE/'hot-cases.csv']
ARRAY=np.ctypeslib.ndpointer(dtype='f8',flags=('C_CONTIGUOUS','ALIGNED'))
TOOLS=FN=None
BASIC,_,_,HEAVY,REGULATED,HIGH=r.uses()
PROFILES=[('typical',BASIC,r.BAT,470.),('stress',HEAVY,r.BAT,470.),
          ('size',HEAVY,r.BAT,2200.),('path',HEAVY,r.PMEG,1000.),
          ('low_drop',REGULATED,r.PMEG,1000.),('controlled',REGULATED,r.BAT,1000.),
          ('high',HIGH,r.BAT,470.)]


def executable(so=None):
    fn=ct.CDLL(str(so or (m.OUT/'bin/floating.so'))).replenishment
    fn.argtypes=[ct.c_int,ARRAY,ARRAY,ARRAY,ct.c_double,ct.c_double,ct.c_double]
    fn.restype=ct.c_int
    return fn


def apply(program,cap,raw,value):
    data=np.ascontiguousarray(raw,dtype=float)
    check(data.ndim==2 and data.shape[1]==3 and np.isfinite(data).all(),'charge input')
    result=np.zeros((len(data),4))
    k=program(len(data),np.array(cap.path.steps,dtype=float),data,result,value,cap.nf,cap.use.bias_mA*.001)
    check(k==0 and np.isfinite(result).all(),('charge evolution',k))
    return result


def repeat(fn):
    for name,use,part,nf in PROFILES:
        for hz,duty,amps in product([40000.,60000.,100000.],[.5,.85,.92],[-60.,0.,60.]):
            cap=r.Pulse(use,part,float(part==r.PMEG),amps,nf,hz,duty)
            _,time,_,q,rail=cap.conditions()
            dc=cap.result()
            solutions=[]
            for entry in (3.86,5.18):
                seq=apply(fn,cap,np.tile([q,time,rail],(500,1)),entry)
                solutions.append(max(abs(seq[-1,0]-dc['low_V']),abs(seq[-1,1]-dc['high_V']),
                              abs(1000.*seq[-1,2]-dc['peak_mA'])*.001))
            check(max(solutions)<1.e-8,('fixed point',solutions))
            yield dict(condition=name,hz=hz,duty=duty,amps=amps,end=dc['low_V'],
                       peak_mA=dc['peak_mA'],from_low=solutions[0],from_high=solutions[1])


def waveform(log,cap,j,readout):
    u=cap.use
    start=log['up_at'][:-1,j]
    lower=log['low_start'][:-1,j]
    high=(log['down_at'][:-1,j]-log['high_start'][:-1,j])*1.e9
    window=(T+log['up_at'][1:,j]-lower)*1.e9-u.lost_ns
    dark=(lower-start)*1.e9+u.lost_ns
    check(min(high)>0. and min(window)>0.,'no recharge interval')
    packet=u.gate_nC+u.dynamics_nC+u.diode_nC
    packet=packet+dark*u.bias_mA*.001+high*(u.leak_mA+u.back_mA)*.001
    a=log['falling'][:-1,j]
    b=log['rising'][1:,j]
    amps={'start':a,'end':b,'center':.5*(a+b)}[readout]
    rail=u.vdd+amps*.001*u.hot_mohm
    return np.column_stack((packet,window,rail)),amps


def jobs():
    for id,(lot,i,label,spec,old) in enumerate(h.catalog()):
        if spec.stage!='G' or label=='foot' or label in ('replay','long'):continue
        yield id,lot,i,label,spec
    for i in range(9790,9793):
        for k,(motor,ratio,speed) in enumerate(product(('M83','D50','H'),(8,12),(24.,32.,36.))):
            spec=p.Load(stage='G',gear=ratio,velocity=speed,motor=motor,clean=motor=='H',
                        span=100.,factor_L=.55,plateau=.05)
            yield 1000+18*(i-9790)+k,'challenge',i,'saturation',spec


def task(arg):
    id,lot,i,label,profile=arg
    z=h.explicit(profile)
    x=p.configuration(TOOLS[-1],lot,i,z)
    schedule,inputs=p.command(z)
    inputs[:,3]*=8./z.gear
    tag=dict(id=id,title=label,device=i,motor=z.motor,gear=z.gear,speed=z.velocity)
    if not x.d.accepted:return [dict(tag,status='calibration')],[]
    take,fn,_,_=TOOLS
    (fault,w),log=m.acquired(take,len(inputs),lambda:p.evaluate(fn,x,z,inputs))
    n=len(w['q'])
    if n==0:return [dict(tag,status='drive',reason=fault)],[]
    check(len(log['up_at'])>=3*n,'carrier count')
    log=f.cut(log,0,n)
    tag.update(status='partial' if fault else 'complete',reason=fault,ticks=n,peak_A=max(w['peak']),
               clipped=int(np.sum(w['limited'])))
    results=[];tracks=[]
    for name,use,part,nf in PROFILES:
        cap=r.Pulse(use,part,float(part==r.PMEG),nf=nf)
        for j in range(3):
            modes=('start','center','end') if name in ('stress','path','low_drop') else ('center',)
            for method in modes:
                raw,current=waveform(log,cap,j,method)
                # Start charged. This test cannot grant startup.
                data=apply(FN,cap,raw,4.45)
                low=np.min(data[:,:2],axis=1)
                highest=np.max(data[:,:2],axis=1)
                k=int(np.argmin(low))
                section=next(key for key,(a,b) in schedule.items() if a<=k//3<b)
                demand=np.sum(data[:,3]*raw[:,1])
                residual=demand-np.sum(raw[:,0]+use.bias_mA*.001*raw[:,1])-(data[-1,1]-4.45)*nf
                check(abs(residual)<1.e-4,'charge integral')
                logrow=dict(**tag,test=name,leg=j,method=method,window_ns=min(raw[:,1]),
                        duty_max=np.max((log['down_at'][:,j]-log['up_at'][:,j])/T),
                        lowest_V=min(low),highest_V=max(highest),peak_mA=1000*max(data[:,2]),
                        mean_mA=1000*demand/(len(data)*T*1.e9),
                        low=int(np.sum(low<r.FLOOR)),high=int(np.sum(highest>r.CEILING)),
                        outside=int(np.sum(data[:,2]>cap.path.end)),where=section,minimum=k,
                        current_A=current[k],interval_ns=raw[k,1],nC=raw[k,0],residual_nC=residual)
                results.append(logrow)
                if method=='center' and name in ('stress','low_drop'):
                    for sample in range(max(0,k-4),min(len(low),k+5)):
                        tracks.append(dict(id=id,leg=j,name=name,index=sample,low=data[sample,0],
                                     high=data[sample,1],amps=current[sample],
                                     ns=raw[sample,1],peak_mA=1000.*data[sample,2]))
    return results,tracks


def run(record=False,workers=1):
    global FN,TOOLS
    check(1<=workers<=4,'pool')
    file,compiled=build.build('floating',[C],c=True,shared=True)
    FN=executable(file)
    proof=list(repeat(FN))
    TOOLS,driver=m.library()
    tasks=list(jobs())
    rows=[];samples=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for n,(rset,waves) in enumerate(pool.imap(task,tasks),1):
            rows+=rset;samples+=waves
            if n%5==0:print(n,len(tasks),flush=True)
    files=p.cc.write('floating',[('fixed',proof,False),('duties',h.land.columns(rows),True),
                    ('traces',samples,True)],record)
    m.receipt('floating',INPUTS,dict(episodes=len(tasks),paths=len(rows),compiler=compiled,drive=driver,
                 comparisons=len(proof)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
