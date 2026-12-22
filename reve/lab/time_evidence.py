"""Independent network date intervals. Compare proposal, evidence and actual physical dates."""
import argparse
import ctypes as C
import numpy as np
from . import compile as tool,cohort,coast_compare as cc
from .records import check,receipt,EVIDENCE

INPUTS=[__file__,tool.__file__,cohort.__file__,cohort.PATH,cc.__file__,
       'reve/controller/time_evidence.h','reve/lab/time_evidence.c',
       'docs/rev-e/TIME-EVIDENCE-TEST.md',EVIDENCE/'array.json']
D0=108*8+8*80+4000
U0=108*80+8*8+4000
BLOCK=1542*80
BURST=400
CONDITIONS=('reserved','serialization','timed_switch','last_wire','ramp','one','four','two_sides',
            'ramp_queue','slow_path','stall','late','damaged','split','fast','optimistic',
            'hidden_fast','shared','silent_master','silent_counter')
BROKEN={'fast','optimistic','hidden_fast','shared','silent_master','silent_counter','split'}


def engine():
    p,info=tool.build('dates',['reve/lab/time_evidence.c'],c=True,shared=True)
    lib=C.CDLL(str(p))
    call=lib.sweep_dates
    call.argtypes=[C.c_void_p]*3+[C.c_uint,C.c_int]
    call.restype=None
    return call,info


def predict(call,inputs,remember):
    inputs=np.ascontiguousarray(inputs,np.int32)
    n=len(inputs)
    check(inputs.shape==(n,12),'observation shape')
    out=np.empty((n,3),np.int32)
    mask=np.empty(n,np.uint32)
    call(inputs.ctypes.data,out.ctypes.data,mask.ctypes.data,n,int(remember))
    return out,mask


def simulate(lot,device,k):
    n=BURST
    idx=np.arange(n)
    r=cohort.rng(lot,device,'link',300)
    def jitter(x):return r.integers(-x,x+1,n)
    host,unit=r.integers(-100,101,(2,n+2))
    if device%4==0:host[:],unit[:]=100,-100
    if device%4==1:host[:],unit[:]=-100,100
    if device%4==2:
        unit[:]=unit[0];host[:]=host[0]
    rate=unit-host
    offset=int(r.integers(-5000000,5000001))
    lo,hi=D0,U0
    # Unknown queue and media delays. No convenient access to the true offset.
    d=D0+r.integers(20,161,n)+r.integers(0,101)
    u=U0+r.integers(20,161,n)+r.integers(0,101)
    drift=np.clip((idx-20)*100,0,15000)*(1 if device%2 else -1)
    force=idx%40==25
    if k=='serialization':lo-=4000;hi-=4000
    if k=='timed_switch':
        # Timestamp correction error remains after removing measured residence.
        d=D0+r.integers(5,45,n);u=U0+r.integers(5,45,n)
    if k=='last_wire':
        lo=hi=110
        d=110+r.integers(5,81,n);u=110+r.integers(5,81,n)
    if k=='one':d[force]+=BLOCK
    if k=='four':u[(idx%40>=25)&(idx%40<29)]+=BLOCK
    if k=='two_sides':d[force]+=BLOCK;u[force]+=BLOCK
    if k=='ramp_queue':d+=abs(drift)*2
    if k=='slow_path':d+=1200;u+=500
    if k=='optimistic':d-=3600
    if k=='hidden_fast':
        d-=3600
        u+=3600
    if k=='fast':rate[100:180]=2400
    phi=offset+np.cumsum(np.r_[0,rate])
    # ns. The true event lies 1.4 ms after t3. Actual times are
    # independently scored. Wall intervals use elapsed master time.
    t2=phi[:n]+np.rint(rate[:n]*d*1e-6).astype(int)
    t3=phi[:n]+np.rint(rate[:n]*.5).astype(int)
    true=phi[1:n+1]+np.rint(rate[1:n+1]*.9).astype(int)
    delta=d+t2+jitter(30)+jitter(30)
    back=t3-u+jitter(30)+jitter(30)
    if k=='shared':delta+=drift;back+=drift
    if k=='silent_master':true+=drift
    if k=='silent_counter':true[force]+=65536
    if k=='split':back[force]+=8000
    if k=='damaged':back[force]=1<<30
    synth=(delta-(110 if k=='last_wire' else D0)+back+(110 if k=='last_wire' else U0))//2
    if k=='ramp':synth+=drift
    build=np.empty((n,12),np.int32)
    build[:]=[0,1100000,1500000,510000,64,100,200,lo,hi,0,0,0]
    build[:,0]=idx+1
    build[:,9:]=np.stack([delta,back,synth],axis=1)
    if k=='stall':build[force,0]-=1
    if k=='late':build[force,2]=2110000
    return build,true,jitter(95),d,u


def test(call,lot,device,k,samples):
    x,true,arrival,d,u=simulate(lot,device,k)
    j=np.arange(len(true))
    cases=[]
    for memory in [False,True]:
        out,mask=predict(call,x,memory)
        possible=(mask&3)==0
        if k not in BROKEN:
            check((abs(out[possible,0]-true[possible])+100<=out[possible,1]).all(),
                  'honest clock outside bound')
        if not memory:
            # Unrestricted offset estimate under the same nominal path correction.
            cases.append(('estimate',x[:,11],np.zeros(len(x),np.uint32),np.zeros(len(x),int)))
        label='recent' if memory else 'single'
        cases.append((label,x[:,11],mask,out[:,2]))
        centered=mask.copy()
        centered[mask==8]=0
        cases.append((label+'_center',out[:,0],centered,out[:,1]))
        if lot=='confirmation' and device==10501:
            for i in j:
                samples.append(dict(case=k,memory=int(memory),seq=int(i+1),fd=d[i],ru=u[i],
                    delta=x[i,9],back=x[i,10],proposal=x[i,11],actual=true[i],path=arrival[i],
                    center=out[i,0],radius=out[i,1],bound=out[i,2],refuse=mask[i]))
    for label,command,reason,bound in cases:
        ok=reason==0
        # Retain wrong proposals even when a different valid date could be generated.
        error=abs(command-true+arrival)
        good=error<=1200
        if label!='estimate' and k not in BROKEN:check(np.all(good[ok]),'incorrect admission')
        def first(cond):return int(j[cond][0])+1 if np.any(cond) else 0
        def peak(data):return int(data.max(initial=0))
        yield dict(lot=lot,device=device,case=k,policy=label,n=len(ok),taken=sum(ok),
            wrong=sum(ok&~good),refused=sum(~ok),valid_refused=sum(~ok&good),
            invalid_refused=sum(~ok&~good),maximum=peak(error[ok]),limit=peak(bound[ok]),
            raw_first=first(~good),first_bad=first(ok&~good),first_reject=first(~ok),
            input=sum(reason==1),conflict=sum(reason==2),uncertain=sum(reason==4),
            unsupported=sum(reason==8))


def run(record=False):
    call,compiler=engine()
    runs=[];samples=[]
    for lot,length in [('development',4),('confirmation',48)]:
        for i in range(10500,10500+length):
            for k in CONDITIONS:runs.extend(test(call,lot,i,k,samples))
    files=cc.write('dates',[('choices',runs,False),('paths',samples,True)],record)
    receipt('dates',INPUTS,dict(compiler=compiler,epochs=BURST,cases=len(runs),
          paths=len(samples),events=BURST*len(runs)//5),record,files)
    print(len(runs),len(samples))


if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--record',action='store_true')
    run(**vars(ap.parse_args()))
