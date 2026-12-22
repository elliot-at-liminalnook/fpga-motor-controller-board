"""Replace the operating force sensor of the previously calibrated hand model."""
import argparse
import ctypes as ct
from functools import lru_cache
from multiprocessing import get_context
from pathlib import Path
import subprocess
import tempfile
from unittest.mock import patch

from . import port as p,handbase as base,coast_compare as cc
from .records import ROOT,EVIDENCE,OUT,check,digest,receipt
from .cohort import rng

np=p.np
B=base.coupled.B
OLD=B.HERE/'sim'
TASKS=(1,2,3,4,5,8,10)
INPUTS=[*base.INPUTS,*p.INPUTS,p.__file__,base.__file__,__file__,EVIDENCE/'handbase.json',
      EVIDENCE/'port.json','reve/lab/port_hand.hpp','reve/controller/observation.h',
      'docs/rev-e/PORT-HAND-TEST.md']
LIB=None
IPS=(12560,12561,12562,12563)
# rate Hz, amplification, transport us, additive offset in gf
OPTIONS={'historic':(0,False,0,0.),'near':(4000,True,25,0.),
   'far':(4000,True,75,0.),'direct':(4000,False,75,0.),'fast':(8000,True,75,0.),
   'direct8':(8000,False,75,0.),'slow':(2000,True,75,0.),
   'behind':(4000,True,425,0.),'warm':(4000,True,75,.39),'cold':(4000,True,75,-.39)}


def build():
    global LIB
    with tempfile.TemporaryDirectory(dir=OUT) as work:
        root=Path(work)
        (root/'m4').mkdir()
        for name in ('step.c','execute.hpp'):
            (root/'m4'/name).write_bytes((B.f.M4/name).read_bytes())
        B.f.carry(root)
        (root/'m4/step.c').rename(root/'carried.inc')
        # Materialize only the two headers and the entry that need redirecting.
        for file in ('main.cpp','control.hpp','measure.hpp','pair.hpp'):
            body=(OLD/file).read_text()
            if file=='measure.hpp':
                assert_one='struct Instruments {'
                before='        // CIC at the controller frame rate'
                check(body.count(assert_one)==1 and body.count(before)==1,'sensor injection')
                body='#include "port_hand.hpp"\n'+body.replace(assert_one,assert_one+'\n    adapter::Sensor wire;')
                body=body.replace(before,'''        if(adapter::port.period) {
            wire.take(tick,raw,r.force_rms,r.force_code,sense,latest);
            z.over=clipped;
            return;
        }
'''+before)
            (root/file).write_text(body)
        command=[*B.f.OPTIONS,'-I',work,'-I',str(OLD),'-I',str(ROOT/'reve/lab'),
                '-I',str(ROOT/'reve/controller'),'main.cpp','-o','wire.so']
        subprocess.run(command,cwd=work,timeout=300,check=True)
        lib=ct.CDLL(str(root/'wire.so'))
        lib.trial.argtypes=B.native('sim').trial.argtypes
        lib.trial.restype=B.I
        lib.port_config.argtypes=[ct.c_uint]*3+[B.A]
        lib.port_config.restype=B.I
        for tool in [lib.port_count,lib.port_oldest]:
            tool.argtypes=[]
            tool.restype=ct.c_uint
        LIB=lib
        return dict(source=digest(root/'measure.hpp'),binary=digest(root/'wire.so'),
                 flags=B.f.OPTIONS,compiler=base.sources()['embed']['compiler'])


@lru_cache
def spec(key):
    rate,amplified,wire,drift=OPTIONS[key]
    if rate:
        config=p.statistics(rate,amplified)
        return (config['sigma_gf']*p.GF,drift*p.GF,1000000//rate,wire,
                   round(config['lag_us']),p.weights(rate,amplified))
    return .00104,0.,0,0,0,np.zeros((2,36))


def operate(key,dev,i,seed):
    noise,shift,rate,delay,lag,sample=spec(key)
    check(not LIB.port_config(rate,delay,lag,sample),'sensor model')
    v=dev.modify(rig={'bias':dev.rig['bias']+shift,
                        'force_rms':dev.rig['force_rms']*(noise/.00104)})
    with patch.object(B,'native',lambda tag:LIB):
        runs=base.h.C.jobs(v,i,seed)
    count,age=LIB.port_count(),LIB.port_oldest()
    if not rate:
        check(count==age==0,'instrument absent')
        if i==0:
            control=base.h.C.jobs(dev,i,seed)
            check(base.h.serialize(runs)==base.h.serialize(control),'historical behavior changed')
    else:check(count>0 and delay+lag<=age<delay+lag+50,'age or delivery')
    return count,age,runs


def trial(job):
    g,i=job
    key=int(rng('confirmation',g,'task',41822).integers(1,1<<30))
    program,station=base.h.L.hardware(key,i,base.stock())
    results=[]
    for tag in OPTIONS:
        records=age=0
        runs={}
        if program:records,age,runs=operate(tag,program,i,key)
        public=dict(page=g,device=i,seed=key,mode=tag,records=records,oldest_us=age,
             refused=int(not program),reason=station.get('refusal',''))
        for k in TASKS:
            row=runs.get(k,{})
            results.append(dict(**public,task=k,won=int(row.get('success',0)),
                 trip=int(row.get('trip',0)),**{z:row.get(z,'') for z in ('peak_N','phase_A','travel_mm',
                 'first_ms','tail_worst_gf','tail_bias_gf','still_gf','up_gf','down_gf','ripple_gf',
                 'relative_gf','detect_ms','false','open_ms','read_rms_gf')}))
    return results


def summarize(samples):
    data=[]
    original=[x for x in samples if x['mode']=='historic']
    for names,collection in cc.group(samples,['mode','task']):
        k=names['task']
        prior=[x for x in original if x['task']==k]
        z=list(zip(collection,prior,strict=True))
        check(all((a['page'],a['device'])==(b['page'],b['device'])for a,b in z),'unpaired outcome')
        delta=[sum(a['won']-b['won']for a,b in z if a['page']==key)for key in IPS]
        def meter(name,q=1.):
            x=[item[name]for item in collection if item[name] is not None and
                    item[name]!=''and np.isfinite(item[name])]
            return np.quantile(np.abs(x),q)if x else ''
        data.append(dict(**names,n=len(collection),wins=sum(i['won']for i in collection),
            refusals=sum(i['refused']for i in collection),trips=sum(i['trip']for i in collection),
            new=sum(a['won']>b['won']for a,b in z),lost=sum(a['won']<b['won']for a,b in z),
            worst_group=min(delta),best_group=max(delta),peak_N=meter('peak_N'),
            peak_A=meter('phase_A'),p95_tail_gf=meter('tail_bias_gf',.95),
            p95_increment_gf=meter('relative_gf',.95),p95_onset=meter('detect_ms',.95),
            count_alarm=sum(i['false']==1 for i in collection),oldest=meter('oldest_us')))
    return data


def run(record=False,workers=1):
    check(1<=workers<=4,'workers')
    with base.linked():
        base.load()
        metadata=build()
        jobs=[(g,k)for g in IPS for k in range(24)]
        out=[]
        with get_context('fork').Pool(workers)as pool:
            for n,part in enumerate(pool.imap(trial,jobs),1):
                out+=part
                if n%8==0:print(n,len(out),flush=True)
    tests=summarize(out)
    files=cc.write('port_hand',[('all',out,True),('scores',tests,False)],record)
    receipt('port_hand',INPUTS,dict(compiled=metadata,conditions=OPTIONS,tasks=len(out),
                delivered=sum(i['records']for i in out if i['task']==1)),record,files)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,default=1)
    parser.add_argument('--record',action='store_true')
    run(**vars(parser.parse_args()))
