"""Bound a synthetic stationary motor experiment and estimate its series impedance."""
import argparse
import dataclasses as dc
import subprocess as sp
import math
from functools import lru_cache
import numpy as np
from . import observed as o,stage
from .held import HERE,EVIDENCE,need,digest,data_hash,canonical
from .baseline import save,tab,rounded
from .native import compile_native

PROFILES=('P','arm','H6')
METHODS=('command','direction','table','scaled','individual','terminal','delayed')
BLOCK={'P':64,'arm':24,'H6':8}
FREQ=60000
# Trial corners. These values are not characterization of any part.
CORNERS={'normal':(1.,1.,1.,10),'warm':(1.4,.84,1.3,10),'cold':(.83,1.13,.75,10),
         'short':(1.,1.,1.,6),'long':(1.,1.,1.,15),'soft':(1.,.55,1.,10),
         'sag':(1.,1.,1.,10),'smallcap':(1.,1.,1.,10),'largecap':(1.,1.,1.,10),
         'unreported':(1.,1.,1.,12)}
UNIT=('normal','smallcap','largecap','unreported')


@dc.dataclass(frozen=True)
class Trial:
    path:str
    corner:str='normal'
    phase:int=0
    split:int=48
    fault:int=0
    calibration:bool=False

    @property
    def key(self):return f'{self.path}_{self.corner}_{self.phase}_{self.split}_{self.fault}_{int(self.calibration)}'

    @lru_cache(maxsize=512)
    def target(self):
        t,_=o.d.case(self.path,'lag_clean_240')
        values=t.line().split()
        keys='dc R L kt gear eff J wire shunt switch cap diode delay span peak'.split()
        p=dict(zip(keys,map(float,values[9:24]),strict=True))
        prof=stage.PROF[t.run.motor]
        need(p['R']==prof['R'] and p['peak']==prof['peak'] and p['span']==prof['span'],'Drive profile changed')
        base=p['R']+p['wire']+p['shunt']+p['switch']
        amps=.35*prof['continuous']
        p['amplitude']=base*amps+.004*p['dc']
        p['nominal_dc']=p['dc']
        p['hold']=max(32,8*round(4.*FREQ*p['L']*1.e-6/base/8))
        p['limit']=.8*prof['continuous']
        p['budget']=.35
        scale,ratio,bridge,blank=CORNERS[self.corner]
        p['R']*=scale
        p['L']*=ratio
        p['nominal_switch']=p['switch']
        p['switch']*=bridge
        if self.corner=='sag':p['dc']*=.80
        if self.corner=='smallcap':p['cap']*=.7
        if self.corner=='largecap':p['cap']*=1.3
        if self.calibration:
            need(self.corner in UNIT,'Unknown calibration board')
            p['amplitude']*=1.35
            p['R']*=1.07
            p['L']*=.90
        p['stated_blank']=10 if self.corner=='unreported' else blank
        p['blank']=blank*16
        if self.fault==4:p['limit']*=.1
        if self.fault==5:p['budget']=.001
        return p

    def stimulus(self):
        d=self.target()
        keys='dc R L kt gear eff J wire shunt switch cap diode blank'.split()
        return ' '.join(map(str,[self.key,*(d[k] for k in keys),self.split,self.phase,
                     d['limit'],d['budget'],d['amplitude'],d['hold'],self.fault]))+'\n'


def experiment(items):
    source=HERE/'tools/identify.cpp'
    binary,info=compile_native('identify',source,[HERE/'plant/motor.hpp',HERE/'plant/charge.hpp'])
    text=''.join(t.stimulus() for t in items)
    result=sp.run([binary],input=text,text=True,capture_output=True,timeout=150,check=True).stdout
    info.update(stimulus=data_hash(text.encode()),raw=data_hash(result.encode()),
                config=digest(stage.PROFILES),numpy=np.__version__)
    blocks=result.split('summary ')
    need(len(blocks)==len(items)+1,'Experiment boundary')
    measures=[]
    for i,t in enumerate(items):
        header,block=blocks[i].split('\n',1) if i==0 else blocks[i].split('\n',2)[1:]
        status,periods,peak,motion,heat,energy,torque,error=map(float,blocks[i+1].split('\n',1)[0].split())
        data=np.fromstring(block,sep=' ').reshape(-1,6)
        need(header==t.key and periods==len(data) and status==t.fault,'Aborted '+t.key+' '+str(status))
        measures.append((t,data,dict(code=int(status),cycles=int(periods),peak_A=peak,
                         travel_rad=motion,heat_J=heat,total_J=energy,torque_Nm=torque,balance_J=error)))
    return measures,info


def taps(d,values,seed):
    # Synthetic external instrumentation. Sample one current at the
    # beginning and end of each carrier. Integrate terminal voltage.
    step=d['span']/1638.4
    rng=np.random.Generator(np.random.PCG64(seed))
    amps=np.r_[values[:,2],values[-1,3]]
    volts=values[:,5]
    if seed:
        amps=step*np.rint(amps*(1+rng.uniform(-.0025,.0025))/step+
                          rng.uniform(-.25,.25)+rng.normal(0.,.3,size=len(amps)))
        volts=.0005*np.rint((volts*(1+rng.uniform(-.002,.002))+rng.uniform(-.001,.001)+
                                   rng.normal(0.,.002,size=len(volts)))/.0005)
    return amps,volts


def average(x,n):
    return x.reshape(-1,n).mean(axis=1)


def reference(d,data,seed):
    # Infer an odd error curve from a separate reference fixture.
    amps,volts=taps(d,data,seed)
    current=(amps[1:]+amps[:-1])*.5
    mag=np.abs(current)
    error=(data[:,1]-volts-d['nominal_switch']*current)*np.sign(current)
    step=d['span']/256
    edges=np.arange(0,mag.max()+step,step)
    bins=np.digitize(mag,edges)
    centers=[0.]
    values=[0.]
    for i in range(1,len(edges)):
        mask=bins==i
        if mask.any():
            centers.append(float(np.mean(mag[mask])))
            values.append(float(np.median(error[mask])))
    return np.array(centers),np.array(values)


def fit(d,data,seed,method,n=8,lookup=None):
    amps,volts=taps(d,data,seed)
    need(method in (*METHODS,'internal'),'Estimator')
    if method in ('command','direction','table','scaled','individual'):volts=data[:,1]
    if method=='delayed':volts=np.r_[0.,0.,volts[:-2]]
    current=.5*(amps[1:]+amps[:-1])
    # Fit integral voltage over disjoint blocks, holding the last four
    # segments out. Tests with true means separate the sampling error.
    if method=='internal':current=data[:,4]
    if method in ('table','scaled','individual'):
        v=d['dc']/d['nominal_dc'] if method!='table' else 1.
        b=d['stated_blank']/10. if method!='table' else 1.
        correction=np.interp(np.abs(current)*b/v,*lookup)*b*v
        volts=volts-np.sign(current)*correction
    mean=average(current,n)
    slope=np.diff(amps[::n])*(FREQ/n)*1.e-6
    signals=[mean,slope,np.ones(len(mean))]
    if method=='direction':signals.append(average(np.sign(current),n))
    x=np.stack(signals,axis=1)
    y=average(volts,n)
    train=data[::n,0]<6
    sol,_,rank,_=np.linalg.lstsq(x[train],y[train],rcond=None)
    pred=x@sol
    target=d['R']+d['wire']+d['shunt']
    truth=target+d['switch']
    r=sol[0]+(d['switch'] if method=='internal' else d['nominal_switch'] if method in ('terminal','delayed') else 0.)
    l=sol[1]
    rms=float(np.mean((pred[~train]-y[~train])**2)**.5)
    relative=rms/np.sqrt(np.mean(y[~train]**2))
    cond=np.linalg.cond(x[train]/np.linalg.norm(x[train],axis=0))
    return dict(seed=seed,method=method,group=n,fit_mohm=r*1000,true_mohm=truth*1000,
           fit_uH=l,true_uH=d['L'],R_pct=100*(r/truth-1),L_pct=100*(l/d['L']-1),
           offset_mV=sol[2]*1e3,drop_mV=sol[3]*1e3 if len(sol)>3 else 0.,
           rank=rank,condition=cond,holdout_mV=1000*rms,holdout_pct=100*relative)

def collection():
    for p in PROFILES:
        for k in UNIT:yield Trial(p,k,calibration=True)
        for k in CORNERS:
            for phase in range(3):yield Trial(p,k,phase)
        for code in range(1,7):yield Trial(p,fault=code)
        for split in (24,96,192):yield Trial(p,split=split)


def basis(samples):
    return {(t.path,t.corner):reference(t.target(),v,4307) for t,v,_ in samples if t.calibration}


def coefficients(t,trace,seed,method,curves):
    corner=t.corner if method=='individual' and t.corner in UNIT else 'normal'
    res=fit(t.target(),trace,seed,method,BLOCK[t.path],curves[t.path,corner])
    return {k:float(v) if isinstance(v,np.floating) else int(v) if isinstance(v,np.integer) else v
            for k,v in res.items()}


def verify(record=False):
    samples,info=experiment(list(collection()))
    curves=basis(samples)
    rows=[]
    tests=[]
    drift=[]
    traces=[]
    need(len(samples)==129 and len(curves)==12,'Identification inventory')
    convergence={}
    for t,data,limits in samples:
        d=t.target()
        need(abs(limits['balance_J'])<1e-8,'Power balance')
        report=dict(case=t.key,kick_J=.5*d['J'] if t.fault==3 else 0.,path=t.path,corner=t.corner,phase=t.phase,split=t.split,calibrate=int(t.calibration),
                    limit_A=d['limit'],budget_J=d['budget'],peak_command_V=d['amplitude'],**limits)
        if t.fault:
            if t.fault==1:need(limits['peak_A']==0 and not len(data),'Unauthorized start')
            if t.fault==3:need(limits['travel_rad']>.001,'No motion trip')
            if t.fault==4:need(limits['peak_A']>d['limit'],'No current trip')
            if t.fault==5:need(limits['total_J']>d['budget'],'No energy trip')
            tests.append(rounded(dict(report,oracle_R_pct='',oracle_L_pct='')))
            continue
        need(limits['peak_A']<d['limit'] and limits['travel_rad']==0 and limits['total_J']<=d['budget']
             and len(data)==10*d['hold'],'Invalid stationary test')
        ideal=fit(d,data,0,'internal',BLOCK[t.path])
        need(max(abs(ideal[k]) for k in ('R_pct','L_pct','holdout_pct'))<1e-7,
             'Winding voltage identity')
        tests.append(rounded(dict(report,oracle_R_pct=ideal['R_pct'],oracle_L_pct=ideal['L_pct'])))
        if t.calibration:continue
        if not t.phase and t.corner=='normal':convergence[t.path,t.split]=data
        if t.split!=48:continue
        if not t.phase and t.corner=='normal':
            for i,(index,command,before,after,mean,terminal) in enumerate(data):
                if i%max(1,d['hold']//40):continue
                traces.append(rounded(dict(motor=t.path,carrier=i,segment=int(index),
                                    applied_V=terminal,demand_V=command,mean_A=mean,start_A=before,end_A=after)))
        for seed in range(1,17):
            for method in METHODS:
                res=coefficients(t,data,seed,method,curves)
                need(all(math.isfinite(v) for k,v in res.items() if k!='method') and
                     res['rank']==(4 if method=='direction' else 3),'Rank')
                rows.append(rounded(dict(path=t.path,corner=t.corner,phase=t.phase,**res)))
    for path in PROFILES:
        prior=np.inf
        for coarse,fine in ((24,48),(48,96),(96,192)):
            a,b=convergence[path,coarse],convergence[path,fine]
            dv=np.max(abs(a[:,5]-b[:,5]))
            di=np.max(abs(a[:,3]-b[:,3]))
            drift.append(rounded(dict(path=path,base=coarse,refined=fine,peak_change_A=di,peak_change_V=dv)))
            quantum=Trial(path).target()['span']/1638.4
            scaled=max(di/quantum,dv/.002)
            need(scaled<.06 and scaled<prior*.35,'Time refinement')
            prior=scaled
    for reference_name in ('normal','individual'):
        fit_rows=[x for x in rows if x['method']=='individual' and
                  (reference_name=='individual' or x['corner']=='normal')]
        print(reference_name, len(fit_rows),'max absolute errors',
              *(max(abs(row[k]) for row in fit_rows) for k in ('R_pct','L_pct','holdout_pct')))
    need(len(rows)==10080,'Fitted trial count')
    points=[rounded(dict(path=p,corner=k,amps=float(i),error_V=float(v)))
            for (p,k),(xs,ys) in curves.items() for i,v in zip(xs,ys,strict=True)]
    info['sources']={f:digest(HERE/f) for f in ('identify.py','ranges.py','referee.py','dual_input.py',
                          'm4drive.py','stage.py','observed.py')}
    info['tables']=[data_hash(tab(t).encode()) for t in (tests,rows,drift,points,traces)]
    save(EVIDENCE/'identification.csv',tab(tests),record)
    save(EVIDENCE/'identified.csv',tab(rows),record)
    save(EVIDENCE/'identification-step.csv',tab(drift),record)
    save(EVIDENCE/'drive-error.csv',tab(points),record)
    save(EVIDENCE/'identification-trace.csv',tab(traces),record)
    save(EVIDENCE/'identification.json',canonical(info),record)
    print(len(samples),'stationary trials',len(rows),'fits')


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--record',action='store_true')
    verify(cli.parse_args().record)
