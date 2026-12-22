"""Switch-specific periodic heats. Keep local surfaces and the external boundary distinct."""
from dataclasses import dataclass
import argparse
import csv
import ctypes as ct
import math
from multiprocessing import get_context
import numpy as np
from . import hot_cycle as z
from .hot_cycle import prior as c,check,p,T,EVIDENCE,receipt
from .compile import build
from .records import OUT

CPP='reve/lab/periodic.c'
LEVELS=EVIDENCE/'hot_cycle-levels.csv'
INPUTS=[*z.INPUTS,z.__file__,__file__,CPP,LEVELS,EVIDENCE/'hot_cycle.json']
PATHS=('board','board+5','TGP20-slab')
BATHS={'private':(3.,10.,6),'shared':(1.,40.,7)}
FN=DATA=None


def network(face,terms=32):
    check(face in PATHS and 1<=terms<=96,'surface')
    branches=[(r,r*cap) for r,cap in c.FOSTER['case' if face.startswith('TGP') else 'board']]
    if face=='board+5':branches.append((5.,0.))
    if face=='TGP20-slab':
        d=.001016*.80
        alpha=6./(3200.*1000.)
        modes=[]
        for j in range(terms):
            idx=np.pi*(2*j+1)
            modes.append((8.*d/(6.*c.AREA*1.e-6*idx*idx),(2.*d/idx)**2/alpha))
        rest=c.pad_K_W('TGP20')-sum(k[0] for k in modes)
        check(rest>0.,'negative contact')
        branches.extend([*modes,(rest,0.)])
    return branches


def connect():
    global FN
    FN=ct.CDLL(str(OUT/'bin/periodic.so')).repeated
    vector=np.ctypeslib.ndpointer(dtype=np.float64,flags=('C_CONTIGUOUS','ALIGNED'))
    FN.argtypes=[ct.c_uint]*5+[ct.c_double,vector,vector,vector]
    FN.restype=ct.c_int


def library():
    _,data=build('periodic',[CPP],c=True,shared=True)
    connect()
    return data


def periods(trace,duration):
    span=(duration/trace.dt-len(trace.high))/len(trace.low)
    check(abs(span-round(span))<1.e-9 and span>=-1.e-9,'fractional gap')
    return int(round(span))


def response(trace,duration,modes,which):
    n,l=len(trace.high),len(trace.low)
    repeats=periods(trace,duration)
    total=np.zeros((n+3*l,len(which)))
    x=np.ascontiguousarray(np.vstack((trace.high[:,which],trace.low[:,which])),dtype=np.float64)
    m=np.ascontiguousarray(modes,dtype=np.float64)
    check(m.shape==(len(modes),2) and x.shape==(n+l,len(which)),'shape')
    err=FN(len(which),len(modes),n,l,repeats,trace.dt,m,x,total)
    check(err==0 and np.isfinite(total).all(),'thermal solve')
    return total if repeats else total[:n]


def profile(trace,duration,values):
    if not periods(trace,duration):
        return float(np.max(values)),float(np.max(values))
    n=len(trace.high)+2*len(trace.low)
    return float(np.max(values[:n])),float(np.max(values))


def continuous_peak(face,scale,interval):
    # If each step's nonnegative power is distributed at its hottest
    # instant, compare the maximum possible within-step temperature
    # to our uniform source. Applies to intrinsic device terms only.
    total=0.
    for r,t in network(face)[:3]:
        d=interval/t
        total+=r*scale*(d/(-np.expm1(-d))-1.+d)
    return total


def same_length(trace,duration):
    return (np.vstack([trace.high,*([trace.low]*3)])
            if periods(trace,duration) else trace.high)


def rectangular(trace,duration,face,cooler):
    boost,low=trace.high[:trace.n],trace.low
    r,cap,i=BATHS[cooler]
    peak=float(np.max(np.mean(boost[:,:6],axis=0)))
    base=float(np.max(np.mean(low[:,:6],axis=0)))
    hot=float(np.max(boost[:,:6]))
    quiet=float(np.max(low[:,:6]))
    plate=c.reservoir(r,cap,float(low[:,i].mean()),float(boost[:,i].mean()),trace.on,duration)
    return plate+c.surface(face,base,peak,trace.on,duration),plate+c.surface(
        face,quiet,hot,trace.on,duration)


def evaluate(pr,work,duration,terms,tag,details=False):
    baths={}
    mean=work.mean(duration)
    chip=same_length(work,duration)[:,:6]
    for cooler,(r,cap,j) in BATHS.items():
        bath=response(work,duration,[(r,r*cap)],[j])
        baths[cooler]=bath
    probes=[];panels=[]
    base=None
    for face in PATHS:
        if face=='board+5':
            thermal=base+5.*chip
        else:
            thermal=response(work,duration,network(face,terms),range(6))
        if face=='board':base=thermal
        check(thermal.shape==chip.shape,'source indexing')
        rowdev=continuous_peak(face,float(chip.max()),work.dt)
        for cooler,plate in baths.items():
            r,cap,k=BATHS[cooler]
            theta=thermal+plate
            lo,hi=profile(work,duration,theta)
            hmax=np.unravel_index(np.argmax(theta),theta.shape)
            index,device=hmax
            min_board=float(np.min((c.TARGET-50.-base-plate)/np.maximum(chip,1.e-12)))
            meanheat,over=rectangular(work,duration,face,cooler)
            cols=dict(id=pr,period=duration,bin=tag,terms=terms,surface=face,mount=cooler,
                peak_C_40=40.+hi,peak_C_50=50.+hi,best_C_50=50.+lo,envelope_K=hi-lo,
                chip=z.NAMES[device],at_s=index*work.dt+work.dt if index<len(work.high) else '',
                during=int(index<work.n),enter_C_50=50.+max(theta[0]),plate_C_50=50.+plate[index,0],
                chip_W=chip[index,device],local_K=thermal[index,device],intrinsic_bound_K=rowdev,
                board_max_extra_K_W=min_board,rect_C_50=50.+meanheat,worst_C_50=50.+over,
                mean_plate_C_50=50.+r*mean[k],avg_W=mean[k],motor_W=mean[8],
                pass40=int(hi+40.<=c.TARGET),pass50=int(hi+50.<=c.TARGET))
            panels.append(cols)
            if details and cooler=='shared':
                step=30
                for a in range(0,len(work.high),step):
                    y=slice(a,a+step)
                    level=np.max(theta[y],axis=0)+50.
                    probes.append(dict(id=pr,period=duration,path=face,from_s=a*work.dt,
                     plate=50.+np.mean(plate[y]),**dict(zip(z.NAMES,level,strict=True))))
    return panels,probes


def analytic():
    # Prescribed heat step at the beginning of each cycle, including
    # zero low load and a repeated low-only half second.
    rows=[]
    for face in PATHS:
        for duration in (.5,2.,58.):
            for terms in (32,64) if face=='TGP20-slab' else (32,):
                a=np.full((500,1),1.53)
                b=a.copy()
                a[:240]=5.6
                x=z.Cycle(a,b,240,.001).verify()
                result=response(x,duration,network(face,terms),[0])
                predicted=float(result[:500].max())
                truth=c.surface(face,1.53,5.6,.24,duration)
                if terms!=32:
                    truth+=(5.6-1.53)*(c.slab('TGP20',.24,duration,terms)
                                      -c.slab('TGP20',.24,duration,32))
                check(abs(predicted-truth)<1.e-9,'rectangle mismatch')
                rows.append(dict(face=face,terms=terms,period=duration,
                            predicted=predicted,expected=truth,delta=predicted-truth))
    return rows


def candidate(job):
    idx,(i,gear,motion,on)=job
    work,data=z.history(i,gear,motion,on)
    stored=DATA[idx]
    for name in ('high_speed','hi_torque','lo_torque','amp'):
        check(float(stored[name])==data[name],('changed motion',idx,name))
    for key,j in enumerate(z.COLS):
        check(float(stored['boost_'+j])==work.high[:work.n].mean(axis=0)[key],
              ('changed power',idx,j))
    results=[];probes=[]
    for duration in ((.5,2.,10.,58.) if on<1 else (10.,58.)):
        extra=i==9750 and duration==2. and on==.24
        for group,count in ([(1,32),(1,64),(6,32),(30,32)]if extra else [(1,32)]):
            cases,points=evaluate(idx,work if group==1 else work.group(group),
                        duration,count,group,extra and group==1 and count==32)
            results.extend(cases)
            probes.extend(points)
    return results,probes


def run(record=False,workers=1):
    global DATA
    check(1<=workers<=4,'worker limit')
    with LEVELS.open() as fp:DATA=list(csv.DictReader(fp))
    proof=library()
    single=analytic()
    hardware=z.prepare()
    out=[];probes=[]
    with p.j.extended(),get_context('fork').Pool(workers) as pool:
        for j,(seq,point)in enumerate(pool.imap(candidate,enumerate(z.jobs())),1):
            out.extend(seq);probes.extend(point)
            print(j,len(out),max(t['peak_C_50'] for t in seq),flush=True)
    files=p.cc.write('bursts',[('units',out,False),('traces',probes,True),('analytic',single,False)],record)
    receipt('bursts',INPUTS,dict(thermal=proof,hardware=hardware,histories=len(DATA),
            cases=len(out),traces=len(probes)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
