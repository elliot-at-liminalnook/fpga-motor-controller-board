"""Select a thermal common voltage on matched driven waveforms."""
import argparse
import ctypes as ct
from multiprocessing import get_context
from itertools import product
import numpy as np
from . import bursts as b,overrun as a
from .hot_cycle import m,f,h,p,T,check,receipt,EVIDENCE,ROOT,NAMES
from .records import digest,OUT
from .compile import build
from . import floating as fl
from .thermometer import integrate

BASE='reve/lab/prepared_driver.hpp'
SHIFT='reve/controller/common.h'
INPUTS=[*b.INPUTS,b.__file__,BASE,SHIFT,*fl.INPUTS,fl.__file__,a.__file__,
         'reve/lab/thermometer.py',__file__,'docs/rev-e/SHARING-TEST.md',
          EVIDENCE/'bursts.json',EVIDENCE/'hot_cycle-levels.csv']
CHOICES=((0,0,1600),(360,20,1600),(560,32,1600),(720,64,1600),(800,120,1600),
         (720,64,80),(720,64,32),(560,64,80))
LAB=OPTIONS=CONTROL=BOOTS=HEAT=None
PROBE="""
#include "../../controller/common.h"
static thread_local ESharing strategy{};
static thread_local int shift=0;
static thread_local int offset_count=0;
static thread_local int capacity=0;
static thread_local int *pulse_audit=nullptr;
extern "C" int common_profile(int range,int weight,int slope,int *audit,int n) {
    if(!audit){
        int count=offset_count;
        offset_count=0;pulse_audit=nullptr;shift=0;
        return count;
    }
    strategy=ESharing{range,weight,slope,32.f};
    if(!eb_setting(&strategy)||n<1 || pulse_audit)return -1;
    capacity=n;offset_count=0;pulse_audit=audit;shift=0;
    return 0;
}
"""
MODIFY="""
            if(!r->fault){
                int before=(int)s->sent.width[0];
                int v=(int)s->sent.width[1],w=(int)s->sent.width[2];
                if(!pulse_audit || offset_count>=capacity ||
                    !eb_apply(shift,s->sent.valid,s->sent.width)){
                    r->fault=ep_fail(&s->h,E_STATE);return;
                }
                int changed=(int)s->sent.width[0]-before;
                if((int)s->sent.width[1]-v!=changed || (int)s->sent.width[2]-w!=changed)
                    {r->fault=ep_fail(&s->h,E_STATE);return;}
                pulse_audit[offset_count++]=changed;
                // The null component cancels from the stationary-frame
                // history. Leave uncorrected[] without this integer.
            }
"""


def library():
    global LAB,OPTIONS,CONTROL,BOOTS,HEAT
    CONTROL,base=m.library()
    origin=OUT/'heatmotion'
    folder=OUT/'sharing'
    folder.mkdir(exist_ok=True)
    for name,value in base['instrument'].items():
        path=origin/name
        check(digest(path)==value,'pulse meter')
        code=path.read_text()
        if name=='slots.cpp':
            code=a.changed(code,('"../../lab/prepared_driver.hpp"','"driver.hpp"'))
        (folder/name).write_text(code)
    api=a.changed((ROOT/'reve/lab/short_case.h').read_text(),
        ('"../controller/prepared.h"','"../../controller/prepared.h"'),
        ('"../controller/advance.h"','"../../controller/advance.h"'),
        ('enum { EP_ANGLE',PROBE+'\nenum { EP_ANGLE'),
        ('            if(!r->fault) {',MODIFY+'            if(!r->fault) {'),
        ('case EP_RETIRE:', '''case EP_RETIRE:
            shift=eb_offset(&strategy,shift,s->sent.stat,s->h.command);'''))
    (folder/'short_case.h').write_text(api)
    (folder/'driver.hpp').write_text((ROOT/BASE).read_text())
    so,meta=build('sharing',[folder/'slots.cpp'],shared=True)
    LAB=m.connect(so)
    OPTIONS=ct.CDLL(str(so)).common_profile
    OPTIONS.argtypes=[ct.c_int]*3+[ct.c_void_p,ct.c_int]
    OPTIONS.restype=ct.c_int
    path,gate=build('floating',[fl.C],c=True,shared=True)
    BOOTS=fl.executable(path)
    HEAT=f.Map()
    return dict(pulse=meta,gate=gate,original=base,changed={k:digest(folder/k)
            for k in ('slots.cpp','short_case.h','driver.hpp')})


def run_one(x,z,inputs,choice):
    changes=np.full(len(inputs)*3,-9999,dtype=np.int32)
    err=OPTIONS(*CHOICES[choice],changes.ctypes.data,len(changes))
    check(err==0,'bias setup')
    try:
        (code,w),log=m.acquired(LAB[0],len(inputs),lambda:p.evaluate(LAB[1],x,z,inputs))
    finally:size=OPTIONS(0,0,0,None,0)
    n=len(w['peak'])
    check(3*n<=size<=3*n+3 and len(log['rising'])>=3*n,'bias samples')
    if not n:return code,w,{},changes[:0]
    q=f.cut(log,0,n)
    m.check_history(q,w['rms_sum'],w['peak'])
    return code,w,q,changes[:3*n]


def battery(q):
    name,case,part,nf=fl.PROFILES[4]
    check(name=='low_drop','charger')
    model=fl.r.Pulse(case,part,1.,nf=nf)
    lo=100.
    out=0
    for j in range(3):
        raw,current=fl.waveform(q,model,j,'center')
        recovered=fl.apply(BOOTS,model,raw,4.45)
        lo=min(lo,np.min(recovered[:,:2]))
        out+=int(np.sum(recovered[:,2]>model.path.end))
    return lo,out


def metrics(choice,x,z,inputs,schedule,verify=False):
    code,w,q,shifts=run_one(x,z,inputs,choice)
    n=len(w['peak'])
    check(n>0,'no motion')
    if verify:
        ((old,baseline),original)=m.acquired(CONTROL[0],len(inputs),lambda:p.evaluate(CONTROL[1],x,z,inputs))
        check(old==code and all(np.array_equal(w[k],baseline[k])for k in w)and
              all(np.array_equal(q[k],original[k][:3*n])for k in q),'baseline changed')
    peak=np.max(w['peak'])
    bootstrap,out=battery(q)
    bad=code!=0 or peak>72. or bootstrap<3.8 or out>0
    result=dict(method=choice,fault=code,n=n,peak=peak,gate=bootstrap,out=out,
            clipped=int(sum(w['limited'])),shift=max(abs(shifts)),steps=int(np.count_nonzero(shifts)),
            swing=max(abs(np.diff(shifts))),verify=int(verify))
    for label,(start,end) in schedule.items():
        if end>n or label=='accelerate':continue
        goal=inputs[start,3]
        subset=slice(start+40,end)
        delta=w['q'][subset]-goal
        result[label+'_err']=np.sqrt(np.mean(delta*delta))
        result[label+'_mean']=np.mean(delta)
        result[label+'_u']=np.sqrt(np.mean(w['u'][subset]**2))
        bad=bad or result[label+'_err']>max(1.,.1*abs(goal))
    result['bad']=int(bad)
    start,end=schedule['push']
    if n>=end and np.max(q['max_A'])<=72.:
        smooth=HEAT.calc(q)
        chips=np.column_stack((smooth.high,smooth.low))
        bank=(chips.sum(axis=1)+smooth.drive.sum(axis=1)+(f.SENSE+f.TRACE)*q['mid_A2'].sum(axis=1)/T)
        board=sum(r*integrate(chips,T,r*cap)for r,cap in b.c.FOSTER['board'])
        duty=(q['down_at']-q['up_at'])/T
        segment=slice(start*3,end*3)
        local=chips[segment]
        maximum=np.max(local.mean(axis=0))
        result.update(average=maximum,instant=local.max(),local=np.max((board+5.*chips)[segment]),
                   fast_K=np.max((board+5.*integrate(chips,T,.002))[segment]),
                   slow_K=np.max((board+5.*integrate(chips,T,.02))[segment]),
                   total_W=np.mean(bank[segment]),low_duty=duty.min(),high_duty=duty.max(),
                   qmax=max(abs(w['q'][start+40:end]-inputs[start,3])),
                   qread=np.mean(w['read_q'][start+40:end]-w['q'][start+40:end]),
                   chip=NAMES[int(np.argmax(local.mean(axis=0)))],
                   phase=np.max(np.sqrt(np.mean(q['mid_A2'][segment],axis=0)/T)),
                   boost_peak=max(w['peak'][start:end]))
    return result


def fixture(i,spec,lot):
    z=h.explicit(spec)
    x=p.configuration(LAB[-1],lot,i,z)
    check(x.d.accepted,'profile')
    schedule,inputs=p.command(z)
    inputs[:,3]*=8./z.gear
    return x,z,inputs,schedule


def select():
    for i,(dev,velocity) in enumerate(product(range(9940,9946),(0.,12.,24.))):
        yield i,'selection',dev,p.Load(stage='G',motor='H',gear=8,factor_L=.55,
                          velocity=velocity,plateau=.08),list(range(len(CHOICES)))


def task(job):
    i,lot,device,spec,options=job
    fxt=fixture(device,spec,lot)
    base=dict(id=i,device=device,gear=spec.gear,motor=spec.motor,speed=spec.velocity,
          condition=spec.factor_K,angle=fxt[0].b.initial,job=lot)
    return [dict(**base,**metrics(j,*fxt,verify=j==0)) for j in options]


def summarize(data):
    select=[]
    for key,rows in p.cc.group(data,['method']):
        complete=all('local'in t for t in rows)
        if not complete:
            select.append(dict(**key,failed=sum(t['bad']for t in rows)))
            continue
        select.append(dict(**key,failed=sum(t['bad']for t in rows),
            max_err=max(t['push_err'] for t in rows),gate=min(t['gate']for t in rows),
            high=max(t['peak']for t in rows),mean_load=np.mean([t['total_W']for t in rows]),
            worst_local=max(t['local']for t in rows),mean_local=np.mean([t['local']for t in rows]),
            mean_fast=np.mean([t['fast_K']for t in rows])))
    candidates=[u for u in select if u['failed']==0 and 'mean_local'in u]
    check(candidates,'all rejected')
    win=min(candidates,key=lambda r:(r['worst_local'],r['mean_fast'],r['method']))
    return select,win['method']


def collect(workers,jobs):
    with p.j.extended(),get_context('fork').Pool(workers)as pool:
        output=[]
        for i,values in enumerate(pool.imap(task,jobs),1):
            output.extend(values)
            print(i,len(output),flush=True)
    return output


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    tools=library()
    rows=collect(workers,select())
    result,win=summarize(rows)
    files=p.cc.write('sharing',[('units',h.land.columns(rows),True),
                              ('selection',h.land.columns(result),False)],record)
    receipt('sharing',INPUTS,dict(compiler=tools,count=len(rows),choices=CHOICES,
             winner=int(win)),record,files)


if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--workers',type=int,default=1)
    cli.add_argument('--record',action='store_true')
    run(**vars(cli.parse_args()))
